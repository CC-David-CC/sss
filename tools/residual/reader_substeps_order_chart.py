"""Compare answers kept and lost to the same reordering within each reader."""

import argparse

from .reader_ba_views import within
from .reader_substeps_control_pairs import ARCHES, CONTROLS, SEEDS, align
from .reader_substeps_trajectories import cohort, require

PANELS = (("practice", 2304, "#00665b"), ("fresh", 1728, "#425792"))
LOSS = "#df8531"


def count(cell, n):
    require(cell["membership"]["n"] == n, "Wrong denominator")
    original, _, _, both, _, _ = within(cell["stages"][-1], n)
    return both, original-both


def draw(runs, schedule):
    align(runs, schedule, 36864)
    output = ['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="734" viewBox="0 0 1320 734" '
              'role="img" aria-labelledby="title desc">',
              '<title id="title">Which correct answers survived reordering?</title>',
              '<desc id="desc">Six readers. Each bar shows the fraction of familiar originals answered correctly. '
              'Orange marks correct answers that failed after reordering.</desc>',
              '<rect width="100%" height="100%" fill="#fffdf9"/>',
              '<g font-family="DejaVu Sans, sans-serif" fill="#182f40">']

    def label(x, y, value, size=14, weight=400, anchor="start"):
        output.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                      f'text-anchor="{anchor}">{value}</text>')

    label(34, 42, "Which correct answers survived reordering?", 29, 700)
    label(34, 76, f"{schedule.title()} practice   /   Familiar programs AA, AB and BB   /   Answer and stop required", 17)
    for x, color, key in ((34, PANELS[0][2], "Practice kept   /   2,304"),
                          (317, PANELS[1][2], "Fresh kept   /   1,728"), (588, LOSS, "Lost to reordering")):
        output.append(f'<rect x="{x}" y="98" width="19" height="14" fill="{color}"/>')
        label(x+28, 111, key, 16, 700)
    label(1286, 111, "Counts show kept / original correct", 16, anchor="end")

    for i, arch in enumerate(ARCHES):
        for j, seed in enumerate(SEEDS):
            x, y = 34+430*j, 157+267*i
            label(x, y, f"{arch.title()}   /   {seed}", 18, 700)
            label(x, y+28, "Updates", 13)
            label(x+391, y+28, "Counts", 13, anchor="end")
            for tick in range(3):
                axis = x+82+tick*98
                label(axis, y+28, f"{50*tick}%", 13, anchor="middle")
                output.append(f'<path d="M{axis} {y+35}v176" stroke="#c3d0d4" stroke-dasharray="3 3"/>')
            for k, block in enumerate(runs[arch][seed]):
                row = block["rows"][-1]
                base = y+42+60*k
                label(x, base+23, f'{row["step"]:,}')
                for p, (name, n, color) in enumerate(PANELS):
                    cell = row["scores"][name]["native"]["cells"]["familiar"]
                    kept, lost = count(cell, n)
                    left, top = x+82, base+20*p
                    for value, fill, kind in ((kept, color, "kept"), (lost, LOSS, "lost")):
                        width = 196*value/n
                        output.append(f'<rect x="{left:.2f}" y="{top}" width="{width:.2f}" height="15" '
                                      f'fill="{fill}"><title>{arch} {seed}, {row["step"]:,} updates, '
                                      f'{name} {kind} {value:,}/{n:,}</title></rect>')
                        left += width
                    label(x+391, top+13, f"{kept:,} / {kept+lost:,}", 14, anchor="end")

    label(34, 688, "Within each pair, practice is above fresh. Bar length shows the percentage correct before reordering.", 16)
    label(34, 714, "Kept means correct on both orders at one reading. Retention across training updates is measured separately.", 16)
    return "\n".join(output+["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("schedule", choices=CONTROLS)
    schedule = parser.parse_args().schedule
    print(draw({arch: cohort(arch, schedule, 36864) for arch in ARCHES}, schedule), end="")
