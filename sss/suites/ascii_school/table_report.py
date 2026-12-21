"""Check which key was requested, holding the table and diagnostic prompts fixed."""

import argparse
import json
from pathlib import Path
from statistics import mean

from sss.records import digest

from .plateau import read_run
from .results_matrix import emit, export, write
from .table_practice import practice


def matched_lessons(a, b, n):
    if (
        len(a) != len(b)
        or len(a) != 2048
        or len(set(a)) != len(a)
        or len(set(b)) != len(b)
    ):
        raise ValueError("Expected two complete lesson lists")
    expected = [
        (digest(x), digest(y))
        for x, y in zip(practice(n, "reuse"), practice(n, "independent"), strict=True)
    ]
    if (
        len(expected) != 96
        or [(x, y) for x, y in zip(a, b, strict=True) if x != y] != expected
    ):
        raise ValueError("Unexpected lesson changes")


def verify_probe(probe, candidate, end):
    if probe["candidate"] != candidate or probe["round"] != end:
        raise ValueError("Probe uses a different candidate")
    expected = {
        (size, width, tool, pos)
        for size in (1, 2, 6)
        for width in (1, 6)
        for tool in (False, True)
        for pos in range(size)
    }
    for r in probe["scores"]:
        key = r["rows"], r["width"], r["tool"], r["position"]
        if (
            type(r["tool"]) is not bool
            or any(
                type(r[k]) is not int
                for k in (
                    "rows",
                    "width",
                    "position",
                    "total",
                    "first",
                    "value",
                    "exact",
                    "wrong_row",
                    "call",
                )
            )
            or key not in expected
            or min(r["wrong_row"], r["call"]) < 0
            or r["first"] + r["wrong_row"] + r["call"] > r["total"]
            or r["total"] * r["rows"] != 48
            or not 0 <= r["exact"] <= r["value"] <= r["first"] <= r["total"]
        ):
            raise ValueError("Unbalanced diagnostic")
        expected.remove(key)
    if expected or set(probe["swaps"]) != {"true", "false"}:
        raise ValueError("Missing diagnostic")
    for r in probe["swaps"].values():
        if (
            any(
                type(r[k]) is not int
                for k in ("tables", "constant", "all_six", "first")
            )
            or r["tables"] != 48
            or not 0 <= r["constant"] <= 48
            or not 0 <= r["all_six"] <= 48 - r["constant"]
            or not r["all_six"] * 6
            <= r["first"]
            <= r["constant"] + 5 * (48 - r["constant"]) + r["all_six"]
        ):
            raise ValueError("Invalid key-swap counts")


def run(uniform, main, other, end, out):
    if end <= 64:
        raise ValueError("No practice window")
    data = []
    diagnostics = []
    totals = []
    for seed in range(4201, 4204):
        sid = str(seed)
        ref, control = read_run(uniform / sid, end)
        previous = None
        for mode in ("reuse", "independent"):
            folder = (main if seed != 4203 else other) / mode / sid
            init, rows = read_run(folder, end)
            if init != ref or rows[:64] != control[:64]:
                raise ValueError("Different baseline")
            for row, base in zip(rows[64:], control[64:], strict=True):
                if row["fresh_panel"] != base["fresh_panel"]:
                    raise ValueError("Different fresh question panel")
            if previous is not None:
                path, prior = previous
                for x, y in zip(prior[64:], rows[64:], strict=True):
                    if any(
                        x[k] != y[k]
                        for k in ("round", "tokens", "familiar_panel", "fresh_panel")
                    ):
                        raise ValueError("Unmatched exposures")
                    n = x["round"]
                    file = f"r{n:06d}/assessment.json"
                    matched_lessons(
                        json.loads((path / file).read_bytes())["selection"],
                        json.loads((folder / file).read_bytes())["selection"],
                        n,
                    )
            previous = folder, rows
            probe = json.loads((folder / f"lookup-{end}.json").read_bytes())
            verify_probe(probe, rows[-1]["candidate"], end)
            data.extend(emit(folder, rows[64:], "lookup", mode, seed))
            for item in probe["scores"]:
                diagnostics.append(dict(seed=seed, mode=mode, **item))

            def total(field, swaps=probe["swaps"]):
                return sum(r[field] for r in swaps.values())

            totals.append(
                {
                    "seed": seed,
                    "mode": mode,
                    "round": end,
                    "final": rows[-1]["exact"],
                    "mean8": mean(r["exact"] for r in rows[-8:]),
                    "lookup": rows[-1]["skills"]["ascii.lookup"],
                    "fresh_lookup8": sum(
                        r["fresh_skills"]["lookup"] for r in rows[-8:]
                    ),
                    "tables": total("tables"),
                    "constant": total("constant"),
                    "correct_initial": total("first"),
                    "all_six": total("all_six"),
                }
            )
    export(data, out)
    write(out / "keys.csv", totals)
    write(out / "diagnostics.csv", diagnostics)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("uniform", "main", "other", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--end", type=int, required=True)
    run(**vars(p.parse_args()))
