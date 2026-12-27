"""Validate and compare the two attention and missing-relation study arms."""

import argparse
from functools import lru_cache
import json
from pathlib import Path

from sss.suites.ascii_school.reader_context_cues import (
    ARMS, DEPTHS, EARLY, SCHEMA, SEEDS, TABLES, bank, budget, design, exposure,
)
from .reader_context_depth_report import (
    END, PLAN, PREFIX_STEPS, SAVES, TOP, check, crossing, finite, hash_ok, validate,
    validate_observations,
)

COUNT = "anchor answers keys shared_answers shared_keys answers_changed keys_changed swapped strict"
BASE = {"grouped-single": "Isolated", "grouped-open8": "Full access"}
ALL = {**BASE, "local-explicit": "Local preference", "local-latent": "Local + hidden"}
N = TABLES


@lru_cache(maxsize=6)
def enrollment(seed, arm):
    return design(seed, arm, exposure(seed, arm), bank())


def transition(values, old, new):
    check(set(values) == {"kept", "gained", "lost", "neither"}
          and all(type(x) is int and x >= 0 for x in values.values())
          and sum(values.values()) == N and values["kept"]+values["lost"] == old
          and values["kept"]+values["gained"] == new, "Invalid triple intersection")


def check_cue(scores, previous, final):
    expected = {str(i) for i in (DEPTHS if final else EARLY)}
    if final:
        expected.update(f"other{i}" for i in DEPTHS[1:])
        expected.update(("reverse", "labels", "blocked", "no_answers"))
    check(set(scores) == expected, "Incomplete cue bank")
    for name, row in scores.items():
        required = set(COUNT.split()) | {"stops", "nll", "tables"}
        if name not in ("0", "1"):
            required.add("vs_one")
            transition(row["vs_one"], scores["1"]["strict"], row["strict"])
        if previous is not None and name == "7":
            required.add("vs_previous")
            transition(row["vs_previous"], previous["7"]["strict"], row["strict"])
        check(set(row) == required and row["tables"] == N and finite(row["nll"])
              and all(type(row[k]) is int and 0 <= row[k] <= N for k in COUNT.split())
              and type(row["stops"]) is int and row["anchor"]+row["answers"] <= row["stops"] <= 2*N,
              "Malformed cue count")
        first, both, strict = row["anchor"], row["shared_answers"], row["strict"]
        for member, group, flipped in (("answers", "shared_answers", "answers_changed"),
                                        ("keys", "shared_keys", "keys_changed")):
            check(max(strict, first+row[member]-N) <= row[group] <= min(first, row[member])
                  and row[group] <= row[flipped], "Invalid opposite-answer pair")
        check(both+row["shared_keys"]-first <= strict
              and row["swapped"]+both <= row["answers_changed"]
              and row["swapped"]+first+row["answers"]-both <= N, "Implausible triplet")
        if name in ("0", "blocked"):
            check(not (row["answers_changed"] or row["keys_changed"])
                  and row["answers"] == row["keys"] and row["stops"] % 2 == 0,
                  "Read without context")
        if name == "no_answers":
            check(row["keys_changed"] == 0, "Hidden payload affected prediction")


