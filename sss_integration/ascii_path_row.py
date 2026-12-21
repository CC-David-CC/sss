"""First-edge attention diagnostic. Labels are derived from prompt bytes only."""

import re

import torch

from sss.suites.ascii_school.residual_report import require
from sss_integration.ascii_school_cuda import materialize
from tools.residual.path_depth import panel

from .ascii_heads import distribution, observe
from .ascii_path_aux import Address

ARMS = ("row_plain", "row_true", "row_shift")
RANK = ("rank_plain", "rank_true", "rank_shift")
ALL = ARMS + RANK
WEIGHT = 0.25


def relative_loss(scores):
    # Two units per row to match the sum over the two addressed positions.
    mass = scores.logsumexp(-1)
    return -2 * mass.log_softmax(1)[:, 0].sum()


def positions(pair):
    ids, mask = pair
    j = mask.index(1) - 1
    prefix = bytes(ids[: j + 1])
    query = re.findall(rb"Start at ([A-Z][0-9])\.", prefix)
    matches = list(re.finditer(rb"\b([A-Z][0-9])->([A-Z][0-9])\b", prefix))
    targets = {m[2] for m in matches}
    starts = [m for m in matches if m[1] not in targets]
    require(
        len(query) == 1 and len(starts) == 4 and len({m[1] for m in starts}) == 4,
        "Ambiguous graph",
    )
    index = [m[1] for m in starts].index(query[0])
    return j, index, [m.start(2) for m in starts]


def measure(net, captured, pairs, shift=False):
    labels = [positions(p) for p in pairs]
    all_scores = []
    for pos in sorted({r[0] for r in labels}):
        indices = [i for i, r in enumerate(labels) if r[0] == pos]
        logp = distribution(net, captured[indices], pos)[:, 0]
        offsets = torch.tensor(
            [
                [r[2][(r[1] + int(shift) + k) % 4] for k in range(4)]
                for i in indices
                for r in [labels[i]]
            ],
            device=logp.device,
        )
        all_scores.append(
            torch.stack([logp.gather(1, offsets + v) for v in (0, 1)], dim=-1)
        )
    return torch.cat(all_scores)


class Row(Address):
    def __call__(self, batch, count):
        selected = measure(
            self.net,
            self.pending.pop(),
            [pair for _, pair in batch],
            self.targets.endswith("_shift"),
        )
        loss = (
            relative_loss(selected) if self.targets in RANK else -selected[:, 0].sum()
        )
        self.rows += len(batch)
        self.losses.append(loss.detach())
        return WEIGHT * loss / count


@torch.no_grad()
def diagnostic(net):
    net.eval()
    results = []
    for i, d, _, pairs in panel():
        x, _ = materialize(pairs, next(net.parameters()).device.type)
        with observe(net) as logs:
            net(x)
            require(len(logs) == 1, "Unexpected depth")
            scores = measure(net, logs[0], pairs)
        mass = scores.exp().sum(-1)
        results.append(
            {
                "graph": i,
                "hops": d,
                "top": int((mass[:, 0] > mass[:, 1:].amax(1)).sum()),
                "mass": float(mass[:, 0].mean()),
                "nll": float(-scores[:, 0].mean()),
            }
        )
    return results
