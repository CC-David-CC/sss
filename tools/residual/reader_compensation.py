"""Paired differences within and across exact replays of 30M read removal."""

from random import Random

from sss.suites.ascii_school.reader_compensation import HISTORIES, WIRINGS
from .reader_recovery import flags, require


def differences(masks):
    require(set(masks) == set(HISTORIES), "Missing training history")
    values = {}

    def subtract(key, left, right):
        values[key] = [a-b for a, b in zip(left, right, strict=True)]

    for h, probes in masks.items():
        require(set(probes) == set(WIRINGS), "Missing wiring")
        s, f, l, b = (flags(probes[k]) for k in WIRINGS)
        subtract(h+"_four_loss", s, f)
        subtract(h+"_six_loss", s, l)
        subtract(h+"_six_without_four", f, b)
        subtract(h+"_interaction", values[h+"_six_without_four"], values[h+"_six_loss"])
    subtract("primary", values["four_six_without_four"], values["sham_six_loss"])
    subtract("restoration_cost", values["sham_four_loss"], values["four_four_loss"])
    return values


def summarize(masks, controls):
    values = differences(masks)
    counts = {h: {w: sum(row) for w, row in probes.items()} for h, probes in masks.items()}
    eligible = controls and min(counts[h][h] for h in HISTORIES) >= 44
    results = {}
    rng = Random(7686)
    samples = [rng.choices(range(48), k=48) for _ in range(2000)]
    for name, delta in values.items():
        draws = sorted(sum(delta[i] for i in s) for s in samples)
        results[name] = dict(delta=sum(delta), low=draws[49], high=draws[1949])
    decisions = {k: eligible and results[k]["delta"] >= 3 and results[k]["low"] > 0
                 for k in ("primary", "restoration_cost")}
    return dict(counts=counts, eligible=eligible, effects=results, leads=decisions)
