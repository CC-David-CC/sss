"""Verify the intervention counts for the six fixed million-example readers."""

import argparse
import csv
import io
import json
from pathlib import Path
import re

from sss.suites.episodic_memory.algebra import definitions
from sss.suites.episodic_memory.game import SECOND
from .memory_million import require
from .memory_six import DATA, READERS, SOURCES, load

DESIGN = {
    ("atomic", "fallback", 1): 8,
    ("atomic", "follow", 2): 8,
    ("composition", "grandparent", 2): 8,
    ("composition", "follow_actor", 2): 8,
    ("composition", "follow_parent", 2): 8,
    ("composition", "recover_actor", 1): 3,
    ("composition", "recover_actor", 2): 5,
    **{("matched", k, 2): 8 for k in SECOND},
}
CHOICES = {op for op, *_ in definitions(0)} | {"answer", "invalid", "limit"}
ID_KEYS = {"moved_id", "moved_exact", "moved_text", "hidden_id", "hidden_exact"}
COMMAND_KEYS = {"exact", "correct_id", "correct_op", "text_right_id"}
PUBLIC = {"mode", "arch", "rows", "contrasts", "prefixes", "reference"}
CONDITIONS = [(m, a) for m in SOURCES for a in READERS]


def integer(x, n):
    return type(x) is int and 0 <= x <= n


def check_row(r):
    index = (r["panel"], r["skill"], r["calls"])
    n = DESIGN.get(index)
    require(n is not None and type(r["calls"]) is int and r["n"] == n, "Unexpected cohort")
    counts = {"n", "first", "both"}
    if r["calls"] == 1:
        counts.add("answer_exact")
    else:
        counts |= COMMAND_KEYS
        if r["skill"] in SECOND:
            counts |= ID_KEYS
    choices = {k[7:]: v for k, v in r.items() if k.startswith("choice_")}
    require(set(r) == counts | {"panel", "skill", "calls"} | {"choice_"+k for k in choices}
            and set(choices) <= CHOICES and sum(choices.values()) == n
            and all(integer(v, n) and v for v in choices.values())
            and all(integer(r[k], n) for k in counts), "Invalid counts")
    exact = r["exact" if r["calls"] == 2 else "answer_exact"]
    require(max(0, r["first"]+exact-n) <= r["both"] <= min(r["first"], exact), "Bad joint count")
    if r["calls"] == 1:
        require(exact <= choices.get("answer", 0), "Non-answer credited")
        return index
    op = SECOND.get(r["skill"], "actor")
    same, right = r["correct_op"], r["correct_id"]
    id_calls = sum(choices.get(k, 0) for k in SECOND.values())
    text = r["text_right_id"]
    require(same == choices.get(op, 0) and right <= id_calls
            and text >= max(0, choices.get("read", 0)+right-id_calls)
            and max(0, same+right-id_calls) <= exact <= min(same, right)
            and text <= min(choices.get("read", 0), right), "Impossible decision")
    if op == "read":
        require(text == exact, "Incorrect text count")
    else:
        require(text+exact <= right, "Text overlaps another operation")
    if r["skill"] in SECOND:
        moved = r["moved_id"]
        require(moved <= right and r["moved_exact"] <= min(exact, moved)
                and r["moved_text"] <= min(text, moved)
                and r["hidden_exact"] <= r["hidden_id"], "Impossible renamed decision")
        require((r["moved_text"] == r["moved_exact"] if op == "read"
                 else r["moved_text"]+r["moved_exact"] <= moved), "Inconsistent paired text")
    return index


def review(record):
    """Check the overlap, but never add matched contrasts to the original cases."""
    require(set(record) == PUBLIC and type(record["prefixes"]) is int and record["prefixes"] == 246,
            "Changed set of decoder inputs")
    rows = {check_row(r): r for r in record["rows"]}
    require(len(rows) == len(record["rows"]) and set(rows) == set(DESIGN), "Missing or duplicate cohort")
    a, b = (rows[p, "grandparent", 2] for p in ("matched", "composition"))
    require(dict(a, panel="composition") == b, "Different result for a shared question")
    c = record["contrasts"]
    require(set(c) == {"n", "same_clean", "text_clean", "text_both", "all_eight_exact"}
            and c["n"] == 8 and all(integer(v, 8) for v in c.values()), "Invalid contrast")
    require(c["text_both"] <= c["text_clean"]
            and c["all_eight_exact"]+max(c["same_clean"], c["text_clean"]) <= 8,
            "Incompatible field choices")
    for skill in SECOND:
        row = rows["matched", skill, 2]
        require(c["all_eight_exact"] <= row["moved_exact"]
                and c["text_clean"] <= row.get("choice_read", 0), "Contrast exceeds component")
    return rows


