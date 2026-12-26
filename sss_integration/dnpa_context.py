"""Fixed-route optimization with a query-conditioned boundary predictor."""

from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from .dnpa_student import MANIFEST, Predictors, Student, WIDTH
from .dnpa_train import credit


class Context(Predictors):
    """Predict the derivative at each read before distributing it to rows."""

    def __init__(self):
        super().__init__()
        self.local = nn.Sequential(nn.Linear(WIDTH + 8 + 12 + 3, 192), nn.GELU(),
                                   nn.Linear(192, WIDTH))
        nn.init.zeros_(self.local[-1].weight)
        nn.init.zeros_(self.local[-1].bias)

    def contextual(self, packet, weights, starts, paths):
        if paths.size(1) > 3 or starts.shape != paths.shape[:2]:
            raise ValueError("Invalid query context")
        state = weights.detach() @ packet.detach()
        bits = torch.arange(8, device=packet.device)
        key = (starts.unsqueeze(-1) >> bits) & 1
        relations = F.one_hot(paths + 1, 4).flatten(-2)
        ids = torch.arange(paths.size(1), device=packet.device)
        consumers = F.one_hot(ids, 3).expand(len(packet), -1, -1)
        x = torch.cat((state, key.float(), relations.float(), consumers.float()), -1)
        return self.local(x) / 1000

    def predict(self, packet, weights, starts, paths):
        plain = self(packet, weights)
        local = self.contextual(packet, weights, starts, paths)
        gates = weights.detach().unsqueeze(-1)
        return plain, gates * local.unsqueeze(2), gates * local.roll(1, 0).unsqueeze(2)


def step_optimizer(opt, parameters):
    norm = torch.nn.utils.clip_grad_norm_(parameters, 1., error_if_nonfinite=True)
    opt.step()
    return norm


def clock(device):
    if device == "cuda":
        torch.cuda.synchronize()
    return perf_counter()


class Training:
    def __init__(self, seed, arm, device, dropout=0.):
        torch.manual_seed(seed)
        self.arm, self.device = arm, device
        self.student = Student(dropout).to(device)
        self.predictor = Context().to(device)
        self.up = list(self.student.digit.parameters()) + list(self.student.producer.parameters())
        names = {id(p) for p in self.up}
        self.down = [p for p in self.student.parameters() if id(p) not in names]
        self.optimizers = [torch.optim.AdamW(p, lr=.001, weight_decay=.01)
                           for p in (self.up, self.down, self.predictor.parameters())]
        self.cursor = 0

    def update(self, data):
        model, heads, arm = self.student.train(), self.predictor, self.arm
        producer, decoder, fit = self.optimizers
        begin = clock(self.device)
        for opt in self.optimizers:
            opt.zero_grad(set_to_none=True)
        packet = model.produce(data["facts"])
        _, weights = model.route(data["facts"], data["start"], data["paths"], "fixed")
        if weights.size(1) != len(MANIFEST.consumers):
            raise ValueError("Expected both consumers")
        leaves = {name: packet.detach().clone().requires_grad_() for name in MANIFEST.consumers}
        start_predict = clock(self.device)
        keys = data["start"][:, None].expand(-1, weights.size(1))
        plain, predicted, shifted = heads.predict(packet, weights, keys, data["paths"])
        prediction = predicted.detach().mean(1)
        ready = clock(self.device)

        def apply(signal):
            # All targets and predictions are per-example derivatives.
            packet.backward(signal / len(packet))
            return step_optimizer(producer, self.up)

        if arm == "early":
            upstream_norm = apply(prediction)
        start_teacher = clock(self.device)
        reads = torch.stack([(w.unsqueeze(-1) * leaves[name]).sum(1) for name, w in
                             zip(MANIFEST.consumers, weights.unbind(1), strict=True)], 1)
        logits = model.teacher(reads, data["answer"])
        loss = F.cross_entropy(logits.flatten(0, -2), data["answer"].flatten())
        loss.backward()
        parts = torch.stack([leaves[k].grad for k in MANIFEST.consumers], 1).detach()
        parts *= len(packet) * len(MANIFEST.consumers)
        observed = clock(self.device)
        if arm != "early":
            if arm == "context":
                signal = prediction
            elif arm == "shifted":
                signal = shifted.detach().mean(1)
            else:
                signal = credit("bp" if arm == "dropout" else arm, parts,
                                dict(plain, conditioned=predicted))
            upstream_norm = apply(signal) if signal is not None else 0.
        step_optimizer(decoder, self.down)
        start_fit = clock(self.device)
        objective = heads.fit(plain, parts) + ((1000 * (predicted - parts)) ** 2).mean()
        objective.backward()
        step_optimizer(fit, heads.parameters())
        self.cursor += 1
        end = clock(self.device)
        return dict(nll=float(loss.detach()), up_norm=float(upstream_norm),
                    elapsed=end - begin, predict=ready - start_predict,
                    early_update=start_teacher - ready if arm == "early" else 0.,
                    downstream=observed - start_teacher, fit=end - start_fit,
                    upstream_first=arm == "early")

    def snapshot(self, contract, restart=True):
        state = dict(model=self.student.state_dict(), heads=self.predictor.state_dict(),
                     cursor=self.cursor, contract=contract)
        if restart:
            state.update(optimizers=[o.state_dict() for o in self.optimizers],
                         cpu_rng=torch.get_rng_state(),
                         cuda_rng=torch.cuda.get_rng_state() if self.device == "cuda" else None)
        return state

    def restore(self, state, contract, cursor):
        if state["contract"] != contract or state["cursor"] != cursor:
            raise ValueError("Restart identity mismatch")
        if int(state["heads"]["count"]) != cursor * 32 * 2 * 24:
            raise ValueError("Restart target count mismatch")
        self.student.load_state_dict(state["model"])
        self.predictor.load_state_dict(state["heads"])
        for opt, values in zip(self.optimizers, state["optimizers"], strict=True):
            opt.load_state_dict(values)
        torch.set_rng_state(state["cpu_rng"].cpu())
        if self.device == "cuda":
            torch.cuda.set_rng_state(state["cuda_rng"].cpu())
        self.cursor = cursor
