"""Publish only matched Q4 experimental aggregates."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean

from . import SKILLS

MODES = ("constant", "quarter", "q4-master", "q4-direct")


def check(doc, mem):
    if doc["end"] != 272 or set(doc["modes"]) != set(MODES) or set(mem) != set(MODES):
        raise ValueError("Missing control or endpoint")
    reference = doc["modes"]["quarter"]["rounds"]
    for mode, trial in doc["modes"].items():
        rows = trial["rounds"]
        receipt = mem[mode]
        if (
            len(rows) != 16
            or receipt["candidate"] != trial["candidate"]
            or rows[-1]["candidate"] != trial["candidate"]
            or receipt["peak_allocated_bytes"] != max(r["peak"] for r in rows)
        ):
            raise ValueError("Mismatched memory or round receipts")
        if bool(receipt["master_bytes"]) != (mode == "q4-master") or bool(
            receipt["codes_bytes"]
        ) != mode.startswith("q4-"):
            raise ValueError("Wrong training representation")
        for i, (x, y) in enumerate(zip(reference, rows, strict=True), 257):
            if y["round"] != i or any(
                x[k] != y[k]
                for k in ("tokens", "selection", "fresh_panel", "familiar_panel")
            ):
                raise ValueError("Mismatched comparison")
            for col, total in (
                ("skills", "exact"),
                ("fresh_skills", "fresh"),
                ("familiar_skills", "familiar"),
            ):
                if sum(y[col].values()) != y[total] or len(y[col]) != len(SKILLS):
                    raise ValueError("Incorrect skill totals")


def export(source, destination):
    tables = {name: [] for name in ("memory", "rounds", "skills", "summary")}
    parents = set()
    for seed in (4201, 4202, 4203):
        doc = json.loads((source / f"q4-{seed}.json").read_bytes())
        mem = json.loads((source / f"mem{seed}.json").read_bytes())
        check(doc, mem)
        if doc["seed"] != seed or doc["parent"] in parents:
            raise ValueError("Seed mismatch")
        parents.add(doc["parent"])
        for mode in MODES:
            trial = doc["modes"][mode]
            key = dict(seed=seed, mode=mode)
            tables["memory"].append(dict(**key, **mem[mode]))
            rows = trial["rounds"]
            tables["summary"].append(
                dict(
                    **key,
                    **trial["scores"]["overall"],
                    mean_fresh=mean(r["fresh"] for r in rows),
                    mean_familiar=mean(r["familiar"] for r in rows),
                    mean_lost=mean(r["lost"] for r in rows),
                )
            )
            for r in rows:
                tables["rounds"].append(
                    dict(
                        **key, **{k: v for k, v in r.items() if not isinstance(v, dict)}
                    )
                )
                for k in SKILLS:
                    tables["skills"].append(
                        dict(
                            **key,
                            round=r["round"],
                            skill=k,
                            exact=r["skills"]["ascii." + k],
                            fresh=r["fresh_skills"][k],
                            familiar=r["familiar_skills"][k],
                        )
                    )
    destination.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (destination / (name + ".csv")).open("w") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    export(**vars(p.parse_args()))
