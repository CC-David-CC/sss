"""One prompt per question. Compare last-state and query-span retrieval."""

import csv
import sys
from pathlib import Path

import torch

from tools.residual.query_readout import run
from tools.residual.row_copy import decode, group
from tools.residual.row_match import affinities, masked, oracle, require


def layout(p):
    marker = b"Read the value next to "
    require(p.count(marker) == 1, "Missing or ambiguous key marker")
    start = p.index(marker) + len(marker)
    ends = [i for i, c in enumerate(p) if c == 61 and i >= 3 and p[i - 3] == 10]
    require(len(ends) == 6 and ends[-1] + 6 < len(p), "Invalid rows")
    return [start, start + 1], ends


@torch.no_grad()
def measure(net, groups, **kwargs):
    practice = [group("practice", i) for i in range(36)]
    fresh = [group("new-single", i) for i in range(48)]
    data = practice + fresh
    for g in data:
        oracle(g)
    require(
        len({masked(d[: m.index(1)]) for g in data + groups for d, m in g})
        == len(data + groups),
        "Repeated table",
    )
    prompts = [d[: m.index(1)] for g in data for d, m in g]
    qpos, ends = map(torch.tensor, zip(*(layout(p) for p in prompts), strict=True))
    states = []
    hook = net.layers[2].register_forward_hook(
        lambda mod, args, out: states.append(out.float().clone())
    )
    try:
        for batch in torch.tensor([list(p) for p in prompts]).split(12):
            net(batch)
    finally:
        hook.remove()
    h = torch.cat(states)
    i = torch.arange(len(h))[:, None]
    n = len(practice) * 6
    train = torch.arange(len(h)) < n
    target = torch.arange(len(h)) % 6
    keys = torch.cat([h[i, ends - 2], h[i, ends - 1]], -1)
    values = torch.stack([h[i, ends + t] for t in range(1, 7)], 2)

    def answers(items):
        return torch.tensor([[list(d[m.index(1) : -1]) for d, m in g] for g in items])

    fit_values = values[torch.arange(n), target[:n]].reshape(-1, 6, 6, h.shape[-1])
    decoded = decode(torch.cat([fit_values, values[n:]]), answers(practice))
    fit_keys = keys[torch.arange(n), target[:n]].reshape(-1, 6, keys.shape[-1])
    rows = affinities(
        torch.cat([fit_keys, keys[n:]]), torch.arange(n + 6 * (len(h) - n)) < n
    )
    for mode, q in [("last", h[:, -1]), ("span", h[i, qpos].flatten(1))]:
        q = affinities(q.reshape(-1, 6, q.shape[-1]), train).reshape(-1, n)
        chosen = (q[:, None, :] * rows).sum(-1).argmax(-1)
        t = torch.arange(len(chosen))
        truth = answers(fresh).flatten(0, 1)
        yield {
            "mode": mode,
            "questions": len(chosen),
            "rows": int((chosen == target[n:]).sum()),
            "exact": int((decoded[t, chosen] == truth).all(-1).sum()),
            "shifted": int((decoded[t, (chosen + 1) % 6] == truth).all(-1).sum()),
            "decoder_exact": int((decoded[t, target[n:]] == truth).all(-1).sum()),
        }


def random_control():
    from tools.residual.query_readout import SEEDS, new_model, probes

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    for seed in SEEDS:
        net = new_model(seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        for row in measure(net, probes()):
            yield {"seed": seed, "end": 0, **row}


if __name__ == "__main__":
    results = (
        list(random_control())
        if sys.argv[1:] == ["--random"]
        else list(run(Path(sys.argv[1]), int(sys.argv[2]), probe=measure))
    )
    w = csv.DictWriter(sys.stdout, fieldnames=list(results[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(results)
