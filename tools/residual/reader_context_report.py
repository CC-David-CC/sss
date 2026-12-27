"""Read-only checks and paired tables for the 30M context screen."""

import argparse
from html import escape
import json
from math import isclose, isfinite
from pathlib import Path
import re
from statistics import mean

from sss.records import digest
from sss.suites.ascii_school.reader_context import ARMS, DEPTHS, READINGS, SEEDS, order

BANK = "284fa70d0cce4a98911ac0cf1508e51a138915392c788aef1023c9e38d2b42c1"
TARGETS = 96
DEPTH_PROBES = [f"{kind}{n}" for kind in ("related", "unrelated") for n in DEPTHS]
PROBES = ["none", "order", "key", *DEPTH_PROBES]
PAIRS = {f"none->{key}" for key in PROBES[1:]} | {
    f"unrelated{n}->related{n}" for n in DEPTHS}
STEP_STATS = "answer_loss hint_loss route_loss grad_norm objective gained lost".split()
TOP = "schema seed steps order inputs torch cuda hardware elapsed_s max_rss_KiB results"
RUN = ("arm seed steps parameters initial final train_s eval_s readings inputs_per_s "
       "peak_allocated_B peak_reserved_B")
COLORS = ("#304259", "#94692b", "#117363", "#404ead", "#a73359")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def finite(value):
    return type(value) in (int, float) and isfinite(value) and value >= 0


def count(n):
    return type(n) is int and 0 <= n <= TARGETS


def reconcile(row, final, extra=()):
    scores, pairs = row["probes"], row["pairs"]
    more = {f"{kind}{n}" for kind in ("related", "unrelated") for n in extra}
    comparisons = {f"none->{key}" for key in more} | {f"unrelated{n}->related{n}" for n in extra}
    check(set(scores) == (set(PROBES) | more if final else {"none"}), "Probe gap")
    check(set(pairs) == (PAIRS | comparisons if final else set()), "Contrast gap")
    for s in scores.values():
        check(set(s) == set("count exact symbol stop symbol_nll truth_mass".split()) and
              s["count"] == TARGETS and all(count(s[k]) for k in ("exact", "symbol", "stop")) and
              max(0, s["symbol"]+s["stop"]-TARGETS) <= s["exact"] <= min(s["symbol"], s["stop"])
              and finite(s["symbol_nll"]) and finite(s["truth_mass"]) and s["truth_mass"] <= 1,
              "Invalid answer counts or confidence")
    for key, p in pairs.items():
        a, b = key.split("->")
        check(set(p) == set("kept lost gained neither changed".split())
              and all(count(x) for x in p.values())
              and sum(p.values())-p["changed"] == TARGETS
              and p["kept"]+p["lost"] == scores[a]["exact"]
              and p["kept"]+p["gained"] == scores[b]["exact"], "Inconsistent transitions")
        if b == "key":
            check(p["changed"] >= p["kept"], "Both right requires a changed answer")
        else:
            check(p["changed"] <= TARGETS-p["kept"], "Both right requires the same answer")


