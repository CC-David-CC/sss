"""Verify sealed 512-round sources and reproduce earlier dense reports before export."""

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


def verify_inputs(folder, pin):
    """Pin the full archived file manifest and verify every expected relative path."""
    manifest = folder / "source.sha256"
    expected = {"baseline.json", "head.json", "slot0.pt", "slot0.sha256"} | {
        f"r{r:06d}/{name}.json"
        for r in range(1, 513)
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


def compare_prefix(previous, new):
    for name in ("rounds.csv", "skills.csv"):
        with (
            (previous / name).open(newline="") as a,
            (new / name).open(newline="") as b,
        ):
            old = csv.DictReader(a)
            current = csv.DictReader(b)
            require(old.fieldnames == current.fieldnames, "Changed metric names")
            prefix = (r for r in current if int(r["round"]) <= 256)
            count = 0
            for left, right in zip(old, prefix, strict=True):
                require(left == right, "Prior study has a different history")
                count += 1
            require(
                count == 3 * 256 * (21 if name == "skills.csv" else 1),
                "Incomplete prefix",
            )
    prior = json.loads((previous / "decisions.json").read_bytes())
    updated = json.loads((new / "decisions.json").read_bytes())
    require(
        len(prior) == 4 and prior == updated[:-1] and updated[-1]["round"] == 512,
        "Prior decision changed",
    )


def verify_packet(folder, initial, last):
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
        and m["round"] == 512
        and m["step"] == 32768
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
        and all(float(s["step"]) == 32768 for s in states.values()),
        "Optimizer state mismatch",
    )
    return {"checkpoint": file_sha256(path), "candidate": last["candidate"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("manifests", nargs=3)
    args = parser.parse_args()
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
            source = args.root / f"dense-{seed}-512-v1"
            verify_inputs(source, pin)
            (views / str(seed)).symlink_to(source.resolve(), target_is_directory=True)
        document = study(views, 512)
        for seed, pin, initial, rows in zip(
            seeds,
            args.manifests,
            document["initial"],
            document["observations"],
            strict=True,
        ):
            src = args.root / f"dense-{seed}-512-v1"
            outputs.append(
                dict(seed=seed, manifest=pin, **verify_packet(src, initial, rows[-1]))
            )
            verify_inputs(src, pin)
    with tempfile.TemporaryDirectory(dir=args.dest.parent) as tmp:
        stage = Path(tmp) / "report"
        export(document, stage)
        compare_prefix(Path(__file__).parents[2] / "docs/benchmarks/dense256", stage)
        (stage / "sources.json").write_text(json.dumps(outputs, indent=2) + "\n")
        require(not args.dest.exists(), "Output already exists")
        os.rename(stage, args.dest)
    print(json.dumps(document["looks"][-1]))


if __name__ == "__main__":
    main()
