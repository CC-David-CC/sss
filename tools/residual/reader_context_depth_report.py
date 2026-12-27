"""Audit completed 30M trajectories. Paired estimates require the same seeds."""

from functools import lru_cache
from html import escape
import json
from math import isclose
from pathlib import Path
import re
from statistics import mean

from sss.records import digest
from sss.suites.ascii_school.reader_context_depth import (
    CELLS, END, PREFIX_STEPS, SAVES, SEEDS, STEPS, schedule,
)
from .reader_context_report import BANK, check, finite, reconcile

CENSUS = "15cb5647974820462430a54f697e9c9b1122cacb7bfe59c5c0529d784a34a902"
EXTRA = "fab37367a241228180a064e10a45de95d0457b018d2c42200eabbaccf5dc1003"
COUNTS = "key relation row exact symbol stop row_and_exact top_ties".split()
CONFIDENCE = "row_mass truth_mass symbol_nll".split()
TRAIN = "answer_loss hint_loss route_loss grad_norm objective".split()
EXTRAS = (2, 4, 5, 6)
TOP = "design parameters rows checkpoint resumed_at last_invocation_s max_rss_KiB"
PLAN = "schema seed cell horizon order inputs census extra mini hardware torch cuda"
BASE = "step practice fresh train_s eval_s model peak_allocated_B peak_reserved_B"


@lru_cache(maxsize=6)
def order_pin(seed, layout):
    return digest(schedule(seed, layout+"-single"))


def hash_ok(pin):
    return isinstance(pin, str) and bool(re.fullmatch("[a-f0-9]{64}", pin))


def population(data, total, previous):
    keys = set(COUNTS+CONFIDENCE+["count", "distinct"])
    if previous:
        keys.update(("location", "answers"))
    check(set(data) == keys and data["count"] == total and
          all(type(data[k]) is int and 0 <= data[k] <= total for k in COUNTS) and
          type(data["distinct"]) is int and 1 <= data["distinct"] <= 32 and
          all(finite(data[k]) for k in CONFIDENCE) and
          max(data["truth_mass"], data["row_mass"]) <= 1.000001,
          "Invalid counts or probability")
    for a, b, both in (("key", "relation", "row"), ("symbol", "stop", "exact"),
                       ("row", "exact", "row_and_exact")):
        check(data[a]+data[b]-total <= data[both] <= min(data[a], data[b]),
              "Inconsistent joint count")
    if previous:
        for k, metric in (("location", "row"), ("answers", "exact")):
            pairs = data[k]
            check(set(pairs) == {"lost", "gained", "kept", "neither"} and
                  all(type(x) is int and x >= 0 for x in pairs.values()) and
                  sum(pairs.values()) == total and
                  pairs["kept"]+pairs["lost"] == previous[metric] and
                  pairs["kept"]+pairs["gained"] == data[metric],
                  "Inconsistent retention counts")


def validate(run):
    check(set(run) == set(TOP.split()) and set(run["design"]) == set(PLAN.split()),
          "Unexpected columns")
    spec = run["design"]
    seed, cell = spec["seed"], spec["cell"]
    check(spec["schema"] == "sss.reader-context-depth.v1" and spec["mini"] is False
          and spec["horizon"] == END and run["parameters"] == 30451712
          and seed in SEEDS and cell in CELLS and hash_ok(run["checkpoint"])
          and run["resumed_at"] in (None, *SAVES[:-1]), "Wrong run or checkpoint")
    validate_observations(run, cell.split("-")[0])
    return seed, cell