def validate(record):
    check(set(record) == set(TOP.split()) and record["schema"] == "sss.reader-context.v1",
          "Unexpected record schema")
    seed, end = record["seed"], record["steps"]
    check(seed in SEEDS and end in READINGS[1:] and record["order"] == digest(order(seed, end))
          and digest(record["inputs"]) == BANK, "Training stream or probe mismatch")
    check(all(re.fullmatch(r"[A-Za-z0-9_ .()+-]{1,96}", record[k])
              for k in ("hardware", "torch", "cuda")), "Unknown hardware or runtime")
    check(finite(record["elapsed_s"]) and 0 < record["max_rss_KiB"] < 2**35,
          "Missing resource data")
    runs = record["results"]
    check(len(runs) == len(ARMS) and {r["arm"] for r in runs} == ARMS.keys(),
          "Missing or repeated training condition")
    check(len({r["initial"] for r in runs}) == 1, "Mismatched starting state")
    for r in runs:
        check(set(r) == set(RUN.split()) and (r["seed"], r["steps"]) == (seed, end) and
              r["parameters"] == 30451712 and r["initial"] != r["final"] and
              all(re.fullmatch("[a-f0-9]{64}", r[k]) for k in ("initial", "final")),
              "Invalid model identity")
        check(0 < r["peak_allocated_B"] <= r["peak_reserved_B"] and
              r["train_s"] > 0 and isclose(r["inputs_per_s"]*r["train_s"], 800*end),
              "Inconsistent time or memory")
        rows = r["readings"]
        check([x["step"] for x in rows] == [s for s in READINGS if s <= end], "Partial horizon")
        check(rows[0]["probes"] == runs[0]["readings"][0]["probes"], "Different initial probes")
        previous = None
        for row in rows:
            fields = set("step train_s eval_s probes pairs".split())
            if previous:
                fields.update(STEP_STATS)
            check(set(row) == fields and finite(row["train_s"]) and finite(row["eval_s"]),
                  "Invalid reading")
            reconcile(row, row["step"] == end)
            if previous:
                a = previous["probes"]["none"]["exact"]
                b = row["probes"]["none"]["exact"]
                check(all(finite(row[k]) for k in STEP_STATS) and
                      isclose(row["objective"], row["answer_loss"] +
                              .25*(row["hint_loss"]+row["route_loss"]), rel_tol=3e-6),
                      "Invalid training objective")
                check(count(row["gained"]) and count(row["lost"]) and
                      row["lost"] <= a and row["gained"] <= TARGETS-a
                      and a+row["gained"]-row["lost"] == b, "Invalid learning gain")
                check(all(row[k] > previous[k] for k in ("train_s", "eval_s")),
                      "Nonmonotonic time")
            else:
                check(row["train_s"] == 0, "Missing initial evaluation")
            previous = row
        check(all(r[k] == previous[k] for k in ("train_s", "eval_s")), "Time mismatch")
    check(sum(r["train_s"]+r["eval_s"] for r in runs) <= record["elapsed_s"],
          "Incorrect elapsed time")
    return {r["arm"]: r for r in runs}


def cohort(records):
    check(records and len({(r["hardware"], r["torch"], r["cuda"], r["steps"])
                           for r in records}) == 1, "Require one matched device, runtime and horizon")
    check(len({r["seed"] for r in records}) == len(records), "Repeated seed")
    by_seed = {r["seed"]: validate(r) for r in sorted(records, key=lambda r: r["seed"])}
    check(len({r["single"]["initial"] for r in by_seed.values()}) == len(records),
          "Repeated initialization")
    return by_seed


def points(run):
    return [r["probes"]["none"]["exact"] for r in run["readings"]]


def exact(run, probe="none"):
    return run["readings"][-1]["probes"][probe]["exact"]


