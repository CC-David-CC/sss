"""Reconcile complete paired blocks with the 98,304 replay and plot the same 48 families."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
from xml.etree import ElementTree

from .structured_continuation import PIN, PRIOR, require, transitions, verify
from .structured_extension import verify as replay


def costs(runs):
    """Use the initial replay once and include stream time only inside archive time."""
    total = Counter()
    for i, run in enumerate(runs):
        start = run["setup_s"] if i == 0 else sum(run[k] for k in ("restore_s", "check_s", "split_s"))
        row, receipt = run["rows"][-1], run["receipt"]
        extra = row["elapsed"]-row["train_s"]-start
        require(extra >= 0, "Inconsistent elapsed time")
        total.update(positions=run["train_tokens"], startup=start, updates=row["train_s"],
                     other=extra, prepare=receipt["prepare_s"], archive=receipt["archive_s"])
    require(total["positions"] == 800*row["step"], "Missing exposure")
    return total


def summarize(end):
    require(end >= 147456 and end % 49152 == 0, "Use an entire block")
    raw = PRIOR.read_bytes()
    pin = sha256(raw).hexdigest()
    require(pin == PIN, "Changed first replay")
    histories = replay(json.loads(raw))["runs"]
    blocks = [histories]
    for step in range(147456, end+1, 49152):
        raw = PRIOR.with_name(f"pair{step}.json").read_bytes()
        runs = verify(json.loads(raw), histories, pin)["runs"]
        blocks.append(runs)
        histories = [dict(new, rows=old["rows"]+new["rows"])
                     for old, new in zip(histories, runs, strict=True)]
        pin = sha256(raw).hexdigest()
    summaries = []
    for history, runs in zip(histories, zip(*blocks, strict=True), strict=True):
        require(history["receipt"]["cursor"] == end, "Missing endpoint")
        points = []
        for previous, current in zip(runs, runs[1:]):
            batch = current["rows"]
            t = transitions(previous["rows"][-1], batch)
            points.append(dict(step=batch[-1]["step"], fit=sum(r["fit"] for r in batch),
                               originals=sum(r["exact"] for r in batch), **t))
        summaries.append((costs(runs), points))
    return pin, summaries


def render(summaries):
    series = [points for _, points in summaries]
    steps = [p["step"] for p in series[0]]
    require(len(series) == 2 and [p["step"] for p in series[1]] == steps, "Unpaired")
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="654" viewBox="0 0 1060 654"',
             ' role="img" aria-labelledby="title desc">',
             '<title id="title">Repeated practice after 98,304 updates</title>',
             '<desc id="desc">Each panel counts outcomes across eight probes per block on a fixed panel. '
             'Retention requires success at consecutive probes, including the previous endpoint.</desc>',
             '<rect width="1060" height="654" fill="#fafaf8"/>',
             '<g font-family="sans-serif" fill="#172b3c">']

    def label(x, y, s, size=14, weight=400, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                     f'font-weight="{weight}">{s}</text>')

    def line(x, y, right, color="#c3cfd3", dash="none", width=1):
        parts.append(f'<path d="M{x} {y}H{right}" stroke="{color}" stroke-width="{width}" '
                     f'stroke-dasharray="{dash}"/>')

    label(30, 37, "Repeated practice after 98,304 updates", 24, 700)
    label(30, 65, "Seed 7310    /    Eight readings of the same examples per block    /    Counts include stop", 15)
    colors = ("#006b61", "#ab431b")
    for j, name in enumerate(("Teaching", "Full tuning")):
        x = 715+j*149
        line(x, 32, x+39, colors[j], ("none", "6 4")[j], 3)
        label(x+47, 37, name, 15, 600)
    panels = [("Practice errors  /  6,144", lambda p: 6144-p["fit"]),
              ("Validation correct  /  384", lambda p: p["originals"]),
              ("Originals retained  /  384", lambda p: p["exact"]["retained"]),
              ("Families retained  /  384", lambda p: p["groups"]["retained"])]
    xs = [313+688*i/max(1, len(steps)-1) for i in range(len(steps))]
    for k, (name, value) in enumerate(panels):
        y = 110+121*k
        values = [[value(p) for p in arm] for arm in series]
        limit = max(4, 4*((max(map(max, values))+3)//4))
        label(30, y+43, name, 16, 600)
        for tick in (0, limit//2, limit):
            pos = y+84-84*tick/limit
            line(302, pos, 1012)
            label(291, pos+5, tick, anchor="end")
        for j, arm in enumerate(values):
            xy = [(x, y+84-84*v/limit) for x, v in zip(xs, arm, strict=True)]
            pts = " ".join(f"{x:.2f},{z:.2f}" for x, z in xy)
            dash = ("none", "6 4")[j]
            parts.append(f'<polyline points="{pts}" fill="none" stroke="{colors[j]}" '
                         f'stroke-width="2.4" stroke-dasharray="{dash}"/>')
            for (x, z), count in zip(xy, arm, strict=True):
                parts.append(f'<circle cx="{x:.2f}" cy="{z:.2f}" r="{4-2*j}" fill="{colors[j]}">'
                             f'<title>{count}</title></circle>')
    # Always label both ends. Thin the intervening labels until there is ample whitespace.
    stride = max(1, ceil(88*(len(steps)-1)/688))
    ticks = [i for i in range(0, len(steps)-1, stride) if xs[-1]-xs[i] >= 88]+[len(steps)-1]
    for i in ticks:
        label(round(xs[i], 1), 583, f"{steps[i]:,}", anchor="middle")
    label(654, 615, "Cumulative updates at the end of each block", 16, 600, "middle")
    label(30, 640, "Vertical scales differ. Retained means correct at adjacent probes. Overlapping points show equal counts.")
    parts.append("</g></svg>")
    svg = "\n".join(parts)+"\n"
    ElementTree.fromstring(svg)
    return svg


def main():
    p = argparse.ArgumentParser()
    p.add_argument("end", type=int)
    p.add_argument("chart", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    pin, summaries = summarize(a.end)
    print(pin)
    for name, (total, points) in zip(("Teaching", "Full tuning"), summaries, strict=True):
        print(name, total)
        for t in points:
            print(t["step"], 6144-t["fit"], t["originals"], t["exact"]["retained"], t["groups"]["retained"])
    svg = render(summaries)
    if a.check:
        require(a.chart.read_text() == svg, "Different chart")
    else:
        with a.chart.open("x") as f:
            f.write(svg)


if __name__ == "__main__":
    main()