def validate(records, baseline):
    require([(x["mode"], x["arch"]) for x in records] == CONDITIONS, "Wrong readers or order")
    out = {}
    for record in records:
        key = record["mode"], record["arch"]
        ref = baseline[key][125000]
        expected = {k: int(ref[v]) for k, v in (("first", "ops_first"), ("actions", "ops_all_calls"),
                    ("given_results", "ops_given_results"), ("exact", "new_ops"))}
        require(record["reference"] == expected and all(integer(v, 32) for v in record["reference"].values()),
                "Different reference scores")
        out[key] = review(record)
    return out


def export(envelopes, pins, baseline):
    """Only fixed, validated labels and counts enter the public report."""
    records = []
    panels = set()
    require(set(pins) == {f"{arch}-{mode}-125000" for mode, arch in CONDITIONS}
            and len(set(pins.values())) == len(pins), "Different checkpoint set")
    for envelope in envelopes:
        raw = envelope["result"]
        key = f"{raw['arch']}-{raw['mode']}-125000"
        require((raw["parameters"], raw["step"], raw["seed"]) == (30482944, 125000, 7701)
                and re.fullmatch("[0-9a-f]{64}", raw["checkpoint"]) and pins.get(key) == raw["checkpoint"]
                and re.fullmatch("[0-9a-f]{64}", raw["panels"]), "Wrong checkpoint or development panel")
        panels.add(raw["panels"])
        records.append({k: raw[k] for k in PUBLIC})
    require(len(panels) == 1, "Different panels")
    validate(records, baseline)
    return records


def table(records, baseline):
    """Emit one row per cohort. Empty cells denote tests that do not apply."""
    fields = ("format", "reader", "panel", "skill", "calls", "n", "first", "both", "answer_exact",
              "correct_op", "correct_id", "exact", "text_right_id", "moved_id", "moved_exact",
              "moved_text", "hidden_id", "hidden_exact")
    choice_keys = sorted({"choice_"+k for k in CHOICES})
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[*fields, *choice_keys], lineterminator="\n")
    writer.writeheader()
    for (mode, arch), rows in validate(records, baseline).items():
        for index in DESIGN:
            entry = dict.fromkeys(choice_keys, 0)
            entry.update(rows[index], format=mode, reader=arch)
            writer.writerow(entry)
    return output.getvalue()


def comparisons(records, baseline):
    """Count cold first commands only on the original 32 composition questions."""
    groups = validate(records, baseline)
    for key, rows in groups.items():
        cold = sum(r["first"] for (panel, *_), r in rows.items() if panel == "composition")
        yield key, cold, int(baseline[key][125000]["ops_first"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--csv", action="store_true", help="emit all six counts tables as CSV")
    flags.add_argument("--private", nargs=2, type=Path, metavar=("RESULTS", "CHECKPOINTS"))
    args = parser.parse_args()
    if args.private:
        results, receipts = args.private
        raw = [json.loads(line) for line in results.read_text().splitlines()]
        records = export(raw, json.loads(receipts.read_bytes()), load())
        print(json.dumps(records, sort_keys=True, indent=2, allow_nan=False))
    else:
        records = json.loads((DATA/"link1m.json").read_bytes())
        baseline = load()
        counts = table(records, baseline)
        if args.csv:
            print(counts, end="")
            return
        require(counts.encode() == (DATA/"link1m.csv").read_bytes(), "Counts table differs")
        print("Verified six readers, 66 cohorts and six matched contrasts")
        for (mode, arch), cold, reference in comparisons(records, baseline):
            print(mode, arch, "first call from question", cold, "reference prefix", reference)


if __name__ == "__main__":
    main()
