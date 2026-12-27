"""Render a counterfactual memory comparison. Keep matched and reference panels separate."""

from xml.sax.saxutils import escape

from .memory_link import validate
from .memory_plot import INK, MODES, SLATE
from .memory_six import READERS

FIELDS = (("follow", "Text"), ("follow_actor", "Actor"),
          ("grandparent", "Parent ID"), ("follow_parent", "Joined text"))
PALETTE = ("#006c69", "#a85400", "#5441a0", "#dae3eb")


def categories(r):
    correct = r["moved_exact"]
    text = r["moved_text"] if r["skill"] != "follow" else 0
    return correct, text, r["moved_id"]-correct-text, r["n"]-r["moved_id"]


def render(records, baseline):
    """Each colored length counts worlds, without implying alignment by horizontal position."""
    groups = validate(records, baseline)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="894" '
           'viewBox="0 0 1240 894" role="img">',
           '<title>Which field does the reader fetch when the record number changes?</title>',
           '<desc>Eight worlds per question. A bar counts whether the second call uses both the original '
           'and the renamed record number. The table covers the original 32 new combinations.</desc>',
           '<rect width="1240" height="894" fill="#fafcfd"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=16, color=INK, bold=False, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def rect(x, y, w, h, color):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    text(28, 42, "Does the second call follow the record and the question?", 28, bold=True)
    text(28, 76, "Each question uses the same event. Give the correct first result, then change its ID and ask again.", 18)
    text(28, 104, "Counts out of eight worlds. The first three colors require the right ID on both attempts.", 16, SLATE)
    for j, (x, label) in enumerate([(28, "Right operation twice"), (289, "Text twice in error"),
                                    (546, "Other field error"), (799, "Missed an ID or made no valid call")]):
        rect(x, 127, 18, 18, PALETTE[j])
        text(x+26, 142, label, bold=True)

    def headings(y):
        text(28, y, "Format", 16, SLATE, True)
        text(164, y, "Reader", 16, SLATE, True)

    def mark(i, y, key):
        if i % 2 == 0:
            rect(18, y-22, 1204, 36, "#eaf1f5")
            text(28, y+1, MODES[key[0]], bold=True)
        text(164, y+1, READERS[key[1]], bold=True)

    headings(190)
    for j, (_, title) in enumerate(FIELDS):
        text(388+236*j, 190, title, 17, INK, True, "middle")
    for i, (key, rows) in enumerate(groups.items()):
        y = 227+44*i
        mark(i, y, key)
        for j, (skill, _) in enumerate(FIELDS):
            counts = categories(rows["matched", skill, 2])
            x = 280+236*j
            for k, n in enumerate(counts):
                if n:
                    rect(x, y-18, 27*n, 26, PALETTE[k])
                    text(x+13.5*n, y+1, n, 16, "#ffffff" if k < 3 else INK, True, "middle")
                    x += 27*n
    text(28, 501, "How much can each reader do with help?", 24, bold=True)
    text(28, 530, "Original 32 new combinations. Separate measurements on the same checkpoints. Do not add these to the bars.", 16, SLATE)
    headings(573)
    for j, label in enumerate(("First call alone", "All calls¹", "Given results¹", "Free path²")):
        text(388+236*j, 573, label, 16, INK, True, "middle")
    for i, (key, rows) in enumerate(groups.items()):
        y = 607+39*i
        mark(i, y, key)
        scores = baseline[key][125000]
        first = sum(r["first"] for (panel, *_), r in rows.items() if panel == "composition")
        values = [first, *(int(scores[k]) for k in ("ops_all_calls", "ops_given_results", "new_ops_live"))]
        for j, value in enumerate(values):
            text(388+236*j, y+1, value, 18, INK, True, "middle")
    text(28, 849, "¹ Score commands or answer and stop with correct previous tokens. The first call alone is generated from the question.", 15)
    text(28, 875, "² A free path needs the required calls, correct answer and stop with no help. One training seed across all six runs.", 15, SLATE)
    return "\n".join([*out, "</g></svg>"])+"\n"


def main():
    import argparse
    import json
    from .memory_six import DATA, load

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the published chart")
    args = parser.parse_args()
    chart = render(json.loads((DATA/"link1m.json").read_bytes()), load())
    if args.check:
        if (DATA/"link1m.svg").read_bytes() != chart.encode():
            raise SystemExit("Different matched-field chart")
        print("Matched-field chart reproduced")
    else:
        print(chart, end="")


if __name__ == "__main__":
    main()
