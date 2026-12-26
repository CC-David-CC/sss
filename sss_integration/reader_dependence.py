"""Learn or perturb command masks before evaluating frozen reader compositions."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_commands import EXAMPLES, PRACTICE, SEEDS, STEPS
from sss.suites.ascii_school.reader_dependence import CLOSED, TASKS, edits, masks, targets
from .dnpa_probe import identity
from .reader_commands import features


def inputs(cases, mask, blind=False):
    x = features(cases, "blind" if blind else "joint")
    x[:, 24:26] *= torch.tensor(mask).repeat(len(cases), 1)
    return x


def fit(seed, x, y):
    start = perf_counter()
    torch.manual_seed(seed)
    net = nn.Sequential(nn.Linear(28, 32), nn.Tanh(), nn.Linear(32, 2))
    opt = torch.optim.AdamW(net.parameters(), lr=.03, betas=(.9, .95), weight_decay=.01)
    history = {}
    for step in range(STEPS[-1]+1):
        logits = net(x)
        loss = F.cross_entropy(logits, y)
        if step in STEPS:
            model = deepcopy(net).eval().requires_grad_(False)
            history[step] = (model, loss.item(), int((logits.argmax(1) == y).sum()))
        if step == STEPS[-1]:
            break
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    return history, perf_counter()-start


def evaluate(task, history, mask, blind, intervention):
    x = inputs(EXAMPLES, mask, blind)
    actual = torch.tensor(targets(task, EXAMPLES))
    rows = []
    for step, (model, loss, fit_count) in history.items():
        if intervention and step != STEPS[-1]:
            continue
        pin = identity(model)
        decisions = model(x).argmax(1).view(-1, 2)
        if identity(model) != pin:
            raise ValueError("Changed controller")
        both = (actual == decisions).all(1)
        pairs = decisions.tolist()
        row = dict(step=step, model=pin, decisions=digest(pairs), practice=int(both[:432].sum()),
                   withheld=int(both[432:].sum()))
        if not intervention:
            row.update(loss=loss, fit=fit_count)
        if step == STEPS[-1]:
            row["edits"] = edits(task, pairs)
        rows.append(row)
    return rows, pairs


def run():
    start = perf_counter()
    plans = {}
    for task in TASKS:
        begin = perf_counter()
        counts, masks_by_arm = masks(task)
        plans[task] = dict(counts=counts, masks=masks_by_arm, discovery_s=perf_counter()-begin)
    trained, timings, runs, tables = {}, {}, [], {}
    for seed in SEEDS:
        for task, plan in plans.items():
            configs = plan["masks"]
            for arm, mask in configs.items():
                x = inputs(PRACTICE, mask, arm == "blind")
                y = torch.tensor(targets(task, PRACTICE, arm == "shift")).flatten()
                key = digest([seed, x.tolist(), y.tolist()])
                if key not in trained:
                    trained[key], timings[key] = fit(seed, x, y)
                variants = {arm: mask}
                if arm == "joint":
                    variants.update(patch=configs["discovered"], wrong=configs["swapped"], closed=CLOSED)
                for name, used in variants.items():
                    rows, pairs = evaluate(task, trained[key], used, arm == "blind", name != arm)
                    tables[rows[-1]["decisions"]] = pairs
                    runs.append(dict(seed=seed, task=task, arm=name, key=key, rows=rows))
    return dict(torch=str(torch.__version__), plans=plans, timings=timings,
                runs=runs, private_tables=tables, total_s=perf_counter()-start)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    with a.path.open("x") as f:
        data = run()
        print(json.dumps(data, separators=(",", ":"), allow_nan=False), file=f)
    print(len(data["timings"]), len(data["private_tables"]), data["total_s"])


if __name__ == "__main__":
    main()
