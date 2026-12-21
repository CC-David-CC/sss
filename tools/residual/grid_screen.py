"""Read only completed, sealed grid cells. Preserve all gaps in the report."""

import sys
import tempfile
from pathlib import Path
from statistics import mean, median

from sss.records import digest
from sss.suites.ascii_school.residual_report import read, require
from sss.suites.ascii_school.results_matrix import write
from sss.suites.ascii_school.screen import collect, plan_sizes, save

SEEDS = (4201, 4202, 4203)


def pinned(p):
    s = p.lstat()
    require(
        p.is_file()
        and s.st_nlink == 1
        and not s.st_mode & 0o222
        and p.absolute() == p.resolve(),
        "Not sealed",
    )


def link(source, view):
    for seed in SEEDS:
        for _, _, mode, rate in plan_sizes():
            name = Path(str(seed)) / format(rate, ".11f").rstrip("0") / mode
            folder = source / name / "8"
            if not folder.exists():
                continue
            for p in [
                "verified.json",
                "head.json",
                "slot0.pt",
                "slot0.sha256",
                "baseline.json",
            ] + [
                f"r{i:06d}/{kind}.json"
                for i in range(1, 9)
                for kind in ("training", "assessment")
            ]:
                pinned(folder / p)
            receipt = read(folder / "verified.json")
            row = read(folder / "r000008/assessment.json")["row"]
            train = read(folder / "r000008/training.json")
            require(
                receipt["run"] == "sss-grid8/" + str(name)
                and receipt["round"] == 8
                and receipt["step"] == 512
                and receipt["candidate"] == train["candidate_sha256"]
                and receipt["head"] == digest(read(folder / "head.json"))
                and (folder / "slot0.sha256").read_text().split()
                == [receipt["state"], "slot0.pt"]
                and all(row[k] == receipt[k] for k in ("exact", "fresh")),
                "Invalid endpoint",
            )
            dst = view / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.symlink_to(folder.resolve(), target_is_directory=True)


def matrix(rows):
    grouped = {}
    for r in rows:
        key = (r["mode"], r["peak_rate"], r["seed"])
        grouped.setdefault(key, []).append(r)
    for _, _, mode, rate in plan_sizes():
        present = []
        out = {"mode": mode, "rate": rate}
        for seed in SEEDS:
            g = grouped.get((mode, rate, seed), [])
            if g:
                require(
                    [r["round"] for r in g] == list(range(1, 9)),
                    "Incomplete or duplicate cell",
                )
                present.append(g)
            out[f"fresh_{seed}"] = mean(r["fresh"] for r in g[4:]) if g else None
        out["seeds"] = len(present)
        for k in ("fresh", "exact", "lost", "fresh_loss"):
            out[k] = (
                mean(r[k] for g in present for r in g[4:])
                if len(present) == 3
                else None
            )
        out["seconds"] = (
            median(g[-1]["seconds"] for g in present) if len(present) == 3 else None
        )
        yield out


if __name__ == "__main__":
    source, out = map(Path, sys.argv[1:])
    require(
        not out.exists() and not out.resolve().is_relative_to(source.resolve()),
        "New external report required",
    )
    with tempfile.TemporaryDirectory() as tmp:
        link(source, Path(tmp))
        rows = list(collect(Path(tmp), "rates", SEEDS, 8, partial=True))
    summary = list(matrix(rows))
    save(rows, out)
    write(out / "grid.csv", summary)
    print(
        len(rows) // 8,
        "cells",
        sum(r["seeds"] == 3 for r in summary),
        "complete triples",
    )
