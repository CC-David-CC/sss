"""Compare prefix lengths on the same development questions at a fixed horizon."""

import argparse
import json
from pathlib import Path

from sss.suites.ascii_school.reader_context_cues import DEPTHS, SEEDS, TABLES, WIDTH, budget
from .reader_context_amount import saved_bits, skill
from .reader_context_choice import PANELS, ROOT, check_run
from .reader_context_cues import ALL, check, matched
from .reader_context_depth_report import collect

N = len(SEEDS)*TABLES
BASE = ("grouped-single", "grouped-open2", "grouped-open4", "grouped-open8")
DIRECT = (*BASE, "local-explicit", "local-latent")
HIDDEN = ("local-explicit", "local-latent", "choice")
LABEL = {**ALL, "grouped-open2": "Pairs", "grouped-open4": "Groups of four", "choice": "Score two rules"}


def cost(n):
    """Per final question, counting both generation passes and every candidate."""
    check(type(n) is int and n in DEPTHS, "Unmeasured demonstration count")
    # A single training pack here gives eight 100-position isolated forwards.
    ref = budget(1, False)
    forwards = 2*(n+1)
    positions = forwards*(ref["positions"]//WIDTH)
    short = forwards*(ref["score_entries"]//WIDTH)
    long = short*(n+1)
    work = forwards*(ref["forward_matmul_flop"]//WIDTH)
    # Each extra score slot contributes QK and AV at head dimension 64.
    return positions, short, long, work, work+4*64*(long-short)


def load_studies():
    def read(path):
        return json.loads(path.read_text())

    def records(folder, names):
        paths = {p.name: p for p in (ROOT/folder).glob("*.json")}
        check(set(paths) == set(names), "Missing or unexpected records in "+folder)
        return [read(paths[name]) for name in names]

    sources = {(s, c): read(ROOT/"depth-rtx-12288"/f"{s}-{c}.json") for s in SEEDS for c in BASE}
    check(collect(sources.values()) == sources, "Incorrectly filed grouped references")
    ids = [(s, c) for s in SEEDS for c in HIDDEN[:-1]]
    trials = records("cue-rtx-12288", [f"{s}-{c}.json" for s, c in ids])
    for (s, c), row in zip(ids, trials, strict=True):
        check((row["design"]["seed"], row["design"]["cell"]) == (s, c), "Swapped training files")
    grid = {**sources, **matched(trials, sources)}
    frozen = records("choice-rtx-12288", [f"{s}.json" for s in SEEDS])
    for s, run in zip(SEEDS, frozen, strict=True):
        check(check_run(run) == s, "Swapped frozen files")
        grid[s, "choice"] = run
    return measures(grid)


def measures(grid):
    check(set(grid) == {(s, c) for s in SEEDS for c in (*DIRECT, "choice")}, "Incomplete comparison")
    direct, hidden = {}, {}
    for s in SEEDS:
        selector = grid[s, "choice"]
        check(selector["checkpoint"] == grid[s, "grouped-single"]["checkpoint"], "Wrong reader")
        for cell in DIRECT:
            probes = grid[s, cell]["rows"][-1]["probes"]
            direct[s, cell] = [probes[f"related{k}" if k else "none"]["exact"] for k in DEPTHS]
        for cell in HIDDEN:
            if cell != "choice":
                cfg = grid[s, cell]["design"]["cue"]
                check(cfg["trials"] == selector["trials"], "Changed target histories")
                scores = grid[s, cell]["rows"][-1]["cue"]
            for panel in PANELS:
                if cell == "choice":
                    scores = selector["panels"][panel]
                    counts = [scores[str(k)]["answer"]["uvw"] for k in DEPTHS]
                    effect = scores["7"]["one"]
                else:
                    counts = [scores[f"other{k}" if k and panel == "other" else str(k)]["strict"]
                              for k in DEPTHS]
                    # Native vs_one always uses the same-table one-shot panel.
                    # Do not label this as the unrelated-table one-shot comparison.
                    effect = scores["7"]["vs_one"] if panel == "same" else None
                check(counts[0] == 0, "Rule recovered without any evidence")
                hidden[s, cell, panel] = counts, effect
    return direct, hidden, [*training_yield(grid), "", *retention(grid), "", *selector_clock(grid), "",
                            *breakdown(grid), "", *standalone(grid)]


def combine(rows, limit):
    check(set(rows) == set(SEEDS), "Seeds do not match")
    for row in rows.values():
        check(len(row) == len(DEPTHS) and all(type(x) is int and 0 <= x <= limit for x in row),
              "Unknown denominator")
    return [sum(rows[s][n] for s in SEEDS) for n in DEPTHS]


def curves(direct, hidden):
    data = [(LABEL[c], combine({s: direct[s, c] for s in SEEDS}, 96)) for c in DIRECT]
    for panel in PANELS:
        data += [(LABEL[c], combine({s: hidden[s, c, panel][0] for s in SEEDS}, TABLES))
                 for c in HIDDEN]
    return data


def rate(count, n):
    """Correct triples per million positions within one condition, no cache reuse."""
    return 1.e6*count/(N*3*cost(n)[0])


def comparison(hidden):
    out = ["## Did six extra examples recover errors?", "",
           "Each row uses the same 48 final questions for that seed and table source. "
           "Count all three histories correct with stops. The difference is seven "
           "minus one. Dashes mean only the net change can be recovered. The native "
           "other-table records measure transitions from a *same-table* one-example "
           "reference. They cannot tell us which answers changed within that row.", "",
           "|Seed|Reader|Table|One|Seven|Kept|Gained|Lost|Net|",
           "|---:|---|---|---:|---:|---:|---:|---:|---:|"]
    for s in SEEDS:
        for c in HIDDEN:
            f = f"choice-rtx-12288/{s}" if c == "choice" else f"cue-rtx-12288/{s}-{c}"
            for panel in PANELS:
                xs, t = hidden[s, c, panel]
                shift = "—|—|—" if t is None else f'{t["kept"]}|{t["gained"]}|{t["lost"]}'
                if t is not None:
                    check(t["kept"]+t["lost"] == xs[1] and t["kept"]+t["gained"] == xs[7],
                          "Different paired targets")
                out.append(f"|{s}|[{LABEL[c]}](../{f}.json)|{panel}|{xs[1]}|{xs[7]}|"
                           f"{shift}|{xs[7]-xs[1]:+d}|")
    return out


def retention(grid):
    """Entire standalone census. Every condition has the same update count."""
    out = ["## How quickly did standalone answers stick?", "",
           "Take the separate 1,152-question standalone census with the instruction "
           "shown. Each reader started with zero exact answers on this test. "
           "Kept counts the same questions answered correctly at both 9,216 and "
           "12,288 updates. Each stable answer counts once. A rate divides that "
           "count by all training seconds through 12,288. It is a descriptive yield "
           "on this fixed bank. Learning can vary over time. A model can guess "
           "correctly twice. Training seconds exclude evaluation, saves and retries. "
           "Desktop load varied. See [measured clocks](../cue-rtx-12288/DETAIL.md).", "",
           "|Seed|Training|9,216|12,288|Kept|Gained|Lost|Train s|Kept/s|",
           "|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for seed in SEEDS:
        for c in DIRECT:
            steps = grid[seed, c]["rows"]
            first, (left, right) = steps[0], steps[-2:]
            check([r["step"] for r in (first, left, right)] == [0, 9216, 12288]
                  and first["fresh"]["exact"] == 0, "Wrong retention window")
            start, end = left["fresh"]["exact"], right["fresh"]["exact"]
            t = right["fresh"]["answers"]
            seconds = right["train_s"]
            check(seconds > 0 and t["kept"]+t["lost"] == start and t["kept"]+t["gained"] == end,
                  "Inconsistent retention")
            folder = "depth" if c in BASE else "cue"
            file = f"../{folder}-rtx-12288/{seed}-{c}.json"
            out.append(f'|{seed}|[{LABEL[c]}]({file})|{start}|{end}|{t["kept"]}|'
                       f'{t["gained"]}|{t["lost"]}|{seconds:.1f}|{t["kept"]/seconds:.3f}|')
    return out


def selector_clock(grid):
    """Combine synchronized selection and generation times, never the per-run rates."""
    out = ["## Is the extra evidence worth the time?", "",
           "Only the [two-rule procedure](../choice-rtx-12288/DETAIL.md) records a "
           "synchronized clock at each length. Count solved triples out of 48 per seed. "
           "Gained and lost compare with **one** example on the same target. Divide "
           "the total solved across all three seeds by the sum of seconds for all "
           "432 histories, including failures. That clock covers choosing and "
           "generating. It excludes loading, constructing the probes and grading.", "",
           "These are batched measurements in a fixed order, with one timing per "
           "seed and condition on a shared desktop. They describe this replay. "
           "Small differences need repeated, counterbalanced timings. Native timings "
           "do not isolate each length.", "",
           "|Table|Shown|7612|7613|7614|Total /144|Gained|Lost|Seconds|Triples/s|",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for panel in PANELS:
        rows = [grid[s, "choice"]["panels"][panel] for s in SEEDS]
        for n in DEPTHS[1:]:
            samples = [p[str(n)] for p in rows]
            solved = [r["answer"]["uvw"] for r in samples]
            check(all(type(r["seconds"]) in (float, int) and 0 < r["seconds"] <= 180
                      for r in samples), "Missing selection clock")
            seconds = sum(r["seconds"] for r in samples)
            gained, lost = 0, 0
            if n > 1:
                for p, r in zip(rows, samples, strict=True):
                    t = r["one"]
                    check(t["kept"]+t["lost"] == p["1"]["answer"]["uvw"] and
                          t["kept"]+t["gained"] == r["answer"]["uvw"], "Mismatched one-shot scores")
                    gained += t["gained"]
                    lost += t["lost"]
            out.append(f"|{panel}|{n}|"+"".join(f"{v}|" for v in solved)
                       +f"{sum(solved)}|{gained}|{lost}|{seconds:.3f}|{sum(solved)/seconds:.2f}|")
    return out


def training_yield(grid):
    out = ["## Which training setup uses its time well?", "",
           "Each update supervised eight questions at 800 positions total. "
           "With pairs there were four independent groups of two. With fours "
           "there were two independent groups of four. An answer sees earlier "
           "examples in its group only. The last two conditions use the same "
           "group of eight with a different attention preference.", "",
           "All counts here are out of 3,456 standalone trials on the same "
           "1,152 fresh questions across three seeds. **Row** counts how often "
           "block four's highest attention mass identified the right table row. "
           "**Row only** is the subset with a wrong final answer or stop. It is "
           "an internal measurement and cannot tell us whether the model actually "
           "used the row. **Kept** requires a correct answer and stop at both "
           "9,216 and 12,288 updates. Divide kept by total training seconds. "
           "This yield depends on the chosen question bank and checkpoint interval.", "",
           "|Training|Row|Row only|Exact|Kept|Train s|Kept/s|",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for c in DIRECT:
        final = [grid[s, c]["rows"][-1] for s in SEEDS]
        fresh = [r["fresh"] for r in final]
        rows = sum(f["row"] for f in fresh)
        missed = rows-sum(f["row_and_exact"] for f in fresh)
        exact = sum(f["exact"] for f in fresh)
        kept = sum(f["answers"]["kept"] for f in fresh)
        seconds = sum(r["train_s"] for r in final)
        check(0 <= missed <= rows and rows-missed <= exact and seconds > 0, "Invalid yield")
        out.append(f"|{LABEL[c]}|{rows}|{missed}|{exact}|{kept}|{seconds:.1f}|{kept/seconds:.3f}|")
    return out


def breakdown(grid):
    """The two successes are measured on identical triples. A triple can pass either test alone."""
    out = ["## Which part failed?", "",
           "The [two-rule procedure](../CONTEXT-CHOICE.md) chooses an instruction and "
           "then asks the frozen reader for the final value. Each test requires success "
           "on all three histories of a table. **Both** means three correct choices "
           "and three exact answers with stops. **Choice only** means the reader "
           "missed at least one answer or stop despite all choices being correct. "
           "**Answer only** means at least one choice was wrong even though the "
           "three outputs were correct. **Neither** means both tests failed, "
           "possibly on different histories.", "",
           "The four columns sum to 144 table trials per row. The final column "
           "counts answer failures despite correct choices, divided by the number "
           "of perfect choices. Its denominator can change with example count. "
           "Dashes indicate an empty denominator.", "",
           "|Table|Shown|Both|Choice only|Answer only|Neither|Failed after correct choices|",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for panel in PANELS:
        for n in DEPTHS[1:]:
            a = b = c = d = 0
            for s in SEEDS:
                score = grid[s, "choice"]["panels"][panel][str(n)]
                r, y, j = score["rule"]["uvw"], score["answer"]["uvw"], score["both"]
                check(all(type(k) is int and 0 <= k <= TABLES for k in (r, y, j))
                      and max(0, r+y-TABLES) <= j <= min(r, y), "Impossible joint count")
                a += j
                b += r-j
                c += y-j
                d += TABLES-r-y+j
            fraction = f"{b}/{a+b}" if a+b else "—"
            out.append(f"|{panel}|{n}|{a}|{b}|{c}|{d}|{fraction}|")
    return out


def standalone(grid):
    """Use the balanced standalone census only, never the selected or hidden prompts."""
    out = ["## Could the reader locate a key but still miss the answer?", "",
           "On each of the 1,152 explicit standalone questions, the "
           "[reader](../../../../../../sss_integration/reader_context_depth.py) "
           "scores a table row. Key and instruction count matches to the two "
           "parts of its address. Row requires both. Row + answer also requires "
           "a correct output and stop. The symbols column counts distinct first outputs, including "
           "any outside the 12 possible answers. All counts use the final checkpoint.", "",
           "A constant valid answer followed by a stop earns 96 exact answers. "
           "We reuse the [original scores](../../../../../../tools/residual/reader_context_amount.py). "
           "Skill is 100 × (exact − 96) / 1,056. Bits per answer symbol is "
           "log₂(12) minus the model's mean loss on that symbol in bits. "
           "A negative bits score means a uniform distribution on the 12 valid answers "
           "gave better average log likelihood. Neither baseline applies to the "
           "separate 96-request subset or to the hidden triples.", "",
           "|Seed|Training|Key|Instruction|Row|Row + answer|Symbols|Exact|Skill|Bits/symbol|",
           "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in SEEDS:
        for c in DIRECT:
            r = grid[s, c]["rows"][-1]["fresh"]
            key, rel, row, both, y = (r[k] for k in ("key", "relation", "row", "row_and_exact", "exact"))
            check(r["count"] == 1152 and 1 <= r["distinct"] <= 32
                  and max(0, key+rel-1152) <= row <= min(key, rel)
                  and max(0, row+y-1152) <= both <= min(row, y), "Wrong census intersection")
            out.append(f"|{s}|{LABEL[c]}|{key}|{rel}|{row}|{both}|{r['distinct']}|"
                       f"{y}|{skill(y):+.2f}|{saved_bits(r['symbol_nll']):+.4f}|")
    return out


def chart(data):
    """Bar lengths show the fraction correct. The number inside is the raw count."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="860" '
           'viewBox="0 0 1140 860" role="img" aria-labelledby="title desc">',
           '<title id="title">Useful worked examples by reader and task</title>',
           '<desc id="desc">Same question with zero through seven examples. '
           'The instruction is given in the first panel and hidden in the others. '
           'The last column compares seven against one.</desc>',
           '<rect width="1140" height="860" fill="#f4f7fa"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#152f48">']

    def text(x, y, value, size=16, weight=400, anchor="start", ink="#152f48"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}" fill="{ink}">{value}</text>')

    text(30, 42, "When does another example help?", 29, 700)
    text(30, 72, "30.45M parameters   /   12,288 training updates   /   Three seeds per row", 17)
    text(30, 115, "Training or procedure", 16, 700)
    for n in DEPTHS:
        text(293+94*n, 115, f"{n} shown", 15, 700, "middle")
    text(1060, 115, "7 vs 1", 15, 700, "middle")
    sections = (
        (0, 6, 134, 96*len(SEEDS), "Instruction given   ·   Correct answers", "#196793"),
        (6, 9, 429, N, "Hidden instruction   ·   Same table   ·   Correct triples", "#047163"),
        (9, 12, 607, N, "Hidden instruction   ·   Other table   ·   Correct triples", "#047163"),
    )
    for start, end, top, limit, title, ink in sections:
        out.append(f'<rect x="18" y="{top}" width="1104" height="{49+39*(end-start)}" '
                   'rx="10" fill="white"/>')
        text(32, top+28, f"{title}   /   {limit}", 18, 700, ink=ink)
        for i, (name, counts) in enumerate(data[start:end]):
            y = top+59+i*39
            text(32, y, name, 16, 600)
            for n, hits in enumerate(counts):
                x = 293+94*n
                out.extend([f'<g><title>{title}, {name}, {n} examples, {hits}/{limit}</title>',
                            f'<rect x="{x-40}" y="{y+6}" width="80" height="6" fill="#e7ecf1"/>',
                            f'<rect x="{x-40}" y="{y+6}" width="{80*hits/limit:.3f}" height="6" '
                            f'fill="{ink}"/>'])
                text(x, y, hits, 17, 600, "middle")
                out.append("</g>")
            change = counts[7]-counts[1]
            color = "#046656" if change > 0 else "#a13b2a" if change < 0 else "#425c72"
            text(1060, y, f"{change:+}" if change else "0", 18, 700, "middle", color)
    text(30, 806, "Each triple requires three correct answers and stops for one identical final question.", 16)
    text(30, 833, "Score two rules uses an external procedure. Seven examples process four times the positions of one.", 16)
    return "\n".join([*out, "</g></svg>", ""])


def highlights(direct, hidden):
    empty = sum(direct[s, "grouped-single"][0] for s in SEEDS)
    one = sum(direct[s, "grouped-single"][1] for s in SEEDS)

    def tally(panel, n):
        return sum(hidden[s, "choice", panel][0][n] for s in SEEDS)

    return [
        "**Give the example a job.** Imagine a table with two possible instructions "
        "for each key. If the last question gives the instruction, the reader "
        "can look up the answer directly. If the instruction is missing, a single "
        "worked example can reveal it. That still leaves the reader with the job "
        "of finding and returning the new value.", "",
        f"- **Instruction given.** The isolated readers answered {empty} of "
        f"{96*len(SEEDS)} correctly alone and {one} with one worked example. "
        "See [which question they answered](../CONTEXT-INTERVENTION.md).",
        f"- **Instruction missing.** A program compared two possible instructions "
        f"using the same readers. With one, two and seven same-table examples it "
        f"solved {tally('same', 1)}, {tally('same', 2)} and {tally('same', 7)} of "
        f"{N} three-part tests. Using another table gave {tally('other', 1)}, "
        f"{tally('other', 2)} and {tally('other', 7)}. "
        "Seven examples required four times as many input positions as one.", "",
        "That program already knew the alternatives. The separately trained local "
        "readers tried to use the examples directly. The chart shows both methods. "
        "These short, unambiguous examples cannot tell us how many demonstrations "
        "are useful when the examples are noisy or each supplies a different clue.",
    ]


def report(direct, hidden, training):
    data = curves(direct, hidden)
    out = ["# How many examples should come before a question?", "",
           "[Training context](../amount-rtx-12288/README.md) · "
           "[Native context](../cue-rtx-12288/README.md) · "
           "[Two-rule procedure](../choice-rtx-12288/README.md)", "",
           *highlights(direct, hidden), "",
           "Read each row across. Each column adds one more solved example before "
           "the same final request. The reader must supply a value and stop. "
           "The scored targets come from development tables outside training.", "",
           "![Example count and gains with longer prefixes](examples.svg)", "",
           "## What does each row do?", "",
           "- **Isolated** trains on eight independent questions per step. "
           "**Pairs**, **Groups of four** and **Full access** show earlier worked "
           "examples within groups of two, four and eight. During training the "
           "average question has 0.5, 1.5 and 3.5 earlier examples, respectively.",
           "- **Local preference** keeps access but divides the attention odds by "
           "four per boundary crossed at equal scores. **Local + hidden** also "
           "omits the instruction in half of training packs.",
           "- **Score two rules** uses the frozen isolated reader. An external "
           "procedure knows the two candidate instructions. It asks the reader "
           "which better predicts the worked answers and supplies its choice at "
           "the end. The procedure receives no target labels.", "",
           "Each reader has 30,451,712 trainable parameters and trained for 12,288 "
           "updates. Compare lengths on the same row. Moving between rows can change "
           "both training and inference. The isolated row and two-rule procedure use "
           "identical weights within each seed on different tasks.", "",
           "## Same final question, different histories", "",
           "The first panel gives the operation and tests 96 requests per seed "
           "using same-table examples. In the last two panels one demonstration "
           "can identify the missing rule. At zero the instruction is ambiguous. "
           "U and V have identical worked answers. U and W have the same "
           "example keys. The required answer changes in both "
           "contrasts. All three must succeed. No displayed worked answer equals either "
           "candidate answer. See the [construction](../CONTEXT-CUES.md).", "",
           "The three seeds reuse the same 48 tables. Other-table demonstrations "
           "reuse 24 reciprocal pairs. Totals count repeated evaluations. "
           "The 288 single questions and 144 triples are different outcomes. "
           "This exploratory synthesis was added after the first full local-preference run and uses development probes.", "",
           "|Reader|Task|Out of|0|1|2|3|4|5|6|7|", "|---|---|"+"---:|"*9]
    for i, (name, xs) in enumerate(data):
        group = "Given" if i < len(DIRECT) else "Hidden, same" if i < len(DIRECT)+3 else "Hidden, other"
        limit = 96*len(SEEDS) if i < len(DIRECT) else N
        out.append(f"|{name}|{group}|{limit}|"+ "|".join(map(str, xs))+"|")

    out += ["", *training, "", *comparison(hidden), "", "## Count the work as well", "",
            "The [native reader](../../../../../../sss_integration/reader_context.py) runs "
            "two passes over an entire sequence of n + 1 requests. The "
            "[external procedure](../../../../../../sss_integration/reader_context_choice.py) "
            "runs two independent scores per demonstration plus two passes to generate "
            "the final answer. Both process 200 × (n + 1) positions per final question. "
            "Neither caches the first pass. Dense attention scores grow quadratically "
            "in the first case and linearly in the second.", "",
            "Quantities below are **per final question**, counting masked score slots "
            "in eight heads and eight blocks. The forward matrix estimate uses "
            "[the same projections and counting convention](../CONTEXT-CUES.md), "
            "two operations per multiply-add. This excludes softmax, masking, "
            "normalization, lookup, elementwise work, scheduling and selection. "
            "These numbers cannot establish a wall-clock speed ratio.", "",
            "|Shown|Positions|Native score slots|Two-rule slots|Native GFLOP|Two-rule GFLOP|",
            "|---:|---:|---:|---:|---:|---:|"]
    for n in DEPTHS:
        positions, short, long, work, packed = cost(n)
        out.append(f"|{n}|{positions:,}|{long:,}|{short:,}|{packed/1.e9:.3f}|{work/1.e9:.3f}|")
    out += ["", "## How many triples per million processed positions?", "",
            "Divide each total by 144 triples × three final questions × the "
            "positions per question, then multiply by one million. Seven examples "
            "require four times as many positions as one. To increase the yield "
            "per position they must solve more than four times as many triples. "
            "The zero-example condition is ambiguous and omitted here.", "",
            "|Reader|Table|1|2|3|4|5|6|7|", "|---|---|"+"---:|"*7]
    for j, (name, xs) in enumerate(data[len(DIRECT):]):
        panel = "Same" if j < 3 else "Other"
        out.append(f"|{name}|{panel}|"+ "|".join(f"{rate(xs[n], n):.2f}" for n in DEPTHS[1:])+"|")
    out += ["", "## Three different uses of examples", "",
            "1. **Training in batches.** A batch can save hardware time while each "
            "question keeps its own attention mask. In a different setting, "
            "[the Llama 3 team, §3.2](https://arxiv.org/html/2407.21783v3) found "
            "that separating documents mattered more during very long context "
            "training than in standard pretraining. Our questions are short and "
            "the same table may recur within an update.",
            "2. **Prompting.** The model reads a longer sequence and generates the "
            "answer itself. [Agarwal et al.](https://arxiv.org/html/2404.11018v2) "
            "saw accuracy rise and later fall as they added GPQA demonstrations "
            "with reference rationales. The useful counts in that study cannot "
            "predict the useful counts here.",
            "3. **Choosing an instruction.** A program can test a proposed rule "
            "by asking how likely it makes the demonstrated answer. "
            "[Zhou et al.](https://arxiv.org/pdf/2211.01910#page=5) studied "
            "this score for candidate prompts. Here we supply just two possible "
            "rules in advance and measure the selected rule and the final answer "
            "separately.", "",
            "## Reproduce from the SSS root", "",
            "Run the following commands offline with the published aggregates.", "",
            "```sh",
            "python -S -m unittest sss_tests.test_reader_context_budget",
            "python -S -m tools.residual.reader_context_budget "
            "docs/residual/reader-transfer/paired/substeps/context-budget-12288 --check",
            "```", "", "Omit `--check` and give a new directory to build another copy. "
            "This report requires the complete three-seed set. No training, tuning, "
            "blind evaluation or new checkpoint selection takes place.", ""]
    return {"README.md": "\n".join(out), "examples.svg": chart(data)}


def render(folder, documents, verify):
    if not verify:
        folder.mkdir()
    for name, text in documents.items():
        path = folder/name
        if verify:
            check(path.read_text() == text, "Mismatch in "+name)
        else:
            with path.open("x") as stream:
                stream.write(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    render(args.folder, report(*load_studies()), args.check)
