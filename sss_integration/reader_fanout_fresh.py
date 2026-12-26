"""Generate fresh four-call inputs once per frozen model. Keep cache private."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_chain import reference
from sss.suites.ascii_school.reader_fanout_fresh import PANEL, panel
from sss.suites.ascii_school.reader_relay import PRACTICE, READERS, disjoint, items
from .reader_chain import read
from .reader_exchange import run


def collect(net, bank):
    if digest([v.tokens() for v in bank.values()]) != PANEL:
        raise ValueError("Changed content")
    truth = reference(bank)
    cache, counts, seconds = {}, {}, {}
    for i, name in enumerate(("original", "recoded")):
        subset = {k: v for k, v in bank.items() if k[1]//2 == i}
        start = perf_counter()
        free, _, _, info = read(net, subset, 16)
        seconds[name] = perf_counter()-start
        counts[name] = dict(info, exact=sum(v == truth[k] for k, v in free.items()))
        cache.update(free)
    answers = [cache[k] for k in bank]
    return dict(content=PANEL, practice_stream=PRACTICE, calls=counts, seconds=seconds,
                private_cache=answers, responses=digest(answers))


def measure(root, name, expected, practice):
    if name not in READERS:
        raise ValueError("Wrong model")
    start = perf_counter()
    groups = panel()
    disjoint(groups, practice.read_bytes())
    bank = items(groups)
    prepared = perf_counter()-start
    seed, cell, mode = ((7311, "packet_on", name) if name in ("repeat", "new")
                        else (7611, name, "single"))
    r = run(root, seed, cell, mode, expected, lambda net, _: collect(net, bank))
    return dict(r, name=name, prepare_s=prepared, total_s=perf_counter()-start, batch=16)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("practice", type=Path)
    p.add_argument("name", choices=READERS)
    p.add_argument("expected")
    p.add_argument("target", type=Path)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    r = measure(a.root, a.name, a.expected, a.practice)
    with a.target.open("x") as f:
        print(json.dumps(r, allow_nan=False, separators=(",", ":")), file=f)
    print(a.name, [s["exact"] for s in r["calls"].values()], r["total_s"])


if __name__ == "__main__":
    main()
