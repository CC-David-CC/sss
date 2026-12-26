"""Rebuild paired CPU pilot counts and chart. Only aggregate scores leave the host."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.number_stories import READINGS

PUBLIC = Path(__file__).resolve().parents[2]/"docs/residual/transfer"
STARTS = ("zero", "continue")
FIELDS = ("location", "learned", "oracle", "wrong", "blind", "shuffled", "joint")


def build(root, replay):
    result = {"color": json.loads(replay.read_bytes())}
    for study in ("numbers", "routed"):
        arms = {}
        for start in STARTS:
            base = root/f"{study}-cpu-{start}"
            rows = list(map(json.loads, base.with_suffix(".log").read_text().splitlines()))
            design = rows.pop(0)["design"]
            checkpoint = file_sha256(base/"step-384.pt")
            if rows[-1]["checkpoint"] != checkpoint or design["start"] != start:
                raise ValueError("Incorrect receipt")
            if study == "routed":
                series = [dict(step=r["step"], **{k: {m: [r[k][m][key] for key in ("original", "groups")]
                                  for m in FIELDS} for k in ("count", "story")}) for r in rows]
            else:
                series = [{k: r[k] for k in ("step", "clean", "blind", "language_nll", "practice")
                           if k in r} for r in rows]
            arms[start] = dict(checkpoint=checkpoint, source=design["source"], rows=series)
            shared = {k: v for k, v in design.items() if k not in ("start", "prior", "source")}
            if start == "zero":
                arms["shared"] = shared
            elif arms["shared"] != shared:
                raise ValueError("Unmatched inputs")
        result[study] = arms
    audit(result)
    return result


def audit(data):
    expected = [n for n in READINGS if n <= 384]
    for kind in ("routed", "numbers"):
        arms = data[kind]
        if (arms["shared"]["seed"] != 7310 or arms["shared"]["model"] != "packet"
                or arms["shared"]["device"] != "cpu" or arms["zero"]["source"] == arms["continue"]["source"]):
            raise ValueError("Changed participants")
        for start in STARTS:
            if ([r["step"] for r in arms[start]["rows"]] != expected
                    or arms[start]["source"] != data["numbers"][start]["source"]):
                raise ValueError("Missing step or changed starting weights")
    if data["numbers"]["shared"]["windows"] != data["routed"]["shared"]["text"]:
        raise ValueError("Changed language windows")
    for start in STARTS:
        for reading in data["routed"][start]["rows"]:
            for kind in ("count", "story"):
                v = reading[kind]
                if any(not 0 <= v[f][1] <= v[f][0] <= 24 for f in FIELDS):
                    raise ValueError("Group score outside range")
                if v["blind"][1] or v["joint"][1] > min(v["learned"][1], v["location"][1]):
                    raise ValueError("Broken control")
                if v["location"][1] == 24 and v["oracle"] != v["learned"]:
                    raise ValueError("Identical reads disagree")


def chart(result):
    audit(result)
    ink, muted, teal, clay = "#152f37", "#4c666c", "#007667", "#b04b24"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 595" role="img">',
           '<title>Packet selection and complete numerical answers at the same practice steps</title>',
           '<rect width="1200" height="595" fill="#f9f8f2"/>',
           '<g font-family="Liberation Sans,Arial,sans-serif">']

    def label(x, y, caption, size=18, color=ink, anchor="start", weight=400):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'text-anchor="{anchor}" font-weight="{weight}">{caption}</text>')

    label(40, 54, "Can the model find the right packet and use it?", 34, weight=700)
    label(40, 90, "30.48M packet model   /   One matched pair   /   All five versions required per group", 21, muted)
    for j, (start, color, caption) in enumerate((("continue", teal, "After 5,120 language updates"),
                                                  ("zero", clay, "From random weights"))):
        x = 42+455*j
        out.append(f'<path d="M{x} 133 h44" stroke="{color}" stroke-width="4"/>')
        label(x+58, 140, caption, 20, color, weight=700)
    for i, (heading, limit) in enumerate((("Right packet", 48), ("Counting answers", 24),
                                           ("Arithmetic stories", 24))):
        left = 70+387*i
        label(left, 207, heading, 23, weight=700)
        for n in range(5):
            y = 451-51*n
            out.append(f'<path d="M{left} {y} h314" stroke="#c3d1ce"/>')
            label(left-11, y+5, n*limit//4, 16, muted, "end")
        for step in (0, 64, 128, 192, 256, 384):
            label(round(left+314*step/384, 2), 481, step, 16, muted, "middle")
        for start, color in (("continue", teal), ("zero", clay)):
            points = []
            for row in result["routed"][start]["rows"]:
                value = (row["count"]["location"][1]+row["story"]["location"][1] if i == 0
                         else row["count" if i == 1 else "story"]["learned"][1])
                points.append((round(left+314*row["step"]/384, 2), round(451-204*value/limit, 2)))
            coords = " ".join(f"{x},{y}" for x, y in points)
            dash = ' stroke-dasharray="7 5"' if start == "zero" else ""
            out.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3.5"{dash}/>')
            for x, y in points:
                out.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="{color}"/>')
    label(600, 523, "Updates with numerical lessons, stories and dialogue", 20, muted, "middle")
    label(600, 563, "Selection covers both tasks. Each answer panel contains 24 groups. Overlapping lines show ties.",
          18, ink, "middle")
    out.append("</g></svg>")
    return "\n".join(out)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--logs", type=Path)
    parser.add_argument("--replay", type=Path)
    p = parser.parse_args()
    if p.logs and p.replay:
        data = build(p.logs, p.replay)
        (p.out/"pilot.json").write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")
    else:
        data = json.loads((p.out/"pilot.json").read_bytes())
    (p.out/"pilot.svg").write_text(chart(data))
