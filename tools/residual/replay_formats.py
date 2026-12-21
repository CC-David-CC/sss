"""Check committed constant-rate replays against sealed histories, export counts only."""

import argparse
import csv
import json
import math
import tempfile
from pathlib import Path
from statistics import mean

from sss.records import file_sha256
from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.residual_report import require

FORMATS = {
    "fp32": 121931776,
    "bf16": 60983296,
    "sym8": 34318336,
    "sym4": 19081216,
    "q4_k": 17176576,
    "mixed_k": 18545152,
}
GGML = "ac4904ce0c0f2902ea3f2a0e1a61bfcc019cea8febb2d38aaa9231b08fe264c5"


def check(row, seed, n, origin, reference):
    require(
        (row["seed"], row["round"], row["candidate"], row["schedule"], row["ggml"])
        == (seed, n, origin, "constant", GGML),
        "Mismatched replay source",
    )
    scores = row["scores"]
    require(
        scores.keys() == FORMATS.keys() and scores["fp32"]["skills"] == reference,
        "Original skill mismatch",
    )
    total = sum(reference.values())
    out = []
    for kind, size in FORMATS.items():
        r = scores[kind]
        require(
            r["bytes"] == size
            and r["skills"].keys() == SKILLS.keys()
            and all(
                type(v) is int and 0 <= v <= (35 if k == "needle" else 32)
                for k, v in r["skills"].items()
            )
            and all(type(r[k]) is int for k in ("exact", "lost", "gained"))
            and 0 <= r["lost"] <= total
            and 0 <= r["gained"] <= 675 - total
            and sum(r["skills"].values())
            == r["exact"]
            == total + r["gained"] - r["lost"]
            and math.isfinite(r["loss"])
            and r["loss"] >= 0
            and (kind != "fp32" or r["lost"] == r["gained"] == 0),
            "Invalid conversion counts",
        )
        for sign, field in ((1, "gained"), (-1, "lost")):
            require(
                sum(max(sign * (r["skills"][k] - reference[k]), 0) for k in SKILLS)
                <= r[field],
                "Impossible transitions",
            )
        out.append(
            dict(
                seed=seed,
                round=n,
                format=kind,
                weight_bytes=size,
                exact=r["exact"],
                gained=r["gained"],
                lost=r["lost"],
                loss=r["loss"],
                **{k: r["skills"][k] for k in sorted(SKILLS)},
            )
        )
    return out


def collect(src, archive):
    rows = []
    for seed in (4201, 4202, 4203):
        folder = archive / f"dense-{seed}-512-v1"
        for n in range(1, 257):
            token = f"r{n:06d}"
            train = json.loads((folder / token / "training.json").read_bytes())
            assessment = json.loads((folder / token / "assessment.json").read_bytes())
            reference = {
                k.removeprefix("ascii."): r["passed"]
                for k, r in assessment["scores"].items()
            }
            path = src / str(seed) / (token + ".json")
            before = file_sha256(path)
            data = json.loads(path.read_bytes())
            require(file_sha256(path) == before, "Changing replay")
            rows.extend(check(data, seed, n, train["candidate_sha256"], reference))
    return rows


def summarize(rows):
    require(
        len(rows) == len(FORMATS) * 3 * 256
        and {(r["seed"], r["round"], r["format"]) for r in rows}
        == {
            (s, n, f)
            for s in (4201, 4202, 4203)
            for n in range(1, 257)
            for f in FORMATS
        },
        "Duplicate or absent checkpoint",
    )
    for kind, size in FORMATS.items():
        for first, end in [(1, 256), (225, 256), (256, 256)]:
            part = [
                r for r in rows if r["format"] == kind and first <= r["round"] <= end
            ]
            require(len(part) == 3 * (end - first + 1), "Incomplete format window")
            yield dict(
                format=kind,
                first=first,
                last=end,
                models=len(part),
                weight_bytes=size,
                mean_exact=mean(x["exact"] for x in part),
                mean_lost=mean(x["lost"] for x in part),
                mean_gained=mean(x["gained"] for x in part),
                mean_delta=mean(x["gained"] - x["lost"] for x in part),
                changed_rounds=sum(x["gained"] + x["lost"] > 0 for x in part),
                **{
                    f"delta_{seed}": mean(
                        x["gained"] - x["lost"] for x in part if x["seed"] == seed
                    )
                    for seed in (4201, 4202, 4203)
                },
            )


def main():
    p = argparse.ArgumentParser()
    for key in ("source", "archive", "output"):
        p.add_argument(key, type=Path)
    a = p.parse_args()
    require(
        not a.output.exists()
        and all(
            not a.output.resolve().is_relative_to(x.resolve())
            for x in (a.archive, a.source)
        ),
        "Choose a new output",
    )
    rows = collect(a.source, a.archive)
    with tempfile.TemporaryDirectory(dir=a.output.parent) as temp:
        folder = Path(temp) / "export"
        folder.mkdir()
        for name, items in (("formats", rows), ("summary", list(summarize(rows)))):
            with (folder / (name + ".csv")).open("x", newline="") as f:
                writer = csv.DictWriter(
                    f, fieldnames=list(items[0]), lineterminator="\n"
                )
                writer.writeheader()
                writer.writerows(items)
        folder.rename(a.output)


if __name__ == "__main__":
    main()
