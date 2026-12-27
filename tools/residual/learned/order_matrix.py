"""Display one E3 pair from the policy and action audits without opening raw observations."""

import argparse
import json
from math import isclose
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.learned.curriculum import COMMON, READINGS, SEEDS, block, program
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import publish, sha, stable
from .action_pairs import FOUR

ARMS = ("concentrated", "balanced")
PANELS = ("validation", "fresh")
N = 12*12
STEPS = tuple(map(str, READINGS[-2:]))
DOCS = Path(__file__).resolve().parents[3]/"docs/residual/learned-composition"


def changes(item, before, after, n):
    counts = [item[k] for k in ("retained", "lost", "gained", "neither")]
    need(all(type(v) is int and v >= 0 for v in counts) and sum(counts) == n,
         "Incomplete transition counts")
    same, lost, gained, _ = counts
    need(same+lost == before and same+gained == after, "Different readings")
    return same


def panel_cells(panel, audit):
    result = {}
    for name in FOUR:
        first, last = [panel["counts"][step][name] for step in STEPS]
        pair, fixed = panel["retention"][name], panel["unchanged_instruction"][name]
        need(first["groups"] == last["groups"] == fixed["n"] == pair["n"] == N,
             "Wrong two-step denominator")
        strict = changes(pair["strict"], first["strict"], last["strict"], N)
        original = changes(pair["original"], first["original"], last["original"], N)
        kept = changes(fixed["change"], fixed["before"], fixed["after"], N)
        need(strict <= kept <= original <= last["endpoint"] <= N, "Non-nested successes")
        view = audit["views"][name]["original"]
        issued = view["executed"]
        need(set(issued) <= set(FOUR) | {"incomplete"}
             and all(type(v) is int and v >= 0 for v in issued.values())
             and sum(issued.values()) == N and issued.get(name, 0) >= last["original"],
             "Invalid action totals")
        for field, count in (("correct_endpoint", last["endpoint"]), ("correct_path", last["original"])):
            values = view[field]
            need(sum(values.values()) == count and all(
                k in issued and type(v) is int and 0 <= v <= issued[k] for k, v in values.items()),
                "Different action outcomes")
        result[name] = dict(strict=strict, fixed=kept, original=original,
                            endpoint=last["endpoint"], issued=issued)
    need(sum(c["strict"] for c in result.values()) == panel["retention"]["all"]["strict"]["retained"],
         "Wrong retained total")
    return result


def paired_rows(cells, summary):
    """The first five contrasts each cover 12 episodes with 12 starts per episode."""
    a, b = [cells[arm] for arm in ARMS]
    out = []
    for label in (*COMMON, "common"):
        keys = COMMON if label == "common" else [label]
        n = N*len(keys)
        x, y = [sum(grid[k]["strict"] for k in keys) for grid in (a, b)]
        v = summary["matched"][label]
        need((v["left"], v["right"], v["n"]) == (x, y, n), "Unpaired treatment")
        changes(v, x, y, n)
        delta, tables = v["delta"], v["per_table"]
        need(len(tables) == delta["tables"] == 12 and delta["numerator"] == y-x
             and sum(t for t, _ in tables) == y-x and all(
                 -s <= t <= s == 12*len(keys) for t, s in tables)
             and isclose(delta["mean"], (y-x)/n), "Table contrast mismatch")
        low, high = delta["interval"]
        need(-1 <= low <= high <= 1, "Invalid paired interval")
        out.append(f'| {label} | {x}/{n} | {y}/{n} | {v["lost"]} | {v["gained"]} | '
                   f'{100*(y-x)/n:+.2f} | {100*low:+.2f} to {100*high:+.2f} |')
    need(isclose(summary["macro"], (y-x)/n, abs_tol=1e-12), "Macro denominator")
    return out


