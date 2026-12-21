"""Offline companion to the pinned geometry atlas, no training or web services."""

import argparse
import csv
import json
import shutil
import tempfile
import time
from pathlib import Path

from sss.records import canonical, digest, file_sha256
from sss.suites.ascii_school.bit_review import check_bits
from sss.suites.ascii_school.dense_windows import windows
from sss.suites.ascii_school.depth_review import validate
from sss.suites.ascii_school.direction_review import directional
from sss.suites.ascii_school.head_report import link_selectivity
from sss.suites.ascii_school.lookup_replay import review as lookup_review
from sss.suites.ascii_school.rate_depth import summary as rate_summary
from sss.suites.ascii_school.residual_history import import_history
from sss.suites.ascii_school.residual_report import collect, read, require
from sss.suites.ascii_school.row_analysis import checked as check_rows
from sss.suites.ascii_school.rule_evidence import screen as rule_screen
from sss.suites.ascii_school.scratch_windows import LOW, Q3, Q4
from sss.suites.ascii_school.scratch_windows import review as scratch_review
from sss.suites.ascii_school.triage import review

HERE = Path(__file__).parent
TEMPLATES = HERE / "explorer"
BASE = HERE.parent / "docs/benchmarks"
LEGACY = {
    "atlas.html": "1f568cf3b4b1d6905d0492c3215c101db7f05a9de9fd6ee68f47b5698cfb849b",
    "atlas.pdf": "53421f3817cf474178fae5e5eb05639d92ce0a47708781547b8710fabdd00a1b",
}


