"""Answer the example-count question on matched SSS reader trajectories."""

from html import escape
import json
from math import isfinite, log
from pathlib import Path

from .reader_context_depth_report import CELLS, SEEDS, check, collect, crossing, verify_prefix
from .reader_context_interventions import observations

ORIGINAL = "depth-rtx-12288"
ABLATIONS = "interventions-rtx-12288"
LABELS = dict(zip(CELLS, ("Same table · 1", "Same table · 2", "Same table · 4",
                          "Same table · 8", "Shuffled · 1", "Shuffled · 8"), strict=True))
CORE = ("grouped-single", "grouped-open8", "mixed-single", "mixed-open8")


def cohort(grid):
    """Use the SAME preassigned seeds for every row shown in aggregate."""
    return tuple(s for s in SEEDS if all((s, c) in grid for c in CORE))


def read(base):
    def load(path):
        return json.loads(path.read_text())

    candidates = sorted((base/ORIGINAL).glob("*.json"))
    grid = collect([load(p) for p in candidates])
    for (seed, arm), run in grid.items():
        check(load(base/ORIGINAL/f"{seed}-{arm}.json") == run, "Misnamed training record")
        if arm.startswith("grouped-"):
            verify_prefix(run, load(base/"ctx-rtx-1152"/f"{seed}.json"))
    checked = observations(grid, [load(p) for p in sorted((base/ABLATIONS).glob("*.json"))])
    probes = {(d["seed"], d["cell"]): d for d in checked}
    for (seed, arm), run in probes.items():
        check(load(base/ABLATIONS/f"{seed}-{arm}.json") == run, "Misnamed intervention")
    return grid, probes


def pool(grid, arm, which):
    seeds = cohort(grid)
    if not seeds or any((s, arm) not in grid for s in seeds):
        return None
    last = [grid[s, arm]["rows"][-1] for s in seeds]
    probes = [sum(r["probes"][which+str(n) if n else "none"]["exact"] for r in last)
              for n in range(8)]
    return sum(r["fresh"]["exact"] for r in last), probes


def skill(correct):
    """Balanced 12-value census only. Assume a guaranteed stop for the baseline."""
    return 100*(correct-96)/1056


def series(grid, probes, seed, arm):
    run = grid[seed, arm]
    rows = run["rows"]
    last = rows[-1]
    fresh = last["fresh"]
    link = f"[{LABELS[arm]}](../{ORIGINAL}/{seed}-{arm}.json)"
    observed = [crossing(rows, k, repeated) for k, repeated in
                (("row", False), ("exact", False), ("exact", True))]
    times = [f'{r["step"]:,} / {r["train_s"]:.1f}' if r else "—" for r in observed]
    single = f'|{seed}|{link}|'+"|".join(times)+(
        f'|{fresh["exact"]}|{skill(fresh["exact"]):+.2f}|{fresh["answers"]["kept"]}|'
        f'{fresh["distinct"]}|{last["train_s"]:.1f}|')
    row90 = next((r for r in rows if r["fresh"]["row"]*10 >= 1152*9), None)
    if row90:
        f = row90["fresh"]
        window = (f'|{seed}|{link}|{row90["step"]:,}|{f["row"]}|{f["exact"]}|'
                  f'{f["row"]-f["row_and_exact"]}|{f["exact"]-f["row_and_exact"]}|'
                  f'{f["truth_mass"]*100:.2f}%|')
    else:
        window = f"|{seed}|{link}|—|—|—|—|—|—|"
    if (seed, arm) not in probes:
        return single, window, f"|{seed}|{link}|Pending| | | | | | |"
    evidence = probes[seed, arm]["results"]
    intervention = evidence["related"]
    cases = intervention["pairs"]
    effect = intervention["changes"]
    direct = f"[{LABELS[arm]}](../{ABLATIONS}/{seed}-{arm}.json)"
    joint = (f'|{seed}|{direct}|{evidence["alone"]}|{cases["isolated"]["exact"]}|'
             f'{cases["aa"]["exact"]}|{cases["aa"]["first"]}|{cases["without_answer"]["exact"]}|'
             f'{effect["key_a"]["changed"]}|{effect["shown_a"]["changed"]}|')
    return single, window, joint


