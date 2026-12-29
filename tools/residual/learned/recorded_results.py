"""Pair recorded-reader scores with the exact selector and its symbolic training history."""

import argparse
import json
from pathlib import Path

from sss.suites.ascii_school.learned.diagnose import need
from .key_results import ARMS, ENDS, LAYOUTS, SEEDS, TITLE, count, keys, tag, validate

VIEWS = ["base", "switch_query", "stay_query", "reverse", "display", "order", "source"]
PARENT = "31d286fcca479e412b1b71853c95e19e6a0ce98a1e779cfef4ebdac6565076e8"
MODEL = "d352952d7b1aee318aa60cdd768ac07152f45dd54d089999d2a96dc9c0cc9f87"
CENSUS = "d4d71b71d32800250f2e5866233436fc3b33b33612a8a7943230b4c728515534"
GROUPS = 1152
TOTAL = 8064


def check_score(r):
    keys(r, ("requests", "reads", "valid_first", "correct_key", "correct_instruction", "valid_final",
             "answers", "paths", "strict", "per_episode", "by_view", "both"))
    keys(r["by_view"], VIEWS)
    keys(r["both"], VIEWS[1:])
    need(r["requests"] == TOTAL and r["reads"] == TOTAL + r["valid_first"], "Call totals")
    count(r["valid_first"], TOTAL)
    for name in ("correct_key", "correct_instruction", "valid_final"):
        count(r[name], r["valid_first"])
    count(r["answers"], r["valid_final"])
    count(r["paths"], min(r["answers"], r["correct_key"], r["correct_instruction"]))
    count(r["strict"], GROUPS)
    need(len(r["per_episode"]) == 12 and sum(r["per_episode"]) == r["strict"], "Missing episodes")
    for n in r["per_episode"]:
        count(n, 96)
    need(sum(r["by_view"].values()) == r["paths"], "Incomplete paths")
    for view, n in r["by_view"].items():
        count(n, GROUPS)
        need(n >= r["strict"], "View deficit")
        if view != "base":
            both, base = r["both"][view], r["by_view"]["base"]
            count(both, min(n, base))
            need(both >= max(r["strict"], n + base - GROUPS), "Unpaired edit")


def join(records, counts):
    validate(counts)
    keys(records, ("reader", "parent", "recording", "views", "protocol", "control", "selectors"))
    need((records["reader"], records["parent"], records["recording"]) == (MODEL, PARENT, CENSUS)
         and records["views"] == VIEWS and records["protocol"] == "sss.key-selection.e3-query.v1",
         "Wrong readout or recording")
    control = records["control"]
    check_score(control)
    keys(records["selectors"], counts)
    for name, row in records["selectors"].items():
        keys(row, ("9216", "12288", "36864", "49152"))
        for at, part in row.items():
            full = int(at) in ENDS
            fields = ["model", "real"] + (["denied", "shifted", "change"] if full else [])
            keys(part, fields)
            need(part["model"] == counts[name]["points"][at]["model"], "Different selector")
            for channel in (("real", "denied", "shifted") if full else ("real",)):
                r = part[channel]
                check_score(r)
                need(all(r[k] == control[k] for k in ("reads", "correct_key", "valid_first")),
                     "First read changed")
                need(r["paths"] <= control["paths"] and
                     all(a <= b for a, b in zip(r["per_episode"], control["per_episode"], strict=True)),
                     "Impossible supplied-path comparison")
                if channel == "denied":
                    need(r["both"]["switch_query"] == r["strict"] == 0, "Key denial leak")
            if full:
                c = part["change"]
                keys(c, ("retained", "lost", "gained", "neither", "per_episode"))
                for k in ("retained", "lost", "gained", "neither"):
                    count(c[k], GROUPS)
                prev, current = row[str(3 * int(at) // 4)]["real"], part["real"]
                need(c["retained"] + c["lost"] == prev["strict"]
                     and c["retained"] + c["gained"] == current["strict"]
                     and c["neither"] + c["lost"] + current["strict"] == GROUPS
                     and sum(c["per_episode"]) == c["retained"], "Mismatched retention")
                for n, a, b in zip(c["per_episode"], prev["per_episode"], current["per_episode"], strict=True):
                    count(n, min(a, b))
                    need(n >= a+b-96, "Episode changed")
    return records


def render(records, counts):
    control = join(records, counts)["control"]
    lines = [
        "# Changing the query on a frozen reader",
        "",
        "[Experiment](README.md) · [Recorded counts](recorded.json) · [Symbolic test](DETAIL.md)",
        "",
        "One 30,451,712-parameter reader trained for 49,152 updates supplied recorded, stopped "
        "responses to single reads on twelve E3 development table pairs. "
        "Its weights stayed fixed. The selector did not train on these queries. "
        "The second lookup uses the actual valid key, including any wrong key. "
        "An invalid first response precludes the second lookup.",
        "",
        "The seven views are base, a query switch, a query change within the same set, "
        "reversing the rule, swapping display order, reordering both tables and changing "
        "the source while keeping the intermediate key. Switch and stay use a different "
        "starting query on a recorded table. Exact recordings for payload edits or "
        "renamed tables were unavailable. These scores cannot be pooled with the "
        "eight-view symbolic test or treated as independent reader replication.",
        "",
        "## Supplied choice on the same recordings", "",
        f"The frozen reader produced {control['correct_key']:,} correct keys, "
        f"{control['answers']:,} correct final answers and {control['paths']:,} complete paths "
        f"in {TOTAL:,} requests. The supplied selector passed {control['strict']:,} of "
        f"{GROUPS:,} seven-view groups. Each evaluation used {control['reads']:,} recorded lookups. "
        "Replay speed does not estimate live inference latency.",
        "", "## Learned choice", "",
        "Kept counts intersect the same groups at 9,216 and 12,288 updates, then at 36,864 and 49,152. "
        "All other columns use the last reading. Only the selector's key is hidden or shifted. "
        "The denominator is 1,152 for groups and 8,064 for answers.", "",
        "| Seed | Layout | Help | Kept at 12,288 | Kept at 49,152 | Last groups | Hidden | Shifted | Answers |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for seed in SEEDS:
        for layout in LAYOUTS:
            for arm in ARMS:
                row = records["selectors"][tag(seed, layout, arm)]
                mid, end = (row[str(s)] for s in ENDS)
                xs = (mid["change"]["retained"], end["change"]["retained"], end["real"]["strict"],
                      end["denied"]["strict"], end["shifted"]["strict"], end["real"]["answers"])
                lines.append(f"| {seed} | {TITLE[layout]} | {TITLE[arm]} | " +
                             " | ".join(f"{v:,}" for v in xs) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    parser.add_argument("counts", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    text = render(json.loads(args.records.read_bytes()), json.loads(args.counts.read_bytes()))
    with args.out.open("x", encoding="utf8", newline="") as f:
        f.write(text)


if __name__ == "__main__":
    main()