def validate_observations(run, layout, extra_observations=()):
    """Check shared banks, clocks and counters after verifying the study identity."""
    rows, spec = run["rows"], run["design"]
    seed = spec["seed"]
    check(all(re.fullmatch(r"[A-Za-z0-9_ .()+-]{1,96}", spec[k])
              for k in ("hardware", "torch", "cuda")), "Unsupported runtime")
    check(spec["order"] == order_pin(seed, layout) and spec["census"] == CENSUS
          and digest(spec["inputs"]) == BANK and digest(spec["extra"]) == EXTRA,
          "Different schedule or development data")
    check(tuple(r["step"] for r in rows) == STEPS, "Incomplete training")
    prev = None
    for row in rows:
        fields = set(BASE.split())
        step = row["step"]
        if step:
            fields.update(TRAIN)
        if step in PREFIX_STEPS:
            fields.update(("probes", "pairs", *extra_observations))
            reconcile(row, True, EXTRAS if step == END else ())
        check(set(row) == fields and hash_ok(row["model"]) and
              0 < row["peak_allocated_B"] <= row["peak_reserved_B"] and
              finite(row["eval_s"]) and finite(row["train_s"]), "Malformed reading")
        for k, n in (("practice", 1536), ("fresh", 1152)):
            population(row[k], n, prev[k] if prev else None)
        if prev:
            check(all(finite(row[k]) for k in TRAIN)
                  and isclose(row["objective"], row["answer_loss"]+.25*(
                      row["hint_loss"]+row["route_loss"]), rel_tol=3.e-6)
                  and row["train_s"] > prev["train_s"] and row["eval_s"] > prev["eval_s"]
                  and row["model"] != prev["model"], "Step, time or loss mismatch")
        else:
            check(row["train_s"] == 0, "Initial step has training time")
        prev = row
    check(finite(run["last_invocation_s"]) and run["last_invocation_s"] > 0
          and 0 < run["max_rss_KiB"] < 2**35, "Invalid resource reading")


def collect(runs):
    grid, starts, runtime = {}, {}, set()
    for r in runs:
        seed, cell = validate(r)
        check((seed, cell) not in grid, "Duplicate trajectory")
        start = r["rows"][0]["model"]
        check(starts.setdefault(seed, start) == start, "Different starting weights")
        runtime.add(tuple(r["design"][k] for k in ("hardware", "torch", "cuda")))
        grid[seed, cell] = r
    check(len(runtime) == 1, "Require a single hardware and runtime cohort")
    check(len(starts) == len(set(starts.values())), "Shared initial weights across seeds")
    return grid


def crossing(rows, metric, repeat=False):
    n = 2 if repeat else 1
    for i in range(n-1, len(rows)):
        window = rows[i+1-n:i+1]
        if all(10*r["fresh"][metric] >= (9 if repeat else 5)*1152 for r in window):
            return rows[i]
    return None


def paired(grid, a, b):
    """Only use the intersection, in the same seed order."""
    return [(seed, grid[seed, a], grid[seed, b]) for seed in SEEDS
            if (seed, a) in grid and (seed, b) in grid]


def verify_prefix(run, screen):
    """Check the replay of the shorter grouped arm, independently of timing."""
    from .reader_context_report import validate as validate_screen
    seed, cell = validate(run)
    short = validate_screen(screen)
    check(cell.startswith("grouped-") and seed == screen["seed"] and screen["steps"] == 1152
          and all(run["design"][k] == screen[k] for k in ("hardware", "cuda", "torch")),
          "Not a paired short screen")
    match = short[cell.split("-")[1]]
    row, = [r for r in run["rows"] if r["step"] == 1152]
    check(match["final"] == row["model"] and row["probes"] == match["readings"][-1]["probes"]
          and row["pairs"] == match["readings"][-1]["pairs"], "Short replay diverged")


def clock_cell(item):
    return f'{item["step"]:,} ({item["train_s"]:.1f} s)' if item else "—"


BUDGETS = (120, 300, 480)


def at_budget(rows, seconds):
    """Never bring a future reading forward to fill a gap."""
    check(finite(seconds), "Invalid training budget")
    return next(r for r in reversed(rows) if r["train_s"] <= seconds)


