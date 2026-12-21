"""Development-only linear readouts with entire tables held out."""

import csv
import sys
from pathlib import Path

import torch

from sss_integration.ascii_same_table import oracle
from tools.residual.layer_probe import (
    SEEDS,
    file_sha256,
    identity,
    load_checkpoint,
    new_model,
    probes,
    read,
    require,
)


def matrices(states, labels, *, single=False):
    require(
        states.ndim == 3
        and states.shape[:2] == labels.shape
        and labels.shape[1] == 6
        and len(states) % 4 == 0,
        "Need groups of six and four folds",
    )
    x = states.double()
    x = (x if single else x - x.mean(1, keepdim=True)).flatten(0, 1)
    y = torch.nn.functional.one_hot(labels.flatten(), 128).double()
    folds = torch.arange(len(states)).repeat_interleave(6) % 4
    for fold in range(4):
        train = folds != fold
        centered = x - x[train].mean(0) if single else x
        a = centered[train]
        k = a @ a.T
        reg = 0.1 * k.diag().mean().clamp_min(1e-16)
        weights = torch.linalg.solve(
            k + reg * torch.eye(len(k), dtype=k.dtype), y[train]
        )
        logits = (centered[~train] @ a.T @ weights).reshape(-1, 6, 128)
        candidates = labels[fold::4]
        z = logits.gather(2, candidates[:, None, :].expand(-1, 6, 6))
        require(torch.isfinite(z).all(), "Invalid score")
        yield z


def credit(z):
    top = z == z.max(-1, keepdim=True).values
    return float((top.diagonal(dim1=1, dim2=2).double() / top.sum(-1)).sum())


def scores(states, labels):
    return (credit(z) for z in matrices(states, labels))


def masked(prompt):
    marker = b"Read the value next to "
    require(prompt.count(marker) == 1, "Ambiguous question")
    start = prompt.index(marker) + len(marker)
    return prompt[:start] + b"??" + prompt[start + 2 :]


@torch.no_grad()
def measure(net, groups, single=False, neutral=False):
    for g in groups:
        oracle(g)
    pairs = [p for g in groups for p in g]
    prompts = [d[: m.index(1)] for d, m in pairs]
    references = [masked(p) for p in prompts[::6]] if neutral else []
    x = torch.tensor([list(p) for p in prompts + references])
    keys = [p.split(b"Read the value next to ")[1][:2] for p in prompts]
    targets = {
        "letter": [k[0] for k in keys],
        "digit": [k[1] for k in keys],
        "row": list(range(6)) * len(groups),
        "value": [d[m.index(1)] for d, m in pairs],
    }
    layers = [[] for _ in net.layers]

    def hook(i):
        def save(module, args, out):
            layers[i].append(out[:, -1].float().clone())

        return save

    handles = [
        layer.register_forward_hook(hook(i)) for i, layer in enumerate(net.layers)
    ]
    try:
        for batch in x.split(24):
            net(batch)
    finally:
        for h in handles:
            h.remove()
    for layer, blocks in enumerate(layers, 1):
        all_states = torch.cat(blocks)
        states = all_states[: len(pairs)].reshape(len(groups), 6, -1)
        if neutral:
            states = states - all_states[len(pairs) :, None, :]
        fields = {
            name: list(matrices(states, torch.tensor(t).reshape(-1, 6), single=single))
            for name, t in targets.items()
        }
        fields["joint"] = [
            a + b for a, b in zip(fields["letter"], fields["digit"], strict=True)
        ]
        for name, values in fields.items():
            vals = [credit(z) for z in values]
            yield dict(
                layer=layer,
                target=name,
                queries=len(pairs),
                hits=sum(vals),
                **{f"fold{i}": v for i, v in enumerate(vals)},
            )


def run(root, end, single=False, neutral=False, *, probe=measure):
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    groups = probes()
    pins = read(Path(f"docs/residual/dense{end}/sources.json"))
    require([p["seed"] for p in pins] == list(SEEDS), "Missing seed")
    for p in pins:
        s = p["seed"]
        path = root / f"dense-{s}-{end}-v1" / "slot0.pt"
        require(file_sha256(path) == p["checkpoint"], "Wrong checkpoint")
        net = new_model(s).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        net.load_state_dict(load_checkpoint(path)["weights"])
        require(identity(net) == p["candidate"], "Wrong model")
        for row in probe(net, groups, single=single, neutral=neutral):
            yield dict(seed=s, end=end, **row)


if __name__ == "__main__":
    require(sys.argv[3:] in ([], ["--single"], ["--neutral"]), "Unknown mode")
    rows = list(
        run(
            Path(sys.argv[1]),
            int(sys.argv[2]),
            bool(sys.argv[3:]),
            "--neutral" in sys.argv,
        )
    )
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
