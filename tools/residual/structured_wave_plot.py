"""Render the fixed initial comparison from reviewed public aggregates only."""

import json

from .structured_wave import PUBLIC, audit


def plot():
    runs = list(map(json.loads, PUBLIC.with_name("wave.jsonl").read_bytes().splitlines()))
    audit(runs)
    data = next(v for v in runs if v["design"]["seed"] == 7311)
    points = [(r["step"], r["first"], r["stages"][-1]["groups"]) for r in data["rows"]]
    fresh = data["fresh"]
    final = fresh["stages"][-1]
    teal, orange, muted, ink = "#00695c", "#ad5325", "#476266", "#13383b"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 560" role="img">',
           '<title>Repeated practice on the 24-record task, seed 7311</title>',
           '<rect width="1200" height="560" fill="#f7f7f1"/>',
           '<g font-family="Liberation Sans, Arial, sans-serif">']

    def label(x, y, text, size=19, color=ink, anchor="start", weight=400):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'text-anchor="{anchor}" font-weight="{weight}">{text}</text>')

    def px(step):
        return 82 + 736 * step / points[-1][0]

    def py(n):
        return 431 - 5.2 * n

    label(40, 52, "When did the model start answering complete groups?", 32, weight=700)
    label(40, 88, "30M taught packet model   /   Seed 7311   /   24 records   /   Repeated practice",
          21, muted)
    for n in (0, 12, 24, 36, 48):
        svg.append(f'<path d="M82 {py(n)} H818" stroke="#bdcbc3"/>')
        label(59, py(n)+6, n, 18, muted, "end")
    for step in (0, 1536, 3072, 6144, 9216, 12288):
        label(px(step), 466, f"{step:,}", 18, muted, "middle")
    label(450, 513, "Training updates", 20, muted, "middle")
    for i, color, x, name in ((1, orange, 40, "First 48 practice prompts"),
                              (2, teal, 412, "48 complete validation groups")):
        dash = ' stroke-dasharray="9 7"' if i == 1 else ""
        svg.append(f'<path d="M{x} 130 h37" stroke="{color}" stroke-width="4"{dash}/>')
        label(x+49, 137, name, 19, color, weight=700)
        line = " ".join(f"{px(row[0])},{py(row[i])}" for row in points)
        svg.append(f'<polyline points="{line}" stroke="{color}" fill="none" '
                   f'stroke-width="4" stroke-linejoin="round"{dash}/>')
        for row in points:
            svg.append(f'<circle cx="{px(row[0])}" cy="{py(row[i])}" r="5" '
                       f'fill="{color}" stroke="#f7f7f1" stroke-width="1.3"/>')
    for row, (dx, dy) in zip(points[-5:], ((28, 2), (24, 12), (0, -18),
                                             (0, 31), (0, -16)), strict=True):
        label(px(row[0])+dx, py(row[2])+dy, row[2], 21, teal, "middle", 700)

    svg.append(f'<rect x="870" y="121" width="293" height="395" fill="{ink}"/>')
    label(898, 165, "FRESH GROUPS", 19, "#b8e0d3", weight=700)
    label(898, 239, f'{final["groups"]} / {final["count"]}', 58, "white", weight=700)
    label(898, 277, "After 12,288 updates", 21, "white")
    for i, (key, name) in enumerate((("oracle", "Oracle"), ("blind", "Blind"),
                                      ("permuted", "Shuffled"))):
        y = 338 + 59*i
        svg.append(f'<path d="M898 {y-26} h237" stroke="#527474"/>')
        label(898, y+9, name, 20, "white")
        label(1136, y+9, f'{fresh["controls"][key]["groups"]} / {final["count"]}',
              20, "white", "end", 700)
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    PUBLIC.with_name("seed-7311.svg").write_text(plot(), encoding="utf-8")
