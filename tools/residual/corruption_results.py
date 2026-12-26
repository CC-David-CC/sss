"""Audit the first four paired lookup conditions and two CPU controls."""

import argparse
import csv
import json
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_schedule import STEPS, indices
from .number_results import require

FOLDER = Path(__file__).resolve().parents[2]/"docs/residual/structured-teaching/corruption"
ARMS = ("clean", "blind", "shuffled", "reorder")
RUNS = [("cuda", a) for a in ARMS]+[("cpu", a) for a in ("blind", "shuffled")]
PANEL = "c98c10f95ba2ded87b715f918283430dc64ff01a2f2d6703c62ec9b4c7167288"
FIELDS = ("device", "training", "step", "panel", "records", "test", "count", "originals",
          "location", "groups", "both", "distinct")


def export(root, dest):
    shared = None
    rows = []
    for device, arm in RUNS:
        prefix = "records-packet-7311-7311" if device == "cuda" else "records-cpu-7311"
        folder = root/"out"/f"{prefix}-{arm}"
        report = json.loads((folder/"result.json").read_bytes())
        header = report["design"]
        require((header["model"], header["parameters"], header["seed"], header["order_seed"],
                 header["device"], header["arm"]) == ("packet", 30451712, 7311, 7311, device, arm)
                and report["panel"] == PANEL and header["order"] == digest(indices(7311, False)),
                "Wrong condition")
        common = {k: header[k] for k in ("initial", "base", "order", "validation")}
        if shared is None:
            shared = common
        require(common == shared and report["rows"][0]["model"] == header["initial"], "Unmatched start")
        raw = folder.with_suffix(".log").read_text().splitlines()
        records = [json.loads(s) for s in raw if s.startswith("{")]
        require(records[0] == dict(design=header, restart=report["restart"])
                and records[1:-1] == report["rows"]
                and records[-1] == dict(panel=PANEL, fresh=report["fresh"]), "Receipt")
        saves = [line.split() for line in raw if line.startswith("saved ")]
        require([int(t) for _, t, _, _ in saves] == [384, 3072, 6144, 12288], "Missing save")
        for _, t, filename, key in saves:
            require(filename == f"step-{t}.pt" and file_sha256(folder/filename) == key, "Changed save")

        def add(t, panel, size, test, counts):
            require(counts["originals"] == counts["correct_by_view"][0] and
                    min(counts["correct_by_view"]) >= counts["groups"], "Score disagreement")
            rows.append([device, arm, t, panel, size, test, *[counts[k] for k in FIELDS[6:]]])

        for sample in report["rows"]:
            for n in (1, 4, 24):
                add(sample["step"], "development", n, "clean", sample["clean"][str(n)])
            for test in ARMS[1:]:
                add(sample["step"], "development", 24, test, sample["controls"][test])
        for test in ARMS:
            add(12288, "fresh", 24, test, report["fresh"][test])
    verify(rows)
    with dest.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)


def verify(rows):
    expected = []
    for d, a in RUNS:
        for t in STEPS:
            expected.extend((d, a, t, "development", n, "clean") for n in (1, 4, 24))
            expected.extend((d, a, t, "development", 24, b) for b in ARMS[1:])
        expected.extend((d, a, 12288, "fresh", 24, b) for b in ARMS)
    require([tuple(r[:6]) for r in rows] == expected, "Missing comparison")
    result = {}
    for row in rows:
        device, arm, step, panel, n, test, size, original, location, answer, both, distinct = row
        require(size == (96 if panel == "fresh" else 48) and 0 <= answer <= original <= size
                and 0 <= location <= size and max(0, location+answer-size) <= both <= min(location, answer)
                and 1 <= distinct <= size*8, "Counts")
        if test == "blind":
            require(distinct == 1 and answer == 0, "Blind input solved edited group")
        result[tuple(row[:6])] = dict(zip(FIELDS[6:], row[6:], strict=True))
    return result


def read(path=FOLDER/"lookup.csv"):
    with path.open(newline="") as f:
        reader = csv.reader(f)
        require(tuple(next(reader)) == FIELDS, "Unexpected fields")
        return verify([[v if i in (0, 1, 3, 5) else int(v) for i, v in enumerate(r)] for r in reader])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path)
    parser.add_argument("--dest", type=Path)
    args = parser.parse_args()
    if args.source:
        if not args.dest:
            parser.error("Supply a private output path")
        export(args.source, args.dest)
    print(len(read(args.dest or FOLDER/"lookup.csv")), "verified comparisons")