def saved_bits(loss, width=1):
    """Difference from a uniform 12-answer model with a perfect stop."""
    if width not in (1, 2) or not isfinite(loss) or loss < 0:
        raise ValueError("Expected a finite mean loss and an explicit token count")
    return (log(12)-loss*width)/log(2)


def information(grid):
    """Answer loss includes stops in training. At test use the recorded first symbol."""
    text = ["## Did it learn on the examples it actually trained with?", "",
            "A reader might do poorly on a standalone evaluation because it practiced "
            "with context. Check its loss **during training** in that original format. "
            "Train NLL is mean cross-entropy per token over the final 3,072 updates, "
            "with one value and one stop token per question. This excludes the route "
            "and hint losses. A model assigning equal probability to the 12 allowed "
            "answers and predicting the stop perfectly would score ln(12)/2, about "
            "1.24245 nats per token. Train bits = (ln(12) − 2 × train NLL) / ln(2). "
            "The window spans 24,576 questions while weights are changing.", "",
            "Practice and fresh NLL use **only the value** in a standalone question, recorded "
            "at the final model on 1,536 and 1,152 questions respectively. Here bits = "
            "(ln(12) − NLL) / ln(2). Positive bits mean a shorter average code for correct "
            "targets than the baseline. Negative bits mean worse predictions. These are "
            "comparisons to a common reference. Subtracting the training and standalone "
            "columns would mix time, context and stop handling. Scores near zero can "
            "also hide gains and losses that cancel across positions.", "",
            "This exploratory analysis was added after nine completed runs. "
            "All three savings are in bits per question.", "",
            "|Seed|Group|Train NLL|Train bits|Practice NLL|Practice bits|Fresh NLL|Fresh bits|",
            "|---:|---|"+"---:|"*6]
    for s in SEEDS:
        for arm in CELLS:
            if (s, arm) not in grid:
                continue
            rows = grid[s, arm]["rows"]
            check([r["step"] for r in rows[-2:]] == [9216, 12288], "Changed loss interval")
            last = rows[-1]
            fields = [(last["answer_loss"], 2), (last["practice"]["symbol_nll"], 1),
                      (last["fresh"]["symbol_nll"], 1)]
            link = f"[{LABELS[arm]}](../{ORIGINAL}/{s}-{arm}.json)"
            text.append(f"|{s}|{link}|"+"".join(f"{nll:.5f}|{saved_bits(nll, w):+.4f}|"
                                                 for nll, w in fields))
    return [*text, ""]


def prefix_effect(grid, arm, n, *, matched=False):
    """Change on the same 96 prompts per seed at the same endpoint."""
    check(type(n) is int and 1 <= n <= 7, "Unsupported prefix length")
    seeds = cohort(grid)
    if not seeds or any((s, arm) not in grid for s in seeds):
        return None
    left = f"unrelated{n}" if matched else "none"
    right = f"related{n}"
    gained = lost = 0
    bits = 0.
    for s in seeds:
        row = grid[s, arm]["rows"][-1]
        before, after = (row["probes"][k] for k in (left, right))
        pair = row["pairs"][left+"->"+right]
        check(before["count"] == after["count"] == 96 and
              all(type(pair[k]) is int and 0 <= pair[k] <= 96
                  for k in ("gained", "lost", "kept", "neither")) and
              pair["kept"] + pair["lost"] == before["exact"] and
              pair["kept"] + pair["gained"] == after["exact"] and
              before["exact"] + pair["gained"] + pair["neither"] == 96,
              "Inconsistent paired results")
        gained += pair["gained"]
        lost += pair["lost"]
        bits += saved_bits(after["symbol_nll"]) - saved_bits(before["symbol_nll"])
    return gained, lost, bits/len(seeds)


