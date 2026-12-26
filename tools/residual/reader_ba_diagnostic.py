"""Describe observed two-read intersections without inferring missing pairs."""

import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

from sss.suites.ascii_school.reader_ba_long import BLOCKS, REFERENCE
from .audit_structured_replication import require
from .reader_address import audit as audit_address, controls_pass as address_controls
from .reader_ba_long import audit_block, load
from .reader_ba_views import observations
from .reader_ordered import audit, controls_pass

ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired"
ADDRESS = "febb7e026e8e7dcc2a0587297a17792822d08aa359f1ec3978be9e3d4137fbc3"
UNKNOWN = "unknown"


def original(parts, pin):
    raw = b"".join((ROOT/name).read_bytes() for name in parts)
    require(sha256(raw).hexdigest() == pin, "Source mismatch")
    return list(map(json.loads, raw.splitlines()))


def anchors():
    runs = original(["BA2.jsonl", *(f"BA-rotation{i}.jsonl" for i in (4, 6, 8))], REFERENCE)
    audit(runs, "BA", 8)
    one = original(["address1.jsonl", *(f"rotation{i}.jsonl" for i in range(2, 11))], ADDRESS)
    audit_address(one, 10)
    require(all(map(address_controls, one)), "One-step controls failed")
    retained = {(r["design"]["seed"], r["design"]["cell"]): sum(r["retention"]) for r in one}
    return runs, retained


def locations(part, source):
    stages = part["stages"]
    n = stages[-1]["common"]["families"]
    first, second = stages[1][source][0], stages[2][source][1]
    paths = part["dependency"][source]
    both = paths["both"]["n"]
    first_only, second_only = first-both, second-both
    neither = n-first-second+both
    require(min(both, first_only, second_only, neither) >= 0
            and paths["second_miss"]["n"] == first_only
            and paths["first_miss"]["n"] == neither+second_only
            and all(0 <= v["exact"] <= v["n"] for v in paths.values())
            and sum(v["exact"] for v in paths.values()) == stages[-1]["exact"], "Invalid path counts")
    # first_miss combines second-only and neither. It is not the neither cell.
    return dict(first=first, second=second, both=both, first_only=first_only,
                second_only=second_only, neither=neither, exact_both=paths["both"]["exact"],
                exact_first_only=paths["second_miss"]["exact"], exact_first_miss=paths["first_miss"]["exact"],
                exact_second_only=UNKNOWN, exact_neither=UNKNOWN)


def describe(part):
    last = part["stages"][-1]
    out = dict(n=last["common"]["families"])
    for path, name in (("native", "native"), ("helper", "trace")):
        out.update({name+"_"+k: v for k, v in locations(part, path).items()})
    out.update(native_trace_overlap=UNKNOWN, intermediate_symbol=UNKNOWN,
               exact=last["exact"], stop=last["stop"], strict=last["strict"],
               symbols=last["common"]["distinct"], margin=last["margin"])
    for edit in ("key", "order", "first", "second", "alternative"):
        p = last["edits"][edit]
        out[edit+"_both"] = p["both"]
        out[edit+"_flips"] = p["flips"]
    out.update(key_order_intersection=UNKNOWN, architecture_answer_overlap=UNKNOWN)
    for control in ("solver", "constant", "blind", "shifted"):
        out[control+"_strict"] = part["controls"][control]["strict"]
    return out


def rows(runs, retained):
    pairs = {}
    for run in runs:
        d = run["design"]
        arch, signal = d["cell"].split("_")
        key = d["seed"], signal
        pair = pairs.setdefault(key, {})
        require(arch not in pair, "Repeated architecture")
        pair[arch] = run
    for (seed, signal), pair in sorted(pairs.items()):
        require(set(pair) == {"packet", "sequence"}, "Missing architecture")
        left, right = (pair[a]["design"] for a in ("packet", "sequence"))
        require(all(left[k] == right[k] for k in ("initial", "practice", "tables", "order", "steps")),
                "Unpaired exposure")
        for arch in ("packet", "sequence"):
            run = pair[arch]
            pos = retained[seed, arch+"_route"]
            negative = retained[seed, arch+"_route_shift"]
            gate = 10*pos >= 9*1152
            for reading in run["rows"]:
                list(observations(reading, {"practice": 768, "validation": 576}))
                for split, panel in reading["scores"].items():
                    for program, part in panel["cells"].items():
                        out = dict(seed=seed, signal=signal, architecture=arch, step=reading["step"],
                                   split=split, program=program, model=reading["model"])
                        out.update(describe(part))
                        out.update(one_step_retained=pos, one_step_shifted=negative,
                                   one_step_90="pass" if gate else "fail",
                                   software_controls="pass" if controls_pass(run) else "fail")
                        yield out


def render(runs, retained):
    stream = StringIO()
    writer = None
    for row in rows(runs, retained):
        if writer is None:
            writer = csv.DictWriter(stream, fieldnames=list(row), lineterminator="\n")
            writer.writeheader()
        writer.writerow(row)
    require(writer is not None, "Empty cohort")
    return stream.getvalue().encode("ascii")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    p.add_argument("blocks", nargs="*", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    runs, retained = anchors()
    require(len(args.blocks) <= len(BLOCKS), "Unknown horizon")
    for start, path in zip(BLOCKS, args.blocks):
        new = load(path)
        audit_block(runs, new, start)
        runs = new
    raw = render(runs, retained)
    if args.check:
        require(args.output.read_bytes() == raw, "Different diagnostic")
    else:
        with args.output.open("xb") as f:
            f.write(raw)
    print(len(raw.splitlines())-1, sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
