"""Aggregate post-hoc prefix interventions against their completed parent records."""

import argparse
import json
from pathlib import Path

from .reader_context_depth_report import CELLS, SEEDS, collect, finite
from .reader_context_report import check, count


def counts(data):
    check(set(data) == {"exact", "symbol", "stop", "first", "second"} and
          all(count(n) for n in data.values()) and
          data["symbol"]+data["first"]+data["second"] <= 96 and
          data["symbol"]+data["stop"]-96 <= data["exact"] <= min(data["symbol"], data["stop"]),
          "Answers must be disjoint and stops must agree")


def switched(item, before, after, first="first", second="second"):
    check(set(item) == {"follows", "changed"} and all(count(n) for n in item.values())
          and before[first]+after[second]-96 <= item["follows"] <=
          min(item["changed"], before[first], after[second])
          and abs(before["symbol"]-after["symbol"]) <= item["changed"]
          and item["changed"] <= 96-max(0, before["symbol"]+after["symbol"]-96),
          "Contradictory edit counts")


def validate(record, parent):
    last = parent["rows"][-1]
    q = record["results"]
    check(set(record) == {"schema", "checkpoint", "model", "seed", "cell", "results", "runtime_s",
                          "peak_allocated_B", "peak_reserved_B"}
          and record["schema"] == "sss.reader-context-intervention.v1"
          and record["seed"] == parent["design"]["seed"]
          and record["cell"] == parent["design"]["cell"]
          and record["checkpoint"] == parent["checkpoint"] and record["model"] == last["model"]
          and finite(record["runtime_s"]) and record["runtime_s"] > 0
          and all(type(record[k]) is int for k in ("peak_allocated_B", "peak_reserved_B"))
          and 0 < record["peak_allocated_B"] <= record["peak_reserved_B"]
          and set(q) == {"n", "alone", "related", "unrelated"}
          and count(q["alone"]) and q["n"] == 96 and q["alone"] == last["probes"]["none"]["exact"],
          "Unverified endpoint")
    for name in ("related", "unrelated"):
        z = q[name]
        p, changes, seven = z["pairs"], z["changes"], z["seven"]
        check(set(z) == {"pairs", "changes", "seven", "isolated_flips"}
              and count(z["isolated_flips"]) and set(p) == {"aa", "ab", "ba", "bb", "isolated",
                                                         "without_answer", "answer_only"}
              and set(changes) == {"shown_a", "shown_b", "key_a", "key_b", "valid"}
              and set(seven) == {"original", "reversed", "tracks_first", "tracks_last"},
              "Missing controls")
        for entry in (*p.values(), seven["original"], seven["reversed"]):
            counts(entry)
        check(z["isolated_flips"] >= abs(p["isolated"]["exact"]-q["alone"]), "Isolated mismatch")
        for suffix, entry in (("1", p["aa"]), ("7", seven["original"])):
            check(all(entry[k] == last["probes"][name+suffix][k] for k in ("exact", "symbol", "stop")),
                  "Original score did not replay")
        for label, before, after in (("shown_a", "aa", "ab"), ("shown_b", "ba", "bb"),
                                     ("key_a", "aa", "ba"), ("key_b", "ab", "bb"),
                                     ("valid", "aa", "bb")):
            switched(changes[label], p[before], p[after])
        for slot in ("first", "second"):
            key = "tracks_first" if slot == "first" else "tracks_last"
            switched(seven[key], seven["original"], seven["reversed"], slot, slot)
        check(seven["tracks_first"]["changed"] == seven["tracks_last"]["changed"]
              and seven["tracks_first"]["follows"]+seven["tracks_last"]["follows"] <=
              seven["tracks_first"]["changed"], "Order effect mismatch")


def observations(grid, interventions):
    seen = set()
    for record in interventions:
        key = record["seed"], record["cell"]
        check(key in grid and key not in seen, "Orphan or duplicate diagnostic")
        validate(record, grid[key])
        seen.add(key)
    check(seen, "No observations")
    return sorted(interventions, key=lambda r: (r["seed"], CELLS.index(r["cell"])))