def reversals(grid):
    """Count the two directions separately even when accuracy is flat."""
    seeds = cohort(grid)
    if not seeds:
        return []
    out = ["## Did the examples fix mistakes or create new ones?", "",
           "The same net score can hide gains and losses on different questions. "
           f"Each cell counts {96*len(seeds)} matched trials. Read **+gained / −lost** as "
           "wrong to correct and correct to wrong, requiring the value and stop. "
           "The next row gives the change in bits per question for the correct first "
           "symbol, (reference NLL − same-table NLL) / ln(2). Positive values mean a higher "
           "geometric mean probability of the true symbol. This can disagree with "
           "the change in exact answers.", "",
           "These exploratory breakdowns were added after the twelve original "
           "isolated and visible-eight runs. Each column uses a fixed reference, "
           "so changes across columns cannot be added. A value near zero may hide "
           "different effects by seed. Raw per-seed pairs are linked below.", ""]
    for matched, title in ((False, "Adding same-table examples to a bare question"),
                           (True, "Replacing another table with the requested table")):
        out.extend(["### "+title, ""])
        if matched:
            out.extend(["Here both prompts have the same number of worked examples "
                        "and the same displayed answers. The table, "
                        "example keys and table familiarity can all change.", ""])
        out.extend(["|Group|1|2|3|4|5|6|7|", "|---|"+"---:|"*7])
        for arm in CELLS:
            values = [prefix_effect(grid, arm, n, matched=matched) for n in range(1, 8)]
            if values[0] is None:
                out.append("|"+LABELS[arm]+"|Pending|"+" |"*6)
                continue
            out.append("|"+LABELS[arm]+"|"+"".join(f"+{g} / −{l}|" for g, l, _ in values))
            out.append("|Δ bits|"+"".join(f"{x:+.3f}|" for _, _, x in values))
        out.append("")
    return out


