"""Reproduce CL-01 through CL-06 on the public development tables, CPU only."""

import argparse
import json
import math
from collections import Counter
from functools import lru_cache
from itertools import product
from math import exp
from pathlib import Path
from random import Random

from sss.records import digest
from sss.suites.ascii_school.coherence_lattice import (
    KEYS,
    LAMBDA,
    OPS,
    PULSES,
    SEED,
    STEADY,
    N,
    Pulse,
    R,
    compare,
    correction,
    equilibrium,
    evolve,
    feedback_trial,
    frozen_copy,
    new_bank,
    read,
    recipient,
    remap,
    responses,
    reversal,
    trajectory,
    write,
)
from sss.suites.ascii_school.reader_compose import functions
from sss.suites.ascii_school.reader_substeps import panels

REPORT = Path(__file__).resolve().parents[2] / "docs/residual/coherence-lattice"
SPLITS = ("validation", "fresh")
TIMES = (0, 4, 8, 16, 32, 64)
NOISE = (0.0, 0.01, 0.10)
TRIPLES = tuple(product(OPS, repeat=3))


def fingerprints():
    pins = json.loads((REPORT.parent / "learned-composition/banks.json").read_text())
    return {name: pins["binary/" + name] for name in SPLITS}


@lru_cache(maxsize=1)
def development():
    """Only table contents are exposed to the writer, never queries or expected paths."""
    expected = fingerprints()
    source = panels()
    out = {}
    for split in SPLITS:
        pairs = source[split]
        if len(pairs) != 48 or digest([(pair,) for pair in pairs]) != expected[split]:
            raise ValueError(f"unexpected {split} table identity")
        out[split] = tuple(functions(rows) for rows, _ in pairs)
    return out


def panel(name):
    if name not in SPLITS:
        raise ValueError("only validation and fresh are available")
    return development()[name]


def ordered_counts(facts, learned, ctr):
    for x in KEYS:
        ab = trajectory(facts, x, (0, 1))
        ba = trajectory(facts, x, (1, 0))
        ctr["pairs"] += 1
        ctr["same_two_hop"] += int(ab[-1] == ba[-1])
        groups = {}
        for ops in TRIPLES:
            target = trajectory(facts, x, ops)
            groups.setdefault(sum(ops), Counter())[target[-1]] += 1
            ctr["paths"] += 1
            for mode, chosen, shift in [
                ("ordered", ops, 0),
                ("reverse", ops[::-1], 0),
                ("shift", ops, 1),
                ("first_only", (ops[0],) * 3, 0),
            ]:
                actual = trajectory(learned, x, chosen, shift)
                ctr[mode + "_exact"] += int(actual == target)
                ctr[mode + "_final"] += int(actual is not None and actual[-1] == target[-1])
                if ops[0] != ops[-1]:
                    ctr[mode + "_nonpalindromic"] += int(actual == target)
        # Best possible deterministic final guess if the model knows only the start,
        # table, and the counts of A and B but loses the order.
        ctr["order_blind_oracle_final"] += sum(max(c.values()) for c in groups.values())
        ctr["order_blind_oracle_exact"] += len(groups)
        ctr["nonpalindromic"] += sum(p[0] != p[-1] for p in TRIPLES)


