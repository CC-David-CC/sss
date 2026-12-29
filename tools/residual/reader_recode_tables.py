"""Compare six external ways to call the same frozen reader on the same starts."""

import argparse
from itertools import combinations, product

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import ARMS, ASSISTED, SEEDS, SPLITS, START
from .reader_key_verify import fields
from .reader_recode import METRICS, N, NAMES, RULES
from .reader_recode_checks import same, verify_panel
from .reader_recode_verify import CLOCKS, STACK, protocol, read, verify
from .reader_rehearse_timeline import ROOT, load
from .reader_substeps_lag_loss import csv_bytes

STEPS = tuple(START+t for t in ASSISTED)
PANELS = tuple(product(SEEDS, SPLITS))
FAMILIAR = tuple(x for x in NAMES if x != "BA")
LESSONS = {"target": "KV", "swap": "VK"}
DOMAIN = tuple(product(SEEDS, ARMS, SPLITS, STEPS))
SIZES = dict(paths=864, pairs=2160, coverage=144, crossing=12, tags=24, decisions=2, reuse=36,
             cost=18)


def paired(group, metric, new, old):
    """What changed on the very same starts? Both prompts are run on one reader."""
    x, y = (group["scores"][r][metric] for r in (new, old))
    shared = same(group["paired"], metric, new, old)
    only_new, only_old, neither = x-shared, y-shared, N-(x+y-shared)
    require(min(shared, only_new, only_old, neither) >= 0, "Invalid intersection")
    return dict(shared=shared, gain=only_new, loss=only_old, neither=neither, delta=x-y)


def coverage(group, field):
    """An answer-informed ceiling on choosing one of the six rules per group."""
    i = ("both", "path_strict").index(field)
    fixed = (1 << 4)-1
    best = max(r[field] for r in group["scores"].values())
    hist = group["paired"]
    yes = sum(row[-1] for row in hist if row[i])
    constant = sum(row[-1] for row in hist if row[i] & fixed)
    unanimous = same(hist, field, *RULES)
    require(unanimous <= best <= yes <= N and constant <= yes, "Invalid coverage")
    return dict(any_rule=yes, any_fixed=constant, all_rules=unanimous, no_rule=N-yes,
                best_total=best, gap_to_union=yes-best)


def prefix(label, items):
    return {label+"_"+k: v for k, v in items.items()}


def neighbors(panel, name, rule):
    """An edit visits each start of the changed program once, in some order."""
    left, right = name
    other = {"A": "B", "B": "A"}
    a = other[left]+right
    b = left+other[right]
    x, y = (panel[k]["scores"][rule]["both"] for k in (a, b))
    row = panel[name]["scores"][rule]
    n, strict = row["both"], row["path_strict"]
    for edit, total in (("key", n), ("first", x), ("alternative", x), ("second", y)):
        require(max(0, n+total-N) <= row["edit_"+edit] <= min(n, total),
                "Impossible edit overlap")
    cap = min(n, x, y)
    require(strict <= cap, "Impossible strict paths")
    return dict(first_change=x, second_change=y, strict_cap=cap,
                forced_drop=n-cap, remaining_drop=cap-strict)


def by_group(rows, cell, panel):
    group = panel[cell["program"]]
    for rule in RULES:
        r = group["scores"][rule]
        values = {k: r[k] for k in METRICS}
        rows["paths"].append(dict(cell, rule=rule, n=N, **values,
                                  **neighbors(panel, cell["program"], rule)))
    cov = dict(cell, n=N)
    for label, metric in (("original", "both"), ("strict", "path_strict")):
        cov.update(prefix(label, coverage(group, metric)))
    require(cov["original_any_fixed"] == cov["original_any_rule"], "Tag changed original union")
    rows["coverage"].append(cov)
    for old, new in combinations(RULES, 2):
        p = dict(cell, old=old, new=new, n=N)
        p.update(prefix("original", paired(group, "both", new, old)))
        p.update(prefix("strict", paired(group, "path_strict", new, old)))
        rows["pairs"].append(p)


def crossing(by_arm):
    """Original and strict crossings must each have both signs on each individual comparison."""
    out = {}
    for label, metric in (("original", "both"), ("strict", "path_strict")):
        scores = {a+"_"+r: by_arm[a]["BA"]["scores"][r][metric] for a, r in product(ARMS, RULES[:4])}
        x = scores["target_KV"]-scores["target_VK"]
        y = scores["swap_VK"]-scores["swap_KV"]
        out.update(prefix(label, dict(scores, target_gap=x, swap_gap=y,
                                      interaction=x+y, crossed=int(x > 0 and y > 0))))
    out["both_crossed"] = out["original_crossed"]*out["strict_crossed"]
    return out


