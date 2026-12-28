"""Short forks from the original field parents. No model dependencies."""

from hashlib import sha256
from itertools import combinations, product

from sss.records import digest
from .reader_compose import OMIT, training
from .reader_key_rank import require
from .reader_switch_early import OFFSETS as EARLY, SPLITS, START, SUBSET, endpoints


PLAN = "c8727c099875b797ea8eef906caf0d0fbe23f9cb2facd4244da4998cc96bf813"
SIGNALS = ("answer", "trace", "native", "both", "shift")
EXECUTION = ("both", "answer", "trace", "native", "shift")
OFFSETS = (0, 1, 8, 32, 128)
FAMILIAR = ("AA", "AB", "BB")
METRICS = ("b_returned", "true_a", "path", "strict", *FAMILIAR)
OVERLAPS = ("same", "first_overlap", "second_overlap", "both_overlap", "repeat")
LOSSES = ("answer", "helper", "first", "second", "moved_first", "moved_second",
          "second_at_four", "first_at_six")
UPDATE = ("answer", "helper", "norm", *OVERLAPS, *LOSSES[2:])
NATIVE = ("n", "symbol", "stop", "exact", "first_row", "second_row", "joint",
          "trace_first", "trace_second", "key_both", "order_both", "key_flips", "order_flips", "three")


def contrasts():
    for (before, after), panel, offset, metric in product(
            combinations(SIGNALS, 2), SPLITS, OFFSETS, METRICS):
        yield dict(before=before, after=after, panel=panel, offset=offset, metric=metric)


def coincidences(batch):
    """Count exactly what rolling both location targets by one preserves."""
    require(len(batch) == 8 and all(len(q.ops) == 2 and q.ops != OMIT for q in batch),
            "Unexpected practice request")
    rows = [q.trace() for q in batch]
    values = [q.answer() for q in batch]
    return dict(same=sum(y == values[i-1] for i, y in enumerate(values))/8,
                first_overlap=sum(r[0] == rows[i-1][0] for i, r in enumerate(rows))/8,
                second_overlap=sum(r[1] == rows[i-1][1] for i, r in enumerate(rows))/8,
                both_overlap=sum(r == rows[i-1] for i, r in enumerate(rows))/8,
                repeat=sum(a == b for a, b in rows)/8)


def source(root, seed, data):
    """Read the locked history and bind the prefix to its actual practice bank."""
    require(sha256((root.parents[1]/"SUBSTEPS-SIGNAL.md").read_bytes()).hexdigest() == PLAN
            and OFFSETS == EARLY[:5], "Changed signal plan")
    parent, child, order = endpoints(root, seed)
    cfg = child["design"]
    cases = training(data, False, OMIT)
    require(digest(data) == cfg["panels"] and len(cases) == 2304
            and all(q.ops != OMIT for q in cases) and digest([q.inputs() for q in cases]) == cfg["composition"],
            "Changed panels or practice")
    prefix = order[START:START+OFFSETS[-1]]
    batches = [ids for task, ids in prefix if task == "C"]
    flat = [i for ids in batches for i in ids]
    require(len(batches) == OFFSETS[-1] and all(len(b) == 8 for b in batches)
            and len(set(flat)) == len(flat) and all(0 <= j < len(cases) for j in flat),
            "Wrong composition prefix")
    pins = dict(plan=PLAN, seed=seed, parent=parent["sha256"], child=child["sha256"],
                start=START, panels=cfg["panels"], subset=SUBSET, order=cfg["order"],
                prefix=digest(prefix), examples=len(flat), tokens=100*len(flat), restart=cfg["restart"])
    return pins, parent, child, cases, batches
