"""Learning-rate comparison using independently verified SSS update reports."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from . import SKILLS
from .interventions import multiplier

MODES = ("double", "constant", "half", "quarter", "eighth", "sixteenth")


def rows(doc):
    modes = doc["modes"]
    if set(modes) != set(MODES) or doc["end"] != 272:
        raise ValueError("Incomplete study")
    for mode in MODES:
        item = modes[mode]
        window = item["rounds"]
        if len(window) != 16 or set(item["scores"]) != set(SKILLS) | {"overall"}:
            raise ValueError("Missing rounds or skills")
        for i, (x, y) in enumerate(
            zip(window, modes["constant"]["rounds"], strict=True), 257
        ):
            if x["round"] != i or any(
                x[k] != y[k]
                for k in ("selection", "tokens", "fresh_panel", "familiar_panel")
            ):
                raise ValueError("Unmatched panels or exposures")
            if x["exact"] != sum(x["skills"].values()) or x["fresh"] != sum(
                x["fresh_skills"].values()
            ):
                raise ValueError("Inconsistent scores")
        score = item["scores"]["overall"]
        if (
            score["last"] != window[-1]["exact"]
            or item["candidate"] != window[-1]["candidate"]
        ):
            raise ValueError("Wrong endpoint")
        yield dict(
            seed=doc["seed"],
            mode=mode,
            rate=round(0.00055 * multiplier(mode, 257 * 64), 10),
            **score,
            **{
                "mean_" + k: mean(r[k] for r in window)
                for k in (
                    "exact",
                    "fresh",
                    "familiar",
                    "lost",
                    "gained",
                    "train_loss",
                    "validation_loss",
                    "fresh_loss",
                )
            },
        )


def save(path, table):
    with path.open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)


def export(source, destination):
    tables = {"summary": [], "rounds": [], "skills": []}
    parents = set()
    for seed in (4201, 4202, 4203):
        doc = json.loads((source / f"rates{seed}.json").read_bytes())
        if doc["seed"] != seed or doc["parent"] in parents:
            raise ValueError("Unexpected or duplicate seed")
        parents.add(doc["parent"])
        tables["summary"].extend(rows(doc))
        for mode, item in doc["modes"].items():
            for r in item["rounds"]:
                tables["rounds"].append(
                    dict(
                        seed=seed,
                        mode=mode,
                        **{
                            k: r[k]
                            for k in (
                                "round",
                                "candidate",
                                "tokens",
                                "seconds",
                                "exact",
                                "fresh",
                                "familiar",
                                "lost",
                                "gained",
                                "retained",
                                "protected_lost",
                                "train_loss",
                                "validation_loss",
                                "fresh_loss",
                                "familiar_loss",
                                "training_tps",
                                "decode_tps",
                                "peak",
                                "qualified",
                            )
                        },
                    )
                )
                for skill in SKILLS:
                    tables["skills"].append(
                        dict(
                            seed=seed,
                            mode=mode,
                            round=r["round"],
                            skill=skill,
                            exact=r["skills"]["ascii." + skill],
                            fresh=r["fresh_skills"][skill],
                            familiar=r["familiar_skills"][skill],
                        )
                    )
    destination.mkdir(parents=True, exist_ok=True)
    for key, table in tables.items():
        save(destination / (key + ".csv"), table)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    export(**vars(p.parse_args()))
