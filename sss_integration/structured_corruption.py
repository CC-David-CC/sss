"""Cross initial weights with practice order and train corrupted-evidence controls."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.structured_replication import bindings, choose, fingerprint, views
from sss.suites.ascii_school.structured_schedule import STEPS, indices
from sss.suites.ascii_school.structured_selection import restrict
from sss.suites.ascii_school.structured_teaching import MASK, panels
from .dnpa_probe import identity
from .structured_confirmation import untouched
from .structured_horizon import snapshot, store
from .structured_smoke import clock, restart, train
from .structured_teaching import Learner, batch

ARMS = ("clean", "blind", "shuffled", "reorder")


def transform(data, arm, width, seed):
    src, answer, support, signals = data
    if arm not in ARMS or width < 2 or len(src) % width:
        raise ValueError("Invalid condition or incomplete block")
    x = src.clone()
    if arm == "blind":
        x[:, :-1] = MASK
    if arm == "shuffled":
        # A distinct donor for every presentation in this independently shuffled epoch.
        x[:, 2:-1] = src[:, 2:-1].reshape(-1, width, src.size(1)-3).roll(1, 1).flatten(0, 1)
    if arm == "reorder":
        n = signals.size(1)
        order = torch.rand(len(x), n, generator=torch.Generator().manual_seed(seed)).argsort(1).to(x.device)
        rows = src[:, 2:-1].reshape(len(x), n, 4)
        x[:, 2:-1] = rows.gather(1, order[:, :, None].expand_as(rows)).flatten(1)
        signals = signals.gather(1, order[:, :, None].expand_as(signals))
        support = signals.all(-1).long().argmax(-1)
    return x, answer, support, signals


def practice(groups, order_seed, arm, device, blocks):
    ids = indices(order_seed, False, blocks)
    original = batch([g["original"] for g in groups], "cpu")
    idx = torch.tensor(ids)
    tensors = transform(tuple(t.index_select(0, idx) for t in original), arm, 768, order_seed)
    steps = list(zip(*(t.to(device).split(8) for t in tensors), strict=True))
    return steps, digest(ids)


def new_groups():
    full = panels(extra=7*768, heldout=768)
    small = restrict(full)
    exclude = {k for split in ("practice", "validation") for g in small[split] for k in bindings(g)}
    first = choose(small["heldout"], exclude)
    second = untouched(first)
    ids = sorted(set(range(768))-set(first)-set(second))[:96]
    if len(ids) != 96 or any(i//24 != ids[j//24*24]//24 for j, i in enumerate(ids)):
        raise ValueError("Invalid block selection")
    return [full["heldout"][i] for i in ids]


@torch.no_grad()
def score(net, groups, device, arm="clean"):
    net.eval()
    n = len(groups)
    data = batch([g[k] for k in groups[0] for g in groups], device)
    x, y, support, _ = transform(data, arm, n, 4041)
    outputs, found = [], []
    for current in x.split(32):
        logits, rows, _, _ = net(current)[-1]
        value = logits[:, 0].argmax(1)
        stop = net(current, value)[-1][0][:, 1].argmax(1)
        outputs.append(torch.stack((value, stop), 1))
        found.append(rows[:, :, 2].argmax(1))
    predictions = torch.cat(outputs)
    exact = (predictions == y).all(-1).reshape(-1, n)
    location = (torch.cat(found) == support).reshape(-1, n)
    if arm == "blind" and (len(predictions.unique(dim=0)) != 1 or exact.all(0).any()):
        raise ValueError("Blind control failed")
    return dict(count=n, originals=int(exact[0].sum()), groups=int(exact.all(0).sum()),
                location=int(location.all(0).sum()), both=int((exact & location).all(0).sum()),
                distinct=len(predictions.unique(dim=0)), correct_by_view=exact.sum(1).tolist())


def run(root, model, seed, order_seed, arm, device, mini=False):
    if device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.68)
    torch.use_deterministic_algorithms(True)
    groups = panels()
    steps, order = practice(groups["practice"], order_seed, arm, device, 1 if mini else 128)
    dev = views(groups["validation"][:8] if mini else groups["validation"])
    torch.manual_seed(seed)
    net = Learner(model == "packet", *((32, 64, 4, 4) if mini else ())).to(device)
    net.taught = True
    opt = torch.optim.AdamW(net.parameters(), lr=.0003, betas=(.9, .95), weight_decay=.01, foreach=False)
    design = dict(model=model, seed=seed, order_seed=order_seed, arm=arm, device=device,
                  parameters=sum(p.numel() for p in net.parameters()), order=order, initial=identity(net),
                  base=fingerprint(groups["practice"]), validation=fingerprint(dev[24]))
    proof = restart(net, opt, steps, device)
    if opt.state or identity(net) != design["initial"]:
        raise ValueError("Restart drift")
    result = dict(design=design, restart=proof, rows=[])
    root.mkdir(mode=0o700)
    print(json.dumps(dict(design=design, restart=proof)), flush=True)
    cursor, total = 0, 0.
    for step in ((0, 2, 3) if mini else STEPS):
        start = clock(device)
        for i in range(cursor, step):
            train(net, opt, steps[i])
        total += clock(device)-start
        cursor = step
        row = dict(step=step, seconds=total, model=identity(net),
                   clean={str(k): score(net, v, device) for k, v in dev.items()},
                   controls={key: score(net, dev[24], device, key) for key in ARMS[1:]})
        result["rows"].append(row)
        print(json.dumps(row), flush=True)
        if step in (384, 3072, 6144, 12288) or mini and step == 3:
            store(root/f"step-{step}.pt", snapshot(net, opt, design, result, device))
    if not mini:
        extra = new_groups()
        result.update(panel=fingerprint(extra), fresh={a: score(net, extra, device, a) for a in ARMS})
        print(json.dumps({"panel": result["panel"], "fresh": result["fresh"]}), flush=True)
    if identity(net) != row["model"]:
        raise ValueError("Assessment changed learner")
    (root/"result.json").write_text(json.dumps(result, allow_nan=False))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("model", choices=("packet", "sequence"))
    p.add_argument("seed", type=int)
    p.add_argument("order", type=int)
    p.add_argument("arm", choices=ARMS)
    p.add_argument("--device", choices=("cuda", "cpu"), required=True)
    a = p.parse_args()
    run(a.out, a.model, a.seed, a.order, a.arm, a.device)
