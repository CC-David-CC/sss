"""Descriptive cross-runtime check, never pool the two devices' scores."""

import json
from pathlib import Path

from sss.suites.ascii_school.reader_context import ARMS, SEEDS
from .reader_context_report import check, cohort, exact

ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired/substeps"


def compare(records_a, records_b):
    a, b = cohort(records_a), cohort(records_b)
    env = [(v[0]["hardware"], v[0]["torch"], v[0]["cuda"]) for v in (records_a, records_b)]
    check(env[0] != env[1], "Expected two different runtime cohorts")
    check(records_a[0]["steps"] == records_b[0]["steps"] == 1152, "Use the 1,152-step screen")
    seeds = [s for s in SEEDS if s in a and s in b]
    check(seeds, "No paired seeds")
    header = ["# One curriculum on two execution stacks", "",
              "Only shared seeds enter this comparison. Do not treat these as extra "
              "independent replicates. Each result counts 96 whole answers without "
              "demonstrations. K counts how often the predicted first symbol changed "
              "when we changed the requested key. The correct symbol changed on all 96. "
              "A change alone does not prove the answer is right.", ""]
    for (device, torch, cuda), name in zip(env, ("A", "B"), strict=True):
        header.append(f"- {name} used {device}, PyTorch {torch} and CUDA {cuda}.")
    header += ["", "Paired seeds " + ", ".join(map(str, seeds)) + ".",
               "Missing pairs " + (", ".join(str(s) for s in SEEDS if s not in seeds) or "none")+".", "",
               "Both weight columns compare exact model hashes. The initial check includes "
               "the query order and input bank. A different final hash says nothing by "
               "itself about how large a change was. The table cannot distinguish "
               "hardware effects from software effects.", "",
               "|Seed|Training|Same start|Same end|A exact|B exact|A K|B K|A train s|B train s|",
               "|---:|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for seed in seeds:
        left, right = [next(r for r in recs if r["seed"] == seed)
                       for recs in (records_a, records_b)]
        check(left["order"] == right["order"] and left["inputs"] == right["inputs"],
              "Different practice or evaluation")
        for arm in ARMS:
            x, y = a[seed][arm], b[seed][arm]
            check(x["initial"] == y["initial"], "Different starting weights")
            same = "Yes" if x["final"] == y["final"] else "No"
            kx, ky = [r["readings"][-1]["pairs"]["none->key"]["changed"] for r in (x, y)]
            header.append(f'|{seed}|{arm}|Yes|{same}|{exact(x)}|{exact(y)}|{kx}|{ky}|'
                          f'{x["train_s"]:.2f}|{y["train_s"]:.2f}|')
    header += ["", "Time includes descheduling within a training interval. Desktop work "
               "and cooling breaks varied on the 3070. Treat the clocks as descriptive. "
               "See [the experimental design](CONTEXT.md).", ""]
    return "\n".join(header)


def read(folder):
    return [json.loads(p.read_text()) for p in sorted((ROOT/folder).glob("*.json"))]


def report():
    return compare(read("ctx-rtx-1152"), read("ctx-pro-1152"))


if __name__ == "__main__":
    print(report(), end="")
