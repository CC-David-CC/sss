"""Validate retrospective timing aggregates against the original staged comparison."""

import argparse
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
import re

from sss.suites.ascii_school.reader_substeps_persistence import AT_73728
from .reader_learning_windows import THRESHOLDS
from .reader_substeps import require


ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired/substeps"
STEP = 384
STEPS = tuple(range(61440, 73728+1, STEP))
TRACKED = ("exact", "strict", "linked")
TOTALS = dict(practice=64, fresh=48)
# SHA256 over the two public files in time order, separate from the private manifest pins.
PINS = {
    7612: "dc6c132287b30b634a6cb7a7dac8b4a3b0a57da708bea8e66514eaa6b745f61b",
    7613: "7c373bde6f86c0e9cc9dc00717446a1c030b23b5cc4b2ef93efbcf417ee10af1",
    7614: "9842f6dd57b09091d741875c85973ecb0956ee5205b6fe4b5ec4a82bfe1b5f5d",
}


def exact_keys(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys), "Unknown or missing fields")


def count(x, n):
    require(type(x) is int and 0 <= x <= n, "Invalid count")


def number(x):
    require(type(x) in (int, float) and isfinite(x) and x >= 0, "Invalid measurement")


def reference(seed, root=ROOT):
    require(type(seed) is int and seed in PINS, "Wrong seed")
    paths = [root/f"compare-{seed}-packet-staged-{end}.json" for end in (STEPS[0], STEPS[-1])]
    require(all(p.is_file() and not p.is_symlink() for p in paths), "Missing reference")
    records = [p.read_bytes() for p in paths]
    require(sha256(b"".join(records)).hexdigest() == PINS[seed], "Changed reference")
    a, b = map(json.loads, records)
    require(b["sha256"] == AT_73728[seed] and a["sha256"] == b["design"]["parent"]
            and b["design"]["steps"] == list(STEPS[8::8]), "Wrong registered pair")
    return a, b


def link_count(obj, before, n):
    exact_keys(obj, ("now",) if before is None else ("now", "kept", "lost", "gained"))
    for value in obj.values():
        count(value, n)
    if before is not None:
        require(obj["kept"]+obj["lost"] == before["now"]
                and obj["kept"]+obj["gained"] == obj["now"]
                and before["now"]+obj["gained"] <= n, "Impossible paired turnover")


def cell(row, before, tables, width, expected):
    n = tables*width
    keys = "n symbol stop loss first second linked_exact shifted_strict".split()
    exact_keys(row, keys+list(TRACKED)+(["tables_up", "tables_down"] if before else []))
    for field in set(keys)-{"loss"}:
        count(row[field], n)
    number(row["loss"])
    for name in TRACKED:
        link_count(row[name], before[name] if before else None, n)
    exact, strict, linked = [row[name]["now"] for name in TRACKED]
    require(row["n"] == n and strict <= exact, "Impossible exact counts")
    for both, a, b in ((exact, row["symbol"], row["stop"]), (linked, row["first"], row["second"]),
                       (row["linked_exact"], exact, linked)):
        require(a+b-n <= both <= min(a, b), "Impossible intersection")
    if before:
        up, down = row["tables_up"], row["tables_down"]
        count(up, tables)
        count(down, tables)
        net = exact-before["exact"]["now"]
        require(up+down <= tables and up <= row["exact"]["gained"] and down <= row["exact"]["lost"]
                and up-width*down <= net <= width*up-down, "Table deltas incompatible with gains")
    if expected:
        end = expected["stages"][-1]
        traces = expected["dependency"]["native"]
        require(end["exact"] == exact and end["stop"] == row["stop"] and end["strict"] == strict
                and end["loss"] == row["loss"] and expected["membership"] == dict(n=n, strict=strict)
                and traces["first_miss"]["n"] == n-row["first"]
                and traces["both"] == dict(n=linked, exact=row["linked_exact"])
                and expected["controls"]["shifted"]["strict"] == row["shifted_strict"],
                "Different endpoint measurement")


def verify(data, root=ROOT):
    exact_keys(data, "schema seed mini stride parent original checked replay_s peak_B readings".split())
    a, b = reference(data["seed"], root)
    number(data["replay_s"])
    require(type(data["schema"]) is int and data["schema"] == 1 and data["mini"] is False
            and type(data["stride"]) is int and data["stride"] == STEP
            and (data["parent"], data["original"]) == (a["sha256"], b["sha256"])
            and data["checked"] == list(STEPS[8::8]) and all(type(x) is int for x in data["checked"])
            and type(data["peak_B"]) is int and data["peak_B"] > 0 and data["replay_s"] > 0,
            "Wrong trajectory or cost")
    readings = data["readings"]
    require(type(readings) is list and len(readings) == len(STEPS), "Different cadence")
    known = {r["step"]: r for r in [a["rows"][-1], *b["rows"]]}
    for i, (step, row) in enumerate(zip(STEPS, readings, strict=True)):
        exact_keys(row, ["step", "observation_s", "model", *TOTALS]+(["train_answer"] if i else []))
        number(row["observation_s"])
        require(type(row["step"]) is int and row["step"] == step and row["observation_s"] > 0
                and re.fullmatch(r"[a-f0-9]{64}", row["model"]), "Bad timing or digest")
        if i:
            number(row["train_answer"])
        if step in known:
            require(row["model"] == known[step]["model"], "Wrong model at a saved reading")
            if i:
                observed = sum(r["train_answer"] for r in readings[i-7:i+1])/8
                require(isclose(observed, known[step]["interval"]["C"]["mean"][0],
                                rel_tol=2e-6, abs_tol=1e-7), "Training CE inconsistent with the original")
        for panel, tables in TOTALS.items():
            exact_keys(row[panel], ("familiar", "omitted"))
            for kind, width in (("familiar", 36), ("omitted", 12)):
                expect = None
                if step in (STEPS[0], STEPS[-1]):
                    expect = known[step]["scores"][panel]["native"]["cells"][kind]
                prev = readings[i-1][panel][kind] if i else None
                cell(row[panel][kind], prev, tables, width, expect)
    require(sum(r["observation_s"] for r in readings) <= data["replay_s"], "Impossible overhead")
    return data


