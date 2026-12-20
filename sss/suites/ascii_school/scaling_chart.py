"""Regenerate the standalone GitHub planning figure."""

from pathlib import Path
from .scaling import plan


def chart():
    ink = "#142e44"
    teal = "#006e67"
    rust = "#b03c16"
    muted = "#476276"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 980" width="1000" height="980" font-family="DejaVu Sans, sans-serif" role="img" aria-labelledby="title desc">',
        '<title id="title">SSS curriculum size and workflow reliability</title>',
        '<desc id="desc">At constant average exposure, 100 skills need 9,753 examples per round. Ten independent steps at 99 percent reliability succeed together 90.4 percent of the time.</desc>',
        '<rect width="1000" height="980" rx="18" fill="#f3f7f8"/>',
    ]

    def label(x, y, t, size=19, color=ink, bold=False, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{t}</text>'
        )

    label(46, 45, "SSS   /   ASCII SCHOOL     •     PLANNING ESTIMATES", 16, teal, True)
    label(46, 94, "How much practice keeps pace?", 36, ink, True)
    label(
        46,
        130,
        "At 2,048 examples across 21 skills, each skill gets about 98 examples per round.",
        20,
        muted,
    )
    label(46, 180, "SKILLS", 16, muted, True)
    label(188, 180, "EXAMPLES PER ROUND AT THE SAME AVERAGE EXPOSURE", 16, muted, True)
    for i, n in enumerate((21, 100, 500, 1000)):
        y = 202 + 51 * i
        total = plan(n)["examples_to_match_mean"]
        w = 630 * total / 97524
        label(46, y + 23, f"{n:,}", 22, ink, True)
        out.append(
            f'<rect x="188" y="{y}" width="{w:.2f}" height="28" rx="4" fill="{teal}"/>'
        )
        label(204 + w, y + 22, f"{total:,}", 21, teal, True)
    label(
        46,
        429,
        "This estimates examples only. Longer lessons and shared skills change the compute cost.",
        18,
        muted,
    )
    out.append('<path d="M46 460H954" stroke="#bcced3" stroke-width="2"/>')
    label(46, 515, "How often does the whole task succeed?", 34, ink, True)
    label(
        46,
        552,
        "Each step must succeed. The curves assume independent steps and no retries.",
        20,
        muted,
    )
    x = lambda n: 118 + n * 14
    y = lambda p: 852 - 254 * p
    for i in range(5):
        v = i / 4
        out.append(f'<path d="M118 {y(v)}H818" stroke="#c5d4da"/>')
        label(102, y(v) + 6, f"{v:.0%}", 16, muted, False, "end")
    for n in range(0, 51, 10):
        label(x(n), 882, n, 18, muted, False, "middle")
    label(468, 915, "Required steps", 18, ink, True, "middle")
    for p, c in ((0.999, teal), (0.99, rust), (0.95, ink)):
        points = " ".join(f"{x(n)},{y(p**n):.2f}" for n in range(51))
        out.append(
            f'<polyline points="{points}" fill="none" stroke="{c}" stroke-width="4"/>'
        )
        label(835, y(p**50) + 6, f"{p * 100:g}% step", 17, c, True)
    h = y(0.99**10)
    out.append(
        f'<path d="M258 {h}V852" stroke="{rust}" stroke-dasharray="5 5"/><circle cx="258" cy="{h}" r="7" fill="{rust}" stroke="white" stroke-width="2"/>'
    )
    label(271, 679, "90.4%", 23, rust, True)
    label(
        46,
        957,
        "At 99% per step, success drops to 90.4% over 10 steps and 60.5% over 50.",
        21,
        ink,
        True,
    )
    return "\n".join(out + ["</svg>", ""])


if __name__ == "__main__":
    Path("docs/benchmarks/scaling.svg").write_text(chart())
