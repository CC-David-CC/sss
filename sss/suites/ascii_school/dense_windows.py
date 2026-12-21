"""Display windows for long dense studies. Keep plateau decisions at their original horizons."""

import csv
import json
from math import isfinite
from statistics import mean

from sss.records import file_sha256

from . import SKILLS
from .plateau import looks
from .residual_report import require


def windows(folder, horizon=512):
    seeds = (4201, 4202, 4203)
    series = {s: [] for s in seeds}
    require(horizon in (256, 512), "Unexpected dense horizon")
    with (folder / "rounds.csv").open() as f:
        for raw in csv.DictReader(f):
            r = {k: float(v) for k, v in raw.items() if v != ""}
            require(all(isfinite(v) and v >= 0 for v in r.values()), "Bad dense metric")
            for k in (
                "round",
                "seed",
                "tokens",
                "exact",
                "fresh",
                "retained",
                "lost",
                "gained",
            ):
                require(r[k].is_integer(), "Fractional count")
                r[k] = int(r[k])
            require(r["seed"] in seeds, "Unexpected seed")
            seq = series[r["seed"]]
            require(
                r["round"] == len(seq) + 1
                and r["exact"] == r["retained"] + r["gained"]
                and r["exact"] <= 675
                and r["fresh"] <= 168
                and r["tokens"] > 0
                and (
                    not seq
                    or (
                        seq[-1]["exact"] == r["retained"] + r["lost"]
                        and seq[-1]["tokens"] < r["tokens"]
                        and seq[-1]["seconds"] < r["seconds"]
                    )
                ),
                "Dense totals or update order do not match",
            )
            seq.append(r)
    require(
        all(len(x) == horizon for x in series.values()), "Incomplete dense coverage"
    )
    decisions = looks(list(series.values()))
    require(
        decisions == json.loads((folder / "decisions.json").read_text()),
        "Different plateau decisions",
    )
    panels = {}
    with (folder / "skills.csv").open() as f:
        for r in csv.DictReader(f):
            key = int(r["seed"]), int(r["round"])
            skill = r["skill"]
            panel = panels.setdefault(key, {})
            frozen, fresh = int(r["correct"]), int(r["fresh_correct"])
            require(
                skill in SKILLS
                and skill not in panel
                and 0 <= frozen <= int(r["cases"]) == (35 if skill == "needle" else 32)
                and 0 <= fresh <= int(r["fresh_cases"]) == 8,
                "Bad skill counts",
            )
            panel[skill] = (frozen, fresh)
    require(len(panels) == len(seeds) * horizon, "Missing skill panel")
    output = []
    for seed, seq in series.items():
        for r in seq:
            panel = panels.get((seed, r["round"]), {})
            require(
                panel.keys() == SKILLS.keys()
                and sum(x for x, y in panel.values()) == r["exact"]
                and sum(y for x, y in panel.values()) == r["fresh"],
                "Wrong per-skill totals",
            )
        for end in range(32, horizon + 1, 32):
            block = seq[end - 32 : end]
            last = block[-1]
            output.append(
                dict(
                    seed=seed,
                    first=end - 31,
                    end=end,
                    tokens=last["tokens"],
                    seconds=last["seconds"],
                    last_frozen=last["exact"],
                    last_fresh=last["fresh"],
                    max_peak_gib=max(r["memory_gib"] for r in block),
                    **{
                        k: mean(r[k] for r in block)
                        for k in (
                            "exact",
                            "fresh",
                            "retained",
                            "lost",
                            "gained",
                            "train_loss",
                            "validation_loss",
                            "training_tps",
                            "decode_tps",
                        )
                    },
                    skills={
                        s: [
                            sum(panels[seed, r["round"]][s][j] for r in block)
                            for j in range(2)
                        ]
                        for s in SKILLS
                    },
                )
            )
    return {
        "rows": output,
        "decisions": decisions,
        "source": file_sha256(folder / "rounds.csv"),
    }
