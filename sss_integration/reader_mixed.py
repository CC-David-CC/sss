"""Test the same frozen read choices on mixed competition with matched demand."""

import argparse
import json
from pathlib import Path
from time import monotonic

import torch
from torch.nn import functional as F

from sss.records import file_sha256
from sss.suites.ascii_school.reader_mixed import audit, groups
from sss.suites.ascii_school.reader_ports import CURRICULA, SEEDS, STEPS, alphabet
from .dnpa_probe import identity
from .reader_readback import decisions, measure
from .reader_transfer import CELLS
from .structured_teaching import Learner, batch


def preference(y, candidates, logits, output, symbols):
    """Use candidates and labels only to score the model's completed calls."""
    base = torch.tensor(symbols[:12])
    extra = torch.tensor(symbols[12:15])
    if not torch.equal((candidates == y[:, :1]).sum(1), torch.ones_like(y[:, 0])):
        raise ValueError("Invalid competitor")
    other = candidates.sum(1)-y[:, 0]
    margin = logits.gather(1, y[:, :1])-logits.gather(1, other[:, None])
    hit = (output == y).all(1)
    result = {}
    for name, values in (("base", base), ("extra", extra)):
        selected = torch.isin(y[:, 0], values)
        first = output[selected, 0]
        b, e = int(torch.isin(first, base).sum()), int(torch.isin(first, extra).sum())
        if not selected.any():
            raise ValueError("Missing demand")
        result[name] = dict(n=len(first), base=b, extra=e, other=len(first)-b-e,
                            exact=int(hit[selected].sum()), margin=float(margin[selected].mean()))
    return result


@torch.inference_mode()
def evaluate(net, seed, size=64):
    data = groups(seed)
    checks = audit(data, seed)
    result = measure(net, data, size)
    result["controls"] = checks
    # Replay originals separately for margins. Cross-check whole answers against the paired run.
    x, y, support, _ = batch([g["original"] for g in data], "cpu")
    out = {}
    for t, idx in zip(x.split(size), support.split(size), strict=True):
        logits, facts, routes, _ = net(t)[-1]
        options = decisions(routes, facts[:, :, 2])
        oracle = F.one_hot(idx, 2).float()
        options.update(oracle=oracle, wrong=1-oracle, free=None)
        for name, patch in options.items():
            scores = (logits if patch is None else net(t, patch=patch)[-1][0])[:, 0]
            first = scores.argmax(-1)
            stop = net(t, first, patch=patch)[-1][0][:, 1].argmax(-1)
            out.setdefault(name, []).append((scores, torch.stack((first, stop), 1)))
    result["demand"] = {}
    for name, parts in out.items():
        scores, predictions = (torch.cat(v) for v in zip(*parts, strict=True))
        counts = preference(y, x[:, 5:10:4], scores, predictions, alphabet(seed))
        earlier = result["free"] if name == "free" else result["reads"][name]["score"]
        if any(r["n"] != 96 for r in counts.values()) or sum(r["exact"] for r in counts.values()) != earlier["exact"]:
            raise ValueError("Original replay mismatch")
        result["demand"][name] = counts
    return result


def run(root, seed, cell, curriculum, expected):
    start = monotonic()
    path = root/"endpoint.pt"
    if file_sha256(path) != expected:
        raise ValueError("Different endpoint")
    state = torch.load(path, map_location="cpu", weights_only=True)
    config = state["design"]
    if ((config["seed"], config["cell"], config["curriculum"]) != (seed, cell, curriculum)
            or state["cursor"] != STEPS[-1] or config != state["run"]["design"]
            or config["parameters"] != 30451712 or tuple(config["steps"]) != STEPS):
        raise ValueError("Different design")
    net = Learner(cell.startswith("packet"))
    net.load_state_dict(state["net"])
    net.requires_grad_(False).eval()
    pin = identity(net)
    if pin != state["model"] or pin != state["run"]["rows"][-1]["model"]:
        raise ValueError("Different model")
    del state
    ready = monotonic()
    scores = evaluate(net, seed)
    finished = monotonic()
    if identity(net) != pin or file_sha256(path) != expected:
        raise ValueError("Mutation during probe")
    return dict(seed=seed, cell=cell, curriculum=curriculum, model=pin, endpoint=expected,
                scores=scores, setup_s=ready-start, probe_s=finished-ready, total_s=monotonic()-start,
                device="cpu", torch=str(torch.__version__), batch=64)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("cell", choices=CELLS[2:])
    p.add_argument("curriculum", choices=CURRICULA)
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = run(a.root, a.seed, a.cell, a.curriculum, a.expected)
    with a.out.open("x") as f:
        print(json.dumps(result, separators=(",", ":"), allow_nan=False), file=f)
    z = result["scores"]
    print(file_sha256(a.out), result["model"], result["total_s"], flush=True)
    print(z["free"]["strict"], {k: v["score"]["strict"] for k, v in z["reads"].items()},
          z["demand"]["hard"], flush=True)


if __name__ == "__main__":
    main()
