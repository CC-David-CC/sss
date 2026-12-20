"""Summarize exploratory device medians by nominal size, preserving failed bins."""

import csv
from pathlib import Path

BINS = (0.125, 0.4, 2, 4, 27, 40, 48, 64, 80, 96, 112, 128, 144, 160)
ROOT = Path("docs/benchmarks/geometry")


def series():
    groups = {n: [] for n in BINS}
    with (ROOT / "pilot.csv").open() as f:
        for r in csv.DictReader(f):
            total = int(r["total_params"]) / 1e9
            n = min(BINS, key=lambda x: abs(x - total))
            if abs(total / n - 1) > 0.05 or not float(r["min_tps"]) <= float(
                r["median_device_tps"]
            ) <= float(r["max_tps"]):
                raise ValueError("Unexpected timing or bin")
            groups[n].append(r)
    return groups


def chart():
    groups = series()
    ink = "#142e44"
    teal = "#006e67"
    rust = "#b03c16"
    muted = "#476276"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 1180" width="1050" height="1180" font-family="DejaVu Sans, sans-serif" role="img">',
        "<title>Measured single-stream decode speed from 125M to 160B</title>",
        '<rect width="1050" height="1180" rx="18" fill="#f3f7f8"/>',
    ]

    def label(x, y, t, size=18, color=ink, bold=False, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{t}</text>'
        )

    label(
        40,
        42,
        "RTX PRO 6000 BLACKWELL     /     RANDOM WEIGHTS     /     SINGLE STREAM",
        16,
        teal,
        True,
    )
    label(40, 92, "Decode speed from 125M to 160B", 38, ink, True)
    label(
        40,
        130,
        "Fastest passing median in each size group. Each bar represents a different configuration.",
        20,
        muted,
    )
    for x, t in [
        (40, "SIZE"),
        (147, "TOKENS PER SECOND"),
        (780, "ACTIVE"),
        (920, "TOP K"),
    ]:
        label(x, 180, t, 16, muted, True)

    def bar(y, v, color):
        w = v * 0.243
        out.append(
            f'<rect x="147" y="{y - 19}" width="{w:.2f}" height="23" rx="4" fill="{color}"/>'
        )
        label(158 + w, y, f"{v:,.1f}", 18, color, True)

    for i, (n, rows) in enumerate(groups.items()):
        y = 219 + 38 * i
        label(40, y, f"{n:g}B" if n >= 1 else f"{n * 1000:g}M", 19, ink, True)
        if not rows:
            label(
                147, y, "Numerical check failed. No qualifying speed.", 18, rust, True
            )
            continue
        r = max(rows, key=lambda r: float(r["median_device_tps"]))
        dense = r["experts"] == "0"
        bar(y, float(r["median_device_tps"]), ink if dense else teal)
        label(780, y, f"{int(r['active_params']) / 1e9:.3f}B")
        label(920, y, "Dense" if dense else r["top_k"])
    label(
        40,
        770,
        "Active = parameters used per token. Top K = routed experts selected per layer.",
        18,
        muted,
    )
    out.append('<path d="M40 800H1010" stroke="#bcced3" stroke-width="2"/>')
    label(40, 847, "Same 160B model size, different work per token", 29, ink, True)
    for i, r in enumerate(groups[160]):
        y = 895 + 36 * i
        label(40, y, "K = " + r["top_k"], 18, ink, True)
        v = float(r["median_device_tps"])
        w = v * 0.64
        out.append(
            f'<rect x="147" y="{y - 19}" width="{w:.2f}" height="23" rx="4" fill="{teal}"/>'
        )
        label(158 + w, y, f"{v:.1f}", 18, teal, True)
        label(780, y, f"{int(r['active_params']) / 1e9:.3f}B active")
    label(
        40,
        1126,
        "Bar scales differ between panels. The 160B top-14 run failed its numerical check.",
        18,
        muted,
    )
    label(
        40,
        1156,
        "Standalone device timings exclude prefill, application overhead and checkpoint handling.",
        18,
        muted,
    )
    return "\n".join(out + ["</svg>", ""])


if __name__ == "__main__":
    (ROOT / "speed.svg").write_text(chart())