def report(grid, probes):
    seeds = cohort(grid)
    denom = 96*len(seeds)
    out = ["# Does adding examples help?", "",
           "[Protocol](../CONTEXT-DEPTH.md) · [Trajectories](../depth-rtx-12288/README.md) · "
           "[Interventions](../interventions-rtx-12288/README.md) · "
           "[Hidden relation design](../CONTEXT-CUES.md)", "",
           "These are **self-contained** questions. The instruction, lookup key and full table "
           "are in the final request. Examples can be helpful or distracting. For the separate "
           "study of instructions that require evidence from earlier questions, see the hidden "
           "relation design.", "",
           f"Completed **{len(grid)} of {len(SEEDS)*len(CELLS)}** training runs "
           f"and {len(probes)} post-training interventions. This descriptive analysis was "
           "added after the first five runs. The original scores, budgets and decision rules remain "
           "unchanged. Each model has 30,451,712 trainable parameters.", "",
           "![Correct answers as a function of examples at training and evaluation](amount.svg)", "",
           "## Read the grid", "",
           "Every update uses eight supervised requests and 800 positions. The number in "
           "the first column gives the length of each causal group during **training**. "
           "At 1 all eight are isolated. At 2 there are four pairs. At 4 there are two groups. "
           "At 8 the last request can see seven worked examples. A group of eight does not give "
           "every request seven examples. The mean number of preceding requests in it is 3.5. "
           "Same table also fixes the operation within an update. Shuffling changes both order "
           "and batch composition.", "",
           "At **evaluation**, the numbered columns show how many solved examples precede the final "
           "question. Every length uses the very same 96 targets from 48 fresh tables. All require "
           "the target value and its generated stop. Longer prefixes extend shorter ones. The "
           "standalone census covers all 1,152 questions, including these 96. It contains no examples. "
           "Neither panel is an independent test of the other.", ""]
    if seeds:
        out.extend(["Combined rows use the same seeds, "+", ".join(map(str, seeds))+
                    ". Each must have all four isolated and visible-eight controls. A row with "
                    "any of these seeds missing stays pending. Totals count repeated predictions "
                    "on shared questions, so each denominator counts exposures. Each question appears once per seed. The 96-question subset need not be balanced.", ""])
        for key, title in (("related", "Same-table examples"),
                           ("unrelated", "Matched answers on another table")):
            out += ["### "+title, "",
                    f"Full out of {1152*len(seeds):,}. Columns 0 through 7 out of {denom}. "
                    "In the second panel, all examples use a practice table "
                    "with the identical sequence of answer symbols. This also changes table familiarity.", "",
                    "|Training group|Full|0|1|2|3|4|5|6|7|", "|---|"+"---:|"*9]
            for arm in CELLS:
                values = pool(grid, arm, key)
                row = [values[0], *values[1]] if values else ["Pending"]+[" "]*8
                out.append("|"+LABELS[arm]+"|"+"|".join(map(str, row))+"|")
            out.append("")
    else:
        out += ["Combined rows are pending a seed with all four controls.", ""]
    out.extend(reversals(grid))
    individual = [series(grid, probes, s, c) for s in SEEDS for c in CELLS if (s, c) in grid]
    out.extend(["## How quickly did the answer improve?", "",
                "Each crossing shows **update / training seconds** at the first recorded reading. "
                "Row uses block four’s top attention row. The last crossing column gives the second "
                "of two consecutive readings with at least 90% exact. A dash means unreached. "
                "Exact and kept use the full 1,152. Kept requires success at both 9,216 and "
                "12,288. Distinct counts different first symbols at the end.", "",
                "Skill = 100 × (exact − 96) / 1,056. A constant valid answer with a stop scores "
                "zero on this balanced 12-value census. A negative result is possible. "
                "No such correction is applied to the smaller prefix probe.", "",
                "|Seed|Group|50% row|50% exact|Two 90%|Exact|Skill|Kept|Distinct|Train s|",
                "|---:|---|"+"---:|"*8, *[r[0] for r in individual], "",
                "Synchronized training time includes any pause within the measured interval and "
                "excludes evaluation and checkpointing. A resumed run counts progress through "
                "its verified restart, excluding abandoned work and waits between attempts. "
                "GPU time on this shared desktop is descriptive. "
                "[Equal-clock readings and restarts](../depth-rtx-12288/AUDIT.md).", "",
                "## Does location come before the answer?", "",
                "Read each model at the first observed step with at least 90% correct row "
                "locations. Row only means a correct location with a wrong answer. Exact only "
                "means the converse. P(truth) is the mean predicted probability of the correct "
                "first symbol. This attention statistic alone cannot prove which information "
                "the model used. A dash marks a model that never reached the row criterion.", "",
                "|Seed|Group|Update|Row|Exact|Row only|Exact only|P(truth)|",
                "|---:|---|"+"---:|"*6, *[r[1] for r in individual], "",
                *information(grid),
                "## Which question did it answer?", "",
                "Add one previous solved question on the same table. Alone and blocked score "
                "the target with no example or with access to the example blocked. Open scores "
                "the target with context. First counts matches to the earlier answer. Hidden "
                "scores the target after masking just the displayed answer. The last two "
                "columns count prediction changes when editing only the earlier key or only "
                "the displayed answer, starting from the same valid example A. Each is out of "
                "96. A change need not be a correction. Missing interventions are pending.", "",
                "|Seed|Group|Alone|Blocked|Open|First|Hidden|Edit key|Edit display|",
                "|---:|---|"+"---:|"*7, *[r[2] for r in individual], "",
                "## Reproduce from aggregate data", "",
                "Use [the reader](../../../../../../tools/residual/reader_context_amount.py) "
                "from the repository root with a new sibling directory of the original runs. "
                "Pass the path of this directory to verify the published files.", "",
                "```sh",
                "python -S -m tools.residual.reader_context_amount \"$new_sibling\"",
                "python -S -m tools.residual.reader_context_amount \"$new_sibling\" --check",
                "```", ""])
    return "\n".join(out)