def checked(scores, actions, settings, parents):
    need(len(scores["paired"]) == 1, "Use a complete pair from one training seed")
    key, = scores["paired"]
    need(key in {str(i) for i in SEEDS} and set(scores["paired"][key]) == set(PANELS), "Unknown panel")
    names = [f"{key}-{arm}" for arm in ARMS]
    need(actions["version"] == "four-action-pairs-v1"
         and set(scores["runs"]) == set(actions["runs"]) == set(names), "Different action audit")
    controls = settings["seeds"][key]
    parent, = [r["checkpoint"] for r in parents if r["seed"] == int(key)
               and r["step"] == 49152 and r["schedule"] == "p4_fields"]
    runs = [scores["runs"][n] for n in names]
    need(runs[0]["bank"] == runs[1]["bank"] and sha(runs[0]["bank"]), "Different reader data")
    data = {p: {} for p in PANELS}
    for name, arm, run in zip(names, ARMS, runs, strict=True):
        need(run["seed"] == int(key) and run["arm"] == arm and run["parent"] == parent
             and run["models"]["0"]["model"] == controls["initial_model"]
             and run["matched_order"] == controls["requests_by_arm"][arm]
             and run["reader_parameters"] == 30451712 and run["controller_parameters"] == 24648
             and run["cost"]["updates"] == 12288 and run["cost"]["presentations"] == 98304,
             "Different treatment")
        need(set(run["models"]) == set(map(str, READINGS)) and
             all(v["code"] == settings["source_digest"] for v in run["models"].values()),
             "Incomplete or mixed model history")
        for panel in PANELS:
            cells = panel_cells(run["panels"][panel], actions["runs"][name][f"{STEPS[-1]}/{panel}"])
            data[panel][arm] = cells
    for panel in PANELS:
        need(len({r["fingerprints"][s][panel]["ids"] for s in STEPS for r in runs}) == 1,
             "Different request identities")
    return key, data


def render(scores, actions, settings, parents):
    key, panels = checked(scores, actions, settings, parents)
    out = [f"# Four-letter instruction matrix for seed {key}", "",
           "Each entry is **six views / same instruction / original path**, out of 144 groups. "
           "All three counts require success on the same groups at 9,216 and 12,288 updates. "
           "The middle count keeps the two letters fixed across the original, a changed key and "
           "reordered rows. The first count also requires three instruction edits.", "",
           "Rows give the first operation. Columns give the second. A star marks a pair practiced "
           "in that arm. These scores use recorded frozen-reader calls. Online verification and "
           "the other seeds are separate.", ""]
    for panel, grids in panels.items():
        out.extend([f"## {panel.capitalize()}", ""])
        for arm in ARMS:
            practice = {program(x) for x in block(arm)}
            out.extend([f"### {arm.capitalize()}", "", "| First ↓ | A | B | C | D |",
                        "|---|---:|---:|---:|---:|"])
            for first in "ABCD":
                cells = []
                for second in "ABCD":
                    c = grids[arm][first+second]
                    star = " ★" if first+second in practice else ""
                    cells.append(f'{c["strict"]} / {c["fixed"]} / {c["original"]}{star}')
                out.append("| "+first+" | "+" | ".join(cells)+" |")
            out.append("")
        out.extend(["### Orders withheld in both schedules", "",
                    "These paired contrasts use six-view retention. Lost and gained go from "
                    "concentrated to balanced on identical requests. Differences and descriptive "
                    "95% intervals use percentage points and resample whole table pairs.", "",
                    "| Pair | Concentrated | Balanced | Lost | Gained | Difference | 95% interval |",
                    "|---|---:|---:|---:|---:|---:|---:|"])
        out.extend(paired_rows(grids, scores["paired"][key][panel]))
        out.extend(["", "### Actual calls at 12,288 updates", "",
                    "Each row covers the 144 original requests. A stopped final answer can be "
                    "right even if the system followed a different path.", "",
                    "| Requested | Practice | Executed counts | Correct final symbols with stop |",
                    "|---|---|---|---:|"])
        for label in COMMON:
            for arm in ARMS:
                c = grids[arm][label]
                seqs = ", ".join(f"{k} × {n}" for k, n in sorted(c["issued"].items()) if n)
                out.append(f'| {label} | {arm} | {seqs} | {c["endpoint"]} |')
        out.append("")
    out.extend(["[Measured scores](scores.json) · [Action audit](actions.json) · "
                "[How to read the orders](../E3-ORDERS.md)", ""])
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--scores-sha256", required=True)
    parser.add_argument("--actions-sha256", required=True)
    args = parser.parse_args()
    need(args.folder.is_dir() and not args.folder.is_symlink(), "Invalid report directory")
    scores, actions = [json.loads(stable(args.folder/name, pin)) for name, pin in
                       (("scores.json", args.scores_sha256), ("actions.json", args.actions_sha256))]
    settings, parents = [json.loads((DOCS/name).read_bytes()) for name in ("controller.json", "parents.json")]
    report = render(scores, actions, settings, parents)
    path = args.folder/"MATRIX.md"
    publish(path, report.encode())
    print(file_sha256(path), path.name)


if __name__ == "__main__":
    main()
