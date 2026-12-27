"""Audit, compare and render the frozen value interventions with the standard library."""

import argparse
import csv
from functools import lru_cache
from io import StringIO
import json
import math
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_cue_values import (
    FIELDS, SCHEMA, VIEWS, enrolled, fingerprints, pins, questions, require,
)
from .reader_context_cues import check_run
from .reader_context_depth_report import validate

SIZE = 1152
TABLES = 48
STRATA = ("all", "right", "miss")
STUDY = {"grouped-single": "Isolated", "local-explicit": "Explicit", "local-latent": "Half hidden"}
ORDER = tuple((s, c) for s in (7612, 7613, 7614) for c in STUDY)
COUNTS = "n exact symbol stop foil distinct gained lost changed".split()
MEANS = "margin versus_other truth_mass".split()
PAIRS = "both left_only right_only changed table_win table_tie table_loss".split()
ROOT = Path(__file__).resolve().parents[2] / "docs/residual/reader-transfer/paired/substeps"


def fields(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys), "Wrong fields")


def read(path):
    def unique(pairs):
        row = dict(pairs)
        require(len(row) == len(pairs), "Duplicate key")
        return row

    require(path.is_file() and not path.is_symlink(), "Missing or indirect input")
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def count(x, upper=SIZE):
    return type(x) is int and 0 <= x <= upper


def number(x):
    return type(x) in (float, int) and math.isfinite(x)


def probability(x):
    return number(x) and 0 <= x <= 1.000002


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-7, abs_tol=2e-6)


def totals(scores, native, n):
    """Check counts and paired effects within one stratum."""
    fields(scores, COUNTS+MEANS)
    require(all(count(scores[k], n) for k in COUNTS) and scores["n"] == n, "Bad count")
    exact, hit, stop = (scores[k] for k in ("exact", "symbol", "stop"))
    require(max(0, hit+stop-n) <= exact <= min(hit, stop) and
            exact+scores["foil"] <= stop and scores["foil"] <= n-hit, "Inconsistent stop")
    require(bool(scores["distinct"]) == bool(n), "Bad diversity")
    gained, lost = scores["gained"], scores["lost"]
    require(gained <= n-native["exact"] and lost <= native["exact"] and
            gained-lost == exact-native["exact"], "Unpaired gains")
    if scores is native:
        require(gained == lost == scores["changed"] == 0, "Native delta")
    require(abs(hit-native["symbol"]) <= scores["changed"] and
            abs(scores["distinct"]-native["distinct"]) <= scores["changed"] and
            gained+lost <= scores["changed"]+(n-stop)+(n-native["stop"]), "Impossible change")
    if n:
        require(all(number(scores[k]) for k in MEANS) and probability(scores["truth_mass"]) and
                scores["margin"] <= scores["versus_other"]+2e-6, "Impossible mean")
    else:
        require(all(scores[k] is None for k in MEANS), "Invented empty-stratum mean")


def pool(rows, counts, means, sizes):
    """The two strata partition the census, including after an input change."""
    all_rows, right, miss = (rows[s] for s in STRATA)
    for k in counts:
        require(right[k]+miss[k] == all_rows[k], "Unbalanced counts")
    for k in means:
        want = sum(rows[s][k]*sizes[s] for s in STRATA[1:] if sizes[s])/SIZE
        require(close(want, all_rows[k]), "Unbalanced means")


def contrast(pair, a, b, swap=False):
    """The same questions and the same 48 tables must appear on both sides."""
    fields(pair, PAIRS)
    require(all(count(v) for v in pair.values()), "Bad pair count")
    both, left, right, changed, win, tie, loss = (pair[k] for k in PAIRS)
    require(both+left == a["exact"] and both+right == b["exact"] and
            both+left+right <= SIZE, "Wrong paired scores")
    require(win+tie+loss == TABLES and win <= right and loss <= left and
            win-24*loss <= right-left <= 24*win-loss, "Inconsistent table effects")
    require(abs(a["distinct"]-b["distinct"]) <= changed, "Impossible diversity change")
    if swap:
        require(both <= changed and a["exact"] <= b["foil"]+changed+SIZE-b["stop"]
                and b["exact"] <= a["foil"]+changed+SIZE-a["stop"], "Wrong edited target")
    else:
        require(both+changed <= SIZE and abs(a["symbol"]-b["symbol"]) <= changed and
                left+right <= changed+2*SIZE-a["stop"]-b["stop"], "Wrong common target")


