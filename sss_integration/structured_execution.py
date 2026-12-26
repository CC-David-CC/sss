"""Two-update numerical replay and frozen batch-size comparison on structured lookup."""

import argparse
import json
from hashlib import sha256
from itertools import islice
from pathlib import Path
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.structured_replication import fingerprint
from sss.suites.ascii_school.structured_schedule import BLOCK, indices, stream
from sss.suites.ascii_school.structured_teaching import STOP, panels
from .dnpa_probe import identity
from .reader_exchange import run as frozen
from .structured_corruption import practice
from .structured_delayed import optimizer
from .structured_horizon import batches
from .structured_probe import behavior, controls
from .structured_smoke import train
from .structured_teaching import Learner, batch

SEEDS = (7310, 7311)
PANEL = "11d04d227f314a05237bd09409edcae9a3b7e5831ad212e69f8cbde9c2882821"
PINS = dict(repeat="e1b49ef56577a9efd165e24451c9401e9ab195b94b98992f31603f9ab0c4f4af",
            new="30fe7ba1af479480beef4e2e20371281be11dfb5c2584db24cc1f57cdb571e04")


def history(net, opt, step):
    h = sha256()
    for name, p in sorted(net.named_parameters()):
        state = opt.state[p]
        if int(state["step"]) != step:
            raise ValueError("Unmatched optimizer cursor")
        for key in ("exp_avg", "exp_avg_sq"):
            h.update((name+"."+key).encode())
            h.update(state[key].detach().contiguous().numpy().tobytes())
    return h.hexdigest()


def loaders(groups, packed, seed):
    ids = indices(seed, False, 1)
    bank = batch([g["original"] for g in groups], "cpu")
    direct = [tuple(t.index_select(0, torch.tensor(ids[i:i+8])) for t in bank) for i in (0, 8)]
    dense, order = practice(groups, seed, "clean", "cpu", 1)
    if order != digest(ids):
        raise ValueError("Changed clean permutation")
    data = dict(indexed=direct, packed=batches(packed, ids, False, "cpu")[:2], clean=dense[:2],
                replay=[tuple(v.clone() for v in parts) for parts in direct])
    for steps in data.values():
        for left, right in zip(direct, steps, strict=True):
            if not all(a.dtype == b.dtype and torch.equal(a, b) for a, b in zip(left, right, strict=True)):
                raise ValueError("Changed batch")
    return data


def replay(seed, steps, mini=False):
    torch.manual_seed(seed)
    net = Learner(True, *((32, 64, 4, 8) if mini else ()))
    net.taught = True
    opt = optimizer(net)
    start = identity(net)
    rows = []
    for step, items in enumerate(steps, 1):
        values = train(net, opt, items)
        rows.append(dict(losses=values.tolist(), model=identity(net), moments=history(net, opt, step)))
    return dict(initial=start, stride=list(steps[0][0].stride()), rows=rows)


def training():
    start = perf_counter()
    groups = panels()["practice"]
    packed = bytearray(b"".join(islice(stream(), BLOCK)))
    cells = []
    for seed in SEEDS:
        for order in SEEDS:
            work = loaders(groups, packed, order)
            arms = {name: replay(seed, steps) for name, steps in work.items()}
            if arms["indexed"] != arms["replay"] or len({r["initial"] for r in arms.values()}) != 1:
                raise ValueError("Duplicate drift")
            cells.append(dict(seed=seed, order=order, permutation=digest(indices(order, False)), arms=arms))
        if any(cells[-1]["arms"]["indexed"]["rows"][i]["model"] ==
               cells[-2]["arms"]["indexed"]["rows"][i]["model"] for i in (0, 1)):
            raise ValueError("Order change not detected")
    return dict(cells=cells, device="cpu", torch=str(torch.__version__), total_s=perf_counter()-start)


def views(out, keys):
    return dict(zip(keys, out.chunk(len(keys)), strict=True))


@torch.inference_mode()
def read(net, x, n):
    parts = []
    for b in x.split(n):
        stages = net(b)
        scores = torch.stack([s[0][:, 0] for s in stages], 1)
        stops = net(b, scores[:, -1].argmax(1))[-1][0][:, 1]
        native = torch.stack([s[2] for s in stages], 1)
        helper = torch.stack([s[1][:, :, 2] for s in stages], 1)
        parts.append((scores, stops, native, helper))
    return tuple(torch.cat(items) for items in zip(*parts, strict=True))


def score(result, y, support, keys):
    scores, stops, native, helper = result
    gold = y[:, :1, None].expand(-1, scores.size(1), -1)
    gap = scores.gather(2, gold)-scores.scatter(2, gold, -torch.inf).amax(2, keepdim=True)
    out = torch.stack((scores[:, -1].argmax(1), stops.argmax(1)), 1)
    row = behavior(views(out, keys), views(y, keys))
    row.update(margin=gap.double().mean(0).flatten().tolist(),
               symbol=(scores.argmax(2) == y[:, :1]).sum(0).tolist(),
               native=(native.argmax(2) == support[:, None]).sum(0).tolist(),
               helper=(helper.argmax(2) == support[:, None]).sum(0).tolist())
    return row, (out == y).all(1).view(len(keys), -1).all(0)


def compare(a, b):
    delta = {}
    for k, x, y in zip(("symbol", "stop", "native", "helper"), a, b, strict=True):
        if x.shape != y.shape or not torch.isfinite(x).all() or not torch.isfinite(y).all():
            raise ValueError("Incompatible predictions")
        delta[k] = dict(changed=(x.argmax(-1) != y.argmax(-1)).sum(0).tolist(),
                        maximum=(x-y).abs().amax((0, -1)).tolist())
    return delta


def evaluate(net, groups):
    keys = tuple(groups[0])
    examples = [g[k] for k in keys for g in groups]
    x, y, support, _ = batch(examples, "cpu")
    for tokens, target in zip(x.tolist(), y.tolist(), strict=True):
        values = [tokens[i+3] for i in range(2, 98, 4) if tokens[i:i+2] == tokens[:2]]
        if values != [target[0]] or target[1] != STOP:
            raise ValueError("Scan failed")
    checks = controls(views(y, keys))
    a, b, again = [read(net, x, n) for n in (8, 32, 8)]
    if not all(torch.equal(left.view(torch.uint8), right.view(torch.uint8))
               for left, right in zip(a, again, strict=True)):
        raise ValueError("Frozen replay drift")
    small, left = score(a, y, support, keys)
    large, right = score(b, y, support, keys)
    return dict(scan=len(groups), controls={k: v["groups"] for k, v in checks.items()},
                small=small, large=large, difference=compare(a, b), replay=True,
                gained=int((right & ~left).sum()), lost=int((left & ~right).sum()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("mode", choices=("training", *PINS))
    p.add_argument("--root", type=Path)
    a = p.parse_args()
    if (a.root is None) != (a.mode == "training") or torch.get_num_threads() != 2:
        p.error("Use two CPU threads and supply a run directory only for frozen readers")
    torch.use_deterministic_algorithms(True)
    if a.mode == "training":
        data = training()
    else:
        if fingerprint(panels()["validation"]) != PANEL:
            raise ValueError("Changed development groups")
        data = frozen(a.root, 7311, "packet_on", a.mode, PINS[a.mode], evaluate)
    if data["total_s"] > 1200:
        raise ValueError("Time cap exceeded")
    with a.path.open("x") as f:
        print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=f)
    print(a.mode, data["total_s"])


if __name__ == "__main__":
    main()
