"""Gate a paired carry study on independent reproduction of the original trajectory."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.precision_path import (
    RATE,
    SEEDS,
    chain,
    check_head,
    validate_meta,
)
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_school_cuda import load_checkpoint

from .scratch_receipt import verify_state
from .stage_receipt import audit, reconcile, snapshot


def boundary(trace):
    return {k: v for k, v in trace.items() if k != "step_observation_seconds"}


def pair(reference, observed, control):
    require(reference["inputs"] == observed["inputs"], "Lesson or probe mismatch")
    require(
        boundary(reference["trace"]) == boundary(observed["trace"]),
        "Conversion or first update changed",
    )
    if control:
        for key in ("candidate", "passed", "fresh", "familiar"):
            require(reference[key] == observed[key], "Control replay changed " + key)


def records(folder, c, end):
    last = read(folder / "r000272/assessment.json")
    for n in range(273, end + 1):
        d = folder / f"r{n:06d}"
        a, t = read(d / "assessment.json"), read(d / "training.json")
        yield {
            "inputs": reconcile(a, t, last["passed"], last["row"]["tokens"], n, c),
            "trace": a["path"]["boundary"],
            "candidate": t["candidate_sha256"],
            "passed": a["passed"],
            "fresh": a["fresh"],
            "familiar": a["familiar"],
            "row": a["row"],
        }
        last = a


def compare(archives, study, seed, end):
    ref = audit(archives, seed, "ladder", 288)
    c = ref["config"]
    source = archives / "transfer-v2-288" / f"{seed}-ladder-quarter-q4"
    parent = read(
        Path(__file__).resolve().parents[2]
        / f"docs/residual/transfer-272/stage-{seed}-ladder-272.json"
    )
    require(parent["config"] == c, "Parent mismatch")
    original = list(records(source, c, end))
    signatures = []
    impl = None
    for arm in ("off", "fp32"):
        d = study / f"{seed}-{arm}"
        sig = snapshot(d)
        cfg = read(d / "config.json")
        if impl is None:
            impl = cfg["implementation"]
        expected = dict(
            c,
            version="q3-feedback-v1",
            feedback=arm,
            ancestor=parent["checkpoint"],
            runner=file_sha256(Path(__file__).with_name("q3_followup.py")),
            implementation=impl,
            diagnostic="round 274",
            outcome="mean fresh over rounds 273-288",
        )
        require(
            cfg == expected
            and chain(d, digest(c), 272) == chain(source, digest(c), 272),
            "Unmatched study",
        )
        h = check_head(d, cfg)
        require(h["round"] == end, "Wrong horizon")
        state = load_checkpoint(d / (h["slot"] + ".pt"))
        meta = state["meta"]
        validate_meta(d, h, meta, cfg)
        verify_state(state, "q3-sum4", seed, meta, rate=RATE)
        q = state["q4"]
        if arm == "fp32":
            errors = q["carry_v1"]
            require(
                q["carry_steps"] == 64 * (end - 272)
                and errors.keys() == q["codes"].keys()
                and all(
                    e.dtype == torch.float32
                    and list(e.shape) == list(q["codes"][k]["shape"])
                    and torch.isfinite(e).all().item()
                    for k, e in errors.items()
                ),
                "Invalid carry",
            )
        else:
            require(
                "carry_v1" not in q and "carry_steps" not in q, "Control has feedback"
            )
        rows = []
        stable = None
        for r, o in zip(original, records(d, cfg, end), strict=True):
            pair(r, o, arm == "off")
            stable = (
                set(o["passed"]) if stable is None else stable.intersection(o["passed"])
            )
            rows.append(dict(o["row"], candidate=o["candidate"], inputs=o["inputs"]))
        require(
            meta["passed"] == o["passed"]
            and meta["candidate"]["candidate_sha256"] == o["candidate"]
            and snapshot(d) == sig,
            "Endpoint mismatch",
        )
        signatures.append(
            {
                "arm": arm,
                "archive": sig,
                "checkpoint": h["sha256"],
                "stable": len(stable),
                "rows": rows,
            }
        )
    return {
        "seed": seed,
        "end": end,
        "reference": ref["archive"],
        "implementation": impl,
        "runs": signatures,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("archives", "study", "dest"):
        p.add_argument(name, type=Path)
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    p.add_argument("--end", type=int, choices=(273, 274, 288), required=True)
    a = p.parse_args()
    torch.set_num_threads(1)
    output = compare(a.archives, a.study, a.seed, a.end)
    with a.dest.open("x") as f:
        json.dump(output, f, allow_nan=False, sort_keys=True)