def audit(grid):
    out = ["# Time budgets and retention", "",
           "[Overview](README.md) · [Protocol](../CONTEXT-DEPTH.md)", "",
           "## What was available at the same training cost?", "",
           "Each time column gives **correct out of 1,152 at update** using the last "
           "reading at or before that many synchronized training seconds. No interpolation "
           "or best-so-far selection. A finished run keeps its endpoint. Large gaps between "
           "readings can obscure the actual crossing time. The desktop was shared, and "
           "training intervals include thermal pauses. Evaluation and checkpointing are "
           "outside this clock. This compares the observed learning curves, without "
           "assuming an intermediate checkpoint was retained.", "",
           "Positions/s counts 800 input positions per update. Peak MiB reports the largest "
           "allocated and reserved PyTorch readings across all segments, separately. "
           "These include training and evaluation. Restart gives the step of the last "
           "verified resume. A dash means that run finished in a single invocation.", "",
           "|Seed|Training|"+"".join(f"{t} s|" for t in BUDGETS)+
           "Positions/s|Peak MiB alloc / reserve|Restart|", "|---:|---|"+"---:|"*(3+len(BUDGETS))]
    for (seed, arm), run in sorted(grid.items()):
        rows = run["rows"]
        at = [at_budget(rows, t) for t in BUDGETS]
        elapsed = rows[-1]["train_s"]
        peak = [max(r[k] for r in rows)/2**20 for k in ("peak_allocated_B", "peak_reserved_B")]
        out.append(f"|{seed}|[{arm}]({seed}-{arm}.json)|"+
                   "".join(f'{r["fresh"]["exact"]} at {r["step"]:,}|' for r in at)+
                   f'{END*800/elapsed:,.0f}|{peak[0]:.1f} / {peak[1]:.1f}|{run["resumed_at"] or "—"}|')
    out.extend(["", "## Which answers survived?", "",
                "Original questions on 48 fresh tables from 9,216 to 12,288 updates, "
                "without examples at test time. Each row counts 1,152 questions. "
                "Δ is gained minus lost. Row only counts a correct attention location "
                "with an incorrect answer at the endpoint. Answer only counts the converse. "
                "These are diagnostic associations. They do not identify a causal pathway.", "",
                "|Seed|Training|Kept|Gained|Lost|Neither|Δ|Both row and answer|Row only|Answer only|",
                "|---:|---|"+"---:|"*8])
    for (seed, arm), run in sorted(grid.items()):
        last = run["rows"][-1]["fresh"]
        p, both = last["answers"], last["row_and_exact"]
        out.append(f'|{seed}|{arm}|{p["kept"]}|{p["gained"]}|{p["lost"]}|{p["neither"]}|'
                   f'{p["gained"]-p["lost"]:+d}|{both}|{last["row"]-both}|{last["exact"]-both}|')
    out.extend(["", "## Does the prediction follow the question?", "",
                "The 96 repeated subset targets and paired controls. K changes the "
                "requested key and must change the correct symbol. R reorders rows "
                "and must leave the correct symbol unchanged. Change counts first-symbol "
                "flips. Both counts whole-answer success on both sides. P is the mean "
                "probability of the correct first symbol without demonstrations.", "",
                "|Seed|Training|Alone|K change|K both|R change|R both|P|",
                "|---:|---|"+"---:|"*6])
    for (seed, arm), run in sorted(grid.items()):
        last = run["rows"][-1]
        q, k, r = last["probes"]["none"], last["pairs"]["none->key"], last["pairs"]["none->order"]
        out.append(f'|{seed}|{arm}|{q["exact"]}|{k["changed"]}|{k["kept"]}|'
                   f'{r["changed"]}|{r["kept"]}|{q["truth_mass"]:.4f}|')
    return "\n".join(out)+"\n"


