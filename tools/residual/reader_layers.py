"""Verify the frozen half-depth comparison, including crossed reads and paired changes."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from sss.records import file_sha256
from .reader_evidence import check_score
from .reader_grounding import layout
from .reader_mixed import audit as mixed, read

REFERENCE = ("free", "hard", "soft", "reverse", "first", "oracle", "wrong")
HALVES = ("early", "late", "early_wrong", "late_wrong", "native_first", "native_last")
CONTRASTS = ("late_minus_early", "hard_minus_free", "early_minus_hard", "late_minus_hard",
             "early_minus_early_wrong", "late_minus_late_wrong", "native_first_minus_early",
             "native_last_minus_late", "native_first_minus_hard", "native_last_minus_hard",
             "native_last_minus_native_first")


def check_effect(reading, after, before):
    d = reading
    if (d["delta"] != after-before or d["retained"]+d["gained"] != after
            or d["retained"]+d["lost"] != before or after+d["lost"] > 192
            or min(d[k] for k in ("gained", "lost", "retained")) < 0):
        raise ValueError("Bad paired change")
    pairs = d["pairs"]
    if (len(pairs) != 12 or sum(pairs) != d["delta"] or sum(map(abs, pairs)) > d["gained"]+d["lost"]
            or any(type(n) != int or abs(n) > 16 for n in pairs)):
        raise ValueError("Wrong resampling units")
    rng = Random(7511)
    totals = sorted(sum(rng.choices(pairs, k=12)) for _ in range(2000))
    if (d["low"], d["high"]) != (totals[49], totals[1949]):
        raise ValueError("Changed interval")


def validate(row, parent):
    pin = sha256((json.dumps(parent, allow_nan=False, separators=(",", ":"))+"\n").encode()).hexdigest()
    if pin != row["source"] or any(row[k] != parent[k] for k in
            ("seed", "cell", "curriculum", "endpoint", "model", "device", "torch", "batch")):
        raise ValueError("Changed reference")
    old, data = parent["scores"], row["result"]
    scores = data["scores"]
    if (data["panel"] != old["panel"] or data["controls"] != old["controls"]
            or set(scores) != set(REFERENCE+HALVES) or set(data["effects"]) != set(CONTRASTS)):
        raise ValueError("Incomplete comparison")
    total = row["setup_s"]+data["choose_s"]
    for name, entry in scores.items():
        z = entry["score"]
        check_score(z, 192)
        total += entry["seconds"]
        if (entry["seconds"] <= 0 or not 0 <= entry["base"] <= 96 or not 0 <= entry["extra"] <= 96
                or entry["base"]+entry["extra"] != z["exact"]):
            raise ValueError("Invalid demand")
        if name in REFERENCE:
            orig = old["free"] if name == "free" else old["reads"][name]["score"]
            if z != orig or any(entry[k] != old["demand"][name][k]["exact"] for k in ("base", "extra")):
                raise ValueError("Replay mismatch")
    if total > row["total_s"] or min(row["setup_s"], data["choose_s"]) <= 0:
        raise ValueError("Invalid timing")
    for name, reading in data["effects"].items():
        a, b = name.split("_minus_")
        check_effect(reading, scores[a]["score"]["strict"], scores[b]["score"]["strict"])


def audit(rows, parents, sources, block):
    mixed(parents, sources, block)
    for row, parent in zip(rows, parents, strict=True):
        validate(row, parent)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--block", type=int, choices=range(1, 5), required=True)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    parents = read(a.folder/f"mixed{a.block}.jsonl")
    sources = read(a.folder/f"ground{a.block}.jsonl")
    if a.source:
        rows = [json.loads((a.source/f"{s}-{c}-{m}.json").read_bytes()) for s, c, m in layout(a.block)]
        audit(rows, parents, sources, a.block)
        with a.path.open("x") as stream:
            for r in rows:
                print(json.dumps(r, separators=(",", ":"), allow_nan=False), file=stream)
    rows = read(a.path)
    audit(rows, parents, sources, a.block)
    print(file_sha256(a.path))
    for r in rows:
        d = r["result"]
        print(r["seed"], r["curriculum"], round(r["total_s"], 2),
              *(d["scores"][k]["score"]["strict"] for k in REFERENCE+HALVES),
              d["effects"]["late_minus_early"])


if __name__ == "__main__":
    main()
