"""Check a complete six-cell reader capacity record and reproduce its Markdown."""

import json
from math import isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS
from sss.suites.ascii_school.reader_averaging import PRACTICE, STEPS, WIDTH, draws

ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired/substeps"
RULES = ("mean_gradient", "mean_delta")
COLUMNS = ("seed", "rule", "schema", "gpu", "cuda", "torch", "parameters", "replicas", "steps",
           "microbatch", "warmup", "high", "low", "practice", "draws", "initial", "final", "total_s",
           "steady_s", "allocated_bytes", "reserved_bytes", "clipped", "first_answer_loss", "last_answer_loss")


def check(ok):
    if not ok:
        raise ValueError("Incomplete or incompatible capacity evidence")


def report(records):
    result = ["|Seed|Averaged|Allocated MiB|Reserved MiB|Seconds|Updates/s|Positions/s|Clips|",
              "|---:|---|---:|---:|---:|---:|---:|---:|"]
    check(len(records) == 6 and all(set(r) == set(COLUMNS) for r in records))
    by_pair = {(r["seed"], r["rule"]): r for r in records}
    check(set(by_pair) == {(s, k) for s in SEEDS for k in RULES})
    check(len({r["initial"] for r in records}) == 3)
    check(len({(r["gpu"], r["cuda"], r["torch"]) for r in records}) == 1)
    for seed in SEEDS:
        pin = digest([[r.inputs() for r in view] for view in draws(seed)])
        left, right = [by_pair[seed, k] for k in RULES]
        check(left["initial"] == right["initial"] and left["final"] != right["final"])
        check(left["first_answer_loss"] == right["first_answer_loss"])
        for r in (left, right):
            check(r["schema"] == "sss.reader-averaging.capacity.v1" and r["practice"] == PRACTICE
                  and r["draws"] == pin and r["steps"] == STEPS and r["warmup"] == 8
                  and r["microbatch"] == WIDTH and r["replicas"] == 3 and r["parameters"] == 30451712
                  and r["high"] == .0003 and r["low"] == .000075)
            check(all(len(bytes.fromhex(r[k])) == 32 for k in ("initial", "final")))
            check(r["initial"] != r["final"] and 0 < r["allocated_bytes"] <= r["reserved_bytes"]
                  and 0 < r["steady_s"] < r["total_s"] and 0 <= r["clipped"] <= 3*STEPS)
            check(all(isfinite(r[k]) and r[k] >= 0 for k in
                      ("total_s", "first_answer_loss", "last_answer_loss")))
            speed = (STEPS-r["warmup"])/r["steady_s"]
            label = "Gradient" if r["rule"] == RULES[0] else "Signed change"
            result.append(f'|{seed}|{label}|{r["allocated_bytes"]/2**20:.1f}|'
                          f'{r["reserved_bytes"]/2**20:.1f}|{r["total_s"]:.2f}|{speed:.2f}|'
                          f'{speed*WIDTH*3*100:,.0f}|{r["clipped"]}/{3*STEPS}|')
    return "\n".join(result)


if __name__ == "__main__":
    print(report(json.loads((ROOT/"averaging-capacity.json").read_text())))