def check_run(run):
    cfg = run["design"]
    seed, cell = cfg["seed"], cfg["cell"]
    check(set(run) == set(TOP.split()) | {"seals"} and set(cfg) == set(PLAN.split()) | {"cue"}
          and cfg["schema"] == SCHEMA and cfg["mini"] is False and cfg["horizon"] == END
          and run["parameters"] == 30451712 and type(seed) is int and seed in SEEDS and
          cell in {"local-"+name for name in ARMS} and hash_ok(run["checkpoint"])
          and run["resumed_at"] in (None, *SAVES[:-1]), "Wrong experiment")
    check(cfg["cue"] == enrollment(seed, cell[6:]), "Changed practice or probes")
    validate_observations(run, "grouped", ("cue",))
    previous, clock, seals = None, 0, run["seals"]
    check([s["step"] for s in seals] == list(SAVES)
          and seals[-1]["sha256"] == run["checkpoint"], "Missing verified boundary")
    for r in run["rows"]:
        k = r["step"]
        if k in SAVES:
            s = seals[SAVES.index(k)]
            check(set(s) == {"step", "sha256", "model", "save_s", "elapsed_s"}
                  and hash_ok(s["sha256"]) and s["model"] == r["model"] and finite(s["save_s"])
                  and finite(s["elapsed_s"]) and clock+s["save_s"] < s["elapsed_s"]
                  and r["train_s"]+r["eval_s"]+s["save_s"] <= s["elapsed_s"], "Invalid cost or seal")
            clock = s["elapsed_s"]
        if k in PREFIX_STEPS:
            check_cue(r["cue"], previous, k == END)
            previous = r["cue"]
    return seed, cell


def matched(records, sources):
    group = {}
    for run in records:
        key = check_run(run)
        check(key not in group, "Duplicate arm")
        group[key] = run
    check(group, "No completed observations")
    for seed in sorted({s for s, _ in group}):
        for cell in BASE:
            check((seed, cell) in sources, "Missing parent comparison")
            base = sources[seed, cell]
            check(validate(base) == (seed, cell), "Wrong comparison")
            group[seed, cell] = base
        same = [r for (s, c), r in group.items() if seed == s]
        for run in same:
            cfg = run["design"]
            check((cfg["hardware"], cfg["torch"], cfg["cuda"])
                  == ("NVIDIA GeForce RTX 3070", "2.7.1+cu118", "11.8"), "Wrong stack")
            check(run["rows"][0]["model"] == base["rows"][0]["model"]
                  and run["rows"][0]["fresh"] == base["rows"][0]["fresh"]
                  and run["rows"][0]["practice"] == base["rows"][0]["practice"],
                  "Unequal initial conditions")
    return group



def raw_link(seed, cell):
    return ("../depth-rtx-12288/" if cell in BASE else "")+f"{seed}-{cell}.json"


def label(seed, cell):
    return f"[{ALL[cell]}]({raw_link(seed, cell)})"


def milestone(row):
    if row is None:
        return "Unreached"
    return f'{row["step"]:,} ({row["train_s"]:.1f} s)'


