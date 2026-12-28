"""Frozen key-decoding comparison on the original field and composition fork."""

from hashlib import sha256
import json

from .reader_compose import KEYS, PROGRAMS, SINGLE, Request, functions
from .reader_substeps import SEEDS
from .reader_substeps_field_switch import PINS
from .structured_teaching import PAYLOAD

PLAN = "ff966987230cd647b5486c9ff820e1c948693add0b71d374fcaa52ce5eddbd81"
SOURCES = (
    ("p4-49152.jsonl", "9a9d0e58e10afc43413a86d68b94e79f31c421577ec0567b49e82359da66e763"),
    ("switch-49152-52224.jsonl", "1a342a4d186d92e9af9a2e80a7bdb96983b8d6f36079c71decadf77016271c05"),
)
STEPS = (49152, 52224)
POSITIONS = ("self", "row", "wrong")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def schedule():
    return tuple((step, seed) for step in STEPS for seed in SEEDS)


def readings(root):
    """Pin both histories. The early switch also has a step 52,224."""
    require(sha256((root.parents[1]/"SUBSTEPS-KEY-RANK.md").read_bytes()).hexdigest() == PLAN,
            "Different protocol")
    grid = {}
    for step, (name, pin) in zip(STEPS, SOURCES, strict=True):
        raw = (root/name).read_bytes()
        require(sha256(raw).hexdigest() == pin, "Different source")
        for seed, line in zip(SEEDS, raw.splitlines(), strict=True):
            run = json.loads(line)
            cfg, last = run["design"], run["rows"][-1]
            require(cfg["seed"] == seed and cfg["cell"] == "packet_route" and not cfg["mini"]
                    and cfg["arch"] == "packet" and cfg["parameters"] == 30451712
                    and cfg["start"] == step-3072 and last["step"] == step, "Wrong reader")
            if step == STEPS[0]:
                require(cfg["schedule"] == "p4_fields" and run["sha256"] == PINS[step][seed],
                        "Different field parent")
            else:
                parent = grid[STEPS[0], seed]
                require(cfg["schedule"] == "p4_compose" and cfg["fork"] == STEPS[0]
                        and cfg["parent"] == cfg["field_parent"] == parent["sha256"]
                        and all(cfg[k] == parent["design"][k] for k in ("initial", "panels", "torch")),
                        "Different switch")
            grid[step, seed] = run
    require(tuple(grid) == schedule() and len({v["sha256"] for v in grid.values()}) == 6,
            "Incomplete checkpoint set")
    return grid


def census(pairs):
    """Bind the two position controls and the matched second calls to the same tables."""
    singles, wires = [], []
    for pair in pairs:
        require(len(pair) == 2 and pair[0] != pair[1] and sorted(pair[0]) == sorted(pair[1])
                and functions(pair[0]) == functions(pair[1]), "Different reorder")
        for table in pair:
            offset = len(singles)
            for ops in SINGLE:
                calls = [Request(table, k, ops) for k in KEYS]
                ids = [q.answer()-PAYLOAD for q in calls]
                require(tuple(sorted(ids)) == tuple(sorted(k ^ 1 for k in ids)) == KEYS,
                        "Unbalanced key control")
                for k, q in enumerate(calls):
                    right = q.trace()[0]
                    wrong = calls[(k+1) % len(KEYS)].trace()[0]
                    require(right != wrong and table[right][3] != table[wrong][3], "Unchanged wrong row")
                    singles.append((q, right, wrong))
            for ops in PROGRAMS:
                for k in KEYS:
                    q = Request(table, k, ops)
                    first = offset+len(KEYS)*ops[0]+k
                    bridge = singles[first][0].answer()-PAYLOAD
                    base = offset+len(KEYS)*ops[1]
                    correct, swapped = base+bridge, base+(bridge ^ 1)
                    require(singles[correct][0].answer() == q.answer() != singles[swapped][0].answer()
                            and q.trace() == (singles[first][1], singles[correct][1]), "Different chain")
                    wires.append((q, first, base, correct, swapped))
    require(len({s[0] for s in singles}) == len(singles) > 0 and len(wires) == 2*len(singles),
            "Repeated or missing calls")
    return singles, wires


def beats_controls(total, hits, shifted):
    """All keys are balanced, so the fixed zero guess succeeds on one in twelve."""
    require(all(type(k) is int for k in (total, hits, shifted))
            and total > 0 and total % len(KEYS) == 0 and min(hits, shifted) >= 0
            and hits+shifted <= total, "Invalid label contrast")
    return hits > max(total//len(KEYS), shifted)
