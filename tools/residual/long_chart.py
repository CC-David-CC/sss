"""Build a separate GitHub-readable scorecard using public SSS aggregates only."""

import argparse
import json
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

from sss.records import file_sha256
from sss.signed import VERSION
from sss.suites.ascii_school.long_scores import (
    DOCS,
    FORMATS,
    MAIN,
    NAMES,
    PANELS,
    SEEDS,
    SKILLS,
    STOPS,
    UPDATES,
    Evidence,
    measure,
)
from sss.suites.ascii_school.residual_report import require
from sss.suites.ascii_school.results_matrix import write

INK = "#102b41"
SLATE = "#425d70"
GREEN = "#00786c"
BLUE = "#315abe"
PAPER = "#ffffff"
LABELS = dict(
    zip(
        SKILLS,
        [
            "Numbered word",
            "Exact copy",
            "String equality",
            "Counting",
            "Alphabetical order",
            "Arithmetic",
            "Story arithmetic",
            "Reading",
            "Pattern repetition",
            "Wildcard",
            "Prefix or suffix",
            "Variables",
            "List position",
            "Brackets",
            "Path checking",
            "Chat revision",
            "Table lookup",
            "Needle retrieval",
            "Tool selection",
            "Paired tool calls",
            "Weather choice",
        ],
        strict=True,
    )
)


def fmt(v, precision=2):
    if v is None:
        return "—"
    return f"{v:+.{precision}f}" if round(v, precision) else "0"


class Chart:
    def __init__(self, w, h, title, description):
        self.w = w
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            "<style>text{font-family:DejaVu Sans,Arial,sans-serif;font-variant-numeric:tabular-nums}</style>",
        ]
        self.rect(0, 0, w, h, PAPER)
        self.text(
            34, 34, "S³    /    ASCII SCHOOL      •      30.48M DENSE", 14, GREEN, 700
        )
        self.text(w - 34, 34, "SIGNED SCORES     /     3 SEEDS", 14, SLATE, 700, "end")
        self.text(34, 80, title, 31, INK, 700)
        self.text(34, 111, description, 17, SLATE)

    def rect(self, x, y, w, h, color, r=0):
        self.svg.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'
        )

    def text(self, x, y, t, size=16, color=INK, weight=400, align="start"):
        self.svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{align}">{escape(str(t))}</text>'
        )

    def save(self, path):
        path.write_text("\n".join([*self.svg, "</svg>", ""]))


def learning(z, out):
    c = Chart(
        1060,
        593,
        "What changed after round 128?",
        "One point for each correct answer, minus one per error, scaled to 100. Zero means half correct.",
    )
    rows = []
    for j, (panel, n) in enumerate(PANELS.items()):
        color = [BLUE, GREEN][j]
        left = 76 + j * 514
        c.text(left - 39, 163, ["Frozen questions", "Fresh questions"][j], 21, INK, 700)
        c.text(left + 411, 162, f"{n} per seed", 15, SLATE, 400, "end")

        def x(i, left=left):
            return left + 407 * (i - 128) / 384

        def y(v):
            return 474 - 3.8 * (v + 15)

        for v in range(-10, 61, 10):
            c.rect(left, y(v), 410, 2 if v == 0 else 1, SLATE if v == 0 else "#dce5ee")
            c.text(
                left - 10, y(v) + 5, fmt(v, 0), 14, SLATE, 600 if not v else 400, "end"
            )
        for i in STOPS:
            c.text(x(i), 499, i, 14, SLATE, 400, "middle")
        for window in (1, 32):
            seq = []
            for i in range(128, 513):
                row = measure(z.learn, MAIN, i + 1 - window, i, n, panel)
                rows.append(row)
                v = row["normalized"]
                seq.append(f"{x(i):.2f},{y(v):.2f}")
            width = 1.7 if window == 1 else 4
            shade = "#bccee8" if not j else "#abdcd3"
            c.svg.append(
                f'<polyline fill="none" stroke="{shade if window == 1 else color}" stroke-linejoin="round" stroke-width="{width}" points="{" ".join(seq)}"/>'
            )
        for i in STOPS:
            r = measure(z.learn, MAIN, i, i, n, panel)
            v = r["normalized"]
            c.svg.append(
                f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" fill="{color}" stroke="white" stroke-width="2" r="5.7"><title>Round {i} • {r["correct"]}/{r["observed_n"]} • {fmt(v)}</title></circle>'
            )
            if i in (128, 256, 512):
                x0 = x(i) + (5 if i == 128 else -3 if i == 512 else 0)
                y0 = y(v) - (39 if i == 128 else 33)
                anchor = "end" if i == 512 else "start" if i == 128 else "middle"
                c.text(x0, y0, fmt(v), 16, color, 700, anchor)
    c.rect(35, 530, 31, 3, "#abc1d6")
    c.text(79, 537, "Each round", 15, SLATE)
    c.rect(217, 529, 31, 4, INK)
    c.text(260, 537, "Trailing 32 rounds", 15, SLATE)
    c.text(466, 537, "●   Selected checkpoints", 15, SLATE)
    c.text(1022, 537, "Training round", 15, INK, 700, "end")
    c.text(
        35,
        574,
        "Each trace averages the same three seeds. The fresh questions rotate. The frozen questions stay fixed.",
        16,
        SLATE,
    )
    c.save(out / "learning.svg")
    write(out / "learning.csv", rows)


