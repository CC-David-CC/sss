"""A direct count comparison for the two-step reader replay."""

from xml.sax.saxutils import escape
from .position_replay_report import N, PANELS, SEEDS, SETTINGS, STEPS


ROWS = (
    ("native", "Learned attention"),
    ("first", "Point at first only"),
    ("second", "Point at second only"),
    ("both", "Point at both in order"),
    ("reverse", "Point in reverse"),
    ("equal", "Weight both equally"),
    ("both_shift", "Both, shift returned key"),
    ("supplied", "Supply all commands"),
)


def chart(cells):
    """One cell per reading, controller and intervention. Wider bars mean more successes."""
    if {r[0] for r in ROWS[:-1]} != set(SETTINGS):
        raise ValueError("Chart settings changed")
    ink, grey, blue, green = "#122c3c", "#465e70", "#21689e", "#00715c"
    width, height = 1500, 1246
    art = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Two-step replay on the omitted B then A program</title>',
        '<desc id="desc">Each row compares the number of fully correct paths and the subset '
        'also passing the stricter controls. The two development panels use different tables. '
        'The supplied caller is independent of controller training and repeats in both columns.</desc>',
        '<g font-family="DejaVu Sans, sans-serif">',
    ]

    def box(x, y, w, h, color):
        art.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def text(x, y, value, size=16, color=ink, weight=400, align="start"):
        art.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{align}" '
                   f'font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>')

    box(0, 0, width, height, "#ffffff")
    text(36, 50, "Can the reader use both instructions?", 32, ink, 700)
    text(36, 85, "B then A was absent from practice. Each cell counts 576 starts across 48 tables.", 19, grey)
    for x, c, label in ((36, blue, "Original path correct"), (368, green, "Also passes all controls")):
        box(x, 112, 31, 10, c)
        text(x+41, 123, label, 17, c, 700)
    text(823, 123, "Numbers and bars use the same order and scale.", 17, grey)
    for panel_no, panel in enumerate(PANELS):
        y = 153+panel_no*488
        box(24, y, 1452, 69, "#eaf1f5")
        text(40, y+39, panel.capitalize()+" panel", 22, ink, 700)
        for r, (mode, title) in enumerate(ROWS):
            top = y+70+49*r
            fill = "#e5f5ee" if mode == "both" else ("#f4f7fa" if r % 2 else "#ffffff")
            box(24, top, 1452, 48, fill)
            text(40, top+29, title, 17, ink, 700 if mode in ("both", "native") else 400)
        for i, seed in enumerate(SEEDS):
            left = 298+394*i
            text(left+187, y+25, f"Reader {seed}", 18, ink, 700, "middle")
            box(left-12, y, 1, 461, "#c8d6de")
            rec = cells[seed, panel]
            for j, step in enumerate(STEPS):
                x = left+194*j
                text(x+88, y+52, f"{step:,} updates", 15, grey, 400, "middle")
                row = rec["checkpoints"][str(step)]
                for r, (mode, label) in enumerate(ROWS):
                    a = (rec["supplied"] if mode == "supplied" else row[mode])["orders"]["BA"]
                    for m, (k, c) in enumerate((("original", blue), ("strict", green))):
                        top = y+80+49*r+18*m
                        value = a[k]
                        box(x, top, 125, 9, "#dae4e9")
                        if value:
                            box(x, top, f"{125*value/N:.3f}", 9, c)
                        text(x+168, top+10, value, 15, c, 700, "end")
    text(36, 1149, "The last row gives the reader each command directly. It repeats as a reference.", 17, ink)
    text(36, 1180, "The shifted key control sends the next symbol in a cycle of 12 after the first read.", 17, ink)
    text(36, 1211, "These are recorded reads with frozen weights. Pointing is an intervention during evaluation.", 17, grey)
    return ("\n".join(art+["</g>", "</svg>"])+"\n").encode()
