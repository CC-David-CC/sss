"""Within-parent ranking of the second rotation endpoint from the first four windows."""

from collections import Counter
from csv import DictWriter
from hashlib import sha256
from io import StringIO
from pathlib import Path

from sss.suites.ascii_school.reader_substeps_order import grid
from .reader_substeps import require
from .reader_substeps_direct_fit import windows_of
from .reader_substeps_order_cost import ROOT
from .reader_substeps_order_grid import histories

FOLDER = ROOT/"order-windows"
PLAN = "edc7567d3efb0c01af2ba1c414f6a21bb18419debaa9c9eb486b4bc3cc88ea0b"
WINDOWS = dict(answer=0, helper=1, first=8, second=9)
READINGS = (36864, 49152)
SKILLS = dict(familiar=1728, omitted=576)
PANELS = ("fresh", "validation")
PHASES = ((0, 1), (0, 2), (1, 2))


def sign(x):
    return int(x > 0) - int(x < 0)


def relation(vote, target):
    """Positive means the second phase scores higher. Ties remain visible."""
    require(vote in (-1, 0, 1) and target in (-1, 0, 1), "Need signed comparisons")
    if not target:
        return "both_tie" if not vote else "outcome_tie"
    if not vote:
        return "predictor_tie"
    return "agrees" if vote == target else "disagrees"


def window_rows(runs):
    require(tuple(runs) == grid(), "Need all three phases of each parent")
    out = []
    for cell, pair in runs.items():
        require(len(pair) == 2, "Expected two composition blocks")
        for block, end in zip(pair, READINGS, strict=True):
            start = block["design"]["start"]
            require(start == end-12288, "Block does not end at the requested update")
            raw = windows_of(block, 3072)
            require(len(raw) == 4, "Incomplete block")
            for j, row in enumerate(raw, 1):
                out.append(dict(init=cell[0], stream=cell[1], phase=cell[2], end=start+3072*j,
                                **{k: row[i] for k, i in WINDOWS.items()}))
    return out


def check_transition(previous, current, changes, n):
    """Strict six-view groups are the only paired outcome available in this export."""
    retained, gained, lost = (changes[k] for k in ("retained", "gained", "lost"))
    require(all(type(v) is int and v >= 0 for v in (retained, gained, lost))
            and retained+lost == previous and retained+gained == current
            and retained+lost+gained <= n, "Invalid paired group transition")
    return dict(retained=retained, gained=gained, lost=lost, neither=n-retained-gained-lost)


def score(item, n):
    member = item["membership"]
    stage = item["stages"][-1]
    exact = stage["exact"]
    strict = member["strict"]
    require(all(type(a) is int for a in (strict, exact)) and 0 <= strict <= exact <= n
            and member["n"] == stage["common"]["families"] == n
            and stage["common"]["complete"] == strict
            and stage["common"]["total"] == n*6, "Changed score or views")
    positive = item["controls"]["solver"]
    require(positive["strict"] == positive["exact"] == n, "Incomplete positive control")
    return dict(exact=exact, strict=strict)


def readings(runs):
    samples = {}
    for cell, pair in runs.items():
        i, s, p = cell
        ref = runs[i, s, 0][0]["design"]
        for block in pair:
            design = block["design"]
            require(all(design[k] == ref[k] for k in ("panels", "practice", "initial", "composition")),
                    "Different comparison data or initial weights")
        require(all(pair[0]["design"][k] == ref[k] for k in ("boundary", "parent")),
                "Different field endpoint")
        for panel in PANELS:
            for skill, n in SKILLS.items():
                before, after = (q["rows"][-1]["scores"][panel]["native"]["cells"][skill] for q in pair)
                a, b = score(before, n), score(after, n)
                movement = check_transition(a["strict"], b["strict"], after["change"], n)
                samples[i, s, p, panel, skill] = dict(
                    init=i, stream=s, phase=p, panel=panel, skill=skill, n=n,
                    original_1=a["exact"], original_2=b["exact"], original_change=b["exact"]-a["exact"],
                    strict_1=a["strict"], strict_2=b["strict"], strict_change=b["strict"]-a["strict"],
                    **movement)
    return samples


def pairs(samples, windows):
    losses = {(r["init"], r["stream"], r["phase"]): r for r in windows if r["end"] == READINGS[0]}
    require(len(losses) == sum(r["end"] == READINGS[0] for r in windows) == len(grid())
            and set(losses) == set(grid()), "Fourth window missing or duplicated")
    results = []
    for i, s, phase in grid():
        if phase:
            continue
        for a, b in PHASES:
            x, y = (losses[i, s, p] for p in (a, b))
            for panel in PANELS:
                for skill in SKILLS:
                    left, right = (samples[i, s, p, panel, skill] for p in (a, b))
                    for measure in ("original", "strict"):
                        first, last = (right[k]-left[k] for k in (measure+"_1", measure+"_2"))
                        votes = {k: sign(x[k]-y[k]) for k in WINDOWS}
                        votes["earlier"] = sign(first)
                        for predictor, vote in votes.items():
                            results.append(dict(
                                init=i, stream=s, a=a, b=b, panel=panel, skill=skill, measure=measure,
                                predictor=predictor, predicted=vote, observed=sign(last), earlier_gap=first,
                                final_gap=last, change_a=left[measure+"_change"], change_b=right[measure+"_change"],
                                verdict=relation(vote, sign(last))))
    return results


def summary(results):
    counts = {}
    for row in results:
        condition = "primary" if row["a"] == 0 else "additional"
        key = condition, *(row[k] for k in ("panel", "skill", "measure", "predictor"))
        counts.setdefault(key, Counter())[row["verdict"]] += 1
    rows = []
    labels = ("agrees", "disagrees", "predictor_tie", "outcome_tie", "both_tie")
    require(len(counts) == 2*len(PANELS)*len(SKILLS)*2*(1+len(WINDOWS)), "Missing contrasts")
    for key, c in counts.items():
        require(sum(c[l] for l in labels) == (10 if key[0] == "primary" else 5), "Wrong group size")
        rows.append(dict(zip(("set", "panel", "skill", "measure", "predictor"), key, strict=True))
                    | {l: c[l] for l in labels})
    return rows


def encode(rows):
    dest = StringIO()
    writer = DictWriter(dest, tuple(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return dest.getvalue()


def build(runs):
    windows = window_rows(runs)
    outcomes = readings(runs)
    directions = pairs(outcomes, windows)
    return dict(windows=windows, outcomes=list(outcomes.values()), directions=directions,
                summary=summary(directions))


def main():
    from argparse import ArgumentParser
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true", help="Create new files in an empty output location")
    p.add_argument("--out", type=Path, default=FOLDER)
    args = p.parse_args()
    require(sha256((FOLDER/"PLAN.md").read_bytes()).hexdigest() == PLAN, "Different plan")
    runs, _ = histories(READINGS[1])
    data = build(runs)
    if args.write:
        args.out.mkdir(parents=True, exist_ok=True)
        require(all(not (args.out/(k+".csv")).exists() for k in data), "Output exists")
    for key, rows in data.items():
        path = args.out/(key+".csv")
        payload = encode(rows).encode()
        if args.write:
            with path.open("xb") as f:
                f.write(payload)
        require(path.read_bytes() == payload, "Changed "+key)
        print(key, len(rows), sha256(payload).hexdigest())


if __name__ == "__main__":
    main()