def experiment(name, pulse):
    stats = Counter()
    recall = Counter()
    paths = Counter()
    transfer = Counter()
    interference = Counter()
    margins = Counter()
    graphs = panel(name)
    for index, facts in enumerate(graphs):
        keys = f"CL-v1/{name}/{index}"
        banks = write(facts, Random(keys + "/teach"), pulse)
        mem = frozen_copy(banks["clr"])
        blank = [new_bank(), new_bank()]
        stats["queries"] += 2 * N
        stats["retained"] += compare(facts, responses(mem))
        stats["blank"] += compare(facts, responses(blank))
        stats["rotate"] += compare(
            facts, responses([[row[1:] + row[:1] for row in layer] for layer in mem])
        )
        for how in ("clr", "ema", "mixed", "shared"):
            interference[how] += compare(facts, responses(banks[how]))
        ordered_counts(facts, responses(mem), paths)
        ordered_maps = responses(banks["ema"])
        for key in KEYS:
            for ops in TRIPLES:
                paths["ema_exact"] += int(
                    trajectory(ordered_maps, key, ops) == trajectory(facts, key, ops)
                )
        code = Random(keys + "/transfer")
        perm = code.sample(KEYS, N)
        sham = code.sample(KEYS, N)
        for tag, m in [
            ("copy", mem),
            ("aligned", remap(mem, perm)),
            ("sham", remap(mem, sham)),
            ("blank", blank),
        ]:
            transfer[tag] += compare(facts, recipient(m, perm))
        noise_rng = Random(keys + "/noise")
        for op in OPS:
            for x in KEYS:
                target = facts[op][x]
                eps = [noise_rng.gauss(0, 1) for _ in KEYS]
                for method in ("clr", "ema"):
                    row = banks[method][op][x]
                    distractor = max(v for j, v in enumerate(row) if j != target)
                    margins[method] += row[target] - distractor
                    for sigma in NOISE:
                        noise = [sigma * n for n in eps]
                        for time in TIMES:
                            prediction = read(row, noise, math.exp(-LAMBDA * time))
                            recall[method, sigma, time] += int(prediction == target)
    n = stats["queries"]
    paths["order_blind_two_final_cap"] = paths["pairs"] + paths["same_two_hop"]
    return {
        "fixture_sha256": fingerprints()[name],
        "tables": len(graphs),
        "one_hop": n,
        "CL01": [
            {"model": method, "sigma": sigma, "silence": time, "correct": count, "n": n}
            for (method, sigma, time), count in sorted(recall.items())
        ],
        "mean_written_gap": {k: round(v / n, 8) for k, v in margins.items()},
        "CL02": dict(stats),
        "CL04": dict(paths),
        "CL05": dict(interference),
        "CL06": dict(transfer),
    }


def primary(resolution=4096, subdivisions=8):
    before = evolve(SEED, 1, 32)
    pulse = Pulse(resolution, subdivisions)
    return {
        "parameters": {
            "r": R,
            "eta": 1,
            "k0": SEED,
            "events": PULSES,
            "step": 1.0,
            "steady": STEADY,
            "grid": resolution,
            "subdivisions": subdivisions,
            "noise": NOISE,
        },
        "equilibrium": {str(r): equilibrium(1, r) for r in (3, 4, 5, 6, 8, 12)},
        "CL01": [
            {
                "elapsed": t,
                "zero_agreement": evolve(before, 0, t),
                "fixed_decay": before * math.exp(-LAMBDA * t),
                "frozen": before,
                "all_equal": evolve(before, 1, t),
                "weak_equal": evolve(SEED, 1, t),
            }
            for t in TIMES
        ],
        "CL03": [reversal(age, model) for age in TIMES[1:] for model in ("clr", "ema")]
        + [reversal(32, model, prune=True) for model in ("clr", "ema")],
        "panels": {name: experiment(name, pulse) for name in SPLITS},
    }


WRITERS = ("clr", "ema", "centered_ema", "centered_count")
DURATIONS = (0.125, 0.25, 0.5, 1, 2, 4, 8)


def count_bank(maps, rng):
    # Same clamped input phase codes as in write. One signed count per link.
    values = [[[0] * N for x in KEYS] for o in OPS]
    for _ in range(PULSES):
        for op in OPS:
            q = [rng.getrandbits(1) for x in KEYS]
            for x in KEYS:
                for y in KEYS:
                    values[op][x][maps[op][y]] += 1 if q[x] == q[y] else -1
    return [[[STEADY * max(0, w / PULSES) for w in row] for row in mat] for mat in values]


def comparison(name, pulse, durations, stream, grid=DURATIONS):
    counts = Counter()
    n = 0
    for idx, facts in enumerate(panel(name)):
        key = f"CL-v1/{name}/{idx}"
        if stream:
            key += f"/sensitivity/{stream}"
        banks = write(facts, Random(key + "/teach"), pulse)
        banks["centered_ema"] = [
            [[max(0, 2 * k - STEADY) for k in row] for row in layer] for layer in banks["ema"]
        ]
        banks["centered_count"] = count_bank(facts, Random(key + "/teach"))
        noise_rng = Random(key + "/noise")
        for op in OPS:
            for x in KEYS:
                n += 1
                target = facts[op][x]
                eps = [0.1 * noise_rng.gauss(0, 1) for _ in KEYS]
                for method in WRITERS:
                    row = banks[method][op][x]
                    if durations is None:
                        for t in grid:
                            counts[method, t] += int(read(row, eps, t) == target)
                    else:
                        for delay in TIMES:
                            counts[method, delay] += int(
                                read(row, eps, durations[method] * exp(-LAMBDA * delay)) == target
                            )
    return n, counts


