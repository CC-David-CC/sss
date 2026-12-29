"""Matched CPU studies of instruction choice. The symbolic reader is fixed."""

import argparse
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.learned import key_choice as kc
from sss.suites.ascii_school.learned.diagnose import need

LAYOUTS = ("flat", "aligned")
ARMS = ("action", "always", "fade", "shuffled")
SEEDS = (8212, 8213, 8214)
STEPS = (0, 96, 192, 384, 768, 1536, 3072, 4608, 6144, 6528, 7680, 9216, 12288,
         18432, 24576, 36864, 49152)
ENDPOINTS = (12288, 49152)
BATCH = 16
PROTOCOL = "sss.key-selection.v1"


class Selector(nn.Module):
    """Same parameter count. Only the aligned layout shares its encoder over IDs."""

    def __init__(self, layout):
        super().__init__()
        need(layout in LAYOUTS, "Unknown layout")
        self.layout = layout
        width = 32 if layout == "flat" else 64
        self.encoder = nn.Linear(36 if layout == "flat" else 3, width)
        self.shared = nn.Linear(width + 4, 29)
        self.heads = nn.Linear(29, 4)
        need(sum(p.numel() for p in self.parameters()) == 2377, "Capacity changed")

    def forward(self, x):
        triples, display = x[:, :36].reshape(-1, 12, 3), x[:, 36:]
        if self.layout == "aligned":
            z = self.encoder(triples).relu().sum(1) / math.sqrt(12)
        else:
            z = self.encoder(triples.flatten(1)).relu()
        y = self.heads(self.shared(torch.cat((z, display), dim=1)).relu())
        return y[:, :2], y[:, 2:]


def features(rule, returned, channel="real"):
    """Only the displayed rows and the actually returned key enter the model."""
    need(type(returned) is int and returned in kc.KEYS, "Invalid returned key")
    need(channel in ("real", "shifted", "denied"), "Bad key channel")
    k = {"real": returned, "shifted": (returned + 1) % 12, "denied": None}[channel]
    (a, left), (b, right) = rule.rows
    bits = [int(x) for i in kc.KEYS for x in (i == k, i in left, i in right)]
    return bits + [int(op == choice) for op in (a, b) for choice in (kc.C, kc.D)]


@dataclass(frozen=True)
class Panel:
    x: torch.Tensor
    action: torch.Tensor
    position: torch.Tensor
    views: tuple
    episodes: int

    def intervene(self, channel):
        need(channel in ("real", "denied", "shifted"), "Bad intervention")
        if channel == "real":
            return self.x
        x = self.x.clone()
        keys = x[:, :36:3]
        keys.copy_(keys.roll(1, dims=1) if channel == "shifted" else torch.zeros_like(keys))
        return x


def symbolic(split):
    """Cache only supplied, valid first reads. The symbolic second maps never collide."""
    xs, targets, positions = [], [], []
    views = ("base",) if split == "practice" else kc.VIEWS
    for group in kc.groups(split):
        for name in views:
            case = group[name]
            key, stop = kc.supplied_reader(case.first_rows, case.start, case.first)
            need(stop == kc.STOP, "Failed supplied read")
            xs.append(features(case.rule, key))
            op = case.rule.action(key)
            expected = case.target()
            right = kc.supplied_reader(case.second_rows, key, op)
            wrong = kc.supplied_reader(case.second_rows, key, kc.C + kc.D - op)
            need(expected == (key, op, right[0]) and right[0] != wrong[0]
                 and right[1] == wrong[1] == kc.STOP, "Cannot reduce answer scoring to instruction")
            targets.append(op - kc.C)
            positions.append(int(case.rule.rows[1][0] == op))
    need(len(xs) == kc.SPLITS[split] * 96 * len(views), "Missing requests")
    return Panel(torch.tensor(xs, dtype=torch.float32), torch.tensor(targets),
                 torch.tensor(positions), views, kc.SPLITS[split])