def report(grid, records):
    ordered = observations(grid, records)
    out = ["# How much does the earlier example control the answer?", "",
           f"Post-training diagnostic on {len(ordered)} of {len(SEEDS)*len(CELLS)} readers. "
           "Counts are out of 96 paired development questions from 48 tables. "
           "Unlisted conditions remain unmeasured. Each diagnostic must reproduce the "
           "original model digest and all checked baseline counts. This exploratory "
           "study was designed after seeing the first isolated result.", "",
           "[Method and replay](../CONTEXT-INTERVENTION.md) · "
           "[Parent trajectories](../depth-rtx-12288/README.md)", ""]
    for name, title in (("related", "The example uses the same table"),
                        ("unrelated", "The example uses another table")):
        out += [f"## {title}", "",
                "Alone uses one question. Packed keeps the example but blocks every link "
                "between examples. Flips counts differences in symbol or stop from Alone. "
                "Open allows all causal links. Hide answer excludes the displayed answer "
                "position. Only answer allows that one position from the example. It can "
                "contain information about the whole example. All five scores require "
                "the target symbol and a correct stop.", "",
                "|Seed|Training|Alone|Packed|Flips|Open|Hide answer|Only answer|",
                "|---:|---|"+"---:|"*6]
        for rec in ordered:
            seed, arm, results = rec["seed"], rec["cell"], rec["results"]
            v = results[name]
            p = v["pairs"]
            out.append(f'|{seed}|[{arm}]({seed}-{arm}.json)|{results["alone"]}|'
                       f'{p["isolated"]["exact"]}|{v["isolated_flips"]}|{p["aa"]["exact"]}|'
                       f'{p["without_answer"]["exact"]}|{p["answer_only"]["exact"]}|')
        out += ["", "### Change the earlier key and answer independently", "",
                "Keep the final question fixed. The demonstration changes from A to B. "
                "A, B and the target have three distinct answers. Each cell gives "
                "**followed / changed**. Followed means the prediction moved specifically "
                "from A’s answer to B’s. Changed counts all first-symbol changes. "
                "In the four single-change conditions, one of the two examples deliberately "
                "shows an incorrect answer. The model never trains on them.", "",
                "|Seed|Training|Key and display|Display at key A|Display at key B|Key at display A|Key at display B|",
                "|---:|---|"+"---:|"*5]
        for rec in ordered:
            q = rec["results"][name]["changes"]
            values = [q[k] for k in ("valid", "shown_a", "shown_b", "key_a", "key_b")]
            out.append(f'|{rec["seed"]}|{rec["cell"]}|'+
                       "".join(f'{r["follows"]} / {r["changed"]}|' for r in values))
        out += ["", "### Reverse seven demonstrations", "",
                "Forward and reversed give exact target counts. Changed counts first-symbol flips. "
                "First and Last count predictions matching the answer at that position in both "
                "orders. All seven demonstrations and the target have distinct answers.", "",
                "|Seed|Training|Forward|Reversed|Changed|First|Last|", "|---:|---|"+"---:|"*5]
        for rec in ordered:
            v = rec["results"][name]["seven"]
            out.append(f'|{rec["seed"]}|{rec["cell"]}|{v["original"]["exact"]}|{v["reversed"]["exact"]}|'
                       f'{v["tracks_first"]["changed"]}|{v["tracks_first"]["follows"]}|'
                       f'{v["tracks_last"]["follows"]}|')
        out.append("")
    return "\n".join(out)


def render(folder, verify=True):
    parents = folder.parent/"depth-rtx-12288"
    grid = collect([json.loads(p.read_text()) for p in sorted(parents.glob("*.json"))])
    data = []
    for path in sorted(folder.glob("*.json")):
        record = json.loads(path.read_text())
        check(path.name == f'{record["seed"]}-{record["cell"]}.json', "Renamed record")
        data.append(record)
    md = report(grid, data)
    path = folder/"README.md"
    if verify:
        check(md == path.read_text(), "Report does not match measurements")
    else:
        with path.open("x") as f:
            f.write(md)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    render(args.folder, args.check)
