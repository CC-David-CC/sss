"""Training-only address readout at the last prompt token after block four."""

import torch
import torch.nn.functional as F

from sss.suites.ascii_school.residual_report import require
from tools.residual.path_depth import panel

WEIGHT = 0.25


class Address:
    def __init__(self, net, targets):
        self.net = net
        self.targets = targets
        self.pending = []
        self.losses = []
        self.rows = 0

    def capture(self, layer, args, out):
        require(not self.pending, "Unconsumed address batch")
        self.pending.append(out)

    def __call__(self, batch, count):
        state = self.pending.pop()
        require(state.size(0) == len(batch), "Batch mismatch")
        indices = [mask.index(1) - 1 for _, (_, mask) in batch]
        require(min(indices) >= 0, "No causal source")
        h = F.rms_norm(state[range(len(batch)), indices].float(), (state.size(-1),))
        loss = 0
        for j, (base, size) in enumerate(((65, 26), (48, 10))):
            y = torch.tensor(
                [ord(self.targets[k][j]) - base for k, _ in batch], device=h.device
            )
            logits = F.linear(h, self.net.embed.weight[base : base + size].detach())
            loss = loss + F.cross_entropy(logits, y, reduction="sum")
        self.losses.append(loss.detach())
        self.rows += len(batch)
        return WEIGHT * loss / count


def assess(net, score):
    graphs = list(panel())
    items = [
        (f"{i}-{d}-{j}", p) for i, d, _, cases in graphs for j, p in enumerate(cases)
    ]
    passed, nll = score(net, items, 2048)
    counts = []
    for depth in range(1, 4):
        totals = [int(f"{i}-{depth}-{j}" in passed) for i in range(4) for j in range(8)]
        counts.append(
            {
                "hops": depth,
                "exact": sum(totals),
                "both": sum(
                    totals[k] and totals[k + 4] for k in range(32) if k % 8 < 4
                ),
            }
        )
    return {"counts": counts, "passed": passed, "nll": nll}