def prefix_plot(grid):
    """The same exact targets, with two different reference conditions."""
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 920" role="img" '
           'aria-labelledby="title desc">',
           '<title id="title">Do more solved examples improve an answer?</title>',
           '<desc id="desc">Two sets of differences in correct answers for 96 questions. '
           'Compare same-table demonstrations to none and to other-table demonstrations. '
           'The table in the report gives the absolute scores.</desc>',
           '<rect width="1240" height="920" fill="#f3f6fa"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#172941">']

    def text(x, y, label, size=15, color="#172941", weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{weight}" fill="{color}">{escape(str(label))}</text>')

    text(30, 48, "Do more solved examples improve an answer?", 32, weight=700)
    text(30, 80, "Change in correct answers on the same 96 questions after 12,288 updates. Each column adds a demonstration.", 17)
    text(30, 133, "Training", weight=700)
    text(177, 133, "Seed", weight=700)
    for left, name in ((240, "Compared with no examples"), (749, "Compared with a different table")):
        text(left, 133, name, 19, weight=700)
        for n in range(7):
            text(left+32+66*n, 164, str(n+1), 16, weight=700, anchor="middle")
    for i, cell in enumerate(CELLS):
        y = 176+114*i
        svg.append(f'<rect x="20" y="{y}" width="1200" height="106" rx="9" fill="#ffffff"/>')
        layout, group = cell.split("-")
        text(30, y+46, layout.title(), 16, weight=700)
        text(30, y+68, "Isolated" if group == "single" else f"Groups of {group[-1]}", 15)
        for j, seed in enumerate(SEEDS):
            cy = y+8+31*j
            text(177, cy+19, str(seed), 14)
            if (seed, cell) not in grid:
                text(240, cy+19, "Pending", 14, "#54657c")
                continue
            tests = grid[seed, cell]["rows"][-1]["probes"]
            for n in range(1, 8):
                for left, baseline in ((240, "none"), (749, f"unrelated{n}")):
                    x = left+66*(n-1)
                    value = tests[f"related{n}"]["exact"]-tests[baseline]["exact"]
                    color = "#036859" if value > 0 else "#9c3328"
                    opacity = .0 if not value else min(.85, .14+.06*abs(value))
                    svg.append(f'<rect x="{x}" y="{cy}" width="62" height="28" rx="4" '
                               f'fill="{color}" fill-opacity="{opacity:.2f}"/>')
                    ink = "#ffffff" if opacity >= .74 else "#172941"
                    text(x+31, cy+19, f"{value:+d}" if value else "0", 15, ink, 700, "middle")
    text(30, 894, "Green gains · Red losses · Darkest at 12+ answers. Both tables show identical solved answer sequences at each length.", 16)
    return "\n".join([*svg, "</g></svg>", ""])


def results(grid):
    spec = next(iter(grid.values()))["design"]
    out = ["# Can a longer prefix speed up learning?", "",
           f'{len(grid)} of {len(CELLS)*len(SEEDS)} trajectories on {spec["hardware"]}. '
           f'PyTorch {spec["torch"]}, CUDA {spec["cuda"]}. '
           'Each completed arm includes 98,304 questions in 12,288 updates.',
           "", "[Design and replay](../CONTEXT-DEPTH.md) · [Short comparison](../CONTEXT.md)",
           "", "## Learning without examples at test time", "",
           "The first two milestones are the first observed 50% correct on 1,152 "
           "questions from 48 fresh tables. Sustained requires at least 90% on the indicated metric on "
           "each of two consecutive readings and reports the later step. Times in "
           "parentheses count synchronized training only. A dash means unreached "
           "within the observed range. Row uses block four's top attention row. "
           "Exact requires the correct symbol and its generated stop.", "",
           "|Seed|Training|First 50% row|First 50% exact|Sustained row|Sustained exact|Final row|Final exact|Practice /1,536|Train s|Eval s|",
           "|---:|---|"+"---:|"*9]
    for s in SEEDS:
        for a in CELLS:
            if (s, a) not in grid:
                out.append(f'|{s}|{a}|Pending|'+" |"*8)
                continue
            rows = grid[s, a]["rows"]
            last = rows[-1]
            out.append(f'|{s}|[{a}]({s}-{a}.json)|{clock_cell(crossing(rows, "row"))}|'
                       f'{clock_cell(crossing(rows, "exact"))}|'
                       f'{clock_cell(crossing(rows, "row", True))}|{clock_cell(crossing(rows, "exact", True))}|'
                       f'{last["fresh"]["row"]}|{last["fresh"]["exact"]}|{last["practice"]["exact"]}|'
                       f'{last["train_s"]:.1f}|{last["eval_s"]:.1f}|')
    out.extend(["", "[See scores at equal training budgets, retention and key changes](AUDIT.md)",
                "", "## Same-seed contrasts", "",
                "Each difference is the second condition minus the first at the endpoint. "
                "The last column divides the two training times. Missing pairs are excluded. "
                "Different question orders change the gradient batches.", "",
                "|First|Second|Seeds|Δ exact by seed|Mean change|Mean time ratio|",
                "|---|---|---|---|---:|---:|"])
    for a, b in [(CELLS[0], c) for c in CELLS[1:5]]+[(CELLS[4], CELLS[5]), (CELLS[3], CELLS[5])]:
        pairs = paired(grid, a, b)
        if not pairs:
            out.append(f'|{a}|{b}|Pending| | | |')
            continue
        ids = ", ".join(str(s) for s, _, _ in pairs)
        ends = [(x["rows"][-1], y["rows"][-1]) for _, x, y in pairs]
        diffs = [y["fresh"]["exact"]-x["fresh"]["exact"] for x, y in ends]
        ratio = mean(y["train_s"]/x["train_s"] for x, y in ends)
        signs = ", ".join(f"{x:+d}" for x in diffs)
        out.append(f'|{a}|{b}|{ids}|{signs}|{mean(diffs):+.1f}|{ratio:.2f}×|')
    out.extend(["", "## How many solved examples help?", "",
                "![Change in correct answers by prefix length](prefix.svg)", "",
                "One fixed subset of 96 queries. Each cell shows exact answers with the "
                "requested table followed by the signed difference against the same answers "
                "shown on another table. A negative value means the different table did better. "
                "The Alone column gives the unassisted score. Do not pool the repeated queries.", "",
                "|Seed|Training|Alone|1|2|3|4|5|6|7|", "|---:|---|"+"---:|"*8])
    for (seed, arm), r in sorted(grid.items()):
        scores = r["rows"][-1]["probes"]
        cells = []
        for n in range(1, 8):
            hits = scores[f"related{n}"]["exact"]
            delta = hits-scores[f"unrelated{n}"]["exact"]
            cells.append(f"{hits} ({delta:+d})")
        out.append(f'|{seed}|{arm}|{scores["none"]["exact"]}|'+"|".join(cells)+"|")
    return "\n".join(out)+"\n"


def chart(grid, seconds=False):
    hardware = next(iter(grid.values()))["design"]["hardware"]
    xmax = max(run["rows"][-1]["train_s"] for run in grid.values()) if seconds else END
    units = "synchronized training seconds" if seconds else "training updates"
    palette = ("#066a63", "#8b4e08", "#6044a9")
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1260 1110" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">When do the readers learn to retrieve an answer?</title>',
           '<desc id="desc">Each plot shows the share of 1,152 development requests '
           f'solved alone by {units}. Counts and crossing times are in the '
           'accompanying tables. Dots mark observations and lines connect them.</desc>',
           '<rect width="1260" height="1110" fill="#f3f6fa"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#152638">']

    def text(x, y, value, size=14, color="#152638", weight=400, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')

    def line(x1, y1, x2, y2, color="#dce3ea", width=1, more=""):
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
                   f'stroke-width="{width}" {more}/>')

    text(36, 47, "When does a longer context help?", 33, weight=700)
    text(36, 81, f"{hardware}   /   30.45M weights   /   1,152 unassisted questions on 48 fresh tables", 18)
    for i, (seed, color) in enumerate(zip(SEEDS, palette, strict=True)):
        x = 866+i*119
        line(x, 41, x+27, 41, color, 4)
        text(x+35, 47, str(seed), 17, color, 700)
    text(36, 118, f"Answer and stop both correct, by {units}. Every update uses eight questions.", 16, "#536278")
    for j, (cell, caption) in enumerate(zip(CELLS, (
            "One table, questions isolated", "One table, pairs",
            "One table, groups of four", "One table, groups of eight",
            "Shuffled tables, questions isolated", "Shuffled tables, groups of eight"), strict=True)):
        x, y = 31+606*(j % 2), 144+299*(j//2)
        svg.append(f'<rect x="{x}" y="{y}" width="589" height="282" rx="12" fill="#fff"/>')
        text(x+22, y+33, caption, 19, weight=700)
        for percent in (0, 25, 50, 75, 100):
            ypos = y+235-percent*1.7
            line(x+71, ypos, x+554, ypos)
            text(x+60, ypos+5, f"{percent}%", 13, "#536278", anchor="end")
        line(x+71, y+82, x+554, y+82, "#687690", more='stroke-dasharray="4 4"')
        for tick in range(5):
            label = f"{xmax*tick/4:,.0f}"+(" s" if seconds else "")
            text(x+71+483*tick/4, y+259, label, 13, "#536278", anchor="middle")
        present = [(s, c) for s, c in zip(SEEDS, palette, strict=True) if (s, cell) in grid]
        text(x+559, y+33, f"{len(present)}/3 seeds", 14, "#536278", anchor="end")
        for seed, color in present:
            coords = [(round(x+71+483*r["train_s" if seconds else "step"]/xmax, 2), round(y+235-170*r["fresh"]["exact"]/1152, 2))
                      for r in grid[seed, cell]["rows"]]
            path = " ".join(f"{a},{b}" for a, b in coords)
            svg.append(f'<polyline points="{path}" fill="none" stroke-width="2.7" stroke="{color}"/>')
            for a, b in coords:
                svg.append(f'<circle cx="{a}" cy="{b}" r="3.5" fill="{color}" stroke="white"/>')
    text(37, 1061, "Dashed line marks 90%. Connected observations may hide changes between readings.", 16, "#475a70")
    text(37, 1088, "A group can read previous solved examples during training. Each test prompt above contains one question.", 16, "#475a70")
    svg.append("</g></svg>")
    return "\n".join(svg)+"\n"


def render(folder, verify=True):
    grid = collect([json.loads(p.read_text()) for p in sorted(folder.glob("*.json"))])
    for (seed, arm), item in grid.items():
        path = folder/f"{seed}-{arm}.json"
        check(json.loads(path.read_text()) == item, "Wrong file name")
        if arm.startswith("grouped"):
            base = folder.parent/"ctx-rtx-1152"/f"{seed}.json"
            verify_prefix(item, json.loads(base.read_text()))
    md = results(grid).replace("## Learning without", "![Learning curves](training.svg)\n\n## Learning without")
    md = md.replace("## Same-seed contrasts", "![Synchronized training times](training-time.svg)\n\n## Same-seed contrasts")
    outputs = {"README.md": md, "training.svg": chart(grid), "training-time.svg": chart(grid, True),
               "AUDIT.md": audit(grid), "prefix.svg": prefix_plot(grid)}
    if verify:
        for name, content in outputs.items():
            check((folder/name).read_text() == content, "Published output differs")
    else:
        check(not any((folder/name).exists() for name in outputs), "Use a new report directory")
        for name, content in outputs.items():
            with (folder/name).open("x") as f:
                f.write(content)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    render(args.directory, args.check)
