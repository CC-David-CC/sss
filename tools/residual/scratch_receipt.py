"""Reconcile sealed 30M scratch experiments with the previously published uniform reference."""

import argparse
import csv
import json
from pathlib import Path
import stat
from statistics import mean, median
import tempfile
from collections import Counter

import torch

from sss.records import file_sha256, digest
from sss.suites.ascii_school import curves, stability
from sss.suites.ascii_school.interventions import LOW_STATE
from sss.suites.ascii_school.plateau import read_run, looks
from sss.suites.ascii_school.phase_report import phases
from sss.suites.ascii_school.results_matrix import match, write
from sss.suites.ascii_school.residual_report import require, HASH, read
from sss_integration.ascii_head_screen import PIN
from sss_integration.ascii_packed import expand_binary, expand_ternary, expand_three_bit
from sss_integration.ascii_q4 import unpack
from sss_integration.ascii_recurrent import new_model
from sss_integration.ascii_school_cuda import identity, load_checkpoint

BENCHMARKS = Path(__file__).resolve().parents[2] / "docs/benchmarks"
REFERENCE = "258abcd06af3daaa9caa39aa1a4199e1d0ed15ab58dc49d655c4be59a25c6eda"
GROUPS = {
    "q4": ("q4-master", "q4-direct", "q4-stream"),
    "low": ("q1-sum4", "q2-sum4", "q4-sum4"),
    "q3": ("q3-sum4", "q3-sum8", "q3-bf16", "q3-fp32"),
}
SEEDS = range(4201, 4204)
ROUND = 256


def pinned(p):
    s = p.lstat()
    require(
        stat.S_ISREG(s.st_mode)
        and not s.st_mode & 0o222
        and s.st_nlink == 1
        and p.absolute() == p.resolve(),
        "Require an independent sealed source",
    )
    return file_sha256(p)


def baseline(root):
    src = root / "reference/uniform256.json"
    require(pinned(src) == REFERENCE, "Wrong archived uniform study")
    doc = read(src)
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "uniform"
        curves.export(doc, target)
        for path in ("rounds.csv", "skills.csv", "decisions.json"):
            require(
                (target / path).read_bytes()
                == (BENCHMARKS / "uniform256" / path).read_bytes(),
                "Published uniform history changed",
            )
    with (BENCHMARKS / "uniform256/stability.csv").open() as f:
        stable = {
            int(x["seed"]): int(x["always"])
            for x in csv.DictReader(f)
            if x["schedule"] == "uniform"
            and x["skill"] == "overall"
            and x["round"] == "256"
            and x["width"] == "16"
        }
    require(set(stable) == set(SEEDS), "Incomplete reference stability")
    return doc, stable


def aligned(rows, ref, initial, expected, *, horizon=ROUND):
    require(
        horizon in (128, ROUND)
        and initial == expected
        and len(rows) == len(ref) == horizon,
        "Initialization or horizon mismatch",
    )
    match(rows, ref)
    for i, (a, b) in enumerate(zip(rows, ref, strict=True), 1):
        require(
            i == a["round"] and a["qualified"] is False and b["qualified"] is False,
            "Unverified round",
        )
        for key in ("selection", "fresh_panel", "candidate"):
            require(
                HASH.fullmatch(a[key]) and HASH.fullmatch(b[key]), "Invalid identity"
            )


