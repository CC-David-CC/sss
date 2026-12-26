"""Report paired interventions on the sibling request channel."""

import argparse
import json
from pathlib import Path

from .dnpa_comparison import paired
from .dnpa_compose import SEEDS
from .dnpa_compose_report import collect
from .dnpa_interference import ARMS, assignment, generate, select


def pair(i, transfer):
    return assignment("heldout", i)[1][transfer]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("study", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    _, ids = generate(("practice", "validation", "heldout"))
    pilot = json.loads((args.study / "pilot.json").read_bytes())
    if (select(pilot["curves"]) != (pilot["middle"], pilot["passed"])
            or pilot["panels"] != {k: ids[k] for k in ("practice", "validation")}):
        raise ValueError("Wrong calibration")
    runs = {(s, a): collect(args.study, s, a, ids, pilot, pair=pair, diagnostic=a not in ("fixed", "oracle"))
            for s in SEEDS for a in ARMS}
    for s in SEEDS:
        if len({runs[s, a][0][0]["training"]["model"] for a in ARMS}) != 1:
            raise ValueError("Different starting weights")
    results = {a: [runs[s, a][1] for s in SEEDS] for a in ARMS}
    effects = {}
    for key in ("base", "transfer"):
        effects[key] = {}
        for a, b in (("masked_ste", "ste"), ("masked_soft", "soft"), ("shift_ste", "ste"),
                     ("shift_soft", "soft"), ("soft", "ste"), ("masked_soft", "masked_ste")):
            effects[key][a+"-"+b] = paired([
                [x-y for x, y in zip(runs[s, a][2][key], runs[s, b][2][key], strict=True)]
                for s in SEEDS])
    args.out.mkdir()
    with (args.out / "summary.json").open("x") as out:
        json.dump(dict(calibration=pilot, panels=ids, results=results, effects=effects),
                  out, indent=2, allow_nan=False)
        out.write("\n")
    with (args.out / "curves.jsonl").open("x") as out:
        for rows, _, _ in runs.values():
            for row in rows:
                out.write(json.dumps(row, separators=(",", ":"), allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