def tables(records, by_seed):
    missed = [str(s) for s in SEEDS if s not in by_seed]
    first = records[0]
    out = [f'# {first["hardware"]} at {first["steps"]:,} updates',
           "", f'PyTorch {first["torch"]}, CUDA {first["cuda"]}. Each score counts '
           'whole answers out of 96 including the generated stop. Two targets share each '
           'of 48 unseen development tables. Compare seeds within this device and horizon.',
           "", "Missing seeds " + (", ".join(missed) if missed else "none") + ".",
           "", "![Training and demonstration effects](context.svg)", "",
           "## Training with and without prior examples", "",
           "Unassisted exact answers by step. The last three columns show the endpoint "
           "difference from single on the same seed, first sampled step with at least 48 "
           "correct, and synchronized training seconds excluding probes. A dash means no "
           "observed crossing.", ""]
    steps = [s for s in READINGS if s <= first["steps"]]
    out += ["|Seed|Arm|"+"|".join(map(str, steps))+"|Δ vs single|First ≥48|Train s|",
            "|---:|---|"+"---:|"*(len(steps)+3)]
    for seed, runs in by_seed.items():
        for arm in ARMS:
            r = runs[arm]
            xs = points(r)
            crossing = next((str(s) for s, n in zip(steps, xs, strict=True) if n >= 48), "—")
            out.append(f'|{seed}|{arm}|'+"|".join(map(str, xs))+
                       f'|{xs[-1]-exact(runs["single"]):+d}|{crossing}|{r["train_s"]:.2f}|')
    out += ["", "## Solved examples at test time", "",
            "R uses the requested table. U uses another table with the same answer sequence. "
            "Each pair of changes shows gained / lost answers when switching from U to R "
            "at that depth. The same 96 targets recur across columns.", "",
            "|Seed|Arm|Alone|R1|U1|+ / −|R3|U3|+ / −|R7|U7|+ / −|",
            "|---:|---|"+"---:|"*10]
    for seed, runs in by_seed.items():
        for arm in ARMS:
            r = runs[arm]
            values = []
            for n in DEPTHS:
                pair = r["readings"][-1]["pairs"][f"unrelated{n}->related{n}"]
                values.extend([str(exact(r, f"related{n}")), str(exact(r, f"unrelated{n}")),
                               f'{pair["gained"]} / {pair["lost"]}'])
            out.append(f'|{seed}|{arm}|{exact(r)}|'+"|".join(values)+"|")
    out += ["", "## Transfer and cost", "",
            "Order and Key give exact answers when reordering the rows or changing the key. "
            "Both counts original and changed-key pairs solved together. P is mean probability "
            "of the correct symbol alone. Time includes only the indicated computation. "
            "Allocated and reserved are separate process peaks for the arm.", "",
            "|Seed|Arm|Order|Key|Both|P|Positions/s|Eval s|Alloc MiB|Reserve MiB|",
            "|---:|---|"+"---:|"*8]
    for seed, runs in by_seed.items():
        for arm in ARMS:
            r = runs[arm]
            end = r["readings"][-1]
            out.append(f'|{seed}|{arm}|{exact(r, "order")}|{exact(r, "key")}|'
                       f'{end["pairs"]["none->key"]["kept"]}|'
                       f'{end["probes"]["none"]["truth_mass"]:.4f}|{r["inputs_per_s"]:,.0f}|'
                       f'{r["eval_s"]:.2f}|{r["peak_allocated_B"]/2**20:.1f}|'
                       f'{r["peak_reserved_B"]/2**20:.1f}|')
    out.extend(["", "## Measurement order", ""])
    for rec in sorted(records, key=lambda r: r["seed"]):
        line = " → ".join(r["arm"] for r in rec["results"])
        out.append(f'- [{rec["seed"]}]({rec["seed"]}.json) ran {line} in '
                   f'{rec["elapsed_s"]:.1f} s including setup inside the runner. '
                   f'Process RSS peaked at {rec["max_rss_KiB"]/1024:.0f} MiB.')
    out.extend(["", "See the [design and limitations](../CONTEXT.md).", ""])
    return "\n".join(out)