def chart(grid):
    seeds = cohort(grid)
    dark, muted = "#142f45", "#485f71"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 892" '
           'width="1100" height="892" role="img" aria-labelledby="title desc">',
           '<title id="title">Correct answers by training group and number of solved examples</title>',
           '<desc id="desc">The upper grid shows examples on the same table. The lower uses '
           'different tables with the same answer sequence. Darker cells are more accurate. '
           'Both data tables follow the figure.</desc>',
           '<rect width="1100" height="892" fill="#f2f6f8"/>',
           '<g font-family="DejaVu Sans, sans-serif" style="font-variant-numeric:tabular-nums">']

    def label(x, y, body, size=16, weight=400, color=dark, center=False):
        anchor = "middle" if center else "start"
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(body))}</text>')

    def tile(x, y, w, value, num):
        pct = value/num
        ramp = [(0, "#e6eef2"), (.12, "#c2e1e0"), (.25, "#8bc8c4"),
                (.50, "#167873"), (.75, "#085957"), (.95, "#053c41")]
        fill = next(c for floor, c in reversed(ramp) if pct >= floor)
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="35" rx="5" fill="{fill}"/>')
        label(x+w//2, y+24, f"{value:,}", 17, 700, "#ffffff" if pct >= .5 else dark, True)

    label(30, 44, "How many examples help a 30M reader?", 31, 700)
    label(31, 74, "12,288 updates   /   Eight questions per update   /   "
          +("Seed"+("s" if len(seeds) > 1 else "")+" "+", ".join(map(str, seeds)) if seeds else "Awaiting matched seeds"),
          17, 400, muted)
    for k, (source, title) in enumerate((("related", "Examples use the same table"),
                                         ("unrelated", "Examples use another table with matched answers"))):
        y = 99+359*k
        svg.append(f'<rect x="20" y="{y}" width="1060" height="346" rx="13" fill="#fff"/>')
        label(38, y+36, title, 22, 700)
        label(39, y+83, "Training group", 16, 700, muted)
        label(257, y+83, "Full", 16, 700, muted, True)
        label(702, y+59, "Solved examples before the question", 15, 400, muted, True)
        for n in range(8):
            label(374+93*n, y+83, n, 16, 700, muted, True)
        for a, arm in enumerate(CELLS):
            t = y+93+39*a+(7 if a >= 4 else 0)
            label(40, t+24, LABELS[arm], 17, 400)
            data = pool(grid, arm, source)
            if data:
                full, seq = data
                tile(206, t, 102, full, 1152*len(seeds))
                for n, count in enumerate(seq):
                    tile(330+93*n, t, 88, count, 96*len(seeds))
            else:
                label(230, t+23, "Pending matched seeds", 15, 400, muted)
    legend = (f"Full = {1152*len(seeds):,} standalone trials.    "
              f"0–7 = {96*len(seeds)} matched trials per column.    Darker cells mean higher accuracy."
              if seeds else "No seed has a complete set of isolated and visible-eight controls.")
    label(30, 843, legend, 16, 700)
    label(30, 872, "Training group size 1 isolates each question. Size 8 lets later questions see earlier ones.",
          16, 400, muted)
    return "\n".join([*svg, "</g></svg>", ""])


def render(folder, verify=True):
    grid, probes = read(folder.parent)
    outputs = {"README.md": report(grid, probes), "amount.svg": chart(grid)}
    if not verify:
        folder.mkdir()
    for filename, body in outputs.items():
        path = folder/filename
        if verify:
            check(path.read_text() == body, "Count panel disagrees with measurements")
        else:
            with path.open("x") as stream:
                stream.write(body)


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--check", action="store_true")
    a = cli.parse_args()
    render(a.folder, a.check)