def summarize(readings):
    """Local crossings only. Leave the registered 12,288-update confirmation rule intact."""
    def first(bits):
        return next((s for s, flag in zip(STEPS, bits, strict=True) if flag), None)

    def persists(bits):
        return next((STEPS[i] for i in range(len(bits)-1) if all(bits[i:])), None)

    require(tuple(row["step"] for row in readings) == STEPS, "Incomplete timing")
    passed = [[r[name]["familiar"]["exact"]["now"] >= gate for r in readings]
              for name, gate in zip(("practice", "fresh"), THRESHOLDS, strict=True)]
    joint = [a and b for a, b in zip(*passed, strict=True)]
    fresh = [r["fresh"]["familiar"]["exact"]["now"] for r in readings]
    changes = [b-a for a, b in zip(fresh, fresh[1:])]
    return dict(practice=first(passed[0]), fresh=first(passed[1]), joint=first(joint),
                through_end=persists(joint), exits=sum(a and not b for a, b in zip(joint, joint[1:])),
                largest_gain=max(changes), largest_gain_ends=[s for s, d in zip(STEPS[1:], changes, strict=True)
                                                            if d == max(changes)])


PROGRAMS = ("AA", "AB", "BB", "BA")
FLAGS = ("exact", "same", "strict", "linked", "joint")


def check_instruction(row, before, n):
    """Same-instruction edits are nested between single answers and six-view groups."""
    exact_keys(row, ("first", "second", *FLAGS))
    count(row["first"], n)
    count(row["second"], n)
    for key in FLAGS:
        link_count(row[key], before[key] if before is not None else None, n)
    for key in (("now", "kept") if before is not None else ("now",)):
        exact, same, strict, linked, joint = [row[k][key] for k in FLAGS]
        require(strict <= same <= exact and joint <= min(exact, linked), "Inconsistent subsets")
        if key == "now":
            require(max(0, row["first"]+row["second"]-n) <= linked <= min(row["first"], row["second"])
                    and joint >= exact+linked-n, "Impossible overlap")
    if before is not None:
        for inner, outer in (("strict", "same"), ("same", "exact"),
                             ("joint", "exact"), ("joint", "linked")):
            kept = row[outer]["kept"]
            require(kept >= row[inner]["kept"] >=
                    before[inner]["now"]+row[inner]["now"]-before[outer]["now"]-row[outer]["now"]+kept,
                    "Impossible retained subset")


def check_split(orders, previous, panel, n):
    exact_keys(orders, PROGRAMS)
    for code, row in orders.items():
        check_instruction(row, previous[code] if previous is not None else None, n)
    for family, codes in (("familiar", PROGRAMS[:3]), ("omitted", PROGRAMS[3:])):
        total = panel[family]
        for metric in TRACKED:
            for measure, count_value in total[metric].items():
                require(sum(orders[c][metric][measure] for c in codes) == count_value,
                        "Order totals differ")
        for name in ("first", "second"):
            require(sum(orders[c][name] for c in codes) == total[name], "Location totals differ")
        require(sum(orders[c]["joint"]["now"] for c in codes) == total["linked_exact"],
                "Linked totals differ")


def verify_orders(data, extra, root=ROOT):
    from sss.records import digest
    verify(data, root)
    exact_keys(extra, ("schema", "seed", "timing", "orders"))
    require(type(extra["schema"]) is int and extra["schema"] == 1
            and type(extra["seed"]) is int and extra["seed"] == data["seed"]
            and extra["timing"] == digest(data), "Unmatched timing report")
    rows = extra["orders"]
    require(type(rows) is list and len(rows) == len(STEPS), "Missing order reading")
    for i, (base, row) in enumerate(zip(data["readings"], rows, strict=True)):
        exact_keys(row, ("step", *TOTALS))
        require(type(row["step"]) is int and row["step"] == base["step"], "Order clock changed")
        for split, tables in TOTALS.items():
            check_split(row[split], rows[i-1][split] if i else None, base[split], 12*tables)
    return rows


def load_json(path):
    def unique(pairs):
        table = dict(pairs)
        require(len(table) == len(pairs), "Repeated field")
        return table
    require(path.is_file() and not path.is_symlink() and path.stat().st_size < 400000, "Bad aggregate file")
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def read(path):
    return verify(load_json(path))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aggregate", type=Path)
    parser.add_argument("--orders", type=Path)
    args = parser.parse_args()
    checked = read(args.aggregate)
    if args.orders:
        extra = verify_orders(checked, load_json(args.orders))
        print("Verified original and fixed-instruction readings", len(extra))
    print(checked["seed"], summarize(checked["readings"]))