def report(grid):
    out = ["# Which examples carry a useful rule?", "",
           "[Study design](../CONTEXT-CUES.md) · [Original trajectories](../depth-rtx-12288/README.md) "
           "· [All measured points](DETAIL.md)", "",
           "Each seed starts from the same weights across conditions. All training packs "
           "contain eight requests. Local preference makes crossing an example boundary "
           "cost a factor of four in the attention odds. The latent condition also hides "
           "the requested relation throughout half the packs.", "",
           "## Does it answer both versions?", "",
           "The last input is identical. U and V have exactly the same sequence of "
           "worked answers. U and W have the same earlier inputs but different worked "
           "answers. Success requires the correct answer and stop for both variants. "
           "Triples require all three. Each count is out of 48 fresh tables. Retained "
           "requires a triple at both 9,216 and 12,288 updates.", "",
           "|Seed|Training|U,V at seven|U,W at seven|Triples at seven|Retained|",
           "|---:|---|---:|---:|---:|---:|"]
    for seed in SEEDS:
        for cell in ("local-explicit", "local-latent"):
            if (seed, cell) not in grid:
                out.append(f"|{seed}|{ALL[cell]}|Pending| | | |")
                continue
            r = grid[seed, cell]["rows"][-1]["cue"]["7"]
            out.append(f'|{seed}|{label(seed, cell)}|{r["shared_answers"]}|{r["shared_keys"]}|'
                       f'{r["strict"]}|{r["vs_previous"]["kept"]}|')
    out += ["", "![Paired rule and standalone results](cues.svg)", "",
            "## How many worked examples?", "",
            "Every entry counts complete triples out of 48. With zero demonstrations "
            "the rule is ambiguous. The same table and unrelated table versions use "
            "the same target. Longer prefixes include all earlier examples. Compare "
            "columns within one reader. These columns are repeated measurements.", "",
            "|Seed|Training|Example table|0|1|2|3|4|5|6|7|", "|---:|---|---|"+"---:|"*8]
    for (seed, cell), record in sorted(grid.items()):
        if cell in BASE:
            continue
        last = record["rows"][-1]["cue"]
        for start, table in (("", "Same"), ("other", "Unrelated")):
            counts = [last[start+str(k) if k else "0"]["strict"] for k in DEPTHS]
            out.append(f'|{seed}|{label(seed, cell)}|{table}|'+"".join(f"{n}|" for n in counts))
    out += ["", "## Transfer to a standalone question", "",
            "The target itself supplies its relation here. Score all 1,152 standalone "
            "questions. First is the first observed half correct. Sustained is the "
            "second of two consecutive readings at 90% or better. Intermediate "
            "crossing times are unknown. See the detailed report for compute "
            "and separate clocks. The 96-question column uses a smaller standalone "
            "subset, then the same subset with seven solved examples.", "",
            "|Seed|Condition|First 50%|Sustained 90%|Final /1,152|Alone → seven /96|",
            "|---:|---|---:|---:|---:|---:|"]
    for seed in SEEDS:
        for cell in ALL:
            if (seed, cell) not in grid:
                out.append(f"|{seed}|{ALL[cell]}|Pending| | | |")
                continue
            rows = grid[seed, cell]["rows"]
            last = rows[-1]
            end = last["probes"]
            out.append(f'|{seed}|{label(seed, cell)}|{milestone(crossing(rows, "exact"))}|'
                       f'{milestone(crossing(rows, "exact", True))}|{last["fresh"]["exact"]}|'
                       f'{end["none"]["exact"]} → {end["related7"]["exact"]}|')
    out += ["", "## What happens when the evidence changes?", "",
            "Counts out of 48 at seven examples. Hidden is the ordinary triple. "
            "Reverse keeps all demonstrations. Labels makes the relation of each "
            "example visible. The target's relation stays hidden. Removing answers "
            "makes U and W indistinguishable. Blocking all links removes all "
            "evidence. Swapped counts the U,V pair if both responses would be correct "
            "under each other's assignments.", "",
            "|Seed|Condition|Hidden|Reverse|Labels|No answers|Blocked|Swapped pair|",
            "|---:|---|"+"---:|"*6]
    for (seed, cell), record in sorted(grid.items()):
        if cell in BASE:
            continue
        scores = record["rows"][-1]["cue"]
        vals = [scores[k]["strict"] for k in ("7", "reverse", "labels", "no_answers", "blocked")]
        out.append(f'|{seed}|{label(seed, cell)}|'+"".join(f"{n}|" for n in vals)
                   +f'{scores["7"]["swapped"]}|')
    out += ["", "No trial selection, blind data, equivalence test or learning ceiling. "
            "Earlier grouped readers only contribute to the standalone comparison. "
            "Their hidden-rule outcomes have not been measured.", ""]
    return "\n".join(out)