def comparisons(view):
    modes = tuple(k for k in enrolled(view) if k != "sham")
    pairs = {mode: ("native", mode) for mode in modes[1:]}
    for prefix in ("", "weighted_"):
        if prefix+"payload" in modes:
            for ctrl in ("other", "relation"):
                pairs[prefix+ctrl+"_to_payload"] = (prefix+ctrl, prefix+"payload")
    return modes, pairs


def verify_views(record):
    views, edits = record["views"], record["edits"]
    fields(views, VIEWS)
    fields(edits, VIEWS[1:])
    right = views["original"]["right"]
    require(count(right), "Malformed original location")
    sizes = dict(all=SIZE, right=right, miss=SIZE-right)
    for view in VIEWS:
        row = views[view]
        fields(row, ("n", "right", "ties", "sham_equal", "attention", "scores", "paired"))
        require(all(count(row[k]) for k in ("n", "right", "ties", "sham_equal"))
                and row["n"] == row["sham_equal"] == SIZE, "Incomplete sham or population")
        mass = row["attention"]
        fields(mass, STRATA)
        for key, n in sizes.items():
            if n:
                fields(mass[key], FIELDS)
                require(all(probability(x) for x in mass[key].values()) and
                        probability(sum(mass[key].values())), "Bad attention")
            else:
                require(mass[key] is None, "Empty mass")
        pool(mass, (), FIELDS, sizes)
        modes, pairs = comparisons(view)
        scores = row["scores"]
        fields(scores, modes)
        for mode in modes:
            group = scores[mode]
            fields(group, STRATA)
            for key, n in sizes.items():
                totals(group[key], scores["native"][key], n)
            pool(group, set(COUNTS)-{"distinct"}, MEANS, sizes)
            a, b, c = (group[s]["distinct"] for s in STRATA)
            require(max(b, c) <= a <= b+c, "Invalid symbol union")
        fields(row["paired"], pairs)
        for name, (left, target) in pairs.items():
            pair, result = row["paired"][name], scores[target]["all"]
            contrast(pair, scores[left]["all"], result)
            if left == "native":
                require((pair["left_only"], pair["right_only"], pair["changed"]) ==
                        (result["lost"], result["gained"], result["changed"]), "Delta mismatch")
        if view != "original":
            fields(edits[view], modes)
            for mode in modes:
                contrast(edits[view][mode], views["original"]["scores"][mode]["all"],
                         scores[mode]["all"], swap=view == "swap")


@lru_cache(maxsize=1)
def inputs():
    return fingerprints(questions())


def source(seed, cell):
    subdir = "depth-rtx-12288" if cell == "grouped-single" else "cue-rtx-12288"
    return subdir + "/" + str(seed) + "-" + cell + ".json"


def check(record, root=ROOT):
    fields(record, "schema seed cell checkpoint model parent inputs eval_s elapsed_s peak_B views edits".split())
    seed, cell = key = record["seed"], record["cell"]
    require(type(seed) is int and key in ORDER and record["schema"] == SCHEMA
            and record["checkpoint"] == pins()[key] and record["inputs"] == inputs(), "Different plan")
    require(number(record["elapsed_s"]) and number(record["eval_s"]) and
            0 < record["eval_s"] <= record["elapsed_s"] and type(record["peak_B"]) is int
            and record["peak_B"] > 0, "Bad costs")
    parent = read(root/source(*key))
    audit = validate if cell == "grouped-single" else check_run
    require(digest(parent) == record["parent"] and audit(parent) == key and
            parent["checkpoint"] == record["checkpoint"] and
            record["model"] == parent["rows"][-1]["model"], "Incorrect source")
    verify_views(record)
    row = record["views"]["original"]
    native = row["scores"]["native"]
    base = parent["rows"][-1]["fresh"]
    require(row["right"] == base["row"] and row["ties"] == base["top_ties"]
            and native["right"]["exact"] == base["row_and_exact"]
            and all(native["all"][k] == base[k] for k in ("symbol", "stop", "exact", "distinct"))
            and close(sum(row["attention"]["all"].values()), base["row_mass"])
            and close(native["all"]["truth_mass"], base["truth_mass"]), "Native replay mismatch")
    return key


def rows(grid):
    require(set(grid) == set(ORDER), "Need all nine readers")
    for seed, cell in ORDER:
        yield seed, cell, grid[seed, cell]


def csv_text(columns, data):
    stream = StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(data)
    return stream.getvalue()


