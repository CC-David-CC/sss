"""Training-only comparison of the first character across queries of one table."""

from contextlib import contextmanager

import torch

from sss.suites.ascii_school.attention import WEIGHT, annotations
from sss.suites.ascii_school.residual_report import require


def centered(logits, pairs, shift):
    require(
        len(pairs) > 0 and len(pairs) % 6 == 0 and logits.size(0) == len(pairs),
        "Split table",
    )
    candidates = []
    for start in range(0, len(pairs), 6):
        group = pairs[start : start + 6]
        require(
            len({d[d.index(b"\n") : m.index(1)] for d, m in group}) == 1, "Mixed tables"
        )
        ids = []
        for d, m in group:
            j, (_, _, v) = annotations((d, m))
            require(j + 1 == m.index(1) and d[v] == d[j + 1], "Incorrect key")
            ids.append(d[v])
        require(len(set(ids)) == 6, "Ambiguous initials")
        candidates.append(ids)
    positions = {m.index(1) - 1 for _, m in pairs}
    require(len(positions) == 1, "Misaligned queries")
    z = logits[:, positions.pop()].float().reshape(-1, 6, logits.size(-1))
    idx = torch.tensor(candidates, device=z.device)[:, None, :].expand(-1, 6, -1)
    z = z.gather(2, idx)
    z = z - z.mean(1, keepdim=True)
    targets = (torch.arange(len(pairs), device=z.device) + int(shift)) % 6
    return torch.nn.functional.cross_entropy(
        z.reshape(-1, 6), targets, reduction="none"
    )


@contextmanager
def contrast(net):
    outputs = []
    handle = net.register_forward_hook(lambda module, args, out: outputs.append(out))

    class Signal:
        def __init__(self, arm):
            self.shift = arm == "N"
            self.totals = []

        def __call__(self, batch, count):
            require(len(outputs) == 1 and count > 0, "Unexpected forward")
            cost = centered(outputs.pop(), [p for _, p in batch], self.shift)
            self.totals.append(cost.detach().sum())
            return WEIGHT * cost.sum() * 7 / count

    try:
        yield Signal
    finally:
        handle.remove()
        outputs.clear()
