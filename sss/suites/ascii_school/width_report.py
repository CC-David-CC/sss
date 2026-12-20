"""Paired exact-answer differences for each stored precision."""

import argparse
import csv
import json
import math
from pathlib import Path
from . import SKILLS


def compare(doc, ref, seed):
    if (
        doc["round"] != ref["round"]
        or ref["candidate"] != doc["candidate"]
        or [r["bits"] for r in doc["results"]] != [32, *range(1, 9)]
    ):
        raise ValueError("Missing width or mismatched checkpoint")
    for r in doc["results"]:
        bits = r["bits"]
        expected = 121931776 if bits == 32 else 34816 + 30474240 * (bits + 1) // 8
        if r["bytes"] != expected or not math.isfinite(r["loss"]) or r["loss"] < 0:
            raise ValueError("Invalid payload or loss")
        for count, field in (
            ("exact", "skills"),
            ("gained", "gained_skills"),
            ("lost", "lost_skills"),
        ):
            if set(r[field]) != set(SKILLS) or sum(r[field].values()) != r[count]:
                raise ValueError("Incomplete skill scores")
        for name in SKILLS:
            total = 35 if name == "needle" else 32
            base = ref["skills"]["ascii." + name]
            gained = r["gained_skills"][name]
            lost = r["lost_skills"][name]
            if not (
                0 <= lost <= base
                and 0 <= gained <= total - base
                and r["skills"][name] == base - lost + gained
            ):
                raise ValueError("Impossible change")
            if bits == 32 and (
                gained or lost or abs(r["loss"] - ref["validation_loss"]) > 1e-6
            ):
                raise ValueError("Control changed")
            yield dict(
                seed=seed,
                round=ref["round"],
                candidate=ref["candidate"],
                bits=bits,
                parameter_bytes=r["bytes"],
                skill=name,
                total=total,
                exact=r["skills"][name],
                retained=base - lost,
                lost=lost,
                gained=gained,
                checkpoint_loss=r["loss"],
            )


def chart(path):
    with path.open() as f:
        data = list(csv.DictReader(f))
    if len(data) != 567:
        raise ValueError("Incomplete study")
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="735" viewBox="0 0 1040 735" font-family="DejaVu Sans,sans-serif" fill="#123047"><title>Paired weight conversion on the ASCII School frozen panel</title><rect width="1040" height="735" fill="#f4f8fb" rx="16"/>'
    ]

    def label(x, y, s, size=18, weight=400, color="#123047"):
        lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{s}</text>'
        )

    label(36, 40, "ASCII SCHOOL   /   ROUND 256   /   THREE SEEDS", 16, 700, "#006d65")
    label(36, 85, "What survives weight conversion?", 34, 700)
    label(
        36,
        122,
        "Mean exact answers on 675 questions. Each format uses the same trained checkpoints.",
        19,
    )
    for x, s in [
        (36, "Format"),
        (150, "Exact answers"),
        (600, "Lost"),
        (716, "Gained"),
        (855, "Weight MB"),
    ]:
        label(x, 175, s, 18, 700)
    for j, b in enumerate((32, 8, 7, 6, 5, 4, 3, 2, 1)):
        group = [r for r in data if int(r["bits"]) == b]
        if len(group) != 63:
            raise ValueError("Incomplete width")
        y = 218 + j * 49

        def avg(k):
            return sum(int(r[k]) for r in group) / 3

        n = avg("exact")
        label(36, y, "FP32" if b == 32 else f"Q{b}", 19, 700)
        lines.append(
            f'<rect x="150" y="{y - 17}" width="340" height="19" rx="4" fill="#dbe6ed"/><rect x="150" y="{y - 17}" width="{340 * n / 675:.3f}" height="19" rx="4" fill="#00766b"/>'
        )
        label(505, y, f"{n:.1f}", 18, 700)
        label(600, y, f"{avg('lost'):.1f}", 18, 400, "#a64713")
        label(716, y, f"{avg('gained'):.1f}", 18, 400, "#006d65")
        label(855, y, f"{int(group[0]['parameter_bytes']) / 1e6:.2f}")
    label(
        36,
        673,
        "Lost and gained count different answers relative to FP32. Equal totals can hide swaps.",
        17,
    )
    label(
        36,
        703,
        "Weights include one FP32 scale per 32 matrix entries. Runtime and training memory are separate.",
        16,
    )
    lines.append("</svg>")
    path.with_suffix(".svg").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    trials = json.loads((a.source / "dense256.json").read_bytes())["observations"]
    rows = []
    for seed, trial in zip((4201, 4202, 4203), trials, strict=True):
        doc = json.loads((a.source / f"widths{seed}.json").read_bytes())
        rows.extend(compare(doc, trial[255], seed))
    with a.out.open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    chart(a.out)
