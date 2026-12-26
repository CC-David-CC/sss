"""Infer the requested use from previous outcomes before pending-reader execution."""

import torch

from sss.suites.ascii_school.dnpa_forecast import ARMS, lag
from .dnpa_binding import Run, derivative, inputs, labels, main
from .dnpa_context import clock, step_optimizer
from .dnpa_field_train import losses
from .dnpa_readers import Edge, Reconciliation
from .dnpa_student import MANIFEST


class ForecastRun(Run):
    def __init__(self, net, seed, arm, device):
        super().__init__(net, seed, arm, device)
        self.execution = f"{seed}-{arm}"
        self.delay = lag(arm)
        self.counts = torch.ones(4, 2, dtype=torch.long, device=device)
        self.history = []

    def prepare(self, values, tag, query, perm, packet):
        # The history contains only completed candidate comparisons, never current labels.
        if self.step >= self.delay:
            self.counts.add_(self.history[self.step-self.delay])
        state = 2*query[:16] + tag[:16]
        count = self.counts[state]
        probability = count[:, 1].float() / count.sum(1)
        candidates = values[:16, 1:]
        refs = self.net.produce(torch.stack((0*candidates, 0*candidates, candidates), -1))
        arm = self.arm
        weight = probability
        if arm == "rule":
            weight = (query ^ tag)[:16].float()
        elif arm == "shuffle":
            weight = probability[perm]
        elif arm == "uniform":
            weight = torch.full_like(probability, .5)
        # A whole-batch wait avoids mixing two AdamW steps or versions.
        decision = "wait" if arm in ("exact", "query") else "zero" if arm == "ready" else "forecast"
        if arm in ("wait", "abstain") and bool((torch.maximum(weight, 1-weight) < .9).any()):
            decision = "wait" if arm == "wait" else "zero"
        target = torch.lerp(refs[:, 0], refs[:, 1], weight[:, None])
        leaf = packet.detach().requires_grad_()
        objective = (leaf[:16].sum(1) - target).square().mean(-1).sum()
        signal, = torch.autograd.grad(objective, leaf)
        return state, refs, weight, decision, signal

    def update(self, d, entry):
        net = self.net
        q, perm = [torch.tensor(entry[k], device=self.device) for k in ("query", "permutation")]
        start = clock(self.device)
        self.opt.zero_grad(set_to_none=True)
        values, tag = inputs(net, d)
        packet, _ = self.model(values, tag, q, self.arm == "query")
        ready, _ = derivative(net, packet[:, 0], d["answer"][:, 0])
        state, refs, weight, decision, signal = self.prepare(values, tag, q, perm, packet[:, 1])
        provisional = signal if decision == "forecast" else torch.zeros_like(signal)
        key = Edge(self.execution, self.step, self.step, MANIFEST.consumers[1])
        ledger = Reconciliation(key, provisional)

        def apply(grad):
            packet.backward(torch.stack((ready/32, grad/16), 1))
            step_optimizer(self.opt, self.model.parameters())

        if decision != "wait":
            apply(provisional)
        release = clock(self.device)
        answer, field = labels(d, q)
        late, nll = derivative(net, packet[:, 1], answer)
        feedback = clock(self.device)
        eligible = late.clone()
        eligible[16:] = 0
        if decision == "wait":
            apply(eligible)
        # Reference accounting only. Never take a second optimizer step.
        delta = ledger.settle(key, eligible)
        with torch.no_grad():
            scores = losses(net, refs, answer[:16, None].expand(-1, 2, -1))
            winner = scores.argmin(-1)
            index = 2*state + winner
            self.history.append((index[:, None] == torch.arange(8, device=self.device)).sum(0).view(4, 2))
        end = clock(self.device)
        if not torch.equal(tag, d["oracle"]):
            raise ValueError("Unexpected tag at the practice address")
        self.step += 1
        return dict(step=self.step, fields=field[:16].tolist(), use=winner.tolist(),
                    prediction=weight.tolist(), decision=decision,
                    settled=max(0, self.step-self.delay),
                    actual=eligible[:16].flatten(1).norm(dim=1).tolist(),
                    correction=delta[:16].flatten(1).norm(dim=1).tolist(),
                    nll=[float(nll[field == j].mean()) for j in (0, 1)],
                    lead=None if decision == "wait" else feedback-release, total=end-start)

    def state(self, spec):
        state = super().state(spec)
        state.update(counts=self.counts, history=self.history, delay=self.delay)
        return state


if __name__ == "__main__":
    main(ForecastRun, arms=ARMS, forecast=True)