def verify_state(state, mode, seed, meta, *, rate=0.00055):
    model = new_model(seed)
    packet = state["q4"]
    bits = int(mode[1])
    expected = mode if mode == "q4-master" else f"q{bits}-direct"
    require(
        packet["mode"] == expected
        and packet["rng"].dtype == torch.uint8
        and packet["rng"].numel() > 0,
        "Checkpoint codec",
    )
    mats = {name for name, p in model.named_parameters() if p.ndim >= 2}
    require(
        set(packet["codes"]) == mats
        and set(packet["master"]) == (mats if mode == "q4-master" else set())
        and mats.isdisjoint(state["weights"]),
        "Unexpected matrix ownership",
    )
    decode = {1: expand_binary, 2: expand_ternary, 3: expand_three_bit, 4: unpack}[bits]
    model.load_state_dict(
        {**state["weights"], **{k: decode(v) for k, v in packet["codes"].items()}},
        strict=True,
    )
    require(
        identity(model) == meta["candidate"]["candidate_sha256"],
        "Decoded candidate changed",
    )
    for name, w in packet["master"].items():
        require(
            w.shape == model.get_parameter(name).shape
            and w.dtype == torch.float32
            and torch.isfinite(w).all().item(),
            "Invalid master",
        )
    opt = state["optimizer"]
    require(len(opt["param_groups"]) == 1, "Optimizer groups")
    group = opt["param_groups"][0]
    require(
        group["lr"] == rate
        and group["weight_decay"] == 0.1
        and tuple(group["betas"]) == (0.9, 0.95),
        "Optimizer schedule",
    )
    require(
        len(set(group["params"])) == len(opt["state"]) == len(list(model.parameters())),
        "Partial update",
    )
    dtype = torch.bfloat16 if LOW_STATE.get(mode, (False, False))[1] else torch.float32
    for p, k in zip(model.parameters(), group["params"], strict=True):
        pair = opt["state"][k]
        require(pair["step"].item() == meta["step"], "AdamW step")
        for field in ("exp_avg", "exp_avg_sq"):
            v = pair[field]
            require(
                p.shape == v.shape
                and v.dtype == dtype
                and torch.isfinite(v).all().item(),
                "Wrong or nonfinite optimizer state",
            )


def replay(folder, mode, seed, cases, ref, *, horizon=ROUND):
    require(horizon in (128, ROUND), "Unexpected checkpoint horizon")
    head = folder / "head.json"
    source = {
        k: pinned(folder / k)
        for k in ("baseline.json", "head.json", "slot0.pt", "slot0.sha256")
    }
    signature = source["slot0.pt"]
    require(
        (folder / "slot0.sha256").read_text().split() == [signature, "slot0.pt"],
        "Wrong slot",
    )
    state = load_checkpoint(folder / "slot0.pt")
    meta = state["meta"]
    require(
        read(head) == dict(digest=digest(meta), slot="slot0")
        and meta["round"] == horizon
        and meta["step"] == horizon * 64,
        "Uncommitted or incomplete",
    )
    start = read(folder / "baseline.json")
    require(
        HASH.fullmatch(start["contract"])
        and HASH.fullmatch(start["from_start"]["packed_initial"]),
        "Malformed provenance",
    )
    require(
        start["step"] == start["round"] == start["tokens"] == 0
        and not (set(start) & {"start_rate", "depth_screen"})
        and start["from_start"]["mode"] == mode,
        "Unexpected treatment",
    )
    require(
        all(start[k] == meta[k] for k in ("contract", "initial", "from_start")),
        "Contract mismatch",
    )
    initial, rows = read_run(folder, horizon)
    aligned(
        rows,
        ref["observations"][seed - 4201][:horizon],
        initial,
        ref["initial"][seed - 4201],
        horizon=horizon,
    )
    verify_state(state, mode, seed, meta)
    prior = set(start["passed"])
    protected = set(start["protected"])
    elapsed = 0
    hits = []
    for i, r in enumerate(rows, 1):
        d = folder / f"r{i:06d}"
        for name in ("assessment.json", "training.json"):
            key = f"{d.name}/{name}"
            source[key] = pinned(folder / key)
        check = read(d / "assessment.json")
        trained = read(d / "training.json")
        phases(trained, r)
        elapsed += trained["seconds"]
        require(
            trained["steps"] == 64
            and trained["examples"] == 2048
            and elapsed == r["seconds"]
            and trained["nll"] == r["train_loss"]
            and trained["tokens"] / trained["seconds"] == r["training_tps"],
            "Unmatched training receipt",
        )
        current = set(check["passed"])
        require(
            len(current) == len(check["passed"])
            and current <= cases.keys()
            and not current.intersection(check["fresh"]),
            "Unverified split or duplicate hit",
        )
        counts = Counter(cases[key] for key in current)
        require(
            all(counts[s] == r["skills"]["ascii." + s] for s in set(cases.values())),
            "Skill identity mismatch",
        )
        require(
            (len(current - prior), len(prior - current), len(current & prior))
            == (r["gained"], r["lost"], r["retained"]),
            "Transition mismatch",
        )
        require(
            not cases.keys() & check["fresh"].keys(), "Validation overlaps new tasks"
        )
        if not protected - current:
            protected.update(current)
        hits.append(current)
        prior = current
    require(
        set(meta["passed"]) == prior
        and set(meta["protected"]) == protected
        and meta["best"] == max(v["exact"] for v in rows)
        and meta["tokens"] == rows[-1]["tokens"]
        and meta["seconds"] == elapsed
        and meta["candidate"]["candidate_sha256"] == rows[-1]["candidate"],
        "Stored endpoint mismatch",
    )
    require(all(pinned(folder / k) == v for k, v in source.items()), "Source changed")
    groups = {s: {k for k, v in cases.items() if s == v} for s in set(cases.values())}
    groups["overall"] = set(cases)
    stable = {
        s: stability.summarize(
            g, [h & g for h in hits[-32:-16]], [h & g for h in hits[-16:]]
        )
        for s, g in sorted(groups.items())
    }
    return (
        rows,
        stable,
        dict(
            mode=mode,
            seed=seed,
            contract=start["contract"],
            initial=initial,
            packed_initial=start["from_start"]["packed_initial"],
            endpoint=rows[-1]["candidate"],
            schedule=digest(
                [
                    [r["round"], r["selection"], r["tokens"], r["fresh_panel"]]
                    for r in rows
                ]
            ),
            checkpoint=signature,
            checkpoint_bytes=(folder / "slot0.pt").stat().st_size,
            records=digest(source),
        ),
    )


