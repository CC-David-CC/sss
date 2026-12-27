"""Reduce verified private E1 records without exporting individual responses."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

from tools.residual.learned.attest import strip_change

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.diagnose import (
    ALTERNATIVES, ERRORS, analyze, distinguish, edit_scores, need, panels, probes, truth,
)
from sss.suites.ascii_school.learned.ledger import put, stable
from sss.suites.ascii_school.learned.statistics import clustered, trajectory
from sss.suites.ascii_school.structured_teaching import STOP

ROOT = Path(__file__).resolve().parents[3]/"docs/residual/learned-composition"


ORDERS = ("AA", "AB", "BB", "BA")


def by_order(masks):
    """David's instruction-level measure. Exact originals do not require the BA crossing edits."""
    result = {}
    keys = {(table, key) for table, key, _ in masks}
    for order in ORDERS:
        group = {key: row for key, row in masks.items() if key[2] == order}
        need(group and len(group)*4 == len(masks) and {(t, k) for t, k, _ in group} == keys,
             "Incomplete order panel")
        need(all(r["strict"] <= r["three"] <= r["original"] for r in group.values()),
             "Same-instruction score outside original and strict bounds")
        result[order] = dict(n=len(group), practiced=order != "BA",
                             original=sum(r["original"] for r in group.values()),
                             three=sum(r["three"] for r in group.values()),
                             strict=sum(r["strict"] for r in group.values()),
                             crossing=sum(r["crossing"] for r in group.values()))
    return result


def order_change(left, right):
    """Same keys within the same order, independent of totals in other orders."""
    from sss.suites.ascii_school.learned.diagnose import transitions
    out = {}
    for order in ORDERS:
        def rows(data, field):
            return {k: v[field] for k, v in data.items() if k[2] == order}
        out[order] = {name: transitions(rows(left, name), rows(right, name))
                      for name in ("original", "three", "strict")}
    return out


def intervention_intervals(cases, outputs):
    groups = defaultdict(lambda: defaultdict(list))
    for (t, key, focus, move, first, second), (a, b) in zip(cases, outputs, strict=True):
        target = truth(first, key), truth(second, key)
        def matches(name):
            return int(tuple(a) == (target[0][name], STOP) and tuple(b) == (target[1][name], STOP))
        groups[focus+"_move_"+move][t].append(matches(focus)-matches("BA"))
    return {name: clustered([(sum(row), len(row)) for row in tables.values()])
            for name, tables in groups.items()}


def verify(data, pairs, payload):
    need(payload["splits"] == {k: digest(v) for k, v in data.items()}, "Split drift")
    edits = payload["interventions"]
    need(edits["bank"] == digest(pairs) and edits["table"] == edit_scores(pairs, edits["outputs"]),
         "Edited predictions disagree")
    summaries, indexed = {}, {}
    for k, census in data.items():
        cell = payload["panels"][k]
        scores, mask, labels = analyze(census, cell["native"])
        need(scores == cell["summary"], "Prediction mismatch")
        row = scores["scores"]
        if k == "fresh":
            entry = payload["entry"]
            need(row["omitted"]["original"] == entry["ba"] and row["familiar"]["original"] == entry["fam"]
                 and row["omitted"]["strict"] == entry["strict"], "Anchor mismatch")
        indexed[k] = (mask, labels)
        summaries[k] = dict(scores, orders=by_order(mask))
    return summaries, indexed


def verify_pin(payload, pin, source, run_id, committed):
    entry = payload["entry"]
    need(pin["id"] == run_id and pin["checkpoint"] == entry["checkpoint"]
         and int(pin["size"]) == entry["size"] and payload["code"] == source
         and payload["metadata"] == pin["metadata"], "Sealed parent or allocation mismatch")
    doc = ROOT.parent/"reader-transfer/paired/substeps"/entry["source"]
    report = json.loads(stable(doc, entry["summary_sha256"]))
    need(report["sha256"] == pin["checkpoint"] and digest(report["design"]) == pin["design"]
         and report["rows"][-1]["model"] == entry["model"]
         and digest(strip_change(report["rows"][-1]["scores"])) == committed["reduced"]
         and committed["raw"] == payload["replay"] and committed["model"] == entry["model"]
         and committed["step"] == entry["step"] and committed["metadata"] == pin["metadata"]
         and committed["id"] == run_id, "Unverified historical scores")
    return committed["membership"]


