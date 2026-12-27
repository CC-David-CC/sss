"""Render the timing and loss panels from checked aggregate counts only."""

from html import escape
from math import ceil

from .reader_learning_windows import BA, FRESH, PRACTICE, SEEDS, STEP, status

INK = "#162f43"
MUTED = "#496477"
GRID = "#d5dfdf"
PAPER = "#f4f7f6"
FRESH_COLOR = "#006e66"
PRACTICE_COLOR = "#a96007"
ANSWER = "#973363"
STRICT = "#374da1"


class Figure:
    def __init__(self, title, subtitle, label):
        self.out = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1020" '
            'viewBox="0 0 1440 1020" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(subtitle)}</desc>',
            '<rect width="1440" height="1020" fill="'+PAPER+'"/>',
            '<g font-family="DejaVu Sans, sans-serif" fill="'+INK+'">',
        ]
        self.text(44, 42, "SSS    /    30M STAGED PACKET READER     •     "+label, 15, FRESH_COLOR, bold=True)
        self.text(42, 98, title, 41, bold=True)
        self.text(45, 136, subtitle, 19, MUTED)

    def text(self, x, y, text, size, color=INK, *, anchor="start", bold=False):
        weight = "bold" if bold else "normal"
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
                        f'text-anchor="{anchor}" fill="{color}">{escape(str(text))}</text>')

    def line(self, points, color, width=2, dashed=False, tip=""):
        path = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        dash = ' stroke-dasharray="9 6"' if dashed else ""
        self.out.append(f'<polyline points="{path}" stroke="{color}" stroke-width="{width}" '
                        f'fill="none" stroke-linejoin="round"{dash}><title>{escape(tip)}</title></polyline>')

    def key(self, x, y, label, color, dashed=False):
        self.line([(x, y-6), (x+44, y-6)], color, 4, dashed, label)
        self.text(x+54, y, label, 17, color, bold=True)

    def axes(self, x, y, low, high, steps, *, percent=False):
        w, h = 360, 192

        def scale(i, z):
            return x+w*i/(len(steps)-1), y+h-h*(z-low)/(high-low)

        for tick in (low, (low+high)/2, high):
            x0, y0 = scale(0, tick)
            self.line([(x0, y0), (x0+w, y0)], GRID, 1.7)
            tag = f"{tick*100:g}%" if percent else f"{tick:g}"
            self.text(x0-10, y0+5, tag, 14, MUTED, anchor="end")
        for i, step in enumerate(steps):
            tx, ty = scale(i, low)
            self.text(tx, ty+26, f"{step/1000:.1f}", 14, MUTED, anchor="middle")
        return scale

    def series(self, scale, values, color, name, tags, *, dashed=False, width=4):
        pts = [scale(i, v) for i, v in enumerate(values)]
        self.line(pts, color, width, dashed, name)
        for (x, y), tip in zip(pts, tags, strict=True):
            hint = escape(f"{name} · {tip}")
            if dashed:
                mark = f'rect x="{x-5:.2f}" y="{y-5:.2f}" width="10" height="10"'
                self.out.append(f'<{mark} fill="#fff" stroke="{color}" stroke-width="2.5">'
                                f'<title>{hint}</title></rect>')
            else:
                self.out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5.2" fill="{color}" '
                                f'stroke="#fff" stroke-width="1.4"><title>{hint}</title></circle>')

    def finish(self, note, detail):
        self.line([(44, 911), (1396, 911)], GRID, 2)
        self.text(44, 945, note, 18, bold=True)
        self.text(44, 979, detail, 16, MUTED)
        return "\n".join([*self.out, "</g>", "</svg>", ""])