def lesson(seed, through):
    """Each 96-step cycle visits all 1,536 practice anchors once."""
    need(seed in SEEDS and through in STEPS[1:], "Unknown lesson")
    size = kc.SPLITS["practice"] * 96
    need(through * BATCH % size == 0, "Partial cycle")
    rng = torch.Generator().manual_seed(seed + 13000)
    indices = torch.stack([torch.randperm(size, generator=rng)
                           for _ in range(through * BATCH // size)]).reshape(-1, BATCH)
    # Independent of the order stream and consistent at every endpoint.
    mix = torch.rand((through, BATCH), generator=torch.Generator().manual_seed(seed + 17000))
    return indices, mix.argsort(dim=1, stable=True)


def weight(arm, step):
    need(arm in ARMS and 1 <= step <= STEPS[-1], "Out of range")
    if arm == "action":
        return 0.0
    if arm == "always":
        return 1.0
    return max(0.0, min(1.0, (6144 - step) / 3072))


def start(layout, seed):
    need(seed in SEEDS, "Bad seed")
    torch.manual_seed(seed)
    net = Selector(layout)
    return net, torch.optim.AdamW(net.parameters(), lr=0.001, weight_decay=0.01, foreach=False)


def train(net, opt, panel, sequence, arm, begin, end):
    need(panel.views == ("base",) and panel.episodes == 16, "Practice only")
    need(begin in STEPS and end in STEPS and 0 <= begin < end <= len(sequence[0]), "Bad range")
    net.train()
    idx, shuffle = (t[begin:end] for t in sequence)
    x, a, h = panel.x[idx], panel.action[idx], panel.position[idx]
    h = h.gather(1, shuffle) if arm == "shuffled" else h
    for step, (batch, action, row) in enumerate(zip(x, a, h, strict=True), begin + 1):
        opt.zero_grad(set_to_none=True)
        chosen, position = net(batch)
        loss = F.cross_entropy(chosen, action) + weight(arm, step) * F.cross_entropy(position, row)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0, error_if_nonfinite=True, foreach=False)
        opt.step()


def number(mask):
    return int(mask.sum())


def summarize(paths, views, episodes):
    """Each row represents all views of the same anchor, in a fixed order."""
    need(paths.dtype == torch.bool and paths.shape == (96 * episodes, len(views))
         and len(set(views)) == len(views) and views[0] == "base", "Wrong panel")
    strict = paths.all(1)
    return dict(answers=number(paths), strict=number(strict),
                per_episode=strict.view(episodes, 96).sum(1).tolist(),
                by_view={v: number(paths[:, i]) for i, v in enumerate(views)},
                both={v: number(paths[:, 0] & paths[:, i]) for i, v in enumerate(views) if i})


@torch.no_grad()
def evaluate(net, panel, channel="real"):
    net.eval()
    action, position = net(panel.intervene(channel))
    need(torch.isfinite(action).all() and torch.isfinite(position).all(), "Non-finite logits")
    paths = action.argmax(1).eq(panel.action).view(-1, len(panel.views))
    out = summarize(paths, panel.views, panel.episodes)
    out.update(helper=number(position.argmax(1).eq(panel.position)),
               action_loss=float(F.cross_entropy(action, panel.action)), requests=len(panel.action))
    return out, paths.all(1)


def change(before, after):
    need(before.dtype == after.dtype == torch.bool and before.shape == after.shape
         and before.ndim == 1 and len(before) % 96 == 0, "Unmatched anchors")
    return dict(retained=number(before & after), gained=number(~before & after),
                lost=number(before & ~after), neither=number(~before & ~after),
                per_episode=(before & after).view(-1, 96).sum(1).tolist())


def identity(net):
    return digest({k: v.detach().tolist() for k, v in net.state_dict().items()})


def settings(layout, seed, arm):
    need(arm in ARMS and layout in LAYOUTS and seed in SEEDS, "Invalid trial")
    return dict(protocol=PROTOCOL, layout=layout, seed=seed, arm=arm, torch=str(torch.__version__),
                parameters=2377, batch=BATCH, reader="symbolic", panels={
                    s: digest(kc.episodes(s)) for s in kc.SPLITS})


def save(path, record, step, net, opt):
    """Save local training state, immediately verify the model after reloading."""
    data = dict(settings=record, step=step, model=net.state_dict(), opt=opt.state_dict(),
                fingerprint=identity(net))
    with path.open("xb") as f:
        torch.save(data, f)
    restored, _ = restore(path, record, step)
    need(identity(restored) == data["fingerprint"], "Different model after restore")
    return data["fingerprint"]


def restore(path, record, step):
    need(step in STEPS, "Unknown checkpoint")
    data = torch.load(path, map_location="cpu", weights_only=True)
    need(data["step"] == step and data["settings"] == record, "Checkpoint mismatch")
    net, opt = start(record["layout"], record["seed"])
    net.load_state_dict(data["model"])
    opt.load_state_dict(data["opt"])
    need(identity(net) == data["fingerprint"], "Corrupt state")
    return net, opt


def configure():
    need(os.environ.get("CUDA_VISIBLE_DEVICES") == "", "Explicit CPU-only execution required")
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)


def interval(dest, seed, layout, arm, panels, sequence, through, previous=None):
    """One fixed endpoint. Continuation reloads the preceding checkpoint and optimizer."""
    start_time = perf_counter()
    need(through in ENDPOINTS and (through == ENDPOINTS[0]) == (previous is None),
         "Unexpected endpoint or missing prior directory")
    need(tuple(panels) == tuple(kc.SPLITS), "Incomplete development panels")
    spec = settings(layout, seed, arm)
    dest.mkdir(mode=0o700)
    before = {}
    if previous is None:
        net, opt = start(layout, seed)
        begin, readings = 0, STEPS[:STEPS.index(through)+1]
    else:
        begin = ENDPOINTS[0]
        net, opt = restore(previous/f"{begin}.pt", spec, begin)
        readings = STEPS[STEPS.index(begin)+1:]
        before = {s: evaluate(net, p)[1] for s, p in panels.items()}
    outcome = dict(settings=spec, initial=identity(net), points={})
    for step in readings:
        t0 = perf_counter()
        if step > begin:
            train(net, opt, panels["practice"], sequence, arm, begin, step)
        t1 = perf_counter()
        point = dict(model=save(dest/f"{step}.pt", spec, step, net, opt), panels={})
        t2 = perf_counter()
        for name, panel in panels.items():
            score, mask = evaluate(net, panel)
            if name in before:
                score["change"] = change(before[name], mask)
            point["panels"][name] = score
            before[name] = mask
        if step in ENDPOINTS:
            point["ablations"] = {m: evaluate(net, panels["fresh"], m)[0]
                                  for m in ("denied", "shifted")}
        point["seconds"] = dict(train=t1-t0, save_and_restore=t2-t1, eval=perf_counter()-t2)
        outcome["points"][str(step)] = point
        begin = step
    outcome["seconds"] = perf_counter() - start_time
    with (dest/"aggregate.json").open("x") as f:
        json.dump(outcome, f, allow_nan=False, sort_keys=True)
    return outcome


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("layout", choices=LAYOUTS)
    p.add_argument("arm", choices=ARMS)
    p.add_argument("--through", type=int, choices=ENDPOINTS, default=ENDPOINTS[0])
    p.add_argument("--previous", type=Path)
    args = p.parse_args()
    configure()
    panels = {s: symbolic(s) for s in kc.SPLITS}
    sequence = lesson(args.seed, args.through)
    interval(args.directory, args.seed, args.layout, args.arm, panels, sequence,
             args.through, args.previous)


if __name__ == "__main__":
    main()
