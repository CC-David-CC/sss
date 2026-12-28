"""Early signs and later outcomes across the five matched practice histories."""

from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from pathlib import Path
from xml.sax.saxutils import escape

from .reader_substeps_order_windows import (
    FOLDER, PANELS, PHASES, PLAN, READINGS, SKILLS, build, encode, grid, histories, relation, require,
)


SIGNALS = ("answer", "helper", "first", "second", "earlier")
LABELS = ("Loss", "Helper", "Row 1", "Row 2", "Score")
OUTCOMES = ("original", "strict")
KEY = {
    "agrees": ("#d7f2e8", "#00553f", "Agrees"),
    "disagrees": ("#fce1d8", "#862c14", "Disagrees"),
    "predictor_tie": ("#eff1f6", "#4d526a", "Early tie"),
    "outcome_tie": ("#fff0c1", "#634900", "Late tie"),
    "both_tie": ("#e5e4fa", "#46388a", "Tied twice"),
}


def matrices(data, panel, measure):
    require(panel in PANELS and measure in OUTCOMES, "Unknown panel or metric")
    parents = [(i, s) for i, s, p in grid() if not p]
    order = [(i, s, a, b) for a, b in PHASES for i, s in parents]
    result = {}
    for row in data["directions"]:
        if row["panel"] != panel or row["measure"] != measure:
            continue
        key = tuple(row[k] for k in ("init", "stream", "a", "b"))
        at = key, row["skill"]
        name, vote, delta = row["predictor"], row["predicted"], row["final_gap"]
        observed = int(delta > 0)-int(delta < 0)
        require(key in order and name in SIGNALS and row["skill"] in SKILLS
                and observed == row["observed"] and row["verdict"] == relation(vote, observed),
                "Unmatched phase or direction")
        item = result.setdefault(at, [row["earlier_gap"], delta, {}])
        require(item[:2] == [row["earlier_gap"], delta] and name not in item[2],
                "Inconsistent or repeated comparison")
        item[2][name] = (key[3] if vote > 0 else key[2] if vote < 0 else "=", row["verdict"])
    require(len(result) == 30 and all(len(v[2]) == 5 for v in result.values()), "Missing comparison")
    return order, result


