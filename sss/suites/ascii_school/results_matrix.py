"""Generate aggregate matrices after validating SSS records. No raw prompts."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

from .interventions import UPDATES
from .plateau import read_run
from .phase_report import phases
from .update_report import verify


def match(a, b):
    if len(a) != len(b) or not a:
        raise ValueError("Different observation intervals")
    for left, right in zip(a, b, strict=True):
        for key in ("selection", "fresh_panel", "tokens", "round"):
            if left[key] != right[key]:
                raise ValueError("Different " + key)


def emit(folder, rows, group, mode, seed):
    for r in rows:
        receipt = json.loads(
            (folder / f"r{r['round']:06d}" / "training.json").read_bytes()
        )
        if (
            r["train_loss"] != receipt["nll"]
            or abs(receipt["tokens"] / receipt["seconds"] - r["training_tps"]) > 1e-5
        ):
            raise ValueError("Training receipt mismatch")
        yield dict(
            group=group,
            mode=mode,
            seed=seed,
            **phases(receipt, r),
            **{
                k: r[k]
                for k in (
                    "round",
                    "tokens",
                    "seconds",
                    "train_loss",
                    "validation_loss",
                    "fresh_loss",
                    "exact",
                    "retained",
                    "lost",
                    "gained",
                    "fresh",
                    "training_tps",
                    "decode_tps",
                    "skills",
                    "fresh_skills",
                )
            },
        )


def collect(args):
    for seed in (4201, 4202, 4203):
        root = args.updates
        _, base = read_run(root / "constant" / str(seed), 272)
        for mode in sorted(UPDATES):
            folder = root / mode / str(seed)
            if not (folder / "r000272/assessment.json").exists():
                continue
            _, rows = read_run(folder, 272)
            verify(base, rows)
            yield from emit(folder, rows[256:], "update", mode, seed)
        folder = args.uniform / str(seed)
        init, ref = read_run(folder, args.until)
        yield from emit(folder, ref, "scratch", "bf16", seed)
        packed = {}
        for parent in args.packed:
            for mode in sorted(parent.iterdir()):
                path = mode / str(seed)
                if not (path / f"r{args.until:06d}/assessment.json").exists():
                    continue
                got, rows = read_run(path, args.until)
                meta = json.loads((path / "baseline.json").read_bytes())["from_start"]
                if init != got or meta["mode"] != mode.name:
                    raise ValueError("Different initialization or codec")
                key = mode.name.split("-")[0]
                if (
                    packed.setdefault(key, meta["packed_initial"])
                    != meta["packed_initial"]
                ):
                    raise ValueError("Different packed initialization")
                match(ref, rows)
                yield from emit(path, rows, "scratch", mode.name, seed)
        if seed == 4201:
            for size in ("dense8", "dense125", "dense400"):
                start = None
                for mode in ("q4-stream", "q4-sum8", "q1-sum4"):
                    path = args.sizes / size / mode / str(seed)
                    got, rows = read_run(path, 1)
                    if start is not None and got != start:
                        raise ValueError("Different size study initialization")
                    start = got
                    match(ref[:1], rows)
                    yield from emit(path, rows, size, mode, seed)


def summaries(rows):
    groups = defaultdict(list)
    seen = set()
    for r in rows:
        k = r["group"], r["mode"]
        uid = (*k, r["seed"], r["round"])
        if uid in seen:
            raise ValueError("Duplicate result")
        seen.add(uid)
        groups[k].append(r)
    for (group, mode), part in sorted(groups.items()):
        end = max(r["round"] for r in part)
        first = min(r["round"] for r in part)
        seeds = sorted({r["seed"] for r in part})
        if len(part) != len(seeds) * (end - first + 1):
            raise ValueError("Partial results")
        last = [r for r in part if r["round"] == end]
        yield dict(
            group=group,
            mode=mode,
            seeds="/".join(map(str, seeds)),
            start=first,
            end=end,
            final=mean(r["exact"] for r in last),
            final_pct=mean(r["exact"] for r in last) * 100 / 675,
            fresh_pct=mean(r["fresh"] for r in part) * 100 / 168,
            lost=mean(r["lost"] for r in part),
            train_MiB=max(r["training_bytes"] for r in part) / 2**20,
            peak_MiB=max(r["round_bytes"] for r in part) / 2**20,
            training_tps=median(r["training_tps"] for r in part),
            decode_tps=median(r["decode_tps"] for r in part),
        )


def write(path, rows):
    rows = list(rows)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def export(rows, out):
    out.mkdir(parents=True, exist_ok=True)
    write(out / "summary.csv", summaries(rows))
    write(
        out / "rounds.csv",
        (
            {k: v for k, v in row.items() if k not in ("skills", "fresh_skills")}
            for row in rows
        ),
    )
    write(
        out / "skills.csv",
        (
            dict(
                group=r["group"],
                mode=r["mode"],
                seed=r["seed"],
                round=r["round"],
                skill=k,
                exact=v,
                fresh=r["fresh_skills"][k.removeprefix("ascii.")],
            )
            for r in rows
            for k, v in r["skills"].items()
        ),
    )


def paired_times(timings):
    data = []
    if sorted(t["seed"] for t in timings) != [4201, 4202, 4203]:
        raise ValueError("Expected three paired timing trials")
    ref = None
    for t in timings:
        pairs = t["pairs"]
        if (
            len(pairs) != 24
            or t["warmup"] != 4
            or any(
                p["block"] != i
                or p["first"] not in ("bf16", "fp16")
                or min(p["bf16"], p["fp16"], p["tokens"]) <= 0
                for i, p in enumerate(pairs)
            )
        ):
            raise ValueError("Incomplete timing pairs")
        timed = pairs[4:]
        if sum(p["first"] == "bf16" for p in timed) != 10:
            raise ValueError("Unbalanced execution order")
        tokens = [p["tokens"] for p in timed]
        if ref is not None and ref != tokens:
            raise ValueError("Token mismatch")
        ref = tokens
        data.append(
            (
                t["seed"],
                *[sum(tokens) / sum(p[k] for p in timed) for k in ("bf16", "fp16")],
            )
        )
    return data


def render(rows, timings):
    text = [
        "# ASCII School results matrix",
        "The 30.48M dense runs use the same 21 skills. Every score is a whole-answer match. The frozen panel has 675 questions and each fresh panel has 168. Blind tests remain closed. All runs here are research candidates.",
        "Read horizontally within each section. Peak MiB is the maximum PyTorch allocation across training and evaluation. The separate training column excludes evaluation. GPU jobs overlap, so use the paired timing table for precision speed comparisons.",
        "[Round metrics](rounds.csv) · [Skill results](skills.csv) · [Summary](summary.csv) · [Paired timings](timings.csv) · [Training protocol](../../ASCII-CEILING.md) · [Precision methods](../../ASCII-PRECISION.md)",
    ]
    full = list(summaries(rows))
    for group, title, note in [
        (
            "scratch",
            "Random initialization",
            "Each row starts from scratch. A first round measures startup and memory. It gives little information about eventual accuracy. The Q3 matrices store three-bit codes and one FP32 scale per 32 weights. Q3 sums vary independently. Every packed sum is expanded for arithmetic.",
        ),
        (
            "update",
            "Full-weight continuation",
            "Every branch inherits its seed’s round 256 adaptive model. The next 16 rounds have matched practice selections. Precision trials use a quarter of the original learning rate. The constant control uses 0.00055. The sixteenth through double settings are multiples of that control.",
        ),
        (
            "sizes",
            "First-round size screen",
            "These are independent starts with seed 4201 and the same 341,822 training tokens. The 8M, 125M and 400M names are approximate. See the separate MoE pilot below.",
        ),
    ]:
        text.extend(["## " + title, note])
        subset = [
            r
            for r in full
            if r["group"] == group
            or group == "sizes"
            and r["group"].startswith("dense")
        ]
        for count in [3, 2, 1]:
            panel = [r for r in subset if len(r["seeds"].split("/")) == count]
            if not panel:
                continue
            text.append(
                "Final scores are listed in seed order. Fresh accuracy and prior wins lost are averaged over the displayed rounds and seeds."
            )
            lines = [
                "| Mode | Seeds | Rounds | Final / 675 | Exact % | Fresh % | Lost / round | Train MiB | Peak MiB |",
                "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
            ]
            for r in panel:
                finals = sorted(
                    (x["seed"], x["exact"])
                    for x in rows
                    if x["group"] == r["group"]
                    and x["mode"] == r["mode"]
                    and x["round"] == r["end"]
                )
                results = " / ".join(str(t[1]) for t in finals)
                mode = r["mode"] if group != "sizes" else r["group"] + " " + r["mode"]
                interval = (
                    str(r["end"])
                    if r["start"] == r["end"]
                    else f"{r['start']}–{r['end']}"
                )
                lines.append(
                    f"| {mode} | {r['seeds']} | {interval} | {results} | {r['final_pct']:.2f} | {r['fresh_pct']:.2f} | {r['lost']:.1f} | {r['train_MiB']:.1f} | {r['peak_MiB']:.1f} |"
                )
            text.append("\n".join(lines))
    text.extend(
        [
            "## Paired training throughput",
            "Both arms train all weights with FP32 parameters, gradients and AdamW. Each pair uses the same 256 examples in the same order. The first four pairs warm up the GPU and the next 20 balance execution order. Values are total training tokens divided by timed seconds. Other jobs shared the GPU. Test differences on an idle device before extrapolating.",
            "\n".join(
                ["| Seed | BF16 tokens/s | FP16 tokens/s |", "| --- | ---: | ---: |"]
                + [
                    f"| {seed} | {a:,.0f} | {b:,.0f} |"
                    for seed, a, b in paired_times(timings)
                ]
            ),
            "## Related experiments",
            "[Balanced curriculum at 256 rounds](../uniform256/curves.svg) · [Post-training conversion from Q1 to Q8](../q4-study/widths256.csv) · [Six MoE profiles and dense pilots](../geometry/training.csv) · [Model geometry explorer](../explorer/README.md)",
        ]
    )
    return "\n\n".join(text) + "\n"


def publish(rows, timings, out):
    md = render(rows, timings)
    export(rows, out)
    write(
        out / "timings.csv",
        (
            dict(seed=t["seed"], warmup=p["block"] < t["warmup"], **p)
            for t in timings
            for p in t["pairs"]
        ),
    )
    (out / "README.md").write_text(md)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("updates", "uniform", "sizes"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("packed", nargs="+", type=Path)
    parser.add_argument("--until", type=int, default=1)
    parser.add_argument("--times", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    publish(
        list(collect(args)),
        [
            json.loads((args.times / f"time{seed}.json").read_bytes())
            for seed in (4201, 4202, 4203)
        ],
        args.output,
    )
