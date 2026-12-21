"""Trace query-dependent retrieval at the final prompt position across all layers."""

import csv
import sys
from pathlib import Path

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.attention import probes
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_heads import distribution
from sss_integration.ascii_recurrent import new_model
from sss_integration.ascii_same_table import oracle
from sss_integration.ascii_school_cuda import identity, load_checkpoint
from tools.residual.head_selectivity import all_rows
from tools.residual.stage_pairs import SEEDS


def variation(z):
    """RMS change across six queries relative to RMS activation on the same table."""
    require(
        z.ndim == 3 and z.shape[1] == 6 and torch.isfinite(z).all(),
        "Expected six finite states",
    )
    z = z.double()
    return (
        (z - z.mean(1, keepdim=True)).square().mean((1, 2))
        / z.square().mean((1, 2)).clamp_min(1e-30)
    ).sqrt()


@torch.no_grad()
def trace(net, groups):
    pairs = [p for g in groups for p in g]
    for g in groups:
        oracle(g)
    prompts = [list(data[: mask.index(1)]) for data, mask in pairs]
    x = torch.tensor(prompts, dtype=torch.long)
    j = x.shape[1] - 1
    layers = {}
    hooks = []

    def capture(i):
        def hook(_, args, qkv):
            require(i not in layers, "Repeated layer")
            prob = distribution(net, qkv, j).exp()
            layers[i] = (
                variation(args[0][:, j].reshape(-1, 6, args[0].shape[-1])),
                all_rows(prob, pairs),
            )

        return hook

    try:
        for i, layer in enumerate(net.layers):
            require(
                (layer.h, layer.d, layer.g)
                == (net.layers[4].h, net.layers[4].d, net.layers[4].g),
                "Unequal attention layouts",
            )
            hooks.append(layer.qkv.register_forward_hook(capture(i)))
        logits = net(x)[:, j]
        require(
            torch.isfinite(logits).all() and len(layers) == len(net.layers),
            "Invalid forward",
        )
    finally:
        for h in hooks:
            h.remove()
    return layers


def measure(net, groups):
    require(len(groups) == 48, "Incomplete tables")
    blocks = [trace(net, groups[i : i + 4]) for i in range(0, 48, 4)]
    for layer in range(len(net.layers)):
        drift = torch.cat([b[layer][0] for b in blocks])
        for kind in ("key", "value"):
            scores = {
                m: torch.cat([b[layer][1][kind][m] for b in blocks]).mean(2)
                for m in ("share", "top", "correct")
            }
            for head in range(8):
                for start in (0, 24):
                    sl = slice(start, start + 24)
                    yield dict(
                        layer=layer,
                        head=head,
                        kind=kind,
                        start=start,
                        tables=24,
                        variation=float(drift[sl].mean()),
                        **{k: float(v[sl, head].mean()) for k, v in scores.items()},
                    )


def run(root, end):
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
        for row in measure(net, groups):
            yield dict(seed=s, end=end, **row)


if __name__ == "__main__":
    rows = list(run(Path(sys.argv[1]), int(sys.argv[2])))
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