def embedded(data):
    return (
        canonical(data)
        .decode()
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


def build(raw, out):
    started = time.perf_counter()
    if (
        out.exists()
        or out.resolve().is_relative_to(HERE.parent.resolve())
        or out.resolve().is_relative_to(raw.resolve())
    ):
        raise ValueError("Choose a new independent preview destination")
    result = collect(raw)
    result["pilots"] = review(BASE.parents[1])
    result["pilots"]["rules"] = rule_screen()
    result["research"] = result["pilots"].pop("rows")
    result["pilots"]["p4"] = validate(
        json.loads((BASE.parent / "residual/fixture-v1/p4.json").read_bytes())
    )
    result["pilots"]["bits"] = check_bits(
        json.loads((BASE.parent / "residual/fixture-v1/bits.json").read_bytes()),
        result["pilots"]["p4"],
    )
    result["pilots"]["sensitivities"] = directional(
        json.loads(
            (BASE.parent / "residual/fixture-v1/directions-jvp.json").read_bytes()
        ),
        result["pilots"]["p4"],
    )
    rates = json.loads(
        (BASE.parent / "residual/fixture-v1/rate-study.json").read_bytes()
    )
    result["pilots"]["rates"] = {"runs": rates, **rate_summary(rates)}
    dense = BASE.parent / "residual/dense512"
    result["pilots"]["dense"] = windows(dense)
    result["pilots"]["lookup"] = lookup_review(
        json.loads((BASE.parent / "residual/fixture-v1/same-table.json").read_bytes())
    )
    for kind, pin in (
        (
            "signed-scores",
            "6a1c33bba1172324263329af39964aa759f56b42fde0bc771a6571e6b521cd49",
        ),
        (
            "learned-loops",
            "5e71a6c46698678e33e82f0968e6b510421eee04446d151f104042c60d39ccff",
        ),
        (
            "loop-scope",
            "9ad984a7407c8ba0fff336f3139180afeae98b8a25f43306943f67d60f44e7c1",
        ),
        (
            "attention",
            "da4b0f5a8015125ac16e50d37bf2f837a7eb4034ef9e3c17c1aa740fee788045",
        ),
        (
            "selectivity",
            "74e4b981d199d8f6e7fa0e8381cb2f73c06b1246ac75238f2c24ac4f50fd875e",
        ),
        (
            "correction",
            "761275277e965ddce8f05676a0fc521254ac7e00ec56382ca0759941191a4962",
        ),
        (
            "displacement",
            "6338f7ce65c38faf49d8fa8751317e0283302e0632d8ea3b3bb4f7397f33fe54",
        ),
    ):
        path = BASE.parent / f"residual/fixture-v1/{kind}.json"
        require(file_sha256(path) == pin, "Changed study aggregate")
        measurement = json.loads(path.read_bytes())
        result["pilots"][kind] = (
            check_rows(measurement) if kind == "displacement" else measurement
        )
    link_selectivity(result["pilots"]["attention"], result["pilots"]["selectivity"])
    sources = dense / "sources.json"
    require(
        file_sha256(sources)
        == "b5f6cc6cc6e2d18520c8ee0ba1c369be312154d25531bee6b586236af0fccf61",
        "Changed starting candidates",
    )
    result["pilots"]["starting_weights"] = {
        r["checkpoint"]: r["candidate"] for r in json.loads(sources.read_bytes())
    }
    cohorts = {}
    for label, folder, expected in (
        (
            "scratch",
            "q4-start256",
            "0dfe69ce328507ad14ad1506e679090ef5fd413bf20f22297ce31cad876e6b68",
        ),
        (
            "low",
            "low256",
            "c4169e3f76847b73371cdf6f7caeb4aaf3d043f0b3b58e638d8ffdaf618fb6f2",
        ),
        (
            "q3",
            "q3-256",
            "58bdbf3803a9427ebd9ff89b1e27fbf5c00513e10113489180a3eddf3dde6490",
        ),
    ):
        source = BASE / folder
        require(
            file_sha256(source / "manifest.json") == expected,
            "Changed scratch inventory",
        )
        cohorts[folder] = read(source / "manifest.json")
        for name, sig in cohorts[folder].items():
            require(file_sha256(source / name) == sig, "Changed scratch aggregate")
        result["pilots"][label] = (
            scratch_review(source, {"low": LOW, "scratch": Q4, "q3": Q3}[label])
        )
    formats = BASE.parent / "residual/formats256"
    require(
        file_sha256(formats / "summary.csv")
        == "88e9d466548dee82b19dd0b4c133767b8f13b0a5bda91170943eca547250b83c"
        and file_sha256(formats / "formats.csv")
        == "5f6a73cb6596477c2f7fb3150b3c95a5b086336ed0adaf6f4bf22adb1efd7d2b",
        "Unverified formats",
    )
    with (formats / "summary.csv").open() as f:
        result["pilots"]["formats"] = [
            {k: v if k == "format" else float(v) for k, v in r.items()}
            for r in csv.DictReader(f)
        ]
    result["historical"] = import_history(BASE)
    result["snapshot"] = digest(
        [result["snapshot"], result["research"], result["historical"], result["pilots"]]
    )
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp) / "preview"
        (work / "records").mkdir(parents=True)
        for filename, expected in LEGACY.items():
            src = BASE / "explorer" / filename
            require(file_sha256(src) == expected, "Original atlas changed")
            shutil.copyfile(src, work / filename)
        for run in result["runs"]:
            for r in run["rounds"]:
                f = f"records/{run['id']}-{r['round']}.json"
                (work / f).write_bytes(
                    canonical(
                        {
                            "configuration": run["config"],
                            "id": run["id"],
                            "measurement": r,
                        }
                    )
                )
                r["file"] = f
                r["group"] = r["trace"][0]["group"]
                r["layer"] = r["trace"][0]["layer"]
                r["clipped"] = sum(x["clipped"] for x in r["trace"]) / len(r["trace"])
                r["extremes"] = sum(x["extreme_codes"] for x in r["trace"])
                del r["trace"]
                r["failures"] = [
                    {"item": k, "skill": v}
                    for k, v in r["scores"]["frozen"]["items"].items()
                    if k not in r["scores"]["frozen"]["passed"]
                ]
                del r["scores"]
            for k in ("conversion", "original"):
                run[k] = {s: t["exact"] for s, t in run[k].items()}
        result["build"] = digest(
            {f.name: file_sha256(f) for f in [Path(__file__), *TEMPLATES.glob("*.*")]}
        )[:12]
        template = (TEMPLATES / "index.html").read_text()
        page = (
            template.replace("/*STYLES*/", (TEMPLATES / "style.css").read_text())
            .replace(
                "/*APP*/",
                (TEMPLATES / "research.js").read_text()
                + "\n"
                + (TEMPLATES / "app.js").read_text(),
            )
            .replace("__SNAPSHOT__", embedded(result))
        )
        (work / "index.html").write_text(page)
        (work / "depth-study.json").write_text(
            json.dumps(result["pilots"]["p4"], indent=2)
        )
        (work / "directions-jvp.json").write_text(
            json.dumps(result["pilots"]["sensitivities"], indent=2)
        )
        (work / "rate-study.json").write_text(
            json.dumps(result["pilots"]["rates"], indent=2)
        )
        for name in (
            "rounds.csv",
            "skills.csv",
            "decisions.json",
            "sources.json",
            "curves.svg",
        ):
            shutil.copyfile(dense / name, work / ("dense-" + name))
        (work / "same-table.json").write_text(
            json.dumps(result["pilots"]["lookup"], indent=2)
        )
        for kind in (
            "correction",
            "displacement",
            "attention",
            "selectivity",
            "loop-scope",
            "signed-scores",
            "learned-loops",
        ):
            shutil.copyfile(
                BASE.parent / f"residual/fixture-v1/{kind}.json", work / f"{kind}.json"
            )
        for folder, assets in cohorts.items():
            for name in (*assets, "manifest.json"):
                destination = work / folder / name
                destination.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(BASE / folder / name, destination)
        for name in ("rounds.csv", "skills.csv", "decisions.json", "stability.csv"):
            (work / "uniform256").mkdir(exist_ok=True)
            shutil.copyfile(BASE / "uniform256" / name, work / "uniform256" / name)
        shutil.copyfile(formats / "formats.csv", work / "formats.csv")
        (work / "plan.json").write_text(json.dumps(result["manifest"], indent=2))
        files = {
            str(p.relative_to(work)): file_sha256(p)
            for p in sorted(work.rglob("*"))
            if p.is_file()
        }
        index = {
            "build": result["build"],
            "snapshot": result["snapshot"],
            "plan": result["plan_id"],
            "sha256": files,
        }
        (work / "snapshot.json").write_bytes(canonical(index))
        if out.exists():
            raise FileExistsError(out)
        work.rename(out)
    return {
        "snapshot": index["snapshot"],
        "runs": len(result["runs"]),
        "quarantine": result["excluded"],
        "build": result["build"],
        "seconds": time.perf_counter() - started,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    print(json.dumps(build(args.source, args.destination)))


if __name__ == "__main__":
    main()
