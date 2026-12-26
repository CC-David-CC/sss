"""When should a reader receive the other request's low bit?"""

import torch
from torch import nn
from torch.nn import functional as F

from sss.suites.ascii_school.chat import END_TURN
from sss.suites.ascii_school.dnpa_compose import bits, resolve
from sss.suites.ascii_school import dnpa_exposure, dnpa_quota
from sss.suites.ascii_school.dnpa_share import ARMS, MODES, masks
from .dnpa_compose import read
from .dnpa_context import clock, step_optimizer
from .dnpa_field_train import address, losses
from .dnpa_probe import logp


def encode(variants, device, practice=False):
    original = variants["original"]
    result = {}
    for name, rows in variants.items():
        examples = []
        for mode in ([None] if practice else MODES.values()):
            for i, row in enumerate(rows):
                src = original[i]
                q = list(src["queries"][0])
                if name in ("low0", "low1"):
                    q[int(name[-1])] ^= 1
                op = src["operation"] if practice else tuple(n ^ src["tag"] for n in mode)
                route = masks(q, row["tag"], op)
                answer = [[78, *(48+x for x in resolve(row["pair"], m, 0)), END_TURN] for m in route]
                examples.append(dict(facts=row["facts"], start=row["start"], tags=row["tags"],
                                     paths=[row["path"] + (-1,)*(3-len(row["path"]))], values=row["values"],
                                     request=[bits(v) for v in q], operation=op, answer=answer,
                                     truth=[bits(v) for v in route], need=[x ^ row["tag"] for x in op]))
        result[name] = {k: torch.tensor([e[k] for e in examples], device=device) for k in examples[0]}
    return result


def panel(rows, device):
    return encode(dict(rows, low0=rows["original"], low1=rows["original"]), device)


def permute(x, practice):
    if practice:
        return x.roll(5, 0)
    # Permute the four operations within each table. Each offset occurs equally often.
    rows = x.view(4, -1, 2)
    offset = torch.arange(rows.size(1), device=x.device)
    return rows[(torch.arange(4, device=x.device)[:, None]+offset) % 4, offset].view_as(x)


class Policy(nn.Module):
    def __init__(self):
        super().__init__()
        self.gates = nn.Parameter(torch.full((2, 4), .1))
        self.choice = nn.Sequential(nn.Linear(4, 32), nn.GELU(), nn.Linear(32, 1))
        self.register_buffer("totals", torch.zeros(2, 4))
        self.register_buffer("counts", torch.zeros(2, 4))

    def forward(self, data, tag, opened, hard):
        q = data["request"]
        own = 2*q[..., 2].float()-1
        x = torch.stack((own, own.flip(1)*opened, 2*data["operation"]-1,
                         (2*tag-1).expand_as(own)), -1)
        low = self.choice(x).squeeze(-1)
        high = q[..., :2] ^ tag[..., None]
        p = (low > 0).float() if hard else low.sigmoid()
        return torch.cat((high.float(), p[..., None]), -1)


def gate_inputs(net, data):
    pair, index = address(net, data)
    tag = data["tags"].gather(1, index[:, None])
    features = F.one_hot(2*data["operation"]+tag, 4).float()
    return pair, tag, features


