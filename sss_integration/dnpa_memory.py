"""Write once, read at steps four and 64. All parameters stay fixed across chunks."""

import torch
from torch import nn
from torch.nn import functional as F

from sss.suites.ascii_school.dnpa_memory import ARMS, CUTS
from .dnpa_binding import Binding, inputs, labels
from .dnpa_chunks import backward
from .dnpa_context import clock, step_optimizer
from .dnpa_field_train import losses


class Memory(Binding):
    def __init__(self):
        super().__init__()
        self.cell = nn.Linear(128, 128)
        self.depth = 64

    def write(self, values, tag, q):
        slots, w = super().forward(values, tag, q, False)
        return slots.sum(2), w

    def advance(self, h):
        return h + .01 * self.cell(h).tanh()

    def forward(self, values, tag, q, masked):
        if masked or self.depth < 4:
            raise ValueError("Invalid probe")
        h, w = self.write(values, tag, q)
        for i in range(self.depth):
            h = self.advance(h)
            if i == 3:
                ready = h[:, 0]
        return torch.stack((ready, h[:, 1]), 1).unsqueeze(2), w


class Predictor(nn.Module):
    def __init__(self):
        super().__init__()
        self.head = nn.Sequential(nn.Linear(3*128+5, 128), nn.GELU(), nn.Linear(128, 128))
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)
        self.register_buffer("mean", torch.zeros(len(CUTS), 128))
        self.register_buffer("counts", torch.ones(4, 2))

    def features(self, h, end, refs, state, arm):
        depth = torch.full_like(h[:, :1], end/64)
        context = torch.cat((refs.flatten(1), F.one_hot(state, 4).float()), 1)
        if arm == "dni":
            context = torch.zeros_like(context)
        if arm == "shifted":
            context = context.roll(1, 0)
        return torch.cat((h, depth, context), 1)

    def use(self, state):
        c = self.counts[state]
        return c[:, 1] / c.sum(1)

    @torch.no_grad()
    def estimate(self, h, end, refs, state, arm):
        if arm == "mean":
            return self.mean[end//4-1].expand_as(h)
        if arm in ("semantic", "shuffle"):
            use = self.use(state)
            if arm == "shuffle":
                use = use.roll(1, 0)
            target = torch.lerp(refs[:, 0], refs[:, 1], use[:, None])
            # d mean((h - target)^2) / dh, treating target as fixed.
            return 2*(h-target)/h.numel()
        return self.head(self.features(h, end, refs, state, arm))/1000


def vector(parameters):
    return torch.cat([p.grad.flatten() if p.grad is not None else torch.zeros_like(p).flatten()
                      for p in parameters])


def statistics(predicted, actual):
    x, y = predicted.flatten(1), actual.flatten(1)
    return torch.stack(((x*y).sum(1), x.square().sum(1), y.square().sum(1),
                        (x-y).square().sum(1)), 1)


class Run:
    def __init__(self, net, seed, arm, device):
        if arm not in ARMS:
            raise ValueError("Unknown credit arm")
        self.net, self.device, self.arm = net, device, arm
        torch.manual_seed(seed + 4000)
        self.model = Memory().to(device)
        self.pred = Predictor().to(device)
        self.opt = torch.optim.AdamW([dict(params=self.model.banks.parameters(), lr=.005),
                                      dict(params=self.model.cell.parameters(), lr=.001),
                                      dict(params=[self.model.gate], lr=.2)], weight_decay=.01)
        self.teacher = torch.optim.AdamW(self.pred.parameters(), lr=.001, weight_decay=.01)
        self.step = 0

    def state(self, spec):
        return dict(spec=spec, step=self.step, weights=self.model.state_dict(), pred=self.pred.state_dict(),
                    opt=self.opt.state_dict(), teacher=self.teacher.state_dict(), cpu=torch.get_rng_state(),
                    cuda=torch.cuda.get_rng_state() if self.device == "cuda" else None)

    def restore(self, saved, spec):
        if saved["spec"] != spec or not 0 <= saved["step"] <= 48:
            raise ValueError("Wrong run")
        for name, component in (("weights", self.model), ("pred", self.pred),
                                ("opt", self.opt), ("teacher", self.teacher)):
            component.load_state_dict(saved[name])
        self.step = saved["step"]
        torch.set_rng_state(saved["cpu"])
        if self.device == "cuda":
            torch.cuda.set_rng_state(saved["cuda"])

    def update(self, data, entry):
        net, model, pred, arm = self.net, self.model, self.pred, self.arm
        start = clock(self.device)
        q = torch.tensor(entry["query"], device=self.device)
        values, tag = inputs(net, data)
        state = 2*q + tag
        v = values[:, 1:]
        refs = net.produce(torch.stack((v*0, v*0, v), -1)).detach()
        calls = 0
        estimates, states, nll = {}, {}, {}
        mode = {"exact": "checkpoint", "chunk": "chunk", "suffix": "suffix"}.get(arm, "inject")

        def transition(h, t):
            nonlocal calls
            calls += 1
            if t == 0:
                h, _ = model.write(values, tag, q)
            return model.advance(h)

        def local(h, end):
            if end in CUTS:
                states[end] = h[:, 1].detach()
            if end == 4:
                cost = losses(net, h[:, 0], data["answer"][:, 0])
            elif end == 64:
                answer, _ = labels(data, q)
                cost = losses(net, h[:, 1], answer)
            else:
                return h.sum()*0
            nll[end] = cost.detach()
            return cost.mean()

        def future(h, end):
            credit = pred.estimate(h[:, 1], end, refs, state, arm)
            estimates[end] = credit
            return torch.stack((torch.zeros_like(credit), credit), 1)

        zero = refs.new_zeros(len(q), 2, 128)
        self.opt.zero_grad(set_to_none=True)
        value, _ = backward(transition, local, zero, 64, 4, mode,
                            future=future if mode == "inject" else None)
        provisional = clock(self.device)
        count = calls
        params = list(model.parameters())
        grads = [p.grad for p in params]
        used = vector(params)
        self.opt.zero_grad(set_to_none=True)
        reference, targets = backward(transition, local, zero, 64, 4, "full", capture=True)
        expected = vector(params)
        actual = torch.stack([targets[i][:, 1] for i in CUTS])
        if count != (128 if arm == "exact" else 64) or calls != count+64:
            raise ValueError("Unexpected recurrent work")
        torch.testing.assert_close(value, reference)
        if arm == "exact":
            torch.testing.assert_close(used, expected)
        if mode == "inject":
            estimated = torch.stack([estimates[i] for i in CUTS])
        else:
            estimated = actual if arm == "exact" else torch.zeros_like(actual)
        boundary = statistics(estimated, actual)
        gradients = statistics(used[None], expected[None])[0]
        for p, g in zip(params, grads, strict=True):
            p.grad = g
        measured = clock(self.device)
        step_optimizer(self.opt, params)
        applied = clock(self.device)
        # Only now may current practice outcomes update future estimates.
        answer, field = labels(data, q)
        if arm in ("dni", "context", "shifted"):
            features = torch.stack([pred.features(states[i], i, refs, state, arm) for i in CUTS])
            self.teacher.zero_grad(set_to_none=True)
            F.mse_loss(pred.head(features), 1000*actual).backward()
            step_optimizer(self.teacher, pred.parameters())
        if arm == "mean":
            pred.mean.lerp_(actual.mean(1), 1/(self.step+1))
        winner_correct = None
        if arm in ("semantic", "shuffle"):
            winner = losses(net, refs, answer[:, None].expand(-1, 2, -1)).argmin(-1)
            pred.counts.add_(F.one_hot(2*state+winner, 8).sum(0).view(4, 2))
            winner_correct = int((winner == field).sum())
        end = clock(self.device)
        self.step += 1
        if not torch.equal(data["oracle"], tag):
            raise ValueError("Incorrect practice tag")
        return dict(step=self.step, ready=float(nll[4].mean()), late=float(nll[64].mean()),
                    fields=[float(nll[64][field == j].mean()) for j in (0, 1)],
                    winner=winner_correct, boundary=boundary.tolist(), gradient=gradients.tolist(),
                    calls=count, reference_calls=calls-count, production=provisional-start+applied-measured,
                    shadow=measured-provisional, predictor=end-applied)