def make_chart(records, *, losses=False):
    detail, clocks, windows = records
    end = detail[-1]["total"]
    steps = list(range(2*STEP, end+1, STEP))
    fig = Figure(
        "How does loss change during continued training?" if losses else "When did the readers start to generalize?",
        "Training uses the answer and stop. Development loss uses the answer symbol alone. Each row has its own scale."
        if losses else "Each column follows one seed. The first reading is just before composition practice. Follow the same readers down to the unseen order.",
        f"{end:,} UPDATES   /   "+("LOSS" if losses else "ACCURACY"))
    if losses:
        fig.text(44, 196, "A    Training loss in nats", 23, bold=True)
        fig.key(473, 196, "Mean over each 3,072-update interval", PRACTICE_COLOR)
        fig.text(44, 571, "B    Development loss in nats", 23, bold=True)
        fig.key(531, 571, "Familiar orders", FRESH_COLOR)
        fig.key(830, 571, "Unseen B then A", ANSWER, True)
        upper = max(0.5, ceil(max(r["answer_stop_nats"] for r in windows)*2)/2)
        lower = max(2, 2*ceil(max(r["dev_symbol_nats"] for r in detail)/2))
    else:
        fig.text(44, 196, "A    Familiar orders", 23, bold=True)
        fig.key(418, 196, "Practice   /   2,304 requests", PRACTICE_COLOR, True)
        fig.key(833, 196, "Fresh   /   1,728 requests", FRESH_COLOR)
        fig.text(44, 571, "B    Unseen B then A", 23, bold=True)
        fig.key(418, 571, "Original   /   576 requests", ANSWER)
        fig.key(833, 571, "All six variants   /   576 groups", STRICT, True)
        upper = 1
        lower = 1 if any(r["family"] == "omitted" and r["exact"] > BA/2 for r in detail) else 0.5
    for j, (seed, clock) in enumerate(zip(SEEDS, clocks, strict=True)):
        left = 99 + 461*j
        familiar, omitted = [[d for d in detail if d["seed"] == seed and d["family"] == name]
                             for name in ("familiar", "omitted")]
        a = fig.axes(left, 281, 0, upper, steps, percent=not losses)
        b = fig.axes(left, 625, 0, lower, steps, percent=not losses)
        fig.text(left-1, 250, f"Seed {seed}", 21, bold=True)
        if losses:
            row = [d for d in windows if d["seed"] == seed]
            y = [d["answer_stop_nats"] for d in row]
            # First window ends one quarter of a boundary after the start.
            fig.series(lambda i,z: a((i+1)/4, z), y, PRACTICE_COLOR, "Training loss",
                       [f'{d["end"]:,} updates · {v:.5f}' for d,v in zip(row,y,strict=True)], width=3)
            fig.text(left+360, 250, f"Last window   {y[-1]:.3f}", 16, MUTED, anchor="end")
            for data, name, color in [(omitted, "B then A", ANSWER), (familiar, "Familiar", FRESH_COLOR)]:
                y = [d["dev_symbol_nats"] for d in data]
                fig.series(b, y, color, name,
                           [f"{s:,} updates · {v:.5f}" for s,v in zip(steps,y,strict=True)], dashed=color==ANSWER)
            note = f'Last reading    {familiar[-1]["dev_symbol_nats"]:.3f} familiar    /    {omitted[-1]["dev_symbol_nats"]:.3f} BA'
        else:
            label = status(clock)
            fig.text(left+360, 250, label, 16, MUTED, anchor="end", bold=True)
            for draw, group, k, den, name, color in [
                (a, familiar, "practice_familiar", PRACTICE, "Practice", PRACTICE_COLOR),
                (a, familiar, "exact", FRESH, "Fresh", FRESH_COLOR),
                (b, omitted, "exact", BA, "Original", ANSWER),
                (b, omitted, "strict", BA, "All six variants", STRICT),
            ]:
                labels = [f'{d["total"]:,} updates · {d[k]:,} of {den:,}' for d in group]
                fig.series(draw, [d[k]/den for d in group], color, name, labels,
                           dashed=color in (PRACTICE_COLOR, STRICT))
            note = f'BA    {omitted[-1]["exact"]}/576 exact    ·    {omitted[-1]["retained"]}/576 retained'
        fig.text(left+180, 882, note, 15, INK, anchor="middle", bold=True)
    if losses:
        return fig.finish("Horizontal axes show thousands of updates. Lower loss means more probability on the target.",
                          "The upper row excludes helper penalties. The lower row uses the same fresh development tables at every reading.")
    return fig.finish("Thousands of updates    •    Familiar proficiency requires 95% on practice and 90% on fresh requests twice in a row.",
                      "A strict BA group passes all six variants. Retention means the same group passed at both readings. Lines join observations.")
