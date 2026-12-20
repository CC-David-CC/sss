"""Compare interventions sharing the round-256 parent without disclosing prompts."""

import argparse
import json
from pathlib import Path
from statistics import mean
from .interventions import UPDATES
from .plateau import read_run
from .stability import report, validation


def verify(control, trial):
    if (
        len(control) != len(trial)
        or len(control) <= 256
        or control[:256] != trial[:256]
    ):
        raise ValueError("Mismatched parent or observation interval")
    for x, y in zip(control[256:], trial[256:], strict=True):
        for key in ("round", "selection", "fresh_panel", "familiar_panel", "tokens"):
            if x[key] != y[key]:
                raise ValueError("Unmatched " + key)


def compare(root, bank, seed, modes, end):
    if end < 272 or len(set(modes)) != len(modes) or "constant" not in modes:
        raise ValueError("Expected a control and a complete trailing window")
    cases = validation(bank)
    reference = read_run(root / "constant" / str(seed), end)[1]
    result = {}
    for mode in modes:
        if mode not in UPDATES:
            raise ValueError("Unknown intervention")
        folder = root / mode / str(seed)
        _, rows = read_run(folder, end)
        verify(reference, rows)
        window = rows[-16:]
        counts = report(folder, cases, end)
        result[mode] = dict(
            candidate=counts["candidate"],
            scores=counts["scores"],
            mean16={
                key: mean(r[key] for r in window)
                for key in (
                    "exact",
                    "fresh",
                    "familiar",
                    "train_loss",
                    "validation_loss",
                    "lost",
                    "gained",
                    "retained",
                    "fresh_loss",
                    "familiar_loss",
                )
            },
            rounds=rows[256:],
        )
    return dict(seed=seed, end=end, parent=reference[255]["candidate"], modes=result)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("bank", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("end", type=int)
    p.add_argument("modes", nargs="+", choices=UPDATES)
    print(json.dumps(compare(**vars(p.parse_args()))))