def cell_score(v):
    if v is not None and 0 < abs(v) < 0.5:
        return fmt(v, 2) if abs(v) < 0.05 else fmt(v, 1)
    if v is not None and 99.5 <= abs(v) < 100:
        return fmt(v, 1)
    return fmt(v, 0)


def tint(v):
    # Orange versus teal. Signed labels also encode direction.
    if v is None:
        return "#e6ebef", SLATE
    a = (248, 248, 242)
    b = (0, 95, 88) if v >= 0 else (153, 54, 17)
    t = abs(v) / 100
    return "#" + "".join(
        f"{round(lo * (1 - t) + hi * t):02x}" for lo, hi in zip(a, b)
    ), ("#ffffff" if t >= 0.67 else "#102536")


def heat(z, out, skills):
    modes = list(SKILLS if skills else NAMES)
    w = 1110
    h = 239 + 35 * (len(modes) + int(skills))
    c = Chart(
        w,
        h,
        "Which skills transferred to fresh questions?"
        if skills
        else "When did the training methods cross zero?",
        "Signed scores over the last 32 rounds at each checkpoint. Darker cells lie farther from zero."
        if skills
        else "Signed scores at individual checkpoints. A dash means fewer than three verified seeds at that round.",
    )
    stops = STOPS if skills else (128, 160, 192, 224, 256, 384, 512)
    data = z.skills if skills else z.learn
    rows = []
    for j, (panel, count) in enumerate(PANELS.items()):
        start = 246 + j * 426
        c.text(start + 199, 147, panel.capitalize(), 18, INK, 700, "middle")
        for k, end in enumerate(stops):
            c.text(start + 29 + 58 * k, 173, end, 15, SLATE, 600, "middle")
    c.text(33, 173, "Skill" if skills else "Training method", 16, INK, 700)
    for i, m in enumerate(modes + ([MAIN] if skills else [])):
        y = 183 + 35 * i
        label = (
            LABELS.get(m, NAMES.get(m)) if m != MAIN or not skills else "All answers"
        )
        c.text(33, y + 21, label, 16, INK, 700 if m == MAIN else 400)
        for j, (panel, count) in enumerate(PANELS.items()):
            n = (
                count
                if m == MAIN or not skills
                else (8 if j else 35 if m == "needle" else 32)
            )
            for k, end in enumerate(stops):
                row = measure(
                    z.learn if m == MAIN else data,
                    m,
                    end - 31 if skills else end,
                    end,
                    n,
                    panel,
                )
                rows.append(row)
                v = row["normalized"]
                bg, fg = tint(v)
                x = 246 + j * 426 + 58 * k
                c.rect(x, y, 55, 32, bg, 4)
                c.text(
                    x + 27.5,
                    y + 21,
                    cell_score(v),
                    13 if len(cell_score(v)) > 4 else 15,
                    fg,
                    700,
                    "middle",
                )
    for x0, v, label in [
        (34, -100, "−100   All wrong"),
        (313, 0, "0   Equal right and wrong"),
        (659, 100, "+100   All correct"),
        (927, None, "Missing seeds"),
    ]:
        c.rect(x0, h - 35, 19, 19, tint(v)[0], 4)
        c.text(x0 + 27, h - 20, label, 15, SLATE, 600)
    filename = "skills" if skills else "methods"
    c.save(out / (filename + ".svg"))
    write(out / (filename + ".csv"), rows)