def summarize(mode, seed, rows, always):
    r = rows[-1]
    recent = rows[-16:]
    return dict(
        mode=mode,
        seed=seed,
        round=r["round"],
        tokens=r["tokens"],
        seconds=r["seconds"],
        exact=r["exact"],
        fresh=r["fresh"],
        stable16=always,
        peak_bytes=max(v["peak"] for v in rows),
        train_peak=max(v.get("training_peak", 0) for v in rows) or "",
        eval_peak=max(v.get("evaluation_peak", 0) for v in rows) or "",
        training_tps=r["tokens"] / r["seconds"],
        decode_median=median(v["decode_tps"] for v in recent),
        **{
            key + "_mean16": mean(x[key] for x in recent)
            if all(key in x for x in recent)
            else ""
            for key in (
                "exact",
                "fresh",
                "familiar",
                "train_loss",
                "validation_loss",
                "fresh_loss",
                "lost",
                "retained",
                "gained",
            )
        },
    )


def build(root, bank, group, out):
    require(not out.exists() and out.parent.is_dir(), "New output only")
    require(file_sha256(bank / "manifest.json") == PIN, "Wrong bank")
    cases = stability.validation(bank)
    ref, stable = baseline(root)
    signatures = {}
    entries = []
    proofs = []
    skill_rows = []
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        report = Path(tmp) / "report"
        report.mkdir(mode=0o700)
        for i, seed in enumerate(SEEDS):
            entries.append(
                summarize("bf16", seed, ref["observations"][i], stable[seed])
            )
        for mode in GROUPS[group]:
            series = []
            for seed in SEEDS:
                rows, scores, proof = replay(
                    root / mode / str(seed), mode, seed, cases, ref
                )
                key = (seed, mode[:2])
                require(
                    signatures.setdefault(key, proof["packed_initial"])
                    == proof["packed_initial"],
                    "Initial packing differs",
                )
                entries.append(summarize(mode, seed, rows, scores["overall"]["always"]))
                series.append(rows)
                proofs.append(proof)
                skill_rows.extend(
                    dict(mode=mode, seed=seed, skill=k, **v) for k, v in scores.items()
                )
                print(
                    "verified",
                    mode,
                    seed,
                    rows[-1]["exact"],
                    rows[-1]["fresh"],
                    flush=True,
                )
            curves.export(
                dict(looks=looks(series), observations=series, initial=ref["initial"]),
                report / mode,
            )
        write(report / "summary.csv", entries)
        write(report / "stability.csv", skill_rows)
        (report / "proofs.json").write_text(
            json.dumps(dict(bank=PIN, uniform=REFERENCE, runs=proofs), indent=2) + "\n"
        )
        manifest = {
            str(p.relative_to(report)): file_sha256(p)
            for p in sorted(report.rglob("*"))
            if p.is_file()
        }
        (report / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        report.rename(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("bank", type=Path)
    ap.add_argument("group", choices=GROUPS)
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    torch.set_num_threads(1)
    build(a.root, a.bank, a.group, a.out)


if __name__ == "__main__":
    main()