def chart(records, rows):
    """One hardware cohort at a time. Every cell uses all displayed seeds."""
    first = records[0]
    horizon = first["steps"]
    device = escape(first["hardware"].replace("NVIDIA ", ""))
    steps = [s for s in READINGS if s <= horizon]
    data = {a: [v[a] for v in rows.values()] for a in ARMS}
    series = {a: [mean(col) for col in zip(*map(points, data[a]), strict=True)] for a in ARMS}
    top = min(96, max(12, 12*int(max(map(max, series.values()))//12+1)))
    title = f'{device} · {horizon:,} updates · {len(rows)} paired seed' + ("s" if len(rows) != 1 else "")
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 668" '
           'role="img" aria-labelledby="title description">',
           f'<title id="title">One lookup with a longer context. {title}</title>',
           '<desc id="description">Mean unassisted exact answers by training step. '
           'The grid shows mean exact answers with related demonstrations. Smaller '
           'numbers give differences from equal-length unrelated demonstrations. '
           'All individual results are in the accompanying tables.</desc>',
           '<rect width="1200" height="668" fill="#f5f7fa"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#152638">']

    def label(x, y, s, size=15, fill="#152638", anchor="start", weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" text-anchor="{anchor}">{s}</text>')

    def line(x1, y1, x2, y2, color="#dbe1e8", opt=""):
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" {opt}/>')

    label(40, 43, "One lookup  /  How much context helps?", 29, weight=700)
    label(40, 76, title+"  ·  96 questions on 48 development tables", 17, "#475a70")
    for x, w in ((32, 539), (587, 581)):
        svg.append(f'<rect x="{x}" y="107" width="{w}" height="477" rx="14" fill="white"/>')
    label(54, 146, "Learning without hints at test time", 20, weight=700)
    label(54, 174, "Mean exact answers out of 96", 15, "#475a70")
    label(609, 146, "Adding solved examples at test time", 20, weight=700)
    label(609, 174, "Mean exact answers with the same table", 15, "#475a70")

    def py(n):
        return round(451-230*n/top, 2)

    def px(i):
        return round(88+443*i/(len(steps)-1), 2)

    for i in range(5):
        val = top*i//4
        y = py(val)
        label(78, y+5, str(val), 13, "#536278", "end")
        line(88, y, 531, y)
    line(88, py(8), 531, py(8), "#66788c", 'stroke-dasharray="4 4"')
    for i, step in enumerate(steps):
        label(px(i), 475, f"{step:,}", 12, "#536278", "middle")
    label(308, 505, "Updates  ·  sampled steps equally spaced", 14, "#475a70", "middle")
    label(54, 539, "Dashes mark 8 of 96, the uniform payload baseline", 14, "#475a70")
    label(54, 561, "with a correct stop. Coincident curves may overlap.", 14, "#475a70")
    label(608, 209, "Training", 13, "#475a70", weight=700)
    for j, n in enumerate((0, *DEPTHS)):
        label(775+106*j, 209, "Alone" if not n else f"+{n} solved", 14, "#475a70", "middle", 700)
    for i, (arm, color) in enumerate(zip(ARMS, COLORS, strict=True)):
        coords = [(px(j), py(x)) for j, x in enumerate(series[arm])]
        ps = " ".join(f"{x},{y}" for x, y in coords)
        svg.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.8" points="{ps}"/>')
        for x, y in coords:
            svg.append(f'<circle cx="{x}" cy="{y}" r="{6-.6*i}" stroke="white" fill="{color}"/>')
        y = 223+60*i
        line(608, y+27, 626, y+27, color, 'stroke-width="4"')
        label(634, y+32, arm, 15, color, weight=700)
        for j, n in enumerate((0, *DEPTHS)):
            v = mean(exact(r, f"related{n}" if n else "none") for r in data[arm])
            x = 775+106*j
            svg.append(f'<rect x="{x-50}" y="{y}" width="100" height="54" rx="6" '
                       f'fill="#137861" fill-opacity="{.055+.31*v/TARGETS:.3f}"/>')
            label(x, y+(23 if n else 34), f"{v:.1f}", 18, anchor="middle", weight=700)
            if n:
                delta = v-mean(exact(r, f"unrelated{n}") for r in data[arm])
                label(x, y+43, f"{delta:+.1f}", 14,
                      "#87203a" if delta < 0 else "#164841", "middle")
    label(610, 539, "Small numbers give the change from showing those same", 14, "#475a70")
    label(610, 561, "answers on a different table. Negative means fewer correct.", 14, "#475a70")
    label(40, 616, "All arms see the same eight questions per update. Masked8 prevents reading earlier examples.", 16)
    label(40, 644, "A whole answer requires the correct symbol and a stop. This development screen uses no blind tests.", 15, "#475a70")
    svg.append("</g></svg>")
    return "\n".join(svg)+"\n"


def render(root, verify=False):
    records = [json.loads(p.read_text()) for p in sorted(root.glob("*.json"))]
    matched = cohort(records)
    for r in records:
        check(json.loads((root/f'{r["seed"]}.json').read_text()) == r, "Wrong input name")
    outputs = {"README.md": tables(records, matched), "context.svg": chart(records, matched)}
    if verify:
        for name, content in outputs.items():
            check((root/name).read_text() == content, "Published output differs")
    else:
        check(not any((root/name).exists() for name in outputs), "Use a new report directory")
        for name, content in outputs.items():
            with (root/name).open("x") as f:
                f.write(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    render(args.directory, args.check)