def tables(grid):
    execution, outcomes, matches, attention = [], [], [], []
    for seed, cell, record in rows(grid):
        identity = [seed, cell]
        execution.append(identity+[record[k] for k in ("eval_s", "elapsed_s", "peak_B")])
        for name in VIEWS:
            row = record["views"][name]
            group = identity+[name]
            for s in STRATA:
                weights = row["attention"][s]
                attention.append(group+[s, row["scores"]["native"][s]["n"], row["right"], row["ties"],
                                        row["sham_equal"]]+[weights[k] if weights else None for k in FIELDS])
            modes, pairs = comparisons(name)
            for mode in modes:
                for s in STRATA:
                    sample = row["scores"][mode][s]
                    outcomes.append(group+[mode, s]+[sample[k] for k in COUNTS+MEANS])
                if name != "original":
                    change = record["edits"][name][mode]
                    matches.append(identity+["original", mode, name, mode]+[change[k] for k in PAIRS])
            for key, (a, b) in pairs.items():
                matches.append(group+[a, name, b]+[row["paired"][key][k] for k in PAIRS])
    prefix = ["seed", "cell", "view"]
    return {
        "readers.csv": csv_text(["seed", "cell", "eval_s", "elapsed_s", "peak_B"], execution),
        "answers.csv": csv_text(prefix+["mode", "stratum"]+COUNTS+MEANS, outcomes),
        "attention.csv": csv_text(prefix+["stratum", "n", "view_right", "view_ties", "view_sham"]+
                                  list(FIELDS), attention),
        "pairs.csv": csv_text(prefix[:2]+["left_view", "left_mode", "right_view", "right_mode"]+
                              PAIRS, matches),
    }


def edits(record, mode="native"):
    return record["edits"]["swap"][mode]["both"]


def rate(x):
    return "—" if x is None else f"{100*x:.2f}%"


def link(seed, cell):
    return f"[{seed} · {STUDY[cell]}]({seed}-{cell}.json)"


def mdtable(head, data):
    def line(values):
        return "|"+"|".join(map(str, values))+"|"
    return [line(head), line(["---"]+["---:"]*(len(head)-1)), *(line(r) for r in data), ""]


def joint(grid):
    for seed, cell, rec in rows(grid):
        r = rec["views"]["original"]
        a = r["scores"]["native"]
        swap = rec["edits"]["swap"]["native"]
        yield (link(seed, cell), r["right"], a["right"]["exact"], a["all"]["exact"],
               a["all"]["distinct"], swap["changed"], swap["both"],
               rec["edits"]["unrelated"]["native"]["both"], rec["edits"]["order"]["native"]["both"])


def internal(grid, prefix):
    for seed, cell, rec in rows(grid):
        r = rec["views"]["original"]
        modes = [prefix+k for k in ("payload", "other", "relation")]
        unit, other, token = (r["scores"][k]["all"] for k in modes)
        pair = r["paired"][prefix+"other_to_payload"]
        yield (link(seed, cell), unit["exact"], other["exact"], token["exact"], other["foil"],
               unit["gained"], unit["lost"], f'{pair["table_win"]} / {pair["table_tie"]} / {pair["table_loss"]}',
               *(edits(rec, k) for k in modes))


def mass(grid):
    for seed, cell, rec in rows(grid):
        r = rec["views"]["original"]
        a, scores = r["attention"]["all"], r["scores"]
        yield (link(seed, cell), rate(sum(a.values())), *(rate(a[k]) for k in FIELDS),
               *(scores[k]["right"]["exact"] for k in ("native", "weighted_payload", "payload")),
               scores["native"]["right"]["n"])