def detail(grid):
    out = ["# Accounting for every example", "", "[Overview](README.md)", "",
           "The training clock is synchronized around updates. Evaluation is separate. "
           "Save covers writing and reading back the private rolling checkpoint. "
           "Wall includes setup, evaluation and saves through the final seal, excluding "
           "time between invocations and work discarded after the last verified save. "
           "A resumed historical control without a cumulative wall clock is marked "
           "unknown. Historical saves were not timed separately. The desktop also "
           "renders graphics. Resource comparisons are descriptive.", "",
           "## Training costs", "",
           "|Seed|Condition|Train s|Eval s|Save s|Wall s|Requests/s|Positions/s|Peak MiB allocated|",
           "|---:|---|"+"---:|"*7]
    for (seed, cell), run in sorted(grid.items()):
        last = run["rows"][-1]
        wall = "unknown" if run["resumed_at"] else f'{run["last_invocation_s"]:.1f}'
        save = "unknown"
        if cell not in BASE:
            wall = f'{run["seals"][-1]["elapsed_s"]:.1f}'
            save = f'{sum(x["save_s"] for x in run["seals"]):.1f}'
        rate = END*8/last["train_s"]
        peak = max(r["peak_allocated_B"] for r in run["rows"])/2**20
        out.append(f'|{seed}|{label(seed, cell)}|{last["train_s"]:.1f}|{last["eval_s"]:.1f}|'
                   f'{save}|{wall}|{rate:.1f}|{100*rate:,.0f}|{peak:.1f}|')
    out += ["", "## Standalone trajectory", "",
            "All training positions count, including precursors. Estimated forward "
            "matrix work includes all dense attention score slots and projections. "
            "One TFLOP is one trillion operations. These are counts, not measured "
            "hardware throughput. See the [assumptions](../CONTEXT-CUES.md). "
            "Row counts block four's top row. Practice /1,536 and fresh /1,152 "
            "require the whole answer. Retained compares to the preceding reading.", "",
            "|Seed|Condition|Steps|Requests|Positions|Score entries|TFLOP|Train s|Practice|Row|Fresh|Retained|",
            "|---:|---|"+"---:|"*10]
    for (seed, cell), run in sorted(grid.items()):
        for r in run["rows"]:
            estimate = budget(r["step"], cell != "grouped-single")
            q = r["fresh"]
            kept = q.get("answers", {}).get("kept", "—")
            out.append(f'|{seed}|{label(seed, cell)}|{r["step"]:,}|{estimate["requests"]:,}|'
                       f'{estimate["positions"]:,}|{estimate["score_entries"]:,}|'
                       f'{estimate["forward_matmul_flop"]/1.e12:.3f}|{r["train_s"]:.1f}|'
                       f'{r["practice"]["exact"]}|{q["row"]}|{q["exact"]}|{kept}|')
    out += ["", "## Hidden instruction", "",
            "Each step records 48 triples. U,V and U,W are two balanced pairs sharing "
            "a member. NLL averages the 96 correct first symbols across U,V only, in nats. "
            "New and lost compare the seven-example triples to the previous seven-example "
            "reading. At other lengths see the JSON for comparisons with one example.", "",
            "|Seed|Condition|Steps|N|U|V|W|U,V|U,W|Triple|New|Lost|U,V stops /96|NLL|",
            "|---:|---|"+"---:|"*12]
    for (seed, cell), run in sorted(grid.items()):
        if cell in BASE:
            continue
        for r in run["rows"]:
            if "cue" not in r:
                continue
            for k in (DEPTHS if r["step"] == END else EARLY):
                x = r["cue"][str(k)]
                delta = x.get("vs_previous")
                transition = f'{delta["gained"]}|{delta["lost"]}' if delta else "—|—"
                out.append(f'|{seed}|{label(seed, cell)}|{r["step"]:,}|{k}|{x["anchor"]}|'
                           f'{x["answers"]}|{x["keys"]}|{x["shared_answers"]}|{x["shared_keys"]}|'
                           f'{x["strict"]}|{transition}|{x["stops"]}|{x["nll"]:.4f}|')
    return "\n".join(out)+"\n"


