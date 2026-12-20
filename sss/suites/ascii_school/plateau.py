"""Prespecified three-seed learning checks at doubling boundaries."""

import argparse
import json
from collections import Counter
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

from sss.records import digest

from . import SKILLS


def upper(deltas, alpha):
    if len(deltas) != 3 or not 0 < alpha < 0.5:
        raise ValueError("Expected three paired differences and one-sided alpha")
    # Invert F(t) = (1 + t / sqrt(2 + t*t))/2 for Student t with two df.
    x = 1 - 2 * alpha
    critical = x * sqrt(2 / (1 - x * x))
    return mean(deltas) + critical * stdev(deltas) / sqrt(3)


def looks(series):
    if len(series) != 3:
        raise ValueError("Three distinct seeds required")
    n = 32
    previous = False
    out = []
    while all(len(rows) >= n for rows in series):
        j = len(out) + 1
        alpha = 0.05 / (2 * j * (j + 1))
        entry = dict(round=n, alpha=alpha)
        flat = True
        for key, total in [("exact", 675), ("fresh", 168)]:
            deltas = []
            for rows in series:
                v = [100 * r[key] / total for r in rows[n // 2 : n]]
                half = n // 4
                deltas.append(mean(v[half:]) - mean(v[:half]))
            bound = upper(deltas, alpha)
            entry[key] = dict(gain_pp=mean(deltas), upper_pp=bound, by_seed=deltas)
            flat &= bound < 1
        entry["investigate"] = flat and previous
        previous = flat
        out.append(entry)
        n *= 2
    return out


def familiar_scores(record, first, panel):
    data = record.get("familiar", {})
    ids = {k: s for k, (s, v) in data.items()}
    if (
        not ids.keys() <= first
        or (panel is not None and panel != ids)
        or Counter(ids.values()) != Counter({"ascii." + k: 8 for k in SKILLS})
        or any(type(v) != bool for s, v in data.values())
    ):
        raise ValueError("Invalid practice panel")
    scores = {k: sum(v for s, v in data.values() if s == "ascii." + k) for k in SKILLS}
    if sum(scores.values()) != record["row"]["familiar"]:
        raise ValueError("Practice total mismatch")
    return ids, scores


def read_run(folder, limit):
    def read(name):
        return json.loads((folder / name).read_bytes())

    base = read("baseline.json")
    previous = set(base["passed"])
    protected = previous.copy()
    panel = None
    seen_tokens = 0
    rows = []
    for i in range(1, limit + 1):
        prefix = f"r{i:06d}/"
        record = read(prefix + "assessment.json")
        training = read(prefix + "training.json")
        row = record["row"].copy()
        ids = record["selection"]
        if (
            len(ids) != len(set(ids))
            or len(ids) != training["examples"]
            or digest(ids) != training["selection"]
        ):
            raise ValueError("Invalid selection receipt")
        if i == 1:
            first = set(ids)
        if panel is not None or "familiar" in record or "familiar" in row:
            panel, row["familiar_skills"] = familiar_scores(record, first, panel)
            row["familiar_panel"] = digest(panel)
        passed = set(record["passed"])
        fresh = record["fresh"]
        if Counter(s for s, v in fresh.values()) != Counter(
            {s: 8 for s in SKILLS}
        ) or any(type(v) != bool for s, v in fresh.values()):
            raise ValueError("Invalid fresh panel")
        seen_tokens += training["tokens"]
        expected = dict(
            round=i,
            exact=len(passed),
            lost=len(previous - passed),
            gained=len(passed - previous),
            retained=len(passed & previous),
            fresh=sum(v for s, v in fresh.values()),
            protected_lost=len(protected - passed),
            tokens=seen_tokens,
            qualified=False,
        )
        if any(row[k] != v for k, v in expected.items()):
            raise ValueError("Round totals disagree")
        scores = record["scores"]
        if (
            set(scores) != {"ascii." + k for k in SKILLS}
            or sum(s["total"] for s in scores.values()) != 675
            or sum(s["passed"] for s in scores.values()) != len(passed)
        ):
            raise ValueError("Invalid skill coverage")
        if not protected - passed:
            protected.update(passed)
        previous = passed
        row.update(
            candidate=training["candidate_sha256"],
            selection=training["selection"],
            fresh_panel=digest(sorted(fresh)),
            skills={k: v["passed"] for k, v in scores.items()},
            fresh_skills={
                k: sum(v for s, v in fresh.values() if s == k) for k in SKILLS
            },
        )
        if "routing" in training:
            row["routing"] = training["routing"]
        rows.append(row)
    return base["initial"], rows


def study(root, limit):
    if limit <= 0:
        raise ValueError("No observations")
    trials = [read_run(root / str(seed), limit) for seed in (4201, 4202, 4203)]
    if len({initial for initial, _ in trials}) != 3:
        raise ValueError("Duplicate initial state")
    series = [rows for _, rows in trials]
    for match in zip(*series, strict=True):
        if len({row["fresh_panel"] for row in match}) != 1:
            raise ValueError("Mismatched probes")
    return dict(
        looks=looks(series), observations=series, initial=[k for k, _ in trials]
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("limit", type=int)
    args = parser.parse_args()
    print(json.dumps(study(args.root, args.limit)))