def chart(grid):
    """Compare native use and forced reads on the same resampled label task."""
    body = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 720" role="img" '
            'aria-labelledby="t d" font-family="DejaVu Sans, sans-serif" fill="#142742">',
            '<title id="t">Does the answer follow the changed label?</title>',
            '<desc id="d">Both original and relabeled questions correct, out of 1,152. '
            'Native reads and two ways to override them. Exact values appear below.</desc>',
            '<rect width="1160" height="720" fill="#f3f6fa"/>']

    def label(x, y, text, size=16, bold=False, fill="#142742", anchor="start"):
        weight = 700 if bold else 400
        body.append(f'<text x="{x}" y="{y}" fill="{fill}" text-anchor="{anchor}" '
                    f'font-size="{size}" font-weight="{weight}">{text}</text>')

    label(30, 44, "Does the answer follow the changed label?", 30, True)
    label(30, 77, "Both versions correct, including stop   /   1,152 questions per reader   /   12,288 updates", 17)
    label(30, 154, "Seed and training", 16, True)
    label(286, 121, "As trained", 16, True, anchor="middle")
    for x, title in ((542, "Preserve weight"), (903, "Replace entire read")):
        label(x, 121, title, 16, True, anchor="middle")
    col = ("Native", "Correct", "Other", "Instruction", "Correct", "Other", "Instruction")
    colors = ("#324e86", "#007866", "#b04f18", "#665a96", "#007866", "#b04f18", "#665a96")
    for j, (title, color) in enumerate(zip(col, colors, strict=True)):
        label(286+j*124, 154, title, 15, True, color, "middle")
    modes = ("native", "weighted_payload", "weighted_other", "weighted_relation", "payload", "other", "relation")
    for i, (seed, cell, record) in enumerate(rows(grid)):
        y = 189+i*45+10*(i//3)
        if i % 3 == 0:
            body.append(f'<rect x="17" y="{y-25}" width="1125" height="134" rx="10" fill="white"/>')
        label(30, y+3, f"{seed}   {STUDY[cell]}", 16, cell == "grouped-single")
        for j, mode in enumerate(modes):
            n = edits(record, mode)
            x = 286+j*124
            label(x, y, f"{n:,}", 17, True, colors[j], "middle")
            for w, color in ((99, "#e9eef4"), (99*n/SIZE, colors[j])):
                body.append(f'<rect x="{x-49}" y="{y+6}" width="{w:.3f}" height="6" fill="{color}"/>')
    label(30, 635, "Correct = requested payload. Other = payload for the same key under the other instruction.", 16)
    label(30, 664, "Instruction = instruction token in the correct row. Both overrides use privileged row locations.", 16)
    label(30, 694, "A score of zero means no pair was fully correct. Each line is one frozen reader.", 15)
    body.append("</svg>")
    return "\n".join(body)+"\n"


def findings(grid):
    """Describe the range across readers and the strongest grouped locator."""
    single = [r for _, c, r in rows(grid) if c == "grouped-single"]
    grouped = [(s, c, r) for s, c, r in rows(grid) if c != "grouped-single"]
    seed, cell, record = max(grouped, key=lambda t: t[2]["views"]["original"]["right"])
    v = record["views"]["original"]
    base = v["scores"]["native"]["all"]
    att = v["attention"]["all"]

    def span(values):
        a, b = min(values), max(values)
        return f"{a:,}" if a == b else f"{a:,}–{b:,}"

    return [
        "## What changed when we swapped the values?", "",
        f"The three isolated readers scored **{span(list(map(edits, single)))}/1,152** pairs on their own. "
        f"The six group-trained readers scored **{span([edits(r) for _, _, r in grouped])}/1,152**. "
        "With a full replacement using the correct value vector, their respective ranges were "
        f"{span([edits(r, 'payload') for r in single])} and {span([edits(r, 'payload') for _, _, r in grouped])}. "
        "Training also differed in the attention preference and availability of instructions. "
        "This comparison cannot isolate the effect of grouping.", "",
        f"Among the six, {link(seed, cell)} ranked the correct row first most often "
        f"({v['right']:,}/1,152). Its average attention on the requested row placed "
        f"{rate(att['relation'])} of total weight on the instruction and "
        f"{att['payload']*100:.4f}% on the value. The reader emitted {base['distinct']} distinct "
        f"symbols and changed its first answer on {record['edits']['swap']['native']['changed']:,} "
        f"questions after the swap. It got {edits(record):,} pairs right on its own and "
        f"{edits(record, 'payload'):,} with the correct value vector forced into the read.", "",
        "This is a descriptive example chosen by row accuracy. A location score alone cannot "
        "establish that the reader used the requested information. The paired edits test that "
        "behavior directly at this checkpoint. Longer training could change it.", "",
    ]


def report(grid):
    lines = [
        "# Does the answer follow a changed value?", "",
        "[Protocol](../CONTEXT-VALUES.md) · [Worked examples](../cue-rtx-12288/README.md) · "
        "[Isolated readers](../depth-rtx-12288/README.md)", "",
        "Each question asks for one of two values for the same key. Swap their labels everywhere in "
        "the table and ask the same question again. A reader passes the pair only if it gives **both** "
        "correct answers and stops after each. Repeating a favorite answer cannot pass.", "",
        "![Counts correct before and after the swap](values.svg)", "",
        "The native column measures the frozen model on its own. In the other columns we supplied "
        "the row location and changed the read inside block four. These interventions diagnose where "
        "information might be lost. They require information unavailable to a normal reader.", "",
        *findings(grid),
        "## What did the reader do on its own?", "",
        "Each row covers the same 1,152 questions on 48 development tables. Located counts the "
        "correct row ranked first. Joint counts those also answered correctly. Exact includes "
        "every correct answer and stop. Variety counts different symbols emitted. Changed counts "
        "any different first symbol after a relevant edit, even a wrong one.", "",
        "The last three columns count questions correct both before and after each edit. Swap changes "
        "the answer. Unrelated changes two other values. Order rearranges rows. The last two edits "
        "preserve the answer. They can reveal fragility even if most outputs stay unchanged.", "",
        *mdtable(["Reader", "Located", "Joint", "Exact", "Variety", "Changed", "Swap", "Unrelated", "Order"],
                 joint(grid)),
        "## Where was the attention?", "",
        "Mean weight on the correct row and its four fields before any edits. We average over heads. "
        "The last three answer counts use only the questions originally located correctly. "
        "The final column is that denominator. Matched and full force the correct payload.", "",
        *mdtable(["Reader", "Row", "Key", "Instruction", "Destination", "Payload",
                  "Native", "Matched", "Full", "Located"], mass(grid)),
        "## Can a forced read change the result?", "",
        "Correct, other and instruction count original questions answered exactly after replacing "
        "the read with a vector from that token. The other row has the same key and the opposite "
        "instruction. Foil counts the other row’s answer with a stop when we force its payload. "
        "Gains and losses compare the correct payload with the original native read.", "",
        "W / T / L counts tables with more, the same or fewer correct answers under the correct "
        "payload compared with the other payload. The last three columns require both versions of "
        "the relevant edit correct under the same intervention.", "",
    ]
    columns = ["Reader", "Correct", "Other", "Instruction", "Foil", "Gains", "Losses",
               "W / T / L", "Pair correct", "Pair other", "Pair instruction"]
    for prefix, title in (("weighted_", "Move the original row weight in each head"),
                          ("", "Replace the full read with one vector in each head")):
        lines.extend(["### "+title, "", *mdtable(columns, internal(grid, prefix))])
    lines.extend([
        "A matched change can be tiny when the original weight is small. Full replacement can "
        "change the scale of the read. A vector at one token can already contain information from "
        "other tokens. A weak effect alone cannot tell us whether encoding, this intervention or a "
        "later step failed.", "",
        "## Audit and reuse", "",
        "All nine readers had 30,451,712 parameters. The isolated readers trained on one question at "
        "a time. Explicit and half hidden trained on groups of eight with a local attention preference. "
        "Only half hidden practiced without the requested instruction on half the groups. Every test "
        "here supplies the instruction. All are exploratory development measurements. Questions "
        "share tables and are repeated across conditions. The three seeds are separate runs.", "",
        "- [Answers](answers.csv) includes gains and losses relative to the native read on each "
        "input, probability of the correct answer and two logit margins. Margin compares the target "
        "to the strongest alternative. Versus other compares it to the other row’s value.",
        "- [Attention](attention.csv) splits out original hits and misses even after an edit. "
        "The view counts refer to the whole edited or original panel and repeat on each line. "
        "An empty stratum has no mean.",
        "- [Paired changes](pairs.csv) compares the same requests. Table wins count tables on which "
        "the right column scored more exact answers. Changed counts first-symbol differences.",
        "- [Cost](readers.csv) shows evaluation time, total measured time and peak bytes allocated "
        "by the framework. These are per reader across all 20 runs. Each includes a sham for "
        "each of the four inputs with identical logits and row probabilities required.", "",
        "Use Python from the repository root. Checking the aggregate files needs only the standard "
        "library. Reproducing the model interventions requires the original private checkpoints.", "",
        "```sh", "python -BS -m unittest sss_tests.test_reader_cue_values",
        "python -BS -m tools.residual.reader_cue_values docs/residual/reader-transfer/paired/substeps/values-rtx-12288 --check",
        "```", "",
    ])
    return {"README.md": "\n".join(lines), "values.svg": chart(grid), **tables(grid)}


def run(folder, verify):
    expected = {f"{seed}-{cell}.json" for seed, cell in ORDER}
    require({p.name for p in folder.glob("*.json")} == expected, "Missing or extra reader")
    grid = {}
    for key in ORDER:
        data = read(folder/f"{key[0]}-{key[1]}.json")
        require(check(data) == key, "Mislabeled record")
        grid[key] = data
    outputs = report(grid)
    if not verify:
        require(all(not (folder/k).exists() and not (folder/k).is_symlink() for k in outputs),
                "Output exists")
    for name, text in outputs.items():
        path = folder/name
        if verify:
            require(not path.is_symlink() and path.read_bytes() == text.encode(), "Mismatch in "+name)
        else:
            with path.open("xb") as stream:
                stream.write(text.encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--single", action="store_true")
    action.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.single:
        row = read(args.path)
        print(*check(row), row["views"]["original"]["right"],
              *(edits(row, k) for k in comparisons("swap")[0]))
    else:
        run(args.path, args.check)


if __name__ == "__main__":
    main()
