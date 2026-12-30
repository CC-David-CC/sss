"""Rebuild the CL-03 plot and verify the offline reader's embedded measurements."""

import argparse
import json
import math
from pathlib import Path

from sss.suites.ascii_school.coherence_lattice import LAMBDA, evolve
from tools.residual.coherence_lattice import REPORT, verify


def timeline(rows):
    """Plot the time between the new link taking first place and reaching half strength."""
    ages = sorted(
        (r for r in rows if r["model"] == "clr" and not r["pruned"]), key=lambda r: r["age"]
    )
    reference = next(r for r in rows if r["model"] == "ema" and r["age"] == 64 and not r["pruned"])
    if [r["age"] for r in ages] != [4, 8, 16, 32, 64]:
        raise ValueError("expected five unpruned histories")
    parts = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="470" viewBox="0 0 900 470" role="img" aria-labelledby="title desc">
<title id="title">How long does it take to correct a link?</title>
<desc id="desc">CL-03. With more previous practice it takes longer for the replacement to lead, and longer still to regain half of its steady strength. Times are in units of eta times t.</desc>
<style>
text { font-family: system-ui, sans-serif; font-size: 17px; font-variant-numeric: tabular-nums; fill: #193346 }
.bg { fill: #f7f9fa } .grid { stroke: #cdd8de } .gap { fill: #cbdde7 }
.first { fill: #a44413 } .half { fill: #006e65 } .hint { fill: #436175 }
@media (prefers-color-scheme: dark) {
text { fill: #e2eef6 } .bg { fill: #101e28 } .grid { stroke: #314652 }
.gap { fill: #3a566b } .first { fill: #ffb586 } .half { fill: #61dfcb } .hint { fill: #b3c9d6 }
}
</style>
<rect width="900" height="470" rx="12" class="bg"/>
<text x="28" y="42" style="font-weight:650;font-size:26px">More practice delayed the switch to a new answer</text>
<circle class="first" cx="36" cy="76" r="7"/>
<text x="54" y="82">New link takes first place</text>
<rect class="half" x="331" y="69" width="14" height="14"/>
<text x="354" y="82">New link reaches half its steady strength</text>
<text x="28" y="128" class="hint">Prior practice</text>
<text x="204" y="128" class="hint">Time after the switch (ηt)</text>"""
    ]

    def x(t):
        return 204 + 7.6 * t

    for t in range(0, 81, 10):
        xx = x(t)
        parts.append(f'<path d="M{xx:.1f} 145V366" class="grid"/>')
        parts.append(f'<text class="hint" x="{xx:.1f}" y="392" text-anchor="middle">{t}</text>')
    for i, row in enumerate(ages):
        if not 0 < row["cross"] < row["half"] <= 80:
            raise ValueError("expected a lead before the half-strength threshold within 80 units")
        a, b = x(row["cross"]), x(row["half"])
        y = 163 + 46 * i
        parts += [
            f'<text x="93" y="{y + 6}" text-anchor="end" style="font-weight:600">{row["age"]}</text>',
            f'<rect class="gap" x="{a:.1f}" y="{y - 4}" width="{b - a:.1f}" height="8"/>',
            f'<circle class="first" cx="{a:.1f}" cy="{y}" r="7"/>',
            f'<text class="first" x="{a - 14:.1f}" y="{y + 6}" text-anchor="end">{row["cross"]:.2f}</text>',
            f'<rect class="half" x="{b - 7:.1f}" y="{y - 7}" width="14" height="14"/>',
            f'<text class="half" x="{b + 14:.1f}" y="{y + 6}">{row["half"]:.2f}</text>',
        ]
    parts += [
        '<path d="M28 411H872" class="grid"/>',
        f'<text x="28" y="446">At 64 units of practice, the moving average took {reference["cross"]:.2f} to lead and {reference["half"]:.2f} to reach half strength.</text>',
        "</svg>",
    ]
    return "\n".join(parts) + "\n"


def chart_data(row):
    k = row["new"]
    curve = []
    for _ in range(385):
        curve.append(float(f"{k:.11g}"))
        k = evolve(k, 1, 0.25, row["model"], max_dt=1 / 64)
    i = int(4 * row["cross"])

    def first(j):
        return curve[j] >= row["old"] * math.exp(-LAMBDA * j / 4)

    if first(i) or not first(i + 1):
        raise ValueError("trace disagrees with rank change")
    return {**row, "curve": curve}


def measurements():
    def load(name):
        return json.loads((REPORT / name).read_text(encoding="utf-8"))

    summary = load("results.json")
    rows = summary["CL03"]
    data = {
        "charts": {r["model"] + str(r["age"]): chart_data(r) for r in rows if not r["pruned"]},
        "scans": load("durations.json"),
        "switches": load("switch.json")["rows"],
        "feedback": load("followup.json")["feedback"],
        "steady": summary["parameters"]["steady"],
    }
    return timeline(rows), data


def report(output=None):
    svg, data = measurements()
    page = (REPORT / "index.html").read_text(encoding="utf-8")
    start, rest = page.split("const stored=")
    prior, end = rest.split(";", 1)
    if output is None:
        verify(json.loads(prior), data, "interactive figure")
        if (REPORT / "reversal.svg").read_text(encoding="utf-8") != svg:
            raise ValueError("reversal.svg differs from the reversal measurements")
        print("Verified reversal.svg and the offline chart data.")
        return
    output.mkdir(parents=True, exist_ok=False)
    # Keep the narrative as a dated account. Refresh only the embedded chart data.
    encoded = json.dumps(data, indent=1, allow_nan=False)
    for chart in data["charts"].values():
        # Group the sampled curve into short rows instead of 385 lines per trace.
        values = chart["curve"]
        parts = [
            json.dumps(values[i : i + 8], allow_nan=False)[1:-1] for i in range(0, len(values), 8)
        ]
        before = json.dumps(values, indent=1).replace("\n", "\n   ")
        encoded = encoded.replace(before, "[\n    " + ",\n    ".join(parts) + "\n   ]")
    encoded = encoded.replace("<", r"\u003c")
    updated = start + "const stored=" + encoded + ";" + end
    (output / "index.html").write_text(updated, encoding="utf-8")
    (output / "reversal.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, help="write a new directory instead of verifying both figures"
    )
    report(parser.parse_args().output)
