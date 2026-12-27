"""Locate first observed proficiency, confirmation and recovery on fixed staged readings."""

import argparse
import csv
from io import StringIO
from math import isfinite
from pathlib import Path

from sss.suites.ascii_school.reader_substeps import SEEDS
from sss.suites.ascii_school.reader_substeps_persistence import HORIZONS
from .reader_ba_diagnostic import locations
from .reader_substeps import require
from .reader_substeps_direct_fit import block_means, windows_of
from .reader_substeps_stalls import triggers
from .reader_substeps_trajectories import extended_cohort, retained

STEP = 12288
PRACTICE, FRESH, BA = 2304, 1728, 576
THRESHOLDS = (2189, 1556)


def timing(points):
    """Consecutive evidence uses observed scores only. Crossing times are interval censored."""
    require(len(points) >= 2, "Need consecutive composition readings")
    for p, f in points:
        require(type(p) is type(f) is int and 0 <= p <= PRACTICE and 0 <= f <= FRESH,
                "Invalid count")
    practice = [p >= THRESHOLDS[0] for p, _ in points]
    fresh = [f >= THRESHOLDS[1] for _, f in points]
    together = [p and f for p, f in zip(practice, fresh, strict=True)]
    pairs = [triggers(points[j-1:j+1])[1] for j in range(1, len(points))]
    require(all(pair == (together[i] and together[i+1]) for i, pair in enumerate(pairs)),
            "Divergence from the original acquisition rule")

    def first(bits, start=3):
        return next(((start+i)*STEP for i, ok in enumerate(bits) if ok), None)

    def recoveries(bits):
        reached = False
        previous = False
        entries = []
        for j, passes in enumerate(bits, 3):
            if passes and reached and not previous:
                entries.append(j*STEP)
            reached |= passes
            previous = passes
        return " ".join(map(str, entries))

    a, b = first(practice), first(fresh)
    return dict(practice_first=a, fresh_first=b, joint_first=first(together),
                first_pair_start=first(pairs), first_confirmed=first(pairs, 4),
                fresh_minus_practice=None if None in (a, b) else b-a,
                joint_recoveries=recoveries(together), final_pair=pairs[-1],
                final_unconfirmed=together[-1] and not together[-2])


def interval(prior, new, n):
    """Report observed differences and the share gained per thousand updates."""
    require(type(prior) is type(new) is type(n) is int and 0 <= min(prior, new)
            and max(prior, new) <= n and n > 0, "Count outside denominator")
    return new-prior, round((new-prior)*100_000 / (n*STEP), 5)


def panel(row, split, kind):
    return row["scores"][split]["native"]["cells"][kind]


def score(row, split, kind):
    return panel(row, split, kind)["stages"][-1]


def check_pair(prior, current, expected):
    """A successful call on original requests does not certify a complete edited group."""
    pre = prior["membership"]
    now = current["membership"]
    shared = current["change"]
    keep = shared["retained"]
    require(all(type(value) is int and 0 <= value <= expected
                for value in (pre["strict"], now["strict"], keep, shared["gained"], shared["lost"])),
            "Invalid turnover count")
    require(pre["n"] == now["n"] == expected and 0 <= keep <= min(pre["strict"], now["strict"])
            and keep+shared["gained"] == now["strict"] and keep+shared["lost"] == pre["strict"]
            and pre["strict"]+shared["gained"] <= expected, "Inconsistent intersection")


def number(loss):
    require(type(loss) in (int, float) and isfinite(loss) and loss >= 0, "Invalid loss")
    return round(loss, 9)


