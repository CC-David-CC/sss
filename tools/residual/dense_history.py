"""Verify sealed dense sources and reproduce earlier dense reports before export."""

import argparse
import csv
import json
import os
import stat
import tempfile
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.ascii_school.curves import export
from sss.suites.ascii_school.plateau import study
from sss.suites.ascii_school.residual_report import HASH, require

HORIZONS = range(512, 2049, 64)


def check_horizon(end, interim):
    require(
        type(end) is int
        and type(interim) is bool
        and end in HORIZONS
        and interim == (end not in (512, 1024, 2048)),
        "Unexpected horizon",
    )


def previous_look(end):
    """Strict predecessor at a doubling and latest decision between doublings."""
    return 1 << ((end - 1).bit_length() - 1)


def verify_inputs(folder, pin, end=512, *, interim=False):
    """Pin the full archived file manifest and verify every expected relative path."""
    check_horizon(end, interim)
    manifest = folder / "source.sha256"
    expected = {"baseline.json", "head.json", "slot0.pt", "slot0.sha256"} | {
        f"r{r:06d}/{name}.json"
        for r in range(1, end + 1)
        for name in ("training", "assessment")
    }

    def sealed(p):
        s = p.lstat()
        require(
            stat.S_ISREG(s.st_mode)
            and not s.st_mode & 0o222
            and s.st_nlink == 1
            and p.resolve() == p.absolute(),
            "Require independent read-only files",
        )

    sealed(manifest)
    require(file_sha256(manifest) == pin, "Unrecognized manifest")
    for line in manifest.read_text().splitlines():
        signature, name = line.split("  ", 1)
        require(
            name in expected and HASH.fullmatch(signature),
            "Invalid input name or digest",
        )
        expected.remove(name)
        sealed(folder / name)
        require(file_sha256(folder / name) == signature, "Changed input")
    require(not expected and file_sha256(manifest) == pin, "Missing or changed input")


def compare_prefix(previous, new, end=512, *, interim=False):
    check_horizon(end, interim)
    cutoff = previous_look(end)
    for name in ("rounds.csv", "skills.csv"):
        with (
            (previous / name).open(newline="") as a,
            (new / name).open(newline="") as b,
        ):
            old = csv.DictReader(a)
            current = csv.DictReader(b)
            require(old.fieldnames == current.fieldnames, "Changed metric names")
            prefix = (r for r in current if int(r["round"]) <= cutoff)
            count = 0
            for left, right in zip(old, prefix, strict=True):
                require(left == right, "Prior study has a different history")
                count += 1
            require(
                count == 3 * cutoff * (21 if name == "skills.csv" else 1),
                "Incomplete prefix",
            )
    prior = json.loads((previous / "decisions.json").read_bytes())
    updated = json.loads((new / "decisions.json").read_bytes())
    if interim:
        require(
            len(prior) == cutoff.bit_length() - 5
            and prior == updated
            and prior[-1]["round"] == cutoff,
            "Interim decision changed",
        )
        return
    require(
        len(prior) == cutoff.bit_length() - 5
        and prior[-1]["round"] == cutoff
        and prior == updated[:-1]
        and updated[-1]["round"] == end,
        "Prior decision changed",
    )


def verify_packet(folder, initial, last, end=512):
    from sss_integration.ascii_recurrent import new_model
    from sss_integration.ascii_school_cuda import identity, load_checkpoint

    path = folder / "slot0.pt"
    head = json.loads((folder / "head.json").read_bytes())
    packet = load_checkpoint(path)
    m = packet["meta"]
    require(
        head == {"slot": "slot0", "digest": digest(m)}
        and m["initial"] == initial
        and m["contract"]
        == json.loads((folder / "baseline.json").read_bytes())["contract"]
        and m["round"] == end
        and m["step"] == 64 * end
        and m["tokens"] == last["tokens"],
        "Invalid commit boundary",
    )
    net = new_model(0)
    net.load_state_dict(packet["weights"], strict=True)
    require(
        identity(net) == m["candidate"]["candidate_sha256"] == last["candidate"],
        "Wrong candidate",
    )
    states = packet["optimizer"]["state"]
    require(
        len(states) == len(list(net.parameters()))
        and all(float(s["step"]) == 64 * end for s in states.values()),
        "Optimizer state mismatch",
    )
    return {"checkpoint": file_sha256(path), "candidate": last["candidate"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("manifests", nargs=3)
    parser.add_argument("--end", type=int, choices=range(512, 2049, 64), default=512)
    parser.add_argument(
        "--interim",
        action="store_true",
        help="Report between scheduled looks without a new decision",
    )
    args = parser.parse_args()
    check_horizon(args.end, args.interim)
    end = args.end
    require(
        not args.dest.exists()
        and not args.dest.resolve().is_relative_to(args.root.resolve()),
        "Use a fresh external destination",
    )
    from torch import set_num_threads

    set_num_threads(1)
    seeds = (4201, 4202, 4203)
    outputs = []
    with tempfile.TemporaryDirectory() as directory:
        views = Path(directory)
        for seed, pin in zip(seeds, args.manifests, strict=True):
            source = args.root / f"dense-{seed}-{end}-v1"
            verify_inputs(source, pin, end, interim=args.interim)
            (views / str(seed)).symlink_to(source.resolve(), target_is_directory=True)
        document = study(views, end)
        for seed, pin, initial, rows in zip(
            seeds,
            args.manifests,
            document["initial"],
            document["observations"],
            strict=True,
        ):
            src = args.root / f"dense-{seed}-{end}-v1"
            outputs.append(
                dict(
                    seed=seed,
                    manifest=pin,
                    **verify_packet(src, initial, rows[-1], end),
                )
            )
            verify_inputs(src, pin, end, interim=args.interim)
    with tempfile.TemporaryDirectory(dir=args.dest.parent) as tmp:
        stage = Path(tmp) / "report"
        export(document, stage)
        prior = (
            "benchmarks/dense256"
            if end == 512
            else f"residual/dense{previous_look(end)}"
        )
        compare_prefix(
            Path(__file__).parents[2] / "docs" / prior, stage, end, interim=args.interim
        )
        (stage / "sources.json").write_text(json.dumps(outputs, indent=2) + "\n")
        require(not args.dest.exists(), "Output already exists")
        os.rename(stage, args.dest)
    print(
        json.dumps(
            {"interim": end, "last_look": previous_look(end)}
            if args.interim
            else document["looks"][-1]
        )
    )


if __name__ == "__main__":
    main()