def tagged(panel, arm):
    fixed, rule = LESSONS[arm], arm+"_tags"
    group = panel["BA"]
    check = paired(group, "both", rule, fixed)
    require(check["gain"] == check["loss"] == 0, "Tag changes original BA")
    ba = paired(group, "path_strict", rule, fixed)
    out = dict(arm=arm, fixed=fixed, rule=rule, n=N, original=check["shared"], **ba)
    for name in FAMILIAR:
        out.update(prefix(name+"_original", paired(panel[name], "both", rule, fixed)))
        out.update(prefix(name, paired(panel[name], "path_strict", rule, fixed)))
    out["declines"] = sum(out[name+"_delta"] < 0 for name in FAMILIAR)
    out["original_declines"] = sum(out[name+"_original_delta"] < 0 for name in FAMILIAR)
    out["wins"] = int(ba["delta"] > 0)
    return out


def reusable(results):
    """Require both interventions to lose final hits on every comparison independently."""
    require(len(results) == 6, "Missing reader or panel")
    strict = [r["path_strict"] for r in results]
    toggle = [r["exact"]-r["toggle"] for r in results]
    wrong = [r["exact"]-r["wrong"] for r in results]
    n = sum(x >= 87 and y > 0 and z > 0 for x, y, z in zip(strict, toggle, wrong, strict=True))
    return dict(comparisons=6, min_strict=min(strict), min_toggle_gap=min(toggle),
                min_wrong_gap=min(wrong), passes=n, reliable=int(n == 6))


def summarize(rows, cells):
    for step in STEPS:
        for seed, split in PANELS:
            info = dict(seed=seed, panel=split, step=step)
            panels = {a: cells[seed, a, split, step] for a in ARMS}
            rows["crossing"].append(dict(info, n=N, **crossing(panels)))
            for a in LESSONS:
                rows["tags"].append(dict(info, **tagged(panels[a], a)))
        sample = [r for r in rows["crossing"] if r["step"] == step]
        require(len(sample) == 6, "Different crossing count")
        n = sum(r["original_crossed"] for r in sample)
        m = sum(r["both_crossed"] for r in sample)
        entry = dict(step=step, comparisons=6, original_wins=n, strict_and_original_wins=m,
                     original_pass=int(n == 6), strict_pass=int(m == 6))
        for a in LESSONS:
            sub = [r for r in rows["tags"] if (r["step"], r["arm"]) == (step, a)]
            require(len(sub) == 6, "Different tag count")
            wins = sum(r["wins"] for r in sub)
            entry.update(prefix(a, dict(tag_wins=wins, tag_pass=int(wins == 6),
                                        original_declines=sum(r["original_declines"] for r in sub),
                                        familiar_declines=sum(r["declines"] for r in sub))))
        rows["decisions"].append(entry)
    for arm, rule in product(ARMS, RULES):
        results = []
        for step in STEPS:
            scores = [cells[s, arm, p, step]["BA"]["scores"][rule] for s, p in PANELS]
            results.append(dict(arm=arm, rule=rule, step=step, **reusable(scores)))
        for result in results:
            rows["reuse"].append(dict(result, repeated=int(all(r["reliable"] for r in results))))


def tables(cells):
    """Tabulate a complete verified factorial design without pooling readers or panels."""
    fields(cells, DOMAIN)
    rows = {k: [] for k in SIZES if k != "cost"}
    for seed, arm, split, step in DOMAIN:
        panel = verify_panel(cells[seed, arm, split, step])
        for name in NAMES:
            header = dict(seed=seed, arm=arm, panel=split, step=step, program=name)
            by_group(rows, header, panel)
    summarize(rows, cells)
    return rows


def build(reports, refs):
    fields(reports, SEEDS)
    fields(refs, SEEDS)
    cells, costs = {}, []
    for seed in SEEDS:
        r = verify(reports[seed], refs[seed])
        require(r["seed"] == seed, "Unexpected reader")
        for arm in ARMS:
            for record in r["arms"][arm]:
                step = record["step"]
                t = record["timing"]
                cost = dict(seed=seed, arm=arm, step=step, **{k: t[k] for k in CLOCKS})
                costs.append(dict(cost, elapsed=record["elapsed"], peak_bytes=record["peak"],
                                  forward_batches=STACK["forward_batches"]))
                for split in SPLITS:
                    cells[seed, arm, split, step] = record["scores"][split]
    return dict(tables(cells), cost=costs)


def study(root=ROOT):
    protocol(root)
    refs = load(root)
    return build({seed: read(root/f"recode-{seed}.json") for seed in SEEDS}, refs)


def emit(results, write=False, root=ROOT):
    require({k: len(v) for k, v in results.items()} == SIZES, "Incomplete RECODE tables")
    files = {root/f"recode-{k}.csv": csv_bytes(v) for k, v in results.items()}
    if write:
        require(all(not p.exists() and not p.is_symlink() for p in files), "Existing output")
    for path, raw in files.items():
        if write:
            with path.open("xb") as f:
                f.write(raw)
        require(not path.is_symlink() and path.read_bytes() == raw, f"Different {path.name}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    emit(study(), args.write)
    for name, count in SIZES.items():
        print(name, count)