def records(end):
    require(type(end) is int and end in HORIZONS and end >= 73728, "Use a registered follow-up")
    runs, steps = extended_cohort(end)
    require(tuple(runs) == SEEDS and tuple(steps) == tuple(range(STEP, end+1, STEP)), "Missing boundary")
    detail, clocks, training = [], [], []
    for seed, blocks in runs.items():
        last = None
        points = []
        for boundary, block in zip(steps[1:], blocks[1:], strict=True):
            current = block["rows"][-1]
            require(current["step"] == boundary, "Wrong clock")
            practice = score(current, "practice", "familiar")["exact"]
            attrs = dict(seed=seed, total=boundary, composition=boundary-2*STEP)
            loss = None
            if last is not None:
                points.append((practice, score(current, "fresh", "familiar")["exact"]))
                loss = number(block_means(block)[0])
                for j, costs in enumerate(windows_of(block, 3072), 1):
                    training.append(dict(seed=seed, start=boundary-STEP+3072*(j-1),
                                         end=boundary-STEP+3072*j, answer_stop_nats=number(costs[0])))
            for kind, n in (("familiar", FRESH), ("omitted", BA)):
                cell = panel(current, "fresh", kind)
                final = cell["stages"][-1]
                path = locations(cell, "native")
                diff = speed = retained_now = None
                if last is not None:
                    old = panel(last, "fresh", kind)
                    check_pair(old, cell, n)
                    diff, speed = interval(old["stages"][-1]["exact"], final["exact"], n)
                    retained_now = retained(current["scores"], kind)
                practice_change = None
                practice_rate = None
                if last is not None:
                    practice_change, practice_rate = interval(score(last, "practice", "familiar")["exact"],
                                                              practice, PRACTICE)
                detail.append(dict(**attrs, family=kind, n=n, practice_familiar=practice,
                                   practice_change=practice_change, practice_points_per_1000=practice_rate,
                                   train_answer_stop_nats=loss, dev_symbol_nats=number(final["loss"]),
                                   exact=final["exact"], delta_exact=diff, points_per_1000=speed,
                                   examples_per_1000=None if diff is None else round(diff*1000 / STEP, 5),
                                   stop=final["stop"], strict=cell["membership"]["strict"],
                                   retained=cell["change"]["retained"] if last else None, gained=cell["change"]["gained"] if last else None,
                                   lost=cell["change"]["lost"] if last else None, retained_gate=retained_now,
                                   first_row=path["first"], second_row=path["second"],
                                   both_rows=path["both"], exact_both=path["exact_both"]))
                if end >= 98304:
                    practice_path = locations(panel(current, "practice", kind), "native")
                    detail[-1].update(practice_both_rows=practice_path["both"],
                                      practice_exact_both=practice_path["exact_both"],
                                      fresh_exact_first_only=path["exact_first_only"])
            last = current
        clocks.append(dict(seed=seed, **timing(points)))
    return detail, clocks, training