def check_masks(scores, indexed):
    for panel, (masks, _) in indexed.items():
        for family in ("omitted", "familiar"):
            ids = [int(r["strict"]) for (_, _, ops), r in masks.items() if (ops == "BA") == (family == "omitted")]
            need(digest(ids) == scores[panel][family], "Unmatched group IDs")


def collect(root, entries, pins, attested):
    runs, pinset = {}, set()
    verified = {}
    by_parent = {p["checkpoint"]: p for p in pins["runs"]}
    need(len(by_parent) == len(pins["runs"]), "Conflicting parent index")
    for receipt in sorted(root.glob("*/complete.json")):
        record = json.loads(receipt.read_bytes())
        rid, name = record["identity"], receipt.parent.name
        if rid["experiment"] != "E1":
            continue
        need(name == record["run_id"] == digest(rid) and record["status"] == "COMPLETE", "Broken claim")
        summary = record["summary"]
        value = json.loads(stable(receipt.parent/"private.json", summary["sha256"]))
        x = value["entry"]
        need(x in entries and rid["parent"] == x["checkpoint"] == record["save"]
             and x["order"] == rid["order"] and value["protocol"] == rid["protocol"]
             and value["code"] == record["code"] and x["step"] == record["step"], "Identity drift")
        label = x["checkpoint"]
        need(label not in runs, "Duplicate history")
        verified[label] = verify_pin(value, by_parent[label], pins["source"], name, attested[name])
        runs[label] = value
        pinset.add(value["protocol"])
    need(len(pinset) == 1, "Missing data or incompatible replay protocols")
    return runs, verified


def summarize(root, pins, attested):
    entries = json.loads((ROOT/"parents.json").read_bytes())[:18]
    data = panels()
    cases, rejected = probes()
    runs, verified = collect(root, entries, pins, attested)
    lookup, history, links = {}, {}, {}
    for entry in entries:
        label = f'{entry["seed"]}-{entry["schedule"]}-{entry["step"]}'
        payload = runs.get(entry["checkpoint"])
        if payload is None:
            history[label] = dict(status="PENDING")
            continue
        rows, indexed = verify(data, cases, payload)
        check_masks(verified[entry["checkpoint"]], indexed)
        need(payload["interventions"]["rejected"] == rejected, "Probe exclusions changed")
        lookup[label] = indexed
        edits = payload["interventions"]
        history[label] = dict(status="VERIFIED", seed=entry["seed"], step=entry["step"],
                              schedule=entry["schedule"], model=entry["model"], panels=rows,
                              cost=payload["cost"], edits=edits["table"], replay=payload["replay"],
                              contrasts=intervention_intervals(cases, edits["outputs"]))
    for seed in (7612, 7613, 7614):
        for arm in ("staged", "direct"):
            windows = [(36864, 49152)]
            if arm == "staged":
                windows.extend(((49152, 61440), (61440, 73728), (49152, 73728)))
            for a, b in windows:
                left, right = (lookup.get(f"{seed}-{arm}-{step}") for step in (a, b))
                name = f"{seed}-{arm}-{a}-{b}"
                if left is None or right is None:
                    links[name] = None
                    continue
                links[name] = {k: dict(trajectory(left[k][0], right[k][0], left[k][1], right[k][1]),
                                       orders=order_change(left[k][0], right[k][0])) for k in data}
    if "7612-staged-36864-49152" in links and links["7612-staged-36864-49152"]:
        p = links["7612-staged-36864-49152"]["fresh"]
        need((p["familiar_strict"]["retained"], p["omitted_strict"]["retained"]) == (549, 0),
             "Historical retention mismatch")
    return dict(parents=file_sha256(ROOT/"parents.json"), completed=len(runs),
                distinct={k: distinguish(v) for k, v in data.items()}, pairs=len(cases), rejected=rejected,
                histories=history, transitions=links)