def sensitivity():
    sampler = Pulse()
    n, cal = comparison("validation", sampler, None, 0)
    durations = {k: max(DURATIONS, key=lambda t: cal[k, t]) for k in WRITERS}
    validation = {k: [cal[k, t] for t in DURATIONS] for k in WRITERS}
    scored = []
    for stream in range(3):
        n2, counts = comparison("fresh", sampler, durations, stream)
        if n != n2:
            raise ArithmeticError("panel sizes differ")
        scored.append({k: [counts[k, t] for t in TIMES] for k in WRITERS})
    return {
        "queries": n,
        "validation_grid": DURATIONS,
        "validation": validation,
        "duration": durations,
        "silence": TIMES,
        "fresh": scored,
        "feedback": [
            feedback_trial(f, m) for f in (0, 0.5, 1, 1.5, 2, 3, 4, 8) for m in (False, True)
        ]
        + [feedback_trial(f, m, floor=SEED) for f, m in ((8, False), (1, True))],
    }


def read_durations():
    pulse = Pulse()
    # A silence tau multiplies all weights by exp(-tau/4), so the matching duration
    # is identifiable only up to the product of that factor and the read time.
    grid = tuple(t * exp(-8 * LAMBDA) for t in DURATIONS)
    n, cal = comparison("validation", pulse, None, 0, grid)
    v = {k: [cal[k, t] for t in grid] for k in WRITERS}
    durations = {k: DURATIONS[seq.index(max(seq))] for k, seq in v.items()}
    scans = {}
    for tag, ds in [
        ("common_half", {k: 0.5 for k in WRITERS}),
        ("common_one", {k: 1.0 for k in WRITERS}),
        ("delay_eight", durations),
    ]:
        n, counts = comparison("fresh", pulse, ds, 0)
        scans[tag] = {k: [counts[k, t] for t in TIMES] for k in WRITERS}
    return {
        "queries": n,
        "validation_at_eight": v,
        "durations": durations,
        "silence": TIMES,
        "fresh": scans,
    }


def switch_controls(dt=1 / 64):
    """Exploratory CL-03 control. Intervene once before new evidence arrives."""
    rows = []
    for age in TIMES[1:]:
        old = evolve(SEED, 1, age, max_dt=dt)
        new = evolve(SEED, 0, age, max_dt=dt)
        for reset_old, reset_new in product((False, True), repeat=2):
            a = SEED if reset_old else old
            b = SEED if reset_new else new
            rows.append(
                {
                    "age": age,
                    "reset_old": reset_old,
                    "reset_new": reset_new,
                    "old": a,
                    "new": b,
                    **correction(a, b, dt=dt),
                }
            )
    return {"seed": SEED, "dt": dt, "rows": rows}


def verify(expected, actual, path="root"):
    """Require identical counts and fields, allowing tiny float roundoff only."""
    if type(expected) == type(actual):
        if isinstance(expected, dict) and expected.keys() == actual.keys():
            for key in expected:
                verify(expected[key], actual[key], f"{path}/{key}")
            return
        if isinstance(expected, list) and len(expected) == len(actual):
            for i, (a, b) in enumerate(zip(expected, actual)):
                verify(a, b, f"{path}/{i}")
            return
        if isinstance(expected, float):
            if math.isfinite(expected) and math.isclose(
                expected, actual, rel_tol=1e-10, abs_tol=1e-12
            ):
                return
        elif isinstance(expected, (str, int, type(None))) and expected == actual:
            return
    raise ValueError(f"{path}: inconsistent measurement")


def reproduce(output=None, fine=False):
    if output is not None:
        output.mkdir(parents=True, exist_ok=False)
    for filename, fn in [
        ("results.json", primary),
        ("followup.json", sensitivity),
        ("durations.json", read_durations),
        ("switch.json", switch_controls),
    ]:
        text = json.dumps(fn(), indent=2, sort_keys=True, allow_nan=False) + "\n"
        observed = json.loads(text)
        if output is None:
            verify(json.loads((REPORT / filename).read_text()), observed, filename)
            print(f"Verified {filename}")
        else:
            (output / filename).write_text(text)
        if filename == "results.json" and fine:
            refined = primary(8192, 16)
            for split in SPLITS:
                for part in ("CL01", "CL02", "CL04", "CL05", "CL06"):
                    verify(
                        observed["panels"][split][part],
                        refined["panels"][split][part],
                        split + "/" + part,
                    )
            print("Finer integration and interpolation reproduced all panel counts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        "--output",
        type=Path,
        help="write to a new directory instead of checking the published results",
    )
    action.add_argument(
        "--check",
        action="store_true",
        help="recompute and compare to the published files (default)",
    )
    parser.add_argument(
        "--fine",
        action="store_true",
        help="also double the integration and interpolation resolution",
    )
    opt = parser.parse_args()
    reproduce(opt.output, opt.fine)