def precision(z, out):
    """Three separate protocols. Never use them as a paired precision effect."""
    c = Chart(
        1090,
        641,
        "When did low precision enter the experiment?",
        "Frozen answers across three seeds. The studies use different histories, practice schedules and learning rates.",
    )
    arms = [
        ("Trained from scratch", "Q4 sums  ·  round 256", z.learn, 256, "-sum4"),
        ("Converted for evaluation", "Fixed weights  ·  round 256", z.width, 256, ""),
        ("Switched after round 256", "Q4 sums  ·  round 272", z.forks, 272, "-sum4"),
    ]
    rows = []
    for j, (name, desc, data, end, suffix) in enumerate(arms):
        cx = 223 + 335 * j
        c.text(cx, 160, name, 19, INK, 700, "middle")
        c.text(cx, 186, desc, 15, SLATE, 400, "middle")
        for i in range(1, 9):
            y = 208 + (i - 1) * 47
            if not j:
                c.text(31, y + 23, f"Q{i}", 18, INK, 700)
            r = measure(data, f"q{i}" + suffix, end, end, 675, "frozen")
            rows.append(dict(study=name, **r))
            v = r["normalized"]
            if v is None:
                c.rect(cx - 145, y, 290, 35, "#eef2f5", 6)
                c.text(cx, y + 23, f"{r['seeds']}/3 seeds", 15, SLATE, 600, "middle")
            else:
                c.rect(cx - 145, y, 290, 35, "#f4f7f9", 6)
                c.rect(cx - 1, y + 3, 2, 29, "#8395a4")
                width = 1.38 * abs(v)
                c.rect(
                    cx - width if v < 0 else cx,
                    y + 8,
                    width,
                    19,
                    GREEN if v > 0 else "#b0481f",
                    2,
                )
                c.text(
                    cx + (86 if v < 0 else -86), y + 23, fmt(v), 16, INK, 700, "middle"
                )
        for n in [-100, 0, 100]:
            c.text(cx + 1.38 * n, 599, fmt(n, 0), 14, SLATE, 600, "middle")
    c.text(
        33,
        627,
        "Each bar covers 2,025 assessments. Gray cells give the seed count where a comparison is incomplete.",
        16,
        SLATE,
    )
    c.save(out / "precision.svg")
    write(out / "precision.csv", rows)


def net(r):
    return fmt(r["normalized"])


def fraction(r):
    return f"{r['correct']:,}/{r['observed_n']:,}" if r["seeds"] else "—"


def table(header, values):
    return "\n".join(
        [
            "| " + " | ".join(map(str, header)) + " |",
            "|---|" + "---:|" * (len(header) - 1),
        ]
        + ["| " + " | ".join(map(str, r)) + " |" for r in values]
    )


def detail(dataset, modes, end):
    rows = []
    for m in modes:
        a, b = [measure(dataset, m, end, end, n, p) for p, n in PANELS.items()]

        def pair(s, a=a, b=b):
            return (
                "—"
                if a[f"seed_{s}"] is None
                else f"{a[f'seed_{s}']} / {b[f'seed_{s}']}"
            )

        rows.append(
            [
                NAMES.get(m, m),
                *[pair(s) for s in SEEDS],
                f"{a['seeds']}/3",
                fraction(a),
                fmt(a["net"], 0),
                net(a),
                fraction(b),
                fmt(b["net"], 0),
                net(b),
            ]
        )
    return table(
        [
            "Method",
            "4201",
            "4202",
            "4203",
            "Seeds",
            "Frozen",
            "Net",
            "Score",
            "Fresh",
            "Net",
            "Score",
        ],
        rows,
    )


def totals(z):
    rows = []
    for end in STOPS:
        for p, n in PANELS.items():
            r = measure(z.learn, MAIN, end, end, n, p)
            w = measure(z.learn, MAIN, end - 31, end, n, p)
            rows.append(
                [
                    end,
                    p.capitalize(),
                    *[r["seed_" + str(s)] for s in SEEDS],
                    fraction(r),
                    r["wrong"],
                    fmt(r["net"], 0),
                    f"{r['accuracy_pct']:.2f}%",
                    net(r),
                    net(w),
                ]
            )
    return table(
        [
            "Round",
            "Panel",
            "4201",
            "4202",
            "4203",
            "Right / total",
            "Wrong",
            "Net",
            "Accuracy",
            "Score",
            "32 rounds",
        ],
        rows,
    )


