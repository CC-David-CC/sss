"""Render paired development curves from the sealed value reports."""

from xml.sax.saxutils import escape

from .reader_substeps import SIZES, require
from .reader_substeps_paired import load, pairs, read


def chart(runs):
    width, height = 1260, 748
    ink, gray, line = "#152d45", "#445c70", "#cedae0"
    colors = ("#146b84", "#b55015", "#5537a2")
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"'
           ' role="img" aria-labelledby="title desc">',
           '<title id="title">Single-read development curves for each paired seed</title>',
           '<desc id="desc">Top panels show packet readers and bottom panels show sequence readers. Each '
           'panel tracks correct rows, stopped answers and success on all five views against updates.</desc>',
           '<rect width="100%" height="100%" fill="#fcfdfd"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#152d45">']

    def label(x, y, text, size=14, color=ink, anchor="start", bold=False):
        weight = ' font-weight="bold"' if bold else ""
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{weight}>'
                   f'{escape(text)}</text>')

    def path(d, stroke, thickness=1, style=""):
        svg.append(f'<path d="{d}" stroke="{stroke}" fill="none" stroke-width="{thickness}"{style}/>')

    def marker(x, y, i):
        c = colors[i]
        if i == 0:
            svg.append(f'<rect x="{x-4:.2f}" y="{y-4:.2f}" width="8" height="8" fill="{c}"/>')
        elif i == 1:
            svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.5" fill="white" stroke="{c}" stroke-width="2"/>')
        else:
            path(f"M{x-3:.2f} {y:.2f}h6 M{x:.2f} {y-3:.2f}v6", c, 2)

    label(44, 46, "Finding the row and answering the request", 28, bold=True)
    label(44, 76, "Fresh development panel   /   48 tables   /   1,152 requests   /   matched practice order within seed",
          16, gray)
    styles = (' stroke-dasharray="7 4"', '', ' stroke-dasharray="2 3"')
    for i, (x, name) in enumerate(((44, "Correct row at block four"), (415, "Correct symbol and stop"),
                                    (801, "Correct on all five views"))):
        path(f"M{x} 111h45", colors[i], 2.5, styles[i])
        marker(x+22, 111, i)
        label(x+60, 116, name, 16, colors[i], bold=True)

    for col, (seed, packet, sequence) in enumerate(pairs(runs)):
        x = 84+404*col
        w, h = 314, 186
        for j, run in enumerate((packet, sequence)):
            y = 184+269*j
            name = ("Packet", "Sequence")[j]
            label(x, y-22, f"{name}   /   {seed}", 17, bold=True)
            for percent in (0, 25, 50, 75, 100):
                yi = y+h*(1-percent/100)
                label(x-12, yi+5, f"{percent}%", 13, gray, "end")
                path(f"M{x} {yi}h{w}", line)
            for step in (0, 2304, 6144, 9216, 12288):
                xi = x+w*step/12288
                path(f"M{xi:.2f} {y}v{h}", line)
                label(round(xi, 2), y+h+24, f"{step:,}", 13, gray, "middle")
            series = [[], [], []]
            for row in run["rows"]:
                cell = read(row, "fresh")
                values = (cell["block4"]["right"], cell["stages"][-1]["exact"], cell["membership"]["strict"])
                for curve, count in zip(series, values, strict=True):
                    require(0 <= count <= SIZES["fresh"], "Impossible curve count")
                    curve.append((x+w*row["step"]/12288, y+h*(1-count/SIZES["fresh"])))
            for i, points in enumerate(series):
                path("M"+" L".join(f"{u:.2f} {v:.2f}" for u, v in points), colors[i], 2.4, styles[i])
            for i, points in enumerate(series):
                for u, v in points:
                    marker(u, v, i)
    label(630, 698, "Optimizer updates", 16, anchor="middle", bold=True)
    label(630, 728, "Lines join measured checkpoints. Overlapping marks indicate similar scores.",
          14, gray, "middle")
    return "\n".join([*svg, "</g>", "</svg>"])+"\n"


if __name__ == "__main__":
    print(chart(load()), end="")
