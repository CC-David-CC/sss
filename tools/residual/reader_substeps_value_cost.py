"""Show the cost of retaining a single read under each initial curriculum."""

from .reader_substeps import SIZES, STEPS, require
from .reader_substeps_curricula import ARCHES, SEEDS, cohort, table
from .reader_substeps_summary import milestones, read
from .reader_substeps_trajectories import linked

ARMS = ("staged", "direct", "interleaved")


def curves():
    series = {}
    for arch in ARCHES:
        cohorts = {arm: cohort(arch, arm, STEPS[-1]) for arm in ARMS}
        for seed in SEEDS:
            for arm in ARMS:
                block, = cohorts[arm][seed]
                linked(cohorts["staged"][seed][0], block)
                series[arch, seed, arm] = block["rows"]
    return series


def points(rows):
    """No retention reading exists at step zero."""
    require(tuple(row["step"] for row in rows) == STEPS, "Incomplete curve")
    result = []
    for a, b in zip(rows, rows[1:]):
        ca, cb = (read(row, "fresh") for row in (a, b))
        kept = cb["change"]["retained"]
        require(0 <= a["train_s"] < b["train_s"] <= b["elapsed"]
                and 0 <= kept <= min(ca["membership"]["strict"], cb["membership"]["strict"])
                and ca["membership"]["n"] == cb["membership"]["n"] == SIZES["fresh"],
                "Bad retained curve")
        result.append((b["train_s"], kept))
    return result


def report(series):
    rows = []
    for arch in ARCHES:
        for seed in SEEDS:
            for arm in ARMS:
                data = series[arch, seed, arm]
                t, kept = points(data)[-1]
                marks = milestones(data)
                practice, replay, fresh = (read(data[-1], panel) for panel in ("practice", "validation", "fresh"))
                rows.append((seed, arch, arm, marks["fit"] or "—", marks["retained"] or "—",
                             practice["stages"][-1]["exact"], fresh["stages"][-1]["exact"],
                             replay["change"]["retained"], fresh["membership"]["strict"], kept,
                             fresh["change"]["lost"], fresh["change"]["gained"],
                             f"{t:.2f}", f"{kept/t:.3f}"))
    return table("Seed|Reader|Arm|Fit|Gate|Practice|Fresh|Replay kept|Strict|Kept|Lost|New|Train s|Kept/s",
                 rows)


def chart(series):
    """Shared training-time scale across all six panels. Each dot is a measured pair."""
    width = 1250
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="690" viewBox="0 0 {width} 690"'
           ' role="img" aria-labelledby="title desc">',
           '<title id="title">Which single reads stayed correct?</title>',
           '<desc id="desc">Six matched readers, three curricula. Each point counts strict value groups '
           'correct at two consecutive readings, by cumulative training seconds.</desc>',
           '<rect width="100%" height="100%" fill="#fffdf9"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#183246">']

    def label(x, y, text, size=14, anchor="start", weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{weight}">{text}</text>')

    colors = ("#00665f", "#b4450b", "#5631a3")
    dashes = ("none", "9 4", "3 3")

    def draw(coords, i):
        path = " ".join(f"{x:.2f},{y:.2f}" for x, y in coords)
        out.append(f'<polyline points="{path}" stroke="{colors[i]}" stroke-dasharray="{dashes[i]}" '
                   'stroke-width="2.6" fill="none"/>')
        for x, y in coords:
            radius = (6, 4, 2.5)[i]
            out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{colors[i]}"/>')

    label(36, 42, "Which single reads stayed correct?", 28, weight=700)
    label(36, 75, "Strict on all five views at two adjacent readings   /   1,152 fresh value groups   /   12,288 updates", 16)
    for i, (x, name) in enumerate(zip((42, 400, 765), ("Isolated values", "Direct composition", "Interleaved tasks"))):
        draw([(x, 108), (x+42, 108)], i)
        label(x+59, 113, name, 16, weight=700)
    for j, arch in enumerate(ARCHES):
        top = 180+244*j
        for col, seed in enumerate(SEEDS):
            x = 83+402*col
            label(x, top-20, f"{arch.title()}   /   {seed}", 17, weight=700)
            for pct in (0, 25, 50, 75, 100):
                y = top+164-1.64*pct
                out.append(f'<path d="M{x} {y:.1f}h310" stroke="#cbd8dd"/>')
                label(x-12, y+5, f"{pct}%", 13, "end")
            for t in range(0, 301, 50):
                label(x+310*t//300, top+188, t, 13, "middle")
            for i, arm in enumerate(ARMS):
                values = points(series[arch, seed, arm])
                require(values[-1][0] <= 300, "Training time outside plot")
                draw([(x+310*s/300, top+164*(1-n/SIZES["fresh"])) for s, n in values], i)
    label(36, 658, "Cumulative training seconds   /   Probe intervals vary   /   Coincident zero curves overlap", 16)
    return "\n".join(out+["</g>", "</svg>", ""])


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--svg", action="store_true")
    svg = p.parse_args().svg
    data = curves()
    print(chart(data) if svg else report(data), end="" if svg else "\n")