class Run:
    arms = ARMS
    exposure = 0

    def __init__(self, net, seed, arm, device):
        if arm not in self.arms:
            raise ValueError("Unknown treatment")
        self.credit = arm.removeprefix("open_")
        self.net, self.arm, self.device, self.step = net, arm, device, 0
        torch.manual_seed(seed+6000)
        self.policy = Policy().to(device)
        self.opt = torch.optim.AdamW([dict(params=self.policy.choice.parameters(), lr=.02),
                                      dict(params=[self.policy.gates], lr=.1, weight_decay=0.)], weight_decay=.01)

    def decide(self, data, tag, features, practice):
        logit = (self.policy.gates*features).sum(-1)
        oracle = (data["operation"] ^ tag).float()
        shuffled = permute(oracle, practice)
        opened = {"oracle": oracle, "shuffle": shuffled, "always": torch.ones_like(logit),
                  "never": torch.zeros_like(logit)}.get(self.arm, (logit > 0).float())
        if practice and self.arm.startswith("open_") and self.step < self.exposure:
            opened = torch.ones_like(logit)
        return opened, logit.sigmoid()

    def gate_loss(self, signal, probability):
        return (signal*probability).mean()

    def update(self, data):
        p, net = self.policy, self.net
        self.opt.zero_grad(set_to_none=True)
        pair, tag, features = gate_inputs(net, data)
        opened, probability = self.decide(data, tag, features, True)
        table = p.totals/p.counts.clamp_min(1)
        forecast = (features*table).sum(-1)
        shifted = (features*table.roll(2, 1)).sum(-1)  # invert operation only
        predictions = dict(reader=forecast, shift=shifted)
        if self.exposure:
            predictions["mean"] = (p.totals.sum()/p.counts.sum().clamp_min(1)).expand_as(forecast)
        leaf = opened.detach().requires_grad_()
        choice = p(data, tag, leaf, False)
        target = data["answer"]
        cost = losses(net, read(net, pair, choice), target)
        local, = torch.autograd.grad(cost.sum(), leaf, retain_graph=True)
        with torch.no_grad():
            alternative = p(data, tag, 1-opened, False)
            other = losses(net, read(net, pair, alternative), target)
            delta = (cost-other)*(2*opened-1)
        signals = dict(ste=local, exact=delta, **predictions)
        signal = signals.get(self.credit, torch.zeros_like(delta))
        # Only the observed branch teaches digit choice. Gate credit is a
        # separate derivative, including the same marginal cost in learned arms.
        charge = .01 if self.credit in signals else 0.
        objective = cost.mean()+self.gate_loss(signal.detach()+charge, probability)
        objective.backward()
        step_optimizer(self.opt, p.parameters())
        with torch.no_grad():
            if self.exposure:
                p.totals.mul_(.8)
                p.counts.mul_(.8)
            p.totals.add_((features*delta[..., None]).sum(0))
            p.counts.add_(features.sum(0))
            def stats(x):
                return [float(v) for v in ((x*delta).sum(), x.square().sum(), delta.square().sum(),
                                           (x-delta).square().sum(), ((x+.01)*(delta+.01)>0).sum())]
            event = dict(step=self.step+1, nll=float(cost.mean()), open=int(opened.sum()),
                         ste=stats(local), **{k: stats(v) for k, v in predictions.items()})
        self.step += 1
        return event

    def state(self, spec):
        return dict(spec=spec, step=self.step, weights=self.policy.state_dict(), opt=self.opt.state_dict(),
                    cpu=torch.get_rng_state(), cuda=torch.cuda.get_rng_state() if self.device == "cuda" else None)

    def restore(self, state, spec):
        if state["spec"] != spec or not 0 <= state["step"] <= 96:
            raise ValueError("Wrong run")
        self.policy.load_state_dict(state["weights"])
        self.opt.load_state_dict(state["opt"])
        self.step = state["step"]
        torch.set_rng_state(state["cpu"])
        if self.device == "cuda":
            torch.cuda.set_rng_state(state["cuda"])


class ExposureRun(Run):
    arms = dnpa_exposure.ARMS
    exposure = dnpa_exposure.OPEN


