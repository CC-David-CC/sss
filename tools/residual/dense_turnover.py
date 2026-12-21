"""Separate persistently missed frozen questions from changing answers."""

import csv
import gzip
import itertools
import json
import sys
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school import SKILLS
from sss.suites.ascii_school.residual_report import read, require
from tools.residual.dense_history import HORIZONS
from tools.residual.stage_pairs import SEEDS


def survival(panel, hits):
    """Use the first 32 transitions and observe all events for 32 more rounds."""
    require(len(hits) == 65 and all(h <= panel for h in hits), "Incomplete history")
    out = {}
    for kind, series in (("gain", hits), ("loss", [panel - h for h in hits])):
        events = [series[i] - series[i - 1] for i in range(1, 33)]
        out[kind] = sum(map(len, events))
        for lag in (1, 8, 32):
            out[f"{kind}_at_{lag}"] = sum(
                len(event & series[i + lag]) for i, event in enumerate(events, 1)
            )
            out[f"{kind}_through_{lag}"] = sum(
                len(event.intersection(*series[i + 1 : i + lag + 1]))
                for i, event in enumerate(events, 1)
            )
    return out


def transitions(panel, hits):
    require(
        len(hits) >= 2 and all(h <= panel for h in hits),
        "Unknown question or missing round",
    )
    gained = sum(len(b - a) for a, b in itertools.pairwise(hits))
    lost = sum(len(a - b) for a, b in itertools.pairwise(hits))
    stable = len(set.intersection(*hits))
    never = len(panel - set.union(*hits))
    return {
        "items": len(panel),
        "always": stable,
        "never": never,
        "variable": len(panel) - stable - never,
        "gained": gained,
        "lost": lost,
        "net": gained - lost,
    }


def source_end(end, archive_end):
    require(type(end) is int and end in HORIZONS, "Invalid end")
    if archive_end is None:
        return end
    require(
        type(archive_end) is int and archive_end in HORIZONS and archive_end >= end,
        "Missing archive coverage",
    )
    return archive_end


def report(
    bank,
    archive,
    doc,
    end,
    *,
    equality=False,
    persistence=False,
    metric=None,
    archive_end=None,
):
    latest = source_end(end, archive_end)
    require(
        file_sha256(bank / "manifest.json")
        == "11640f0e2a20f4aaa7096d9aae7b1df73db49c4d618fab740121fcf23cadcef7",
        "Wrong bank",
    )
    src = bank / "validation.jsonl.gz"
    require(
        file_sha256(src) == read(bank / "manifest.json")["sha256"]["validation"],
        "Wrong panel",
    )
    with gzip.open(src) as f:
        records = list(map(json.loads, f))
    labels = {r["id"]: r["skill"] for r in records}
    require(
        len(labels) == 675 and set(labels.values()) == set(SKILLS), "Incomplete panel"
    )
    sources = read(doc / "sources.json")
    require([r["seed"] for r in sources] == list(SEEDS), "Incomplete seeds")
    for source in sources:
        seed = source["seed"]
        base = archive / f"dense-{seed}-{latest}-v1"
        proof = base / "source.sha256"
        require(file_sha256(proof) == source["manifest"], "Wrong manifest")
        pins = {s[66:]: s[:64] for s in proof.read_text().splitlines()}
        history = []
        for n in range(end - 64, end + 1):
            name = f"r{n:06d}/assessment.json"
            require(file_sha256(base / name) == pins[name], "Changed assessment")
            data = read(base / name)
            row = data["row"]
            h = set(data["passed"])
            require(
                row["round"] == n
                and len(h) == len(data["passed"]) == row["exact"]
                and h <= labels.keys(),
                "Unexpected IDs",
            )
            if history:
                old = history[-1]
                require(
                    (len(old - h), len(h - old), len(h & old))
                    == (row["lost"], row["gained"], row["retained"]),
                    "Transition mismatch",
                )
            history.append(h)
        if equality:
            equal = {
                r["id"]: r["items"][-1]["content"][0]["text"]
                for r in records
                if r["skill"] == "equal"
            }
            yield from equality_rows(seed, end, equal, history)
            continue
        for skill in sorted(SKILLS):
            panel = {k for k, v in labels.items() if v == skill}
            yield dict(
                seed=seed,
                end=end,
                skill=skill,
                **(metric or (survival if persistence else transitions))(
                    panel, [h & panel for h in history]
                ),
            )


def equality_rows(seed, end, labels, history):
    yes = {k for k, v in labels.items() if v == "yes"}
    no = {k for k, v in labels.items() if v == "no"}
    require(
        len(yes) == len(no) == 16 and len(labels) == 32 and len(history) == 65,
        "Invalid equality panel",
    )
    for n, (old, h) in enumerate(itertools.pairwise(history), end - 63):
        yield {
            "seed": seed,
            "round": n,
            "yes_exact": len(yes & h),
            "no_exact": len(no & h),
            "yes_gain": len(yes & (h - old)),
            "no_gain": len(no & (h - old)),
            "yes_loss": len(yes & (old - h)),
            "no_loss": len(no & (old - h)),
        }


if __name__ == "__main__":
    bank, archive, doc, end, *opts = sys.argv[1:]
    latest = None
    if opts[:1] == ["--archive-end"]:
        require(len(opts) >= 2, "Missing archive end")
        latest = int(opts[1])
        opts = opts[2:]
    require(opts in ([], ["--equality"], ["--persistence"]), "Invalid mode")
    rows = list(
        report(
            Path(bank),
            Path(archive),
            Path(doc),
            int(end),
            archive_end=latest,
            equality="--equality" in opts,
            persistence="--persistence" in opts,
        )
    )
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
