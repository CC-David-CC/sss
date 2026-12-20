"""Draw per-round matched training scores and directly measured memory."""

import csv
from pathlib import Path
from statistics import mean
from .precision_report import MODES


def render(folder):
    def read(name):
        with (folder / (name + ".csv")).open() as f:
            return list(csv.DictReader(f))

    rows = read("rounds")
    memory = read("memory")
    ink = "#102c40"
    muted = "#4b6578"
    names = ["Original rate", "Quarter rate", "Q4 master", "Q4 direct"]
    colors = ["#6a7987", "#8b49aa", "#b45016", "#007465"]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="840" viewBox="0 0 1080 840" font-family="DejaVu Sans, sans-serif" role="img">',
        "<title>Training accuracy and memory for four matched ASCII School branches</title>",
        '<rect width="1080" height="840" fill="#f5f8fa" rx="18"/>',
    ]

    def label(x, y, s, size=18, color=ink, weight=400, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>'
        )

    label(40, 40, "SSS   /   30.48M DENSE   /   THREE SEEDS", 17, colors[-1], 700)
    label(40, 88, "What changes when training targets Q4?", 36, ink, 700)
    label(
        40,
        124,
        "Mean exact answers out of 675. All branches use the same batches after round 256.",
        20,
        muted,
    )
    for j, name in enumerate(names):
        label(40 + j * 253, 168, name, 21, colors[j], 700)
    y = lambda v: 436 - (v - 350) * 2
    x = lambda i: 100 + 61 * (i - 257)
    for tick in range(350, 471, 30):
        out.append(f'<path d="M100 {y(tick)}H1015" stroke="#c9d7de"/>')
        label(87, y(tick) + 6, tick, 16, muted, 400, "end")
    for i in range(257, 273):
        label(x(i), 465, i, 15, muted, 400, "middle")
    for mode, c in zip(MODES, colors):
        coords = []
        for i in range(257, 273):
            selected = [r for r in rows if r["mode"] == mode and int(r["round"]) == i]
            if len(selected) != 3 or len({r["seed"] for r in selected}) != 3:
                raise ValueError("Need three matched seeds")
            v = mean(int(r["exact"]) for r in selected)
            if not 350 <= v <= 470:
                raise ValueError("Expand vertical range")
            coords.append(f"{x(i)},{y(v):.2f}")
        out.append(
            f'<polyline fill="none" stroke="{c}" stroke-width="3" points="{" ".join(coords)}"/>'
        )
    label(40, 515, "Memory by training method", 26, ink, 700)
    label(
        40,
        548,
        "Mean MiB across seeds. Peak allocation includes temporary expanded weights.",
        18,
        muted,
    )
    for j, (key, name, limit) in enumerate(
        [
            ("weights_and_buffers_bytes", "Weights + buffers", 125),
            ("checkpoint_bytes", "Checkpoint", 380),
            ("peak_allocated_bytes", "Peak training VRAM", 1250),
        ]
    ):
        left = 221 + 277 * j
        label(left, 595, name, 17, ink, 700)
        for idx, (mode, c) in enumerate(zip(MODES, colors)):
            v = mean(int(r[key]) for r in memory if r["mode"] == mode) / 2**20
            yy = 634 + 39 * idx
            if j == 0:
                label(40, yy, names[idx], 18, c, 700)
            out.append(
                f'<rect x="{left}" y="{yy - 16}" width="{170 * v / limit:.2f}" height="19" fill="{c}" rx="3"/>'
            )
            label(left + 178, yy, f"{v:,.1f}", 16)
    label(
        40,
        807,
        "Each memory column uses its own scale. The Q4 master checkpoint includes an FP32 matrix copy.",
        17,
        muted,
    )
    return "\n".join(out + ["</svg>", ""])


if __name__ == "__main__":
    folder = Path("docs/benchmarks/q4-study")
    (folder / "comparison.svg").write_text(render(folder))