class QuotaRun(ExposureRun):
    arms = dnpa_quota.ARMS

    def __init__(self, net, seed, arm, device):
        super().__init__(net, seed, arm, device)
        self.schedule = "free"
        if "_" in arm:
            self.schedule, self.credit = arm.split("_")
        self.allocations = self.policy.gates.new_tensor(dnpa_quota.PAIRS)

    def gate_loss(self, signal, probability):
        # In a balanced batch each role has a fixed expected access count.
        # Remove a constant per role so uniform credit gives exactly zero.
        return ((signal-signal[:1])*probability).mean()

    def decide(self, data, tag, features, practice):
        # Enumerate the six two-context subsets separately for each role.
        # Each read depends only on that role's table and its own context.
        if practice and not (features.sum(0) == 4).all():
            raise ValueError("Retrieved contexts violate practice quota")
        scores = self.policy.gates @ self.allocations.T
        hard = self.allocations[scores.argmax(-1)]
        soft = scores.softmax(-1) @ self.allocations
        gate = (hard*features).sum(-1)
        marginal = (soft*features).sum(-1)
        oracle = (data["operation"] ^ tag).float()
        fixed = {"always": torch.ones_like(gate), "zero": torch.ones_like(gate),
                 "never": torch.zeros_like(gate), "oracle": oracle, "shuffle": permute(oracle, practice)}
        forced = dnpa_quota.override(self.schedule, self.step) if practice else None
        opened = fixed.get(self.arm, gate) if forced is None else torch.full_like(gate, float(forced))
        return opened, marginal


@torch.no_grad()
def evaluate(run, inputs):
    start = clock(run.device)
    net = run.net
    edits = {}
    for name, data in inputs.items():
        pair, tag, features = gate_inputs(net, data)
        gate, _ = run.decide(data, tag, features, False)
        choice = run.policy(data, tag, gate, True)
        code = read(net, pair, choice)
        y = net.greedy(code)
        truth = data["answer"]
        ll = logp(net, code, truth)
        hit = (y == truth).all(-1)
        if name == "original":
            base, correct, target, old, scores, opened = y, hit, truth, code, ll, gate
            need = data["need"].bool()
            groups = hit.all(1)
            forced = net.greedy(read(net, pair, data["truth"].float()))
            result = dict(both=int(groups.sum()), readers=hit.sum(0).tolist(), nll=float(-ll.mean()/5),
                          routes=int((choice == data["truth"]).all(-1).all(-1).sum()),
                          forced=int((forced == truth).all(-1).all(-1).sum()),
                          opened=[int(gate[need].sum()), int(gate[~need].sum())])
            if run.exposure:
                swaps = {}
                for label, override in (("always", torch.ones_like(gate)), ("never", torch.zeros_like(gate)),
                                        ("oracle", (data["operation"] ^ tag).float())):
                    route = run.policy(data, tag, override, True)
                    pred = net.greedy(read(net, pair, route))
                    passed = (pred == truth).all(-1).all(-1)
                    swaps[label] = dict(both=int(passed.sum()), rescued=int((passed & ~groups).sum()),
                                        lost=int((~passed & groups).sum()))
                result["swaps"] = swaps
            continue
        groups &= hit.all(1)
        changed = (truth != target).any(-1)
        if name in ("low0", "low1"):
            j = int(name[-1])
            expected = need.clone()
            expected[:, j] = ~expected[:, j]
        else:
            expected = torch.full_like(need, name in ("key", "relation", "needed"))
        if not torch.equal(changed, expected):
            raise ValueError("Invalid intervention")
        flips = (y != base).any(-1)
        a = scores-logp(net, old, truth)
        b = logp(net, code, target)-ll
        e = dict(both=(hit & correct).sum(0).tolist(), flips=flips.sum(0).tolist(),
                 state=(code-old).norm(dim=-1).mean(0).tolist(), gate=(gate != opened).sum(0).tolist())
        if changed.any():
            e.update(directional=int(((a > 0) & (b < 0) & changed).sum()),
                     before=float(a[changed].mean()), after=float(b[changed].mean()))
        if name in ("low0", "low1"):
            other = 1-j
            for label, mask in (("relevant", need[:, other]), ("nuisance", ~need[:, other])):
                e[label] = dict(count=int(mask.sum()), both=int((hit & correct)[mask, other].sum()),
                                flips=int(flips[mask, other].sum()),
                                state=float((code-old)[mask, other].norm(dim=-1).mean()))
        edits[name] = e
    mode = groups.view(4, -1)
    joint = mode.all(0)
    result.update(groups=int(joint.sum()), modes=dict(zip(MODES, mode.sum(1).tolist(), strict=True)),
                  mask=joint.int().tolist(), edits=edits, probe_s=clock(run.device)-start)
    return result