def markdown(z):
    missing = [f"q{i}-sum4" for i in range(5, 9)]
    rows = []
    for mode in NAMES:

        def cell(i, mode=mode):
            a, b = [measure(z.learn, mode, i, i, n, p) for p, n in PANELS.items()]
            return f"{net(a)} / {net(b)}" if a["seeds"] == 3 else f"— ({a['seeds']}/3)"

        rows.append([NAMES[mode], *[cell(i) for i in STOPS]])
    rows.extend([[m, *["— (0/3)"] * len(STOPS)] for m in missing])
    cross = table(["Training", *STOPS], rows)
    grid = []
    for m in ["fp32"] + [f"q{i}" for i in range(1, 9)]:
        a = measure(z.width, m, 256, 256, 675, "frozen")
        grid.append(
            [
                m.upper(),
                *[a[f"seed_{s}"] for s in SEEDS],
                fraction(a),
                a["wrong"],
                fmt(a["net"], 0),
                net(a),
            ]
        )
    formats = []
    for m in FORMATS:
        vals = [measure(z.formats, m, i, i, 675, "frozen") for i in (128, 192, 256)]
        variants = [
            measure(z.later, arm + "/" + m, 272, 272, 675, "frozen")
            for arm in ("constant", "quarter")
        ]
        formats.append(
            [
                m,
                *map(net, vals),
                fraction(vals[-1]),
                fmt(vals[-1]["net"], 0),
                *map(net, variants),
            ]
        )
    skill = []
    for m, label in LABELS.items():

        def cell2(t, m=m):
            f = measure(z.skills, m, t - 31, t, 35 if m == "needle" else 32, "frozen")
            b = measure(z.skills, m, t - 31, t, 8, "fresh")
            return f"{net(f)} / {net(b)}"

        skill.append([label, *[cell2(i) for i in STOPS]])
    skill.append(
        [
            "All answers",
            *[
                " / ".join(
                    net(measure(z.learn, MAIN, t - 31, t, n, p))
                    for p, n in PANELS.items()
                )
                for t in STOPS
            ],
        ]
    )
    early = []
    for m in ["bf16", "q1-sum4", "q2-sum4", "q4-sum4"]:
        early.append(
            [
                NAMES[m],
                *[
                    fraction(measure(z.learn, m, i, i, 675, "frozen"))
                    for i in (16, 128, 256)
                ],
                net(measure(z.learn, m, 256, 256, 675, "frozen")),
            ]
        )
    available = sum(
        measure(z.learn, m, 256, 256, 675, "frozen")["seeds"] for m in NAMES
    )
    coverage = []
    for end in STOPS:
        n = sum(
            measure(z.learn, m, end, end, 675, "frozen")["seeds"]
            for m in [*NAMES, *missing]
        )
        coverage.append(
            [end, n, 48 - n, 675 * n, 675 * (48 - n), 168 * n, 168 * (48 - n)]
        )
    coverage.append(["Total", *[sum(v[j] for v in coverage) for j in range(1, 7)]])
    movement = [
        [
            f"{v['first']}–{v['last']}",
            *[f"{v[k]:,}" for k in ("retained", "gained", "lost", "unresolved")],
            fmt(v["net"], 0),
        ]
        for v in z.movement()
    ]
    return f"""# Signed scores from round 128 to 512

**The 30.48M model improved on both frozen and fresh questions.** With adaptive practice the frozen score climbed from **+1.43 to +42.81**, and fresh questions went from **+7.94 to +43.65**. Averaging over 32 rounds gives the same direction. Three seeds still leave substantial uncertainty.

![Separate curves for frozen and fresh whole answers across training](learning.svg)

[All scores and missing cells](matrix.csv) · [Learning curves](learning.csv) · [Training methods](methods.csv) · [Skills](skills.csv) · [Source hashes](manifest.json)

Each correct whole answer earns one point. Each wrong answer costs one. **Net** is correct minus wrong. **Score** is 100 times net divided by the number scored, from −100 to +100. Here **zero means 50% accuracy**. These 21 skills have different answer spaces, so zero says nothing about chance. These runs required answers. Missing records are excluded.

## Training methods

![Training methods at matched checkpoints, frozen on the left and fresh on the right](methods.svg)

Each cell in the table reads **frozen / fresh**. Charts round to whole points except close to zero and the two extremes. The number beside a dash gives the count of verified seeds in this snapshot. All 36 runs across the 12 methods above have verified histories to round 128. At round 256 the coverage is {available}/36. The four additional Q5–Q8 rows identify gaps in long training. Inference conversions for these widths appear separately below.

{cross}

<details>
<summary>Coverage totals including every gap</summary>

This grid counts 16 methods × 3 seeds at each of the seven displayed rounds. A missing cell may fall outside the original study horizon. It carries no score. The CSV includes the number of unavailable questions for each row. Coverage counts refer to assessments, so the same question can occur many times.

{table(["Round", "Seed runs", "Gaps", "Frozen scored", "Frozen missing", "Fresh scored", "Fresh missing"], [[row[0], *[f"{x:,}" for x in row[1:]]] for row in coverage])}

</details>

Training methods differ in practice selection, arithmetic, rounding and state storage. The first row uses adaptive practice. The remaining measured methods use the uniform schedule. BF16 describes compute with FP32 weights. For example, Q1 / Q4 sums uses one-bit weights and four-bit gradient sums. [Training protocol](../../ASCII-CEILING.md) · [Direct, master and streamed Q4](../../benchmarks/q4-start256/README.md)

## The long adaptive runs

The three seed columns count complete correct answers at that round. The last column pools the 32 assessments ending at that round, with the same number of questions per seed. The 675 frozen questions recur. The 168 fresh questions change between rounds and may recur. Totals count assessments across seeds, including repeats.

{totals(z)}

At 512 the seeds got 521, 508 and 417 frozen questions right. The average hides a 104-answer spread. On the last 32 rounds, fresh performance was positive in all three seeds. The [original statistical checks](../DENSE512.md) have yet to establish a plateau.

### How often did answers change?

Each [row](transitions.csv) sums 32 consecutive round-to-round comparisons on the same frozen item IDs. A change from wrong to right counts once as acquired, and a reversal counts once as lost. **Net learning** is acquired minus lost. A single correction increases the answer net by two points and net learning by one. Repeated flips can cancel.

{table(["Rounds", "Stayed right", "Acquired", "Lost", "Stayed wrong", "Net learning"], movement)}

## What changed by skill?

![Signed score heatmap across all 21 skills and seven matched time windows](skills.svg)

Each cell pools **32 rounds** ending at the listed checkpoint. Each skill has 768 fresh observations per window. Frozen counts use 3,072 observations per skill, except needle retrieval with 3,360. The total weights each answer equally. Positive and negative signs indicate which side of 50% the score falls on.

<details>
<summary>All 21 skills with exact signed scores, frozen / fresh</summary>

{table(["Skill", *STOPS], skill)}

</details>

The fresh panel at 512 alone had 24/24 correct on repeating patterns and 3/24 on table lookup. The longer windows show how consistently this gap appeared. Exact answers alone cannot tell us which operations the model used.

## Round 256 from scratch

The three seed columns below show the numbers correct on **frozen / fresh**. Totals and net include every measured seed. The normalized score requires all three. For instance, a score of zero and a missing seed have different meanings. One missing seed prevents a three-seed comparison.

{detail(z.learn, [*NAMES, *missing], 256)}

### Did a longer run reverse the early result?

{table(["Method", "Round 16", "Round 128", "Round 256", "Score at 256"], early)}

With Q4 gradient sums, Q1 reached 962 correct and Q2 reached 9 out of 2,025 frozen assessments. Q2 stayed near the bottom across all three seeds. These measurements alone cannot distinguish an optimization issue from a limitation of the representation. [Original 16-round results](../../benchmarks/low16/README.md)

## Round 272 after a round-256 fork

These models inherited 256 rounds of learning, then trained for 16 more. Totals refer to the final assessment only. The paired learning-rate and batch variants have uneven seed coverage. The CSV shows all rounds 257–272. The three small-first variants have no published endpoint in this snapshot. [Continuation experiments](../../benchmarks/matrix/README.md) · [Batch order](../../benchmarks/cycles/README.md)

<details>
<summary>All {len(UPDATES)} continuations with measured totals and coverage gaps</summary>

{detail(z.forks, UPDATES, 272)}

</details>

## Q1 through Q8 by training history

[Next test, Q1 → Q2 → Q3 → Q4](../PRECISION-LADDER.md). On all three Q1 parents the first conversion preserved every decoded matrix weight. [First-stage rate comparisons](../TRANSFER-RATES.md) cover the initial switch. Later stages remain separate.

![Signed frozen scores from scratch, conversion only and late switching](precision.svg)

[Precision totals and coverage](precision.csv). At Q2, the models trained from scratch scored 9/2,025. Converting trained weights yielded 657/2,025. Switching the trained models to Q2 and continuing for 16 rounds yielded 1,191/2,025. Each answers a different question. Prior training, learning rate, practice selection and rounding all matter when interpreting these columns.

### Changing precision during evaluation

Here the original adaptive models already trained through round 256. The same three checkpoints are read at different precisions. The table covers frozen questions only.

{table(["Weights", "4201", "4202", "4203", "Right / total", "Wrong", "Net", "Score"], grid)}

[Q1–Q8 measurements](../../benchmarks/q4-study/widths256.csv) · [Storage and changed answers](../formats256/README.md)

The last two columns below apply each conversion to the end of separate constant-rate and quarter-rate continuations. FP32 and BF16 serve as references. These positions share the same checkpoints within each column.

{table(["Format", "128", "192", "256", "Right at 256", "Net at 256", "272 constant", "272 quarter"], formats)}

## Does adding passes help at 512?

These are **separate FP32 replays** of the single-pass checkpoints. Their one-pass totals differ slightly from the training evaluator. Compare like with like within this table. The number in each row gives the number of traversals. The inner variants repeat blocks 3–6 only.

{detail(z.loops, list(dict.fromkeys(m for m, _, _ in z.loops)), 512)}

The models trained to choose when to stop have results through **24 rounds**. They have no 128-round measurement in this snapshot. [Controlled loop replay](../LOOP-SCOPE.md) · [Trained stopping results](../SIGNED-SCORES.md)

## Reproduce the report

The [scoring code](../../../sss/signed.py) reads aggregate outcomes. No optimizer updates, blind examples or changes to qualification criteria are involved. Inputs are [three-seed adaptive histories](../dense512/rounds.csv), [uniform histories](../../benchmarks/uniform256/rounds.csv), [Q4 histories](../../benchmarks/q4-start256/README.md), [low-bit counts and proofs](../long-inputs), [continuations](../../benchmarks/matrix/rounds.csv), [post-training formats](../formats256/formats.csv), [continuation formats](../../benchmarks/q4-study/codecs272.csv), width conversions and the separate loop replay. Each study keeps its own denominator. Pooling all studies would count some checkpoints many times.

From the repository root, choose a new directory. The public build uses Python only.

```sh
python3 -m unittest sss_tests.test_long_scores
python3 -m tools.residual.long_chart new-signed-report
```

The optional [private verifier](../../../tools/residual/long_receipt.py) checks one finalized independent copy at round 128 or 256, including its sidecar, decoded model identity, optimizer, lesson sequence, fresh panels, per-skill totals and prior answer transitions. The published inputs contain counts and fingerprints. No private checkpoint or question text is required to rebuild the charts.
"""


def build(out):
    require(not out.exists() and out.parent.is_dir(), "New destination required")
    z = Evidence(DOCS / "residual/long-inputs")
    for path in sorted(z.folder.glob("*.json")):
        z.recorded(path)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        target = Path(tmp) / "report"
        target.mkdir()
        learning(z, target)
        heat(z, target, True)
        heat(z, target, False)
        precision(z, target)
        write(target / "matrix.csv", z.matrix())
        write(target / "transitions.csv", z.movement())
        (target / "README.md").write_text(markdown(z))
        manifest = {
            "scoring": VERSION,
            "inputs": z.files,
            "outputs": {p.name: file_sha256(p) for p in sorted(target.iterdir())},
        }
        (target / "manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n"
        )
        target.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    build(parser.parse_args().out)
