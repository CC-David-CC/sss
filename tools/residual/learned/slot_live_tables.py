"""Recompute the live comparison tables from the public aggregate alone."""

import argparse
import json

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import sha
from .slot_live_report import (METRICS, MODES, ORDERS, ROOT, SEEDS, STEPS, assemble,
                               count, seconds, sources, turnover)


def check(report):
    """Check arithmetic and the matched references. Raw traces require separate verification."""
    items = []
    for record in report["grid"].values():
        item = {k: v for k, v in record.items() if k != "comparison"}
        need(all(sha(item[k]) for k in ("summary", "receipt")) and
             set(item["results"]) == set(item["retention"]) == set(MODES), "Incomplete evidence")
        calls = item["census_calls"]
        elapsed = seconds(item["census_s"])
        need(calls == 4608, "Changed census")
        ids = set()
        for mode in MODES:
            rows = item["results"][mode]
            need(set(rows) == set(STEPS), "Missing reading")
            for step in STEPS:
                row = rows[step]
                ids.add(row["ids"])
                need(all(sha(row[k]) for k in ("ids", "decisions", "groups", "attention"))
                     and set(row["scores"]) == set(ORDERS), "Missing trace digest or program")
                for score in row["scores"].values():
                    need(set(score) == set(METRICS) and
                         count(score["strict"]) <= count(score["in_family"]) <=
                         count(score["original"]) <= count(score["endpoint"]), "Bad path counts")
                calls += count(row["calls"], 27648)
                for method in ("online", "cached"):
                    timing = row[method]
                    wall = seconds(timing["elapsed_s"])
                    need(seconds(timing["execution_s"]) <= wall, "Impossible execution time")
                    elapsed += wall
            turnover(*(rows[s]["scores"] for s in STEPS), item["retention"][mode])
        need(len(ids) == 1 and item["calls"] == calls and
             elapsed <= seconds(item["evaluation_s"]) <= 1020, "Different groups, calls or cost")
        seconds(item["setup_s"])
        items.append(item)
    need(assemble(items, sources()) == report, "Changed reference, pairing or comparison")


def table(header, rows):
    columns = header.split("|")
    lines = [columns, ["---", "---"]+[":---:"]*(len(columns)-2)]
    for row in rows:
        need(len(row) == len(columns), "Bad table width")
        lines.append(list(map(str, row)))
    return "\n".join("| "+" | ".join(line)+" |" for line in lines)


def tables(report):
    check(report)
    comparison, originals, kept, times = [], [], [], []
    for seed in SEEDS:
        for panel in ("validation", "fresh"):
            item = report["grid"][f"{seed}/{panel}"]
            key = (seed, panel)
            a, b = (item["comparison"][k] for k in ("BA", "familiar"))
            fields = ("action_only", "taught", "difference", "supplied_single")
            comparison.append((*key, *(r[k] for r in (a, b) for k in fields)))
            for step in STEPS:
                row, shift = (item["results"][k][step]["scores"] for k in ("unchanged", "shift"))
                hits = []
                for orders in (("BA",), ("AA", "AB", "BB")):
                    hits.extend(sum(r[o][k] for o in orders) for r, k in
                                ((row, "endpoint"), (row, "original"), (shift, "endpoint")))
                originals.append((*key, step, *hits))
            triples = []
            for o in ORDERS:
                part = item["retention"]["unchanged"][o]["strict"]
                triples.append("/".join(str(part[k]) for k in ("kept", "lost", "gained")))
            kept.append((*key, *triples, a["shifted"], b["shifted"]))
            readings = [r for rows in item["results"].values() for r in rows.values()]
            values = [item["setup_s"], item["census_s"]]
            values += [sum(r[m]["elapsed_s"] for r in readings) for m in ("online", "cached")]
            values.append(item["evaluation_s"])
            times.append((*key, item["calls"], *(f"{v:.2f}" for v in values)))
    return (
        table("Seed|Panel|BA control|BA taught|BA gain|BA supplied|Familiar control|Familiar taught|Familiar gain|Familiar supplied", comparison),
        table("Seed|Panel|Step|BA final|BA path|BA shifted final|Familiar final|Familiar path|Familiar shifted final", originals),
        table("Seed|Panel|AA|AB|BA|BB|Shifted BA kept|Shifted familiar kept", kept),
        table("Seed|Panel|Calls|Setup|Census|Live|Cached|Evaluation", times),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print", action="store_true", dest="emit")
    args = parser.parse_args()
    path = ROOT/"E2-SLOT-LIVE"
    report = json.loads((path/"scores.json").read_bytes())
    result = tables(report)
    if args.emit:
        print("\n\n".join(result))
    else:
        text = (path/"README.md").read_text()
        need(all(text.count(t) == 1 for t in result), "Different published counts")
        print("Verified four tables and", report["calls"], "reader calls")


if __name__ == "__main__":
    main()