def chart(data, panel, measure):
    order, scores = matrices(data, panel, measure)
    colors = "#102d42", "#445e73", "#f0f5f7"
    ink, slate, pale = colors
    title = f"Which practice order would the early signal pick?"
    art = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1480" height="1190" '
        'viewBox="0 0 1480 1190" role="img" aria-labelledby="title desc">',
        f'<title id="title">{title} {panel.capitalize()} {measure} groups</title>',
        '<desc id="desc">The numbers in colored cells show which rotation would win based on '
        'one early signal. Each row compares only two rotations of the same batches. The earlier '
        'score gap and later score gap give the change in correct groups for the second phase '
        'minus the first. The last five comparisons are additional checks.</desc>',
        '<g font-family="DejaVu Sans,sans-serif">',
    ]

    def box(x, y, w, h, fill):
        art.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    def label(x, y, v, size=16, color=ink, bold=400, anchor="start"):
        art.append(f'<text x="{x}" y="{y}" fill="{color}" font-weight="{bold}" '
                   f'font-size="{size}" text-anchor="{anchor}">{escape(str(v))}</text>')

    def middle(x, y, v, size=16, color=ink, bold=400):
        label(x, y, v, size, color, bold, "middle")

    def gap(v):
        return f"{v:+,}".replace("-", "−") if v else "0"

    def ratio(v):
        wins = sum(x == "agrees" for x in v)
        losses = sum(x == "disagrees" for x in v)
        return f"{wins}/{losses}/{len(v)-wins-losses}"

    box(0, 0, 1480, 1190, "#ffffff")
    suffix = "complete original answers" if measure == "original" else "strict groups passing all six views"
    label(32, 48, title, 32, ink, 700)
    label(32, 84, f"{panel.capitalize()} panel   /   {suffix}   /   30M packet model", 20, slate, 600)
    label(32, 122, "Read each pair left to right. Positive gaps favor the second phase. Each colored cell names the predicted winner.", 18)
    for k, (fill, color, name) in enumerate(KEY.values()):
        box(32+211*k, 144, 29, 20, fill)
        label(72+211*k, 161, name, 17, color, 600)
    label(1114, 161, "=   No early preference", 16, slate)
    box(24, 190, 1432, 89, pale)
    label(38, 219, "Practice history", 19, ink, 700)
    for x, name in ((72, "Init"), (164, "Stream"), (262, "Pair")):
        middle(x, 260, name, 16, slate, 600)
    for col, (skill, count) in enumerate(SKILLS.items()):
        x = 328+567*col
        name = "Practiced orders" if skill == "familiar" else "Unpracticed order BA"
        label(x, 219, f"{name}   /   {count:,} groups", 19, ink, 700)
        for j, head in enumerate(("Early", "Late")):
            middle(x+42+j*84, 260, head, 16, slate, 600)
        for j, head in enumerate(LABELS):
            middle(x+213+j*74, 260, head, 16, slate, 600)
    for i, row in enumerate(order):
        init, stream, a, b = row
        y = 284+i*40
        box(24, y, 1432, 38, "#f8fafb" if i % 2 else "#ffffff")
        if i in (5, 10):
            box(24, y-2, 1432, 2, "#576f80" if i == 10 else "#c4d2da")
        for x, n in ((72, init), (164, stream), (262, f"{a} → {b}")):
            middle(x, y+26, n, 17, ink, 500)
        for col, skill in enumerate(SKILLS):
            x = 328+567*col
            early, late, items = scores[row, skill]
            middle(x+42, y+26, gap(early), 17, slate)
            middle(x+126, y+26, gap(late), 17, ink, 700)
            for j, name in enumerate(SIGNALS):
                winner, verdict = items[name]
                fill, text, _ = KEY[verdict]
                pos = x+213+74*j
                box(pos-34, y+3, 68, 33, fill)
                middle(pos, y+26, winner, 18, text, 700)
    box(24, 891, 1432, 88, pale)
    for i, (name, rows) in enumerate((("10 main pairs", order[:10]), ("5 additional pairs", order[10:]))):
        y = 925+36*i
        label(39, y, name, 17, ink, 600)
        for col, skill in enumerate(SKILLS):
            x = 328+567*col
            for j, signal in enumerate(SIGNALS):
                values = [scores[r, skill][2][signal][1] for r in rows]
                middle(x+213+74*j, y, ratio(values), 15, ink, 600)
    label(32, 1014, "Totals give agreement / disagreement / ties. Pairs share training histories.", 18, ink, 600)
    label(32, 1048, "Early and Late give gaps in correct groups at 36,864 and 49,152 updates. Score picks the phase with more early successes.", 17)
    label(32, 1080, "Loss, Helper, Row 1 and Row 2 each favor the lower training loss in the 3,072 updates ending at 36,864.", 17)
    label(32, 1112, "Loss includes answer and stop. Row 1 and Row 2 measure location loss. The same four training signals apply to both tasks.", 17)
    label(32, 1144, "Phases 0, 1 and 2 rotate whole minibatches by zero, one third and two thirds within each matched window.", 17, slate)
    return ("\n".join(art+["</g>", "</svg>"])+"\n").encode()


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=FOLDER)
    p.add_argument("--write", action="store_true", help="Create each figure once, after verifying the tables")
    args = p.parse_args()
    require(sha256((FOLDER/"PLAN.md").read_bytes()).hexdigest() == PLAN, "Changed comparison")
    runs, _ = histories(READINGS[-1])
    data = build(runs)
    for name, rows in data.items():
        require((args.out/(name+".csv")).read_bytes() == encode(rows).encode(), "Different table")
    for panel, measure in product(PANELS, OUTCOMES):
        raw = chart(data, panel, measure)
        dest = args.out/f"{panel}-{measure}.svg"
        if args.write:
            with dest.open("xb") as out:
                out.write(raw)
        require(raw == dest.read_bytes(), "Different figure")
        print(dest.name, len(raw), sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
