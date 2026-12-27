"""Verify exact integer weights and render a portable summary. No model required."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.reader_context_choice import PANELS, PINS
from sss.suites.ascii_school.reader_context_cues import TABLES
from sss.suites.ascii_school.reader_context_noise import CLEAN, CONDITIONS, MASS, METHODS, SCHEMA
from .reader_context_choice import ROOT, check_run as check_control
from .reader_context_report import check, finite

WEIGHT = TABLES*MASS
NAMES = ("exact", "rule", "both", "individual", "ties", "gained", "lost",
         "gain_from_one", "loss_from_one")
METRICS = NAMES[:5]
LABELS = {"sum": "Log scores", "vote": "Vote"}
BASIS = {"clean": "Clean", "independent": "Independent", "common": "Common", "repeat": "Repeat"}


def paired(before, after, gain, loss):
    check(before+gain-loss == after and gain <= WEIGHT-before and loss <= before,
          "Impossible paired change")


def verify_row(t, quantum):
    check(set(t) == set(NAMES) and all(type(v) is int and 0 <= v <= 3*WEIGHT and v % quantum == 0
                                      for v in t.values()), "Non-integer or inconsistent probability mass")
    check(max(0, t["rule"]+t["exact"]-WEIGHT) <= t["both"] <= min(t["rule"], t["exact"]) <= WEIGHT
          and 3*t["exact"] <= t["individual"] <= 2*WEIGHT+t["exact"], "Impossible intersection")


def clean_control(t, original):
    a = original["answer"]
    before, one = original.get("previous", {}), original.get("one", {})
    expected = (a["uvw"], original["rule"]["uvw"], original["both"], a["u"]+a["v"]+a["w"],
                original["ties"], before.get("gained", 0), before.get("lost", 0),
                one.get("gained", 0), one.get("lost", 0))
    check(all(t[k] == want*MASS for k, want in zip(NAMES, expected, strict=True)), "Clean drift")


def verify_panel(sets, control):
    check(set(sets) == set(CONDITIONS) and all(set(d) == set(METHODS) for d in sets.values()),
          "Incomplete controls")
    for c in CONDITIONS:
        for method in METHODS:
            rows = sets[c][method]
            check(type(rows) is list and len(rows) == 8, "Missing lengths")
            for n, row in enumerate(rows):
                unit = 5**(7-n) if c == "independent" else MASS if c == "clean" or not n else MASS//5
                verify_row(row, unit)
                paired(rows[n-1]["exact"] if n else 0, row["exact"], row["gained"], row["lost"])
                paired(rows[1]["exact"] if n else 0, row["exact"], row["gain_from_one"], row["loss_from_one"])
                if n == 0:
                    check(row == sets["clean"]["sum"][0] and row["exact"] == row["rule"] == 0
                          and row["ties"] == 3*WEIGHT, "Unexpected unobserved instruction")
                if n == 1:
                    first = sets["clean" if c == "clean" else "independent"]["sum"][1]
                    check(row == first and row["loss_from_one"] == 0, "Different first example")
                if c == "clean" and method == "sum":
                    clean_control(row, control[str(n)])
                if c == "repeat" and n:
                    check(all(row[k] == rows[1][k] for k in METRICS)
                          and row["gain_from_one"]+row["loss_from_one"] == 0
                          and (n == 1 or row["gained"]+row["lost"] == 0), "Repeated answer changed")
                if c in ("independent", "common") and n:
                    # Each clean event contributes at least the all-clean path to this event.
                    portion = (4**n*5**(7-n) if c == "independent" else 4*MASS//5)
                    clean = sets["clean"][method][n]
                    for k in NAMES:
                        cap = 3*WEIGHT if k in ("individual", "ties") else WEIGHT
                        check(clean[k]*portion <= row[k]*MASS <= clean[k]*portion+(MASS-portion)*cap,
                              "Missing or excessive clean contribution")
    return True


def validate(run):
    check(set(run) == set("schema seed parent checkpoint model clean trials mass tables panels eval_s "
                          "elapsed_s peak_B score_queries final_queries".split()), "Wrong fields")
    seed = run["seed"]
    check(run["schema"] == SCHEMA and type(seed) is int and seed in PINS, "Unknown source")
    path = ROOT/"choice-rtx-12288"/f"{seed}.json"
    check(file_sha256(path) == CLEAN[seed] == run["clean"], "Wrong clean reference")
    ctrl = json.loads(path.read_bytes())
    check(check_control(ctrl) == seed and all(run[k] == ctrl[k] for k in ("parent", "model", "checkpoint", "trials")),
          "Wrong checkpoint or bank")
    counts = {"mass": MASS, "tables": TABLES, "score_queries": 8064, "final_queries": 576}
    check(all(type(run[k]) is int and run[k] == v for k, v in counts.items()), "Unexpected coverage")
    check(finite(run["elapsed_s"]) and finite(run["eval_s"]) and 0 < run["eval_s"] <= run["elapsed_s"] <= 180
          and type(run["peak_B"]) is int and 0 < run["peak_B"] < 5_000_000_000, "Invalid cost")
    check(set(run["panels"]) == set(PANELS), "Missing table source")
    for p in PANELS:
        verify_panel(run["panels"][p], ctrl["panels"][p])
    return seed


def sequence(data, p, c, method="sum", key="exact"):
    return [sum(row["panels"][p][c][method][n][key] for row in data.values())/MASS for n in range(8)]


def plot(data):
    """Two aligned panels. Symbols and line styles identify the mechanisms in print."""
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 622" role="img" '
        'aria-labelledby="noise-title noise-desc">',
        '<title id="noise-title">Independent mistakes and repeated mistakes</title>',
        '<desc id="noise-desc">Expected percent of solved triples at one to seven examples. '
        'Two fixed ways to choose a rule, for the same and a different table. '
        'The table below the chart gives the values.</desc>',
        '<rect width="1080" height="622" fill="#f7f7f0" rx="15"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#152d36">',
    ]

    def text(x, y, value, size=15, color="#152d36", weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}" fill="{color}">{value}</text>')

    text(35, 37, "S³    /    READING FROM EXAMPLES                                      30.45 M     ·     3 SEEDS",
         15, "#27645e", 700)
    text(35, 82, "What if one example in five gives the wrong answer?", 31, weight=700)
    text(35, 115, "Expected share of complete three-part tests solved under the specified error process.",
         18, "#445965")
    styles = [
        ("independent", "sum", "Add log scores", "#13548e", ""),
        ("independent", "vote", "One vote each", "#b6471a", "7 4"),
        ("common", "sum", "Shared mistake", "#385047", "2 4"),
        ("clean", "sum", "Clean reference", "#65788e", "6 4"),
    ]
    for i, (_, _, label, color, dash) in enumerate(styles):
        x = 45 + 258*i
        out.append(f'<path d="M{x} 153h40" fill="none" stroke="{color}" stroke-width="4" '
                   f'stroke-dasharray="{dash or "none"}"/>')
        text(x+49, 159, label, 16, color, 700)
    for j, p in enumerate(PANELS):
        left = 89+525*j
        title = ("Examples from the same table", "Examples from another table")[j]
        text(left-12, 210, title, 19, weight=700)
        out.append(f'<rect x="{left-12}" y="232" width="423" height="259" rx="7" fill="white"/>')
        for pct in range(0, 101, 20):
            y = 482-pct*2.4
            out.append(f'<path d="M{left-9} {y}h417" stroke="#d7e0de"/>')
            text(left-18, y+5, f"{pct}%", 14, "#465c66", anchor="end")
        for n in range(1, 8):
            text(left+66*(n-1), 515, n, 15, weight=600, anchor="middle")
        for condition, method, label, color, dash in reversed(styles):
            vals = sequence(data, p, condition, method)[1:]
            coords = [(left+66*i, 482-240*v/(len(data)*TABLES)) for i, v in enumerate(vals)]
            points = " ".join(f"{x},{y:.3f}" for x, y in coords)
            out.append(f'<polyline points="{points}" stroke="{color}" stroke-width="3.1" '
                       f'stroke-dasharray="{dash or "none"}" fill="none"/>')
            if condition == "independent":
                for n, ((x, y), v) in enumerate(zip(coords, vals, strict=True), 1):
                    tooltip = f"<title>{p} table, {label}, n={n}, {v:.4f} of {len(data)*TABLES}</title>"
                    if method == "vote":
                        out.append(f'<rect x="{x-5.5}" y="{y-5.5:.3f}" width="11" height="11" '
                                   f'fill="white" stroke="{color}" stroke-width="2.5">{tooltip}</rect>')
                    else:
                        out.append(f'<circle cx="{x}" cy="{y:.3f}" r="4.5" fill="{color}">{tooltip}</circle>')
    text(540, 550, "Worked examples shown before the final request", 17, weight=600, anchor="middle")
    text(35, 586, "Blue and orange use independent errors. Shared means all examples are correct or all are wrong.",
         16, "#445965")
    text(35, 609, "The procedure knows the two possible instructions. All three histories share the error positions.",
         16, "#445965")
    return "\n".join([*out, "</g></svg>", ""])



def overview(data):
    out = [
        "# How many examples help when some are wrong?",
        "",
        "[Design before measurement](../CONTEXT-NOISE.md) · [Clean results](../choice-rtx-12288/README.md) · "
        "[Full table](DETAIL.md) · [Training comparison](../context-budget-12288/README.md)",
        "",
        "Imagine a teacher sometimes using the other instruction on a worked example. "
        "If the next example is independent, it can correct a misleading clue. "
        "If the teacher made one mistake across the whole page, the next example can reinforce it.",
        "",
        "We replayed three frozen 30.45M readers. A separate program knows two possible instructions. "
        "It scores each displayed answer under both, selects one instruction and asks the reader "
        "to answer a new question. All three histories for the same question must yield the "
        "right values and stops. A different instruction can change the right value. "
        "The experiment measures this combined procedure. [Direct generation](../CONTEXT-CUES.md) "
        "is a different test.",
        "",
        "![Expected successes for both procedures](reliability.svg)",
        "",
        "## Did seven help more than one?",
        "",
        "These are expected counts out of 48 triples for each seed. The two panels show "
        "examples from the question's own table or a different table. **Gained** means a "
        "complete success at seven after failing at one. **Lost** is the reverse. "
        "Each row uses sums of log scores. Weights and denominators are unrounded, "
        "so totals can differ slightly from displayed components.",
        "",
        "|Seed|Table|Error source|One|Seven|Gained|Lost|Change|",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for seed in data:
        for p in PANELS:
            for c in ("independent", "common"):
                seq = data[seed]["panels"][p][c]["sum"]
                a, z = seq[1]["exact"]/MASS, seq[7]["exact"]/MASS
                gain = seq[7]["gain_from_one"]/MASS
                loss = seq[7]["loss_from_one"]/MASS
                out.append(f"|[{seed}]({seed}.json)|{p}|{BASIS[c]}|{a:.3f}|{z:.3f}|"
                           f"{gain:.3f}|{loss:.3f}|{z-a:+.3f}|")
    out.extend([
        "",
        "## All three seeds together",
        "",
        "Expected complete triples out of 144. **Log scores** weights confident preferences "
        "more. **Vote** gives each example the same say except when it is tied. Both pick A "
        "if the total is tied. The no-example prefix must fail at least one history. "
        "Neither the hidden instruction nor the identity of a bad example reaches the selector.",
        "",
        "|Table|Mistakes|Procedure|0|1|2|3|4|5|6|7|",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for p in PANELS:
        for c in CONDITIONS:
            for method in METHODS:
                vals = sequence(data, p, c, method)
                out.append(f"|{p}|{BASIS[c]}|{LABELS[method]}|"+"|".join(f"{v:.2f}" for v in vals)+"|")
    out.extend([
        "",
        "The three readers share 48 target tables. The other-table examples come from "
        "24 reciprocal pairs. We enumerate all possibilities for one specific noise model. "
        "Each example has a one-in-five chance of showing the opposite instruction's answer "
        "except in the clean control. The three histories in a test always share the same "
        "corrupted positions. The independent condition randomizes each position separately. "
        "The common condition makes every position wrong or every position correct. "
        "Repeat copies the first displayed pair, including any mistake.",
        "",
        "The fractional totals are exact weighted expectations before rounding. They are not "
        "new training examples or independent samples of real-world error rates. With equally "
        "strong voters, two contradictory examples tie. A tie always picks A and fails "
        "the strict comparison. A third vote can break that tie.",
        "",
        "## Success per million processed positions",
        "",
        "One uncached final request takes 200 × (n + 1) positions for n examples. "
        "Each triple needs three requests. We divide expected successes by the work for "
        "144 triples. These are estimates for the uncached procedure. This experiment reused "
        "scores during enumeration, so its runtime cannot establish a serving speed.",
        "",
        "|Table|Independent errors|1|2|3|4|5|6|7|",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for p in PANELS:
        for method in METHODS:
            vals = sequence(data, p, "independent", method)
            rates = [x*1e6/(3*TABLES*len(data)*200*(n+1)) for n, x in enumerate(vals) if n]
            out.append(f"|{p}|{LABELS[method]}|"+"|".join(f"{x:.2f}" for x in rates)+"|")
    out.extend([
        "",
        "## Cost of this diagnostic",
        "",
        "|Seed|Cached score queries|Two-pass generations|Evaluation s|Elapsed s|Allocated peak MiB|",
        "|---:|---:|---:|---:|---:|---:|",
    ])
    for seed, row in data.items():
        out.append(f"|{seed}|{row['score_queries']:,}|{row['final_queries']:,}|{row['eval_s']:.2f}|"
                   f"{row['elapsed_s']:.2f}|{row['peak_B']/2**20:.1f}|")
    out.extend([
        "",
        "Elapsed time starts in the probe after process and device initialization. "
        "It includes reading the weights through the final identity checks. "
        "Allocation is the peak reported by PyTorch on one RTX 3070. "
        "There were zero optimizer steps. All probes used development tables.",
        "",
        "## Verify the report",
        "",
        "From the SSS root with the released summary files, use the following offline checks.",
        "",
        "```sh",
        "python -S -m unittest sss_tests.test_reader_noise_report",
        "python -S -m tools.residual.reader_context_noise "
        "docs/residual/reader-transfer/paired/substeps/noise-rtx-12288 --check",
        "```",
        "",
    ])
    return "\n".join(out)


def detail(data):
    out = ["# Expected counts by seed and condition", "",
           "[Summary and chart](README.md) · [Design](../CONTEXT-NOISE.md)", "",
           "Each result is out of 48 triples except for individual answers and tied totals, "
           "which count 144 histories. **Both** requires all rule choices and generated "
           "answers with stops to be correct. Change counts compare exact triples against "
           "the previous prefix or a single example. At zero there is no change comparison. "
           "Open a seed's file for unrounded integer masses and divide by 78,125.", ""]
    for seed, row in data.items():
        for p in PANELS:
            out.extend([f"## [{seed}]({seed}.json) · {p.capitalize()} table", "",
                        "|Errors|Method|N|Exact|Rule|Both|Individual|Ties|Gained|Lost|Gained vs 1|Lost vs 1|",
                        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
            for c in CONDITIONS:
                for m in METHODS:
                    for n, obs in enumerate(row["panels"][p][c][m]):
                        vals = ["—" if not n and k not in METRICS else f"{obs[k]/MASS:.4f}" for k in NAMES]
                        out.append(f"|{BASIS[c]}|{LABELS[m]}|{n}|"+"|".join(vals)+"|")
            out.append("")
    return "\n".join(out)


def render(folder, verify=True):
    data = {}
    for path in sorted(folder.glob("*.json")):
        check(path.is_file() and not path.is_symlink(), "Expected regular aggregate")
        row = json.loads(path.read_bytes())
        seed = validate(row)
        check(seed not in data and path.name == f"{seed}.json", "Wrong name or duplicate")
        data[seed] = row
    check(set(data) == set(PINS), "Need three completed, matched measurements")
    files = {"README.md": overview(data), "DETAIL.md": detail(data), "reliability.svg": plot(data)}
    if verify:
        for name, body in files.items():
            check((folder/name).read_bytes() == body.encode(), f"Changed {name}")
    else:
        check(all(not (folder/name).exists() and not (folder/name).is_symlink() for name in files),
              "Output already exists")
        for name, body in files.items():
            with (folder/name).open("xb") as f:
                f.write(body.encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    render(args.folder, args.check)