def as_csv(data):
    io = StringIO()
    writer = csv.DictWriter(io, fieldnames=list(data[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    return io.getvalue()



def status(c):
    if c["final_pair"]:
        return "Confirmed"
    if c["final_unconfirmed"]:
        return "Recovered" if c["joint_recoveries"] else "First pass"
    return "Below target"


def report(data):
    detail, clocks, windows = data
    end = detail[-1]["total"]
    table = [
        "# When did the 30M packet readers learn the task?",
        "",
        f"The same three staged readers have reached {end:,} updates. They practiced single reads,",
        "then choosing a field, then combinations in three orders (AA, AB and BB). A full solution uses",
        "two lookups, the right output symbol and a stop. B followed by A (BA) stays out of practice.",
        "",
        "![Practice, fresh examples, and transfer to the missing order by seed](accuracy.svg)",
        "",
        "## First observed success and persistence",
        "",
        "| Seed | Practice ≥95% | Fresh ≥90% | Both | First of a pair | Confirmed | Latest |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]

    def show(v):
        return "—" if v is None else f"{v:,}"

    for c in clocks:
        cells = [show(c[key]) for key in ("practice_first", "fresh_first", "joint_first",
                                         "first_pair_start", "first_confirmed")]
        table.append(f'| {c["seed"]} | '+" | ".join(cells)+f" | {status(c)} |")
    table += [
        "",
        "The [acquisition rule](../../../SUBSTEPS-STALLS.md) requires at least 2,189 of 2,304 practice",
        "and 1,556 of 1,728 fresh familiar requests at each of two consecutive readings.",
        "A dash marks an unobserved milestone. A recovery needs another passing reading for confirmation.",
        "The history starts at 24,576 just before composition practice. Acquisition checks start",
        "at 36,864 and repeat every 12,288 updates. Lines join observations. A first pass at a",
        "given update leaves the timing within the preceding interval unknown.",
        "",
        "## What changed over the last 12,288 updates?",
        "",
        "| Seed | Practice / 2,304 | Fresh / 1,728 | Fresh change | BA / 576 | BA strict / 576 | BA retained / 576 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for seed in SEEDS:
        a, b, c, d = [r for r in detail if r["seed"] == seed][-4:]
        table.append(f'| {seed} | {a["practice_familiar"]:,} → {c["practice_familiar"]:,} | '
                     f'{a["exact"]:,} → {c["exact"]:,} | {c["delta_exact"]:+,} | '
                     f'{b["exact"]} → {d["exact"]} | {b["strict"]} → {d["strict"]} | {d["retained"]} |')
    table += [
        "",
        "BA strict requires success on the original and five edited requests. Retained counts the",
        "same strict groups at both ends of the interval. All table counts refer to original",
        "requests unless labeled strict or retained. The fresh development tables recur across",
        "readings. The blind evaluation remains separate.",
        "",
    ]
    if end >= 86016:
        table += [
            "## Which familiar requests still worked?",
            "",
            "The fresh tables use the practiced instruction orders AA, AB and BB. The first four",
            "columns after the seed use 1,728 original requests. Both rows counts the requests",
            "where both read locations ranked first. Joint also requires the right answer and stop.",
            "The last three columns track six-view groups between the two latest readings.",
            "",
            "| Seed | First row | Second row | Both rows | Joint | Kept | Gained | Lost |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for seed in SEEDS:
            row = [r for r in detail if r["seed"] == seed and r["family"] == "familiar"][-1]
            fields = ("first_row", "second_row", "both_rows", "exact_both", "retained", "gained", "lost")
            table.append(f"| {seed} | " + " | ".join(show(row[key]) for key in fields) + " |")
        table += [
            "",
            "A correct answer can occur without both locations ranking first. These counts alone",
            "cannot show that the model used a record. Six-view groups include edits that can",
            "change the instruction order. They ask more than the original practiced question.",
            "",
        ]
    if end >= 98304:
        table += [
            "## Is the second lookup improving on new tables?",
            "",
            "Each pair shows the previous and current reading. Both counts requests where the",
            "top-ranked location matched the target at each of the two steps. Joint also requires",
            "the correct answer and stop. Practice uses 2,304 originals, fresh uses 1,728.",
            "",
            "| Seed | Practice both | Practice joint | Fresh both | Fresh joint |",
            "|---|---:|---:|---:|---:|",
        ]
        for seed in SEEDS:
            prior, now = [r for r in detail if r["seed"] == seed and r["family"] == "familiar"][-2:]
            columns = ("practice_both_rows", "practice_exact_both", "both_rows", "exact_both")
            changes = [f"{prior[k]:,} → {now[k]:,}" for k in columns]
            table.append(f"| {seed} | " + " | ".join(changes) + " |")
        table += [
            "",
            "Between 86,016 and 98,304, seed 7613 gained 531 joint successes on practice",
            "and three on fresh tables. Its fresh answer count rose by 23. Of the 174 correct",
            "answers at 98,304, 153 came on requests where only the first location ranked first.",
            "Location ranks describe what coincided with success. A causal test would need",
            "an intervention on the information passed between steps.",
            "",
        ]
    table += [
        "## How do accuracy and loss move together?",
        "",
        "![Training and development losses by seed](losses.svg)",
        "",
    ]
    if end >= 86016:
        table += [
            "Training loss averages answer and stop over the preceding block. Fresh loss measures",
            "only the answer symbol at the reading. Compare each series with its own history.",
            "",
            "| Seed | Training loss (nats) | Fresh familiar loss (nats) |",
            "|---|---:|---:|",
        ]
        for seed in SEEDS:
            prior, row = [r for r in detail if r["seed"] == seed and r["family"] == "familiar"][-2:]
            fields = ("train_answer_stop_nats", "dev_symbol_nats")
            values = [f'{prior[k]:.3f} → {row[k]:.3f}' for k in fields]
            table.append(f"| {seed} | " + " | ".join(values) + " |")
        table += [
            "",
            "At 86,016, seed 7614 confirmed its earlier gain on familiar instructions. Its fresh",
            "accuracy rose from 1,670 to 1,684. Yet it lost 104 strict groups while gaining 111.",
            "Seed 7613 reached the practice threshold for the first time at that reading.",
            "It ranked the first row correctly on all 1,728 fresh originals and the second on 173.",
            "Only 18 combined both locations with a correct answer and stop. Track this gap",
            "under the [longer follow-up](../../../SUBSTEPS-LAG.md).",
            "",
        ]
    table += [
        "Between 61,440 and 73,728, seed 7614 went from 161 to 1,670 fresh familiar successes.",
        "Practice also crossed its threshold in that interval. Seed 7613 improved on practice",
        "while losing 32 fresh successes. Its development loss on the familiar order rose",
        "from 2.86 to 7.14 nats. Training loss fell for both seeds. Seed 7612 regained its",
        "practice target while scoring only 1 of 576 on BA at 73,728.",
        "",
        "A delayed jump in familiar accuracy can matter even when it falls short of showing",
        "grokking. To see evidence of a lag, look for sustained practice success while fresh",
        "success remains low, followed by a durable fresh gain. The same reading can hide",
        "the sequence of events between measurements. Transfer to BA asks a separate question.",
        "",
        "## Reproduce the readings",
        "",
        "Run these commands from the repository root with Python 3.11 or later.",
        "",
        chr(96)*3+"sh",
        "python3 -BS -m unittest sss_tests.test_reader_learning_windows",
        f"python3 -BS -m tools.residual.reader_learning_windows {end} --check",
        chr(96)*3,
        "",
        "The reducer uses the [registered histories](../../../SUBSTEPS-PERSISTENCE.md) and",
        "[reader checks](../../../SUBSTEPS.md). All readers retain their original seed and schedule.",
        "",
        "* [Readings](readings.csv) give cumulative and composition updates, the fresh development",
        "  counts and changes from the preceding reading. Point rates are **percentage points per",
        "  1,000 updates** averaged over that interval. Example rates count net additional successes",
        "  per 1,000 updates. Omitted means BA. Practice and training",
        "  columns repeat across orders. The two native row hits and their intersection are",
        "  diagnostics. Their overlap with exact answers alone cannot establish causal use.",
        "  The retained gate requires 90% of the same strict groups in each of validation and fresh.",
        "* [Timing](timing.csv) lists first crossings and recoveries. A positive fresh minus practice",
        "  value counts updates between first observed crossings. Blank fields indicate unavailable",
        "  comparisons. Final pair refers only to the latest two readings.",
        "* [Training](training.csv) breaks each composition interval into four 3,072-update means.",
        "  Training loss uses the answer and stop terms and excludes helper penalties. Development",
        "  loss uses the answer symbol alone. The scales differ. Subtracting them would mix objectives.",
        "",
    ]
    return "\n".join(table)


def outputs(data):
    from .reader_learning_chart import make_chart
    return {"readings.csv": as_csv(data[0]), "timing.csv": as_csv(data[1]), "training.csv": as_csv(data[2]),
            "accuracy.svg": make_chart(data), "losses.svg": make_chart(data, losses=True),
            "README.md": report(data)}


def save(root, items, *, check):
    if check:
        require(root.is_dir() and {p.name for p in root.iterdir()} == set(items), "Output set differs")
    else:
        root.mkdir(parents=True, exist_ok=False)
    for name, body in items.items():
        path = root/name
        if check:
            require(path.is_file() and not path.is_symlink()
                    and path.read_bytes() == body.encode(), f"Stale output {name}")
        else:
            path.write_bytes(body.encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("end", type=int, choices=HORIZONS[1:])
    parser.add_argument("--check", action="store_true", help="Recompute and compare the entire report")
    args = parser.parse_args()
    root = Path("docs/residual/reader-transfer/paired/substeps")/f"learning-{args.end}"
    items = outputs(records(args.end))
    save(root, items, check=args.check)
    print(f"{root}  {len(items)} files")


if __name__ == "__main__":
    main()
