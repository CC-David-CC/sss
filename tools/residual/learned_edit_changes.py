"""Count changes on the same edited tables across all 18 historical E1 readers."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from pathlib import Path
import sys

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import ALTERNATIVES, edit_scores, need, probes, truth
from sss.suites.ascii_school.learned.ledger import regular, sha, stable
from sss.suites.ascii_school.structured_teaching import STOP


DOCUMENTS = Path(__file__).resolve().parents[2] / "docs/residual/learned-composition"
REGISTER = "af64d63c451618b8767d34cea22fc89b46bee0bee7f0d5fc7c380494358e9590"
PRODUCER = "dab1050f8d2eda7d90ba9a0214886fa3ed5d2e160379e516be3b9101b171d62c"
# One commitment to complete and private file digests in register order.
DELIVERY = "64814ae5a8b467e1d3e9ec9b7e5174ccea28ef014b07e00122b8973b6f154c1f"
SEEDS = (7612, 7613, 7614)
STEPS = (36864, 49152, 61440, 73728)
SCHEDULES = {"staged": STEPS, "direct": STEPS[:2]}
SIZES = {"AA": (44, 40), "AB": (39, 35), "BB": (44, 44)}
FIELD_NAMES = ("seed", "schedule", "alternative", "changes", *map(str, STEPS), "tables")


def pair_label(key, alternative, moving, original, changed, answers):
    """Both answers must be correct for the same rule, including both stops."""
    need(alternative in ALTERNATIVES and moving in ("BA", alternative), "Unknown intervention")
    a, b = truth(original, key), truth(changed, key)
    need((a["A"], a["B"]) == (b["A"], b["B"]), "First read changed")
    need(a["BA"] != a[alternative] and b["BA"] != b[alternative], "Indistinguishable rules")
    need({op for op in ("BA", alternative) if a[op] != b[op]} == {moving}, "Wrong edit")
    need(len(answers) == 2 and all(len(x) == 2 and all(type(y) is int and 0 <= y < 32 for y in x)
                                   for x in answers), "Invalid answer record")
    for op in ("BA", alternative):
        if answers == [[a[op], STOP], [b[op], STOP]]:
            return op
    return "other"


def outcomes(pairs, outputs):
    """Index by source table, alternative and edit direction, never by a model's answer."""
    base, cells = {}, {}
    for (i, key, alt, move, left, right), responses in zip(pairs, outputs, strict=True):
        label = pair_label(key, alt, move, left, right, responses)
        source = (key, left, responses[0])
        need(base.setdefault(i, source) == source, "Different answer or input for a repeated source")
        values = cells.setdefault((alt, move), {})
        need(i not in values, "Duplicate table and edit")
        values[i] = label
    for alt in ALTERNATIVES:
        first, second = cells[alt, "BA"], cells[alt, alt]
        common = first.keys() & second.keys()
        need(len(first) == len(second) == SIZES[alt][0] and len(common) == SIZES[alt][1],
             "Missing direction or overlap")
        cells[alt, "both"] = {i: first[i] if first[i] == second[i] else "other" for i in common}
    return cells


def frequencies(points):
    for seed, schedule, alt in product(SEEDS, SCHEDULES, ALTERNATIVES):
        steps = SCHEDULES[schedule]
        for change in ("BA", alt, "both"):
            columns = [points[seed, schedule, t][alt, change] for t in steps]
            ids = columns[0].keys()
            need(all(row.keys() == ids for row in columns), "Different tables across readings")
            paths = Counter(tuple(row[i] for row in columns) for i in ids)
            for path, count in sorted(paths.items()):
                yield (seed, schedule, alt, change, *path, *([""] * (len(STEPS) - len(steps))), count)


def replay(root, register):
    """Use only the sealed E1 deliveries, excluding the separate controller parents."""
    plan = json.loads(stable(register, REGISTER))[:18]
    need(len(plan) == 18, "Incomplete register")
    pairs, rejected = probes()
    seen, points = {}, {}
    for folder in root.iterdir():
        if not sha(folder.name):
            continue
        need(folder.is_dir() and not folder.is_symlink(), "Unexpected replay directory")
        path = folder / "complete.json"
        if not path.exists():
            continue
        need(regular(path)[2] <= 8192, "Oversized receipt")
        pin = sha256(path.read_bytes()).hexdigest()
        meta = json.loads(stable(path, pin))
        identity = meta["identity"]
        if identity["experiment"] != "E1":
            continue
        need(meta["status"] == "COMPLETE" and meta["run_id"] == digest(identity) == folder.name,
             "Different replay")
        summary = meta["summary"]
        need(summary["file"] == "private.json" and sha(summary["sha256"]), "Unknown summary")
        source = folder / "private.json"
        need(regular(source)[2] <= 1_500_000, "Oversized replay")
        data = json.loads(stable(source, summary["sha256"]))
        entry = data["entry"]
        need(entry in plan and meta["code"] == data["code"] == PRODUCER, "Changed reader or code")
        idx = plan.index(entry)
        key = entry["seed"], entry["schedule"], entry["step"]
        need(idx not in seen and key not in points, "Repeated reading")
        need(identity["parent"] == entry["checkpoint"] and identity["order"] == entry["order"]
             and identity["protocol"] == data["protocol"] and meta["step"] == key[2], "Wrong parent")
        item = data["interventions"]
        need(item["bank"] == digest(pairs) and item["rejected"] == rejected, "Different edit bank")
        outputs = item["outputs"]
        points[key] = outcomes(pairs, outputs)
        need(item["table"] == edit_scores(pairs, outputs), "Unmatched per-checkpoint totals")
        seen[idx] = pin, summary["sha256"]
    need(len(seen) == len(plan), "Missing reader")
    need(digest([seen[i] for i in range(len(plan))]) == DELIVERY, "Unrecognized delivery")
    return list(frequencies(points))


def render(rows):
    buf = StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(FIELD_NAMES)
    writer.writerows(rows)
    return buf.getvalue().encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replays", type=Path, help="directory of sealed E1 replays")
    parser.add_argument("--register", type=Path, default=DOCUMENTS / "parents.json")
    parser.add_argument("--check", type=Path, help="compare against a released table instead of printing CSV")
    args = parser.parse_args()
    data = render(replay(args.replays, args.register))
    if args.check is None:
        sys.stdout.buffer.write(data)
    else:
        need(args.check.read_bytes() == data, "Transition table changed")
        print("Verified all 18 E1 readings and their matched edit counts.")


if __name__ == "__main__":
    main()
