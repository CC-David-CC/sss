"""Draw time-aligned counts at the actual 384-update readings."""

from math import ceil

from .reader_learning_chart import (
    ANSWER, FRESH_COLOR, GRID, INK, MUTED, PRACTICE_COLOR, STRICT, Figure,
)
from .reader_learning_windows import FRESH, PRACTICE
from .reader_substeps_zoom import PROGRAMS, STEPS

WIDTH, HEIGHT = 360, 196
RULE_COLORS = (FRESH_COLOR, STRICT, PRACTICE_COLOR, ANSWER)


def axes(fig, x, y, low, high, percent=False):
    def scale(i, v):
        return x+WIDTH*i/(len(STEPS)-1), y+HEIGHT*(high-v)/(high-low)

    for tick in (high, (high+low)/2, low):
        a, b = scale(0, tick)
        fig.line([(a, b), (a+WIDTH, b)], GRID if tick else MUTED, 1.5)
        label = f"{tick:.0%}" if percent else f"{tick:g}"
        fig.text(a-9, b+5, label, 14, MUTED, anchor="end")
    for i in range(0, len(STEPS), 8):
        a, b = scale(i, low)
        fig.line([(a, b), (a, b-HEIGHT)], GRID, 1)
        fig.text(a, b+24, f"{STEPS[i]:,}", 14, MUTED, anchor="middle")
    return scale


def trace(fig, scale, items, label, color, n=None, *, dashed=False):
    values = []
    for j, value in enumerate(items):
        if value is None:
            continue
        x, y = scale(j, value/n if n else value)
        title = f"{label}, update {STEPS[j]:,}, "
        title += f"{value:,} of {n:,}" if n else f"{value:.5f} nats"
        values.append((x, y, title))
    fig.line([(x, y) for x, y, _ in values], color, 3.3, dashed, label)
    for x, y, title in values:
        radius = 3.4 if dashed else 2.2
        fill = "#fff" if dashed else color
        fig.out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" stroke="{color}" '
                       f'stroke-width="1.6" fill="{fill}"><title>{title}</title></circle>')


def churn(fig, scale, records):
    for j, r in enumerate(records[1:], 1):
        x, y0 = scale(j, 0)
        for key, sign, color in (("gained", 1, FRESH_COLOR), ("lost", -1, ANSWER)):
            value = r[key]
            _, y = scale(j, sign*value)
            fig.out.append(f'<rect x="{x-4:.2f}" y="{min(y, y0):.2f}" width="8" height="{abs(y-y0):.2f}" '
                           f'fill="{color}"><title>{value:,} {key} by {STEPS[j]:,}</title></rect>')


