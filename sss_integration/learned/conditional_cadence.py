"""Post-hoc, one-epoch readouts on the exact late segment of each aligned selector."""

import argparse
import json
from pathlib import Path

import torch
from torch.nn import functional as F

from sss_integration.learned import conditional as c

START, MID, END, GAP = 24576, 36864, 49152, 96
AT = (START, MID, END)
READINGS = tuple(range(START, END + 1, GAP))


def same(a, b):
    """Include the actual optimizer buffers, their dtypes and the saved step counters."""
    if type(a) is not type(b):
        return False
    if torch.is_tensor(a):
        return a.dtype == b.dtype and a.device == b.device and torch.equal(a, b)
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def classify(panel):
    """C first, then D first. Within each display the matching row is first, then second."""
    x, action, position = panel.x, panel.action, panel.position
    first = x[:, 37].long()
    cls = 2 * first + position
    c.need(torch.equal(first ^ position, action), "Display and label disagree")
    c.need(len(x) == len(action) and torch.equal(torch.bincount(cls), torch.full((4,), len(x)//4)),
           "Missing or unbalanced conditions")
    return tuple(torch.where(cls == k)[0] for k in range(4))


def stats(logits, target, classes):
    """Correct count, lowest and highest signed true-label gap for each condition."""
    c.need(logits.shape == (len(target), 2) and torch.isfinite(logits).all(), "Invalid head")
    gap = logits[:, 1] - logits[:, 0]
    margin = torch.where(target.bool(), gap, -gap)
    c.need(torch.isfinite(margin).all(), "Invalid gap")
    hits = logits.argmax(1) == target
    return [[c.number(hits[i]), float(margin[i].min()), float(margin[i].max())] for i in classes]


@torch.no_grad()
def measure(net, panel, classes):
    net.eval()
    actions, rows = net(panel.x)
    mask = actions.argmax(1).eq(panel.action).view(-1, len(panel.views))
    totals = c.summarize(mask, panel.views, panel.episodes)
    return dict(action=stats(actions, panel.action, classes),
                row=stats(rows, panel.position, classes),
                loss=float(F.cross_entropy(actions, panel.action)),
                strict=totals["strict"], switch=totals["both"].get("switch"),
                stay=totals["both"].get("stay"))


def confirm(root, step, net, opt, spec, saved, panels, earlier, current):
    reference, state = c.restore(root/f"{step}.pt", spec, step)
    c.need(same(net.state_dict(), reference.state_dict()) and same(opt.state_dict(), state.state_dict()),
           "Replayed model or optimizer diverged")
    fingerprint = c.identity(net)
    c.need(fingerprint == saved["model"], "Different model")
    for name, panel in panels.items():
        row, mask = c.evaluate(net, panel)
        row["change"] = c.change(earlier[name], mask)
        c.need(row == saved["panels"][name], "Original panel or turnover changed")
        earlier[name] = mask
        if name in current:
            small = current[name]
            c.need((row["answers"], row["helper"]) ==
                   tuple(sum(a[0] for a in small[k]) for k in ("action", "row")), "Head changed")
            c.need((row["strict"], row["action_loss"], row["both"].get("switch"), row["both"].get("stay"))
                   == (small["strict"], small["loss"], small["switch"], small["stay"]), "Groups changed")
    if step == END:
        for channel in ("denied", "shifted"):
            c.need(c.evaluate(net, panels["fresh"], channel)[0] == saved["ablations"][channel],
                   "Key intervention diverged")
    return fingerprint


def replay_interval(net, opt, practice, sequence, arm, begin, end, observe):
    """Inspect completed optimizer steps without changing the original training intervals."""
    c.need(begin in c.STEPS and end in c.STEPS and begin < end, "Unregistered interval")
    at = begin

    def record(optimizer, args, kwargs):
        nonlocal at
        at += 1
        if (at-begin) % GAP == 0:
            mode = net.training
            try:
                observe(at)
            finally:
                net.train(mode)

    with opt.register_step_post_hook(record):
        c.train(net, opt, practice, sequence, arm, begin, end)
    c.need(at == end, "Missed optimizer step")


def replay(parent, seed):
    """No state is written back. Begin from the original saved state in each of the four arms."""
    c.need(seed in c.SEEDS, "Unknown pilot seed")
    panels = {k: c.symbolic(k) for k in c.kc.SPLITS}
    classes = {k: classify(panels[k]) for k in ("practice", "fresh")}
    sequence = c.lesson(seed, END)
    order = c.digest([v.tolist() for v in sequence])
    results = {}
    for arm in c.ARMS:
        spec = c.settings("aligned", seed, arm)
        directory = parent/f"pilot-{seed}-aligned-{arm}-{END}"
        saved = json.loads((directory/"aggregate.json").read_bytes())
        c.need(saved["settings"] == spec and set(saved["points"]) == set(map(str, (18432, *AT))),
               "Unexpected earlier study")
        previous, _ = c.restore(directory/"18432.pt", spec, 18432)
        c.need(c.identity(previous) == saved["points"]["18432"]["model"], "Wrong preceding state")
        earlier = {k: c.evaluate(previous, p)[1] for k, p in panels.items()}
        net, opt = c.restore(directory/f"{START}.pt", spec, START)
        readings, pins = [], {}
        def observe(step):
            current = {k: measure(net, panels[k], classes[k]) for k in classes}
            readings.append(dict(step=step, **current))

        observe(START)
        for step in AT:
            if step != START:
                replay_interval(net, opt, panels["practice"], sequence, arm, step-(MID-START), step, observe)
            c.need(readings[-1]["step"] == step, "Failed to observe boundary")
            pins[str(step)] = confirm(directory, step, net, opt, spec, saved["points"][str(step)],
                                      panels, earlier, readings[-1])
        c.need(tuple(row["step"] for row in readings) == READINGS, "Missing or duplicate reading")
        results[arm] = dict(models=pins, readings=readings)
    return dict(protocol="sss.key-selection.cadence.v1", seed=seed, order=order, histories=results)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent", type=Path, help="Original training directories")
    p.add_argument("seed", choices=c.SEEDS, type=int)
    p.add_argument("out", type=Path, help="New aggregate file")
    args = p.parse_args()
    c.configure()
    data = replay(args.parent, args.seed)
    with args.out.open("x", encoding="utf8", newline="") as f:
        json.dump(data, f, allow_nan=False, sort_keys=True, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
