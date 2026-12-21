"""Measure a complete one-round hardware pilot, with no tuning or promotion."""

import argparse
import json
import math
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.displacement import PARENTS
from sss.suites.ascii_school.residual import ARMS, RATE, layout, protocol
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_carry_study import committed
from sss_integration.ascii_residual import fingerprint


def conversion_counts(c):
    before, after = c["before"], c["after"]
    result = {}
    for k in ("frozen", "familiar", "fresh"):
        a, b = set(before[k]["passed"]), set(after[k]["passed"])
        result[k] = {
            "before": len(a),
            "after": len(b),
            "lost": len(a - b),
            "gained": len(b - a),
        }
    a, b = set(c["original"]), set(before["frozen"]["passed"])
    require((a == b) == c["replay_equal"], "Replay status mismatch")
    result["replay"] = {
        "original": len(a),
        "local": len(b),
        "lost": len(a - b),
        "gained": len(b - a),
    }
    return result


def check_row(folder, arm):
    config = read(folder / "config.json")
    require(
        config["pilot"] == "separate-backend-smoke-v1"
        and config["protocol"] == protocol()
        and config["seed"] == 4201
        and config["parent"] == PARENTS[4201]
        and config["arm"] == arm,
        "Not the pinned pilot",
    )
    key = digest(config)
    head, state = committed(folder, key)
    meta = state["meta"]
    require(
        head["round"] == 257 and (state["q4"]["residual"] is None) == (arm == "D"),
        "Need first arm round",
    )
    c = read(folder / "conversion.json")
    a = read(folder / "r000257" / "assessment.json")
    train = read(folder / "r000257" / "training.json")
    f = a["feedback"]
    row = a["row"]
    require(
        c["config"] == key == f["config"]
        and f["rate"] == RATE
        and train["steps"] == 64
        and row["round"] == 257
        and row["qualified"] is False
        and digest(a["selection"]) == train["selection"]
        and len(a["selection"]) == train["examples"] == 2048
        and train["candidate_sha256"] == meta["candidate"]["candidate_sha256"]
        and meta["passed"] == a["passed"]
        and len(set(a["passed"])) == row["exact"]
        and len(a["familiar"]) == len(a["fresh"]) == 168
        and c["fresh"] == digest(sorted(a["fresh"]))
        and len(a["scores"]) == 21
        and sum(s["total"] for s in a["scores"].values()) == 675
        and row["fresh"] == sum(v[1] for v in a["fresh"].values())
        and row["familiar"] == sum(v[1] for v in a["familiar"].values())
        and f["rounding"] == fingerprint(state["q4"]["rng"]),
        "Unmatched observations",
    )
    q = state["q4"]
    require(
        q["checksum"] == fingerprint({k: v for k, v in q.items() if k != "checksum"})
        and not q["master"]
        and q["mapping"]["arm"] == arm,
        "Incorrect feedback packet",
    )
    stages = f["stages"]
    parts = [p for matrix in (q["residual"] or {}).values() for p in matrix]
    expected = layout(arm, 30474240)
    require(
        stages["carry_codes"]
        == sum(t["data"].nbytes for t in parts)
        == expected["payload"]
        and stages["carry_scales"]
        == sum(t["scale"].nbytes for t in parts if "scale" in t)
        == expected["scales"]
        and stages["weight_codes"] == sum(t["data"].nbytes for t in q["codes"].values())
        and stages["weight_scales"]
        == sum(t["scale"].nbytes for t in q["codes"].values())
        and stages["moments"]
        == sum(
            m[k].nbytes
            for m in state["optimizer"]["state"].values()
            for k in ("exp_avg", "exp_avg_sq")
        )
        == 243863552,
        "Incorrect payload accounting",
    )
    events = f["events"]
    require(
        len(events) == 33
        and {e["layer"] for e in events} == set(q["codes"])
        and all(e["step"] == 16385 and not e["skipped"] for e in events)
        and sum(e["weights"] for e in events) == 30474240,
        "Missing matrix observations",
    )
    common = [
        {k: v for k, v in config.items() if k != "arm"},
        {k: v for k, v in c.items() if k not in ("config", "storage")},
        f["inputs"],
        train["selection"],
        train["labels"],
        train["tokens"],
        f["rounding"],
        sorted(a["familiar"]),
        sorted(a["fresh"]),
        [
            {
                k: e[k]
                for k in (
                    "layer",
                    "update",
                    "movement",
                    "changed_scales",
                    "changed_codes",
                    "unchanged",
                )
            }
            for e in events
        ],
    ]
    before = set(c["before"]["frozen"]["passed"])
    converted = set(c["after"]["frozen"]["passed"])
    final = set(a["passed"])
    metrics = {
        "arm": arm,
        "seed": 4201,
        "round": 257,
        "config": key,
        "candidate": train["candidate_sha256"],
        "measurement": file_sha256(folder / "r000257" / "assessment.json"),
        "slot": head["sha256"],
        "slot_bytes": head["bytes"],
        "inclusive_seconds": head["inclusive_seconds"],
        "train_seconds": train["seconds"],
        "host_high_water": head["host_high_water"],
        "observer_cpu_dispatch_seconds": f["observer_cpu_dispatch_seconds"],
        "peak_reserved": f["peak_reserved"],
        "lost_since_local_parent": len(before - final),
        "gained_since_local_parent": len(final - before),
        "lost_since_conversion": len(converted - final),
        "gained_since_conversion": len(final - converted),
        "retained_since_local_parent": len(before & final),
        **{
            k: row[k]
            for k in (
                "fresh",
                "exact",
                "familiar",
                "train_loss",
                "fresh_loss",
                "validation_loss",
                "training_tps",
                "decode_tps",
                "training_peak",
                "evaluation_peak",
                "peak",
            )
        },
        **{k: v for k, v in stages.items() if v is not None},
        **{
            k + "_norm": math.sqrt(sum(e[k] ** 2 for e in events))
            for k in ("update", "movement", "carry", "lost", "roundoff")
        },
        **{
            k: sum(e[k] for e in events)
            for k in ("changed_codes", "changed_scales", "unchanged", "extreme_codes")
        },
    }
    hits = {k for k, v in a["fresh"].items() if v[1]}
    baseline = set(c["after"]["fresh"]["passed"])
    metrics.update(
        fresh_retained=len(hits & baseline),
        fresh_lost=len(baseline - hits),
        fresh_gained=len(hits - baseline),
    )
    return digest(common), conversion_counts(c), metrics, config, hits


def pilot(folder):
    rows = []
    common = None
    successes = []
    for arm in ARMS:
        paired, conversion, row, config, hits = check_row(
            folder / ("carry-a1-" + arm), arm
        )
        if common is None:
            common = paired
        require(paired == common, "Unpaired pilot")
        successes.append(hits)
        row.update(
            fresh_lost_vs_D=len(successes[0] - hits),
            fresh_gained_vs_D=len(hits - successes[0]),
        )
        rows.append(row)
    return {
        "stage": "One-round calibration only",
        "revision": config["revision"],
        "parent": config["parent"],
        "backend": [config["device"], config["torch"]],
        "matched": common,
        "conversion": conversion,
        "correct_in_all": len(set.intersection(*successes)),
        "correct_in_any": len(set.union(*successes)),
        "arms": rows,
        "estimate": {
            "round_seconds": 48 * sum(r["inclusive_seconds"] for r in rows),
            "slot_bytes": 6 * sum(r["slot_bytes"] for r in rows),
            "rounds": 288,
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = pilot(args.root)
    with args.output.open("x") as stream:
        json.dump(result, stream, allow_nan=False, indent=2)
        stream.write("\n")