def render(summary):
    rows = ["# E1 | Which alternative agrees with the errors?", "",
            f'{summary["completed"]}/18 historical parents passed replay. Each answer must end in STOP.',
            "A dash means unmeasured. Labels count disjoint outcomes after correct answers take priority.",
            "Agreement alone does not identify the computation inside the network.", "",
            "## Fresh development tables", "",
            "| Seed and history | Familiar /1728 | BA /576 | Strict BA /576 | Invalid | AA | AB | BB | Tie | None |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, obj in summary["histories"].items():
        if obj["status"] == "PENDING":
            rows.append("| "+name+" |"+" — |"*9)
            continue
        f = obj["panels"]["fresh"]
        counts, a = f["scores"], f["partition"]["oracle"]
        values = [counts["familiar"]["original"], a["correct"], counts["omitted"]["strict"]]
        values += [a[k] for k in ERRORS[1:]]
        rows.append("| "+name+" | "+" | ".join(map(str, values))+" |")
    rows.extend(["", "## Generalization by instruction", "",
                 "We measure generalization separately for each instruction on previously unseen tables. "
                 "The first three orders were practiced. BA tests transfer to a new order. "
                 "These columns score the original symbol and stop, out of 576 per order on fresh tables. "
                 "The six-view gate and delayed-rise tests stay separate. A dash means unavailable.", "",
                 "| History | AA | AB | BB | BA |", "|---|---:|---:|---:|---:|"])
    for name, obj in summary["histories"].items():
        orders = obj.get("panels", {}).get("fresh", {}).get("orders", {})
        cells = [str(orders[k]["original"]) if orders else "—" for k in ORDERS]
        rows.append("| "+name+" | "+" | ".join(cells)+" |")
    rows.extend(["", "### Does that instruction still work when the key and row order change?", "",
                 "Each group requires three correct stopped answers on the same instruction. "
                 "One edit changes the starting key. A separate edit reorders the same facts. "
                 "The denominator stays 576 per order on fresh tables. These are exact intersections "
                 "from replay. They cannot be recovered from the marginal edit counts alone.", "",
                 "| History | AA | AB | BB | BA |", "|---|---:|---:|---:|---:|"])
    for name, obj in summary["histories"].items():
        orders = obj.get("panels", {}).get("fresh", {}).get("orders", {})
        cells = [str(orders[k]["three"]) if orders else "—" for k in ORDERS]
        rows.append("| "+name+" | "+" | ".join(cells)+" |")
    rows.extend(["", "## Stopped answers to both edited and original requests", "",
                 "Each cell shows how often both answers matched the alternative, both matched BA, "
                 "and the number of eligible probes. Moving BA holds the alternative fixed. "
                 "The reverse direction moves the alternative.", "",
                 "| History | AA move BA | Move AA | AB move BA | Move AB | BB move BA | Move BB |",
                 "|---|---:|---:|---:|---:|---:|---:|"])
    for name, obj in summary["histories"].items():
        values = []
        for op in ALTERNATIVES:
            for change in ("BA", op):
                v = obj.get("edits", {}).get(f"{op}_move_{change}")
                values.append(f'{v[op+"_both"]}, {v["BA_both"]} / {v["n"]}' if v else "—")
        rows.append("| "+name+" | "+" | ".join(values)+" |")
    rows.extend(["", "## Same-group development retention", "",
                 "R, L and G count retained, lost and gained. The unit is one six-view group.", "",
                 "| Interval | Familiar R | L | G | BA R | L | G |", "|---|---:|---:|---:|---:|---:|---:|"])
    for name, row in summary["transitions"].items():
        values = [row["fresh"][family+"_strict"][m] if row else "—" for family in ("familiar", "omitted")
                  for m in ("retained", "lost", "gained")]
        rows.append("| "+name+" | "+" | ".join(map(str, values))+" |")
    rows.extend(["", "[Aggregate evidence](evidence.json) covers all panels, collisions, valid own responses, "
                 "single-step and shuffle controls, matching-table changes, split costs and counterfactuals. "
                 "The 95% intervals use 2,000 paired table resamples within each training history. "
                 "The three seeds are three histories. [Registered design](../PLAN.md)", ""])
    return "\n".join(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("ledger", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--pins", type=Path, required=True)
    p.add_argument("--attestations", required=True, type=Path)
    args = p.parse_args()
    summary = summarize(args.ledger, json.loads(args.pins.read_bytes()), json.loads(args.attestations.read_bytes()))
    report = render(summary)
    args.output.mkdir()
    put(args.output/"evidence.json", summary)
    with (args.output/"README.md").open("x") as f:
        f.write(report)