def chart(grid):
    ink, grey = "#10223a", "#486079"
    colors = {"local-explicit": "#007b6f", "local-latent": "#9d4511"}
    result = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 706" '
              'width="1160" height="706" role="img" aria-labelledby="title desc">',
              '<title id="title">Which examples carry a useful rule?</title>',
              '<desc id="desc">Per-seed lines show final complete triples by number of examples, '
              'then standalone accuracy over training. Exact tables in the accompanying report.</desc>',
              '<rect width="1160" height="706" fill="#f1f5fa"/>',
              '<g font-family="DejaVu Sans,sans-serif">']

    def text(x, y, body, size=15, weight=400, color=ink, anchor="start"):
        result.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                      f'text-anchor="{anchor}" fill="{color}">{body}</text>')

    def line(x, y, a, b, color, width=1):
        result.append(f'<path d="M{x} {y} L{a} {b}" stroke="{color}" stroke-width="{width}"/>')

    text(34, 47, "When the examples contain the rule", 30, 700)
    text(34, 78, "30.45M weights · 12,288 updates · same seed and order within each column", 16, color=grey)
    for i, cell in enumerate(colors):
        x = 753+i*190
        line(x, 41, x+25, 41, colors[cell], 4)
        text(x+34, 46, "Visible" if i == 0 else "Half hidden", 16, 700, colors[cell])
    text(34, 122, "Hidden relation    /    Complete triples out of 48 by number of worked examples", 18, 700)
    text(34, 386, "Explicit standalone    /    Whole answers on 1,152 questions by training updates", 18, 700)
    for column, seed in enumerate(SEEDS):
        for row in range(2):
            x, y = 32+370*column, 142+264*row
            result.append(f'<rect x="{x}" y="{y}" width="354" height="215" rx="12" fill="white"/>')
            text(x+14, y+25, f"Seed {seed}", 16, 700)
            present = [(k, grid[seed, k]) for k in colors if (seed, k) in grid]
            if len(present) < 2:
                text(x+338, y+24, "Pair pending", 13, 400, grey, "end")
            left, top = x+54, y+44
            maximum = 1152 if row else 48
            for k in range(3):
                yp = top+64*k
                line(left, yp, left+269, yp, "#d7e1ee")
                tick = f"{100-k*50}%" if row else str(48-k*24)
                text(left-11, yp+5, tick, 13, 400, grey, "end")
            ticks = (0, 3072, 6144, 9216, END) if row else DEPTHS
            for t in ticks:
                text(round(left+t/ticks[-1]*269, 1), top+154, f"{t:,}", 12, 400, grey, "middle")
            for cell, record in present:
                rows = record["rows"]
                if row:
                    data = [(r["step"], r["fresh"]["exact"]) for r in rows]
                else:
                    data = [(d, rows[-1]["cue"][str(d)]["strict"]) for d in DEPTHS]
                points = [(round(left+t/ticks[-1]*269, 1), round(top+128*(1-v/maximum), 1))
                          for t, v in data]
                color = colors[cell]
                coords = " ".join(f"{a},{b}" for a, b in points)
                style = ' stroke-dasharray="6 4"' if cell == "local-latent" else ""
                result.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="2.3" '
                              f'fill="none"{style}/>')
                radius = 2.8 if style else 4
                for (a, b), (t, v) in zip(points, data, strict=True):
                    result.append(f'<circle cx="{a}" cy="{b}" r="{radius}" fill="{color}" '
                                  f'stroke="white" stroke-width=".7"><title>{seed} {cell} · '
                                  f'{t:,} · {v}/{maximum}</title></circle>')
    text(34, 659, "Each triple needs three correct answers and stops. At zero examples the rule is ambiguous.", 15, color=grey)
    text(34, 683, "Lines connect sampled points. Both conditions use the same local attention preference.", 15, color=grey)
    return "\n".join(result+["</g>", "</svg>", ""])


def render(folder, verify=True):
    records, sources = [], {}
    for path in sorted(folder.glob("*.json")):
        run = json.loads(path.read_text())
        seed = run["design"]["seed"]
        arm = run["design"]["cell"]
        check(seed in SEEDS and path.name == raw_link(seed, arm), "Wrong source name")
        records.append(run)
        for baseline in BASE:
            parent = folder/raw_link(seed, baseline)
            sources[seed, baseline] = json.loads(parent.read_text())
    grid = matched(records, sources)
    documents = {"README.md": report(grid), "DETAIL.md": detail(grid), "cues.svg": chart(grid)}
    for name, body in documents.items():
        path = folder/name
        if verify:
            check(path.read_text() == body, "Cue report differs")
        else:
            with path.open("x") as stream:
                stream.write(body)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    render(args.folder, args.check)