def chart(verified, kind):
    titles = {
        "learning": "When did practice carry over to fresh tables?",
        "orders": "Which instructions carried over?",
        "loss": "How did the loss change as training continued?",
        "rows": "Did the reader locate both rows and answer correctly?",
    }
    subtitle = {
        "learning": "Both lines require a correct value and stop on familiar instructions. The bars follow individual fresh answers.",
        "orders": "Each line follows 576 fresh questions on the same instruction. Only BA was withheld from practice.",
        "loss": "Loss in nats. Training averages two positions over 384 updates. The lower panels score the first answer symbol at each reading.",
        "rows": "Each column follows 1,728 fresh questions. A location counts when the correct row receives the highest weight.",
    }
    fig = Figure(titles[kind], subtitle[kind], "61,440 TO 73,728 UPDATES")
    all_rows = [r for run in verified.values() for r in run["counts"]]
    perc = (0, 1, True)
    ticks = [perc, perc]
    if kind == "learning":
        cap = max(r[k] or 0 for r in all_rows for k in ("gained", "lost"))
        lim = max(10, 10*ceil(cap/10))
        ticks[1] = (-lim, lim, False)
        fig.text(44, 194, "A    Correct answers", 23, bold=True)
        fig.key(421, 194, "Practice tables  /  2,304", PRACTICE_COLOR, True)
        fig.key(822, 194, "Fresh tables  /  1,728", FRESH_COLOR)
        fig.text(44, 562, "B    Changed answers", 23, bold=True)
        fig.key(421, 562, "Newly correct", FRESH_COLOR)
        fig.key(822, 562, "Newly wrong", ANSWER)
    elif kind == "orders":
        fig.text(44, 194, "A    Original request", 23, bold=True)
        fig.text(44, 562, "B    Original plus both edits", 23, bold=True)
        for i, code in enumerate(PROGRAMS):
            for y in (194, 562):
                fig.key(518+195*i, y, code, RULE_COLORS[i], i == 3)
    elif kind == "rows":
        fig.text(44, 194, "A    Row locations", 23, bold=True)
        fig.key(421, 194, "First row", PRACTICE_COLOR, True)
        fig.key(690, 194, "Second row", STRICT)
        fig.key(967, 194, "Both rows", FRESH_COLOR)
        fig.text(44, 562, "B    Stopped answers", 23, bold=True)
        fig.key(421, 562, "Correct answer", PRACTICE_COLOR, True)
        fig.key(786, 562, "Both rows and correct answer", FRESH_COLOR)
    else:
        def limit(keys):
            largest = max(r[k] or 0 for r in all_rows for k in keys)
            return max(0.1, ceil(10*largest)/10)
        ticks = [(0, limit(["train_two_positions"]), False),
                 (0, limit(["fresh_symbol_loss", "practice_symbol_loss"]), False)]
        fig.text(44, 194, "A    Training loss", 23, bold=True)
        fig.key(421, 194, "Mean for answer and stop", STRICT)
        fig.text(44, 562, "B    Symbol loss", 23, bold=True)
        fig.key(421, 562, "Practice tables", PRACTICE_COLOR, True)
        fig.key(822, 562, "Fresh tables", FRESH_COLOR)
    for col, (seed, v) in enumerate(verified.items()):
        x = 101+462*col
        for y in (245, 612):
            fig.text(x-1, y, f"Seed {seed}", 20, bold=True)
        a, b = axes(fig, x, 274, *ticks[0]), axes(fig, x, 642, *ticks[1])

        def series(ax, key, label, color, n=None, dashed=False):
            trace(fig, ax, [r[key] for r in v["counts"]], label, color, n, dashed=dashed)

        if kind == "learning":
            series(a, "practice", "Practice", PRACTICE_COLOR, PRACTICE, True)
            series(a, "fresh", "Fresh", FRESH_COLOR, FRESH)
            churn(fig, b, v["counts"])
        elif kind == "orders":
            for i, code in enumerate(PROGRAMS):
                for ax, key in ((a, "exact"), (b, "same")):
                    values = [r["fresh"][code][key]["now"] for r in v["orders"]]
                    trace(fig, ax, values, code+" "+key, RULE_COLORS[i], 576, dashed=i == 3)
        elif kind == "rows":
            series(a, "first", "First row", PRACTICE_COLOR, FRESH, True)
            series(a, "second", "Second row", STRICT, FRESH)
            series(a, "both", "Both rows", FRESH_COLOR, FRESH)
            series(b, "fresh", "Correct answer", PRACTICE_COLOR, FRESH, True)
            series(b, "joint", "Both rows and answer", FRESH_COLOR, FRESH)
        else:
            series(a, "train_two_positions", "Training", STRICT)
            series(b, "practice_symbol_loss", "Practice symbol", PRACTICE_COLOR, dashed=True)
            series(b, "fresh_symbol_loss", "Fresh symbol", FRESH_COLOR)
    note = {
        "learning": "Bars count switches on the same questions. A gain and a loss can cancel in the accuracy curve.",
        "orders": "Both edits keep the operation order fixed. One changes the starting key. The other reorders the rows.",
        "loss": "The two rows have different scales. The panels use the familiar instructions AA, AB and BB.",
        "rows": "Location and answer can agree without establishing that the answer depended causally on both locations.",
    }
    return fig.finish(note[kind], "Horizontal axis in optimizer updates. "
                      "Each seed has 33 readings spaced 384 updates apart. Lines can coincide. Development data only.")
