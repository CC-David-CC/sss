"""Independently score the sealed P4 field-reader tapes before admitting any policies."""

import argparse
from collections import Counter
import json
from math import isfinite
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import analyze, need, program
from sss.suites.ascii_school.learned.ledger import publish, put, sha, stable
from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, SINGLE, Request, views
from sss.suites.ascii_school.reader_substeps import ASK, FIELDS, STOP, emitted_key, field, panels

from .alternatives import ROOT, by_order

SOURCE = "dab1050f8d2eda7d90ba9a0214886fa3ed5d2e160379e516be3b9101b171d62c"
SPLITS = ("practice", "validation", "fresh")


def field_ids(cases):
    return {Request(table, key, ops): (i, order, ops[0], key)
            for i, pair in enumerate(cases) for order, table in enumerate(pair)
            for ops in SINGLE for key in KEYS}


def score_tape(cases, tape):
    """Use the emitted key or fail. The oracle is used for scoring only."""
    ids = field_ids(cases)
    need(len(ids) == 48*len(cases) and set(tape) == set(map(str, FIELDS)), "Incomplete panel")
    outputs, targets = {}, {}
    for prompt in FIELDS:
        bank = tape[str(prompt)]
        need(len(bank) == len(cases) and all(len(pair) == 2 and all(
            len(row) == 2 and all(len(rel) == 12 for rel in row) for row in pair) for pair in bank),
            "Malformed tape")
        for request, (i, order, rel, key) in ids.items():
            symbol = bank[i][order][rel][key]
            need(len(symbol) == 2 and all(type(x) is int and 0 <= x < 32 for x in symbol),
                 "Invalid output shape")
            outputs[prompt, request] = tuple(symbol)
            targets[prompt, request] = field(request, prompt)[1]

    primitive = {str(p): Counter() for p in FIELDS}
    conflict = Counter()
    supplied = {program(op): Counter() for op in PROGRAMS}
    for pair in cases:
        for key in KEYS:
            for op in SINGLE:
                base, *edits = views(pair, key, op).values()
                rows = (base, *edits)
                for prompt in FIELDS:
                    hit = [outputs[prompt, req] == targets[prompt, req] for req in rows]
                    primitive[str(prompt)].update(n=1, exact=hit[0], strict=all(hit),
                                                  stop=outputs[prompt, base][1] == STOP)
                if targets[29, base] != targets[30, base]:
                    correct = [all(outputs[p, req] == targets[p, req] for p in (29, 30)) for req in rows]
                    conflict.update(n=1, both=correct[0], strict=all(correct))
            for op in PROGRAMS:
                paths, final, shifted = [], [], []
                for req in views(pair, key, op).values():
                    a = Request(req.table, req.key, req.ops[:1])
                    bridge = emitted_key(*outputs[30, a], 30)
                    def reply(k):
                        address = Request(req.table, k, req.ops[1:])
                        return outputs[ASK, address] == (req.answer(), STOP)
                    final.append(bridge is not None and reply(bridge))
                    shifted.append(bridge is not None and reply((bridge+1) % 12))
                    paths.append(outputs[30, a] == targets[30, a] and final[-1])
                supplied[program(op)].update(n=1, original=paths[0], strict=all(paths),
                                             final=final[0], final_strict=all(final), shifted=shifted[0])
    return dict(primitive=primitive, conflict=conflict, supplied=supplied)


def require_reference(scores, reference):
    for prompt, raw in scores["primitive"].items():
        prior = reference["fields"][prompt]
        terminal = prior["stages"][-1]
        need(prior["membership"] == {"n": raw["n"], "strict": raw["strict"]} and
             all(raw[name] == terminal[name] for name in ("exact", "strict", "stop")),
             "Changed primitive or stopped output")
    choice = reference["selection"]["conflict"]
    observed = scores["conflict"]
    need((observed["n"], observed["both"], observed["strict"]) ==
         (choice["n"], choice["both"], choice["membership"]["strict"]), "Conflict replay mismatch")
    for family, ops in (("familiar", ("AA", "AB", "BB")), ("omitted", ("BA",))):
        reuse = reference["reuse"]["30"]
        expected = reuse["free"][family]
        # The historical 'strict' grades final answers. Membership additionally requires the bridge.
        values = Counter()
        for op in ops:
            values.update(scores["supplied"][op])
        need(values == dict(n=expected["membership"]["n"], original=expected["both"],
                            strict=expected["membership"]["strict"], final=expected["exact"],
                            final_strict=expected["strict"], shifted=reuse["shift"][family]["exact"]),
             "Emitted or shifted join drift")

def verify(root, entry, reg, delivery, data):
    """Require the reviewed delivery hashes independent of the producer's internal references."""
    rid = reg["parent_replay"]
    home = root/rid
    need(sha(rid) and home.is_dir() and not home.is_symlink() and
         set(delivery) == {"private", "complete"} and all(sha(x) for x in delivery.values()),
         "Unsealed delivery")
    raw, record = (json.loads(stable(home/f"{part}.json", delivery[part])) for part in ("private", "complete"))
    key = record["identity"]
    need(record["status"] == "COMPLETE" and record["summary"]["sha256"] == delivery["private"]
         and record["code"] == raw["code"] == SOURCE and digest(key) == record["run_id"] == rid
         and record["save"] == key["parent"] == entry["checkpoint"] and key["bank"] == digest(data)
         and record["step"] == entry["step"] == 49152 and key["experiment"] == "E2-baseline"
         and raw["protocol"] == key["protocol"] and raw["metadata"] == reg["manifest"]
         and key["seed"] == entry["seed"] == reg["seed"] and key["arm"] == "p4_fields-49152"
         and raw["entry"] == entry and set(raw["panels"]) == set(SPLITS)
         and raw["splits"] == {name: digest(bank) for name, bank in data.items()}, "Wrong parent")
    filename = ROOT.parent/"reader-transfer/paired/substeps/p4-49152.jsonl"
    rows = [json.loads(line) for line in stable(filename, entry["summary_sha256"]).splitlines()]
    history, = (r for r in rows if r["design"]["seed"] == entry["seed"])
    original = history["rows"][-1]
    need(original["model"] == entry["model"] and history["sha256"] == entry["checkpoint"]
         and history["design"]["order"] == entry["order"] and original["step"] == 49152,
         "Different historical reading")
    results = {}
    for name, bank in data.items():
        cell = raw["panels"][name]
        scores = score_tape(bank, cell["single"])
        reference = original["scores"][name]
        require_reference(scores, reference)
        measured, masks, _ = analyze(bank, cell["native"])
        need(measured == cell["summary"], "Bare-reader score mismatch")
        for family in ("omitted", "familiar"):
            historic = reference["native"]["cells"][family]
            points = measured["scores"][family]
            need(historic["membership"] == dict(n=points["n"], strict=points["strict"])
                 and historic["stages"][-1]["exact"] == points["original"], "Changed native answer")
        results[name] = dict(scores, native=by_order(masks))
    ba = results["fresh"]["supplied"]["BA"]
    need(ba["strict"] == entry["supplied"] and ba["shifted"] == entry["shift"] == 0,
         "BA anchor mismatch")
    cost = raw["cost"]
    need(cost["calls"] == sum(len(x)*240+4 for x in data.values()) and cost["edits"] == 0
         and cost["torch"] == entry["runtime"] and "P4" in cost["hardware"]
         and 0 < cost["peak"] <= cost["peak_reserved"]
         and all(isfinite(cost[k]) and cost[k] >= 0
                 for k in ("setup_s", "ingest_s", "replay_s", "edits_s"))
         and 0 < cost["replay_s"] <= 660, "Bad replay measurement")
    return dict(seed=entry["seed"], model=entry["model"], checkpoint=entry["checkpoint"],
                calls=cost["calls"], identity=rid, panels=results, cost=cost)


def summarize(root, delivery):
    entries = json.loads((ROOT/"parents.json").read_bytes())[18:]
    need(len(delivery) == 3, "All three sealed inputs required")
    lock = json.loads(stable(root.parent/"policy-lock-1.json",
                             "a924ad91e8100325f77949a077d04ab358e81a2dc96c70fb0f3c42c95793df20"))
    public = json.loads((ROOT/"controller.json").read_bytes())
    need(all(lock[k] == v for k, v in public.items()), "Controller roster drift")
    reg = lock["p4"]
    ids = [r["parent_replay"] for r in reg]
    need([v["seed"] for v in reg] == [7612, 7613, 7614] and len(entries) == len(set(ids)) == 3
         and set(delivery) == set(ids), "All three sealed inputs required")
    data = panels()
    readers = [verify(root, e, r, delivery[r["parent_replay"]], data)
               for e, r in zip(entries, reg, strict=True)]
    return dict(schema="sss.e2.anchors.v1", replay_code=SOURCE, readers=readers)


def render(report):
    lines = ["# E2 | What can the frozen readers do before learning a caller?", "",
             "We restored the three P4 field readers at 49,152 updates. Each has 30,451,712 "
             "parameters. Each practiced single reads for 12,288 updates and field selection for "
             "36,864. None received composition training. The historical [field results]"
             "(../../reader-transfer/paired/substeps/P4-49152.md) supply an independent check.", "",
             "## Single requests on fresh tables", "",
             "The value, destination and next-key columns count the correct symbol with a stop. "
             "On conflict groups, destination and next key differ. Both fields must be right "
             "across all five views for a strict success.", "",
             "| Seed | Value /1,152 | Destination /1,152 | Next key /1,152 | Both fields on conflicts | Strict conflicts |",
             "|---|---:|---:|---:|---:|---:|"]
    for row in report["readers"]:
        f = row["panels"]["fresh"]
        c = f["conflict"]
        counts = [row["seed"], *(f["primitive"][str(p)]["exact"] for p in FIELDS),
                  f'{c["both"]}/{c["n"]}', f'{c["strict"]}/{c["n"]}']
        lines.append("| "+" | ".join(map(str, counts))+" |")
    lines.extend(["", "## What changes when the caller supplies B followed by A?", "",
                  "Each column is out of 576 BA groups per seed and panel. The native reader "
                  "answers in one request. The supplied loop requests the next key and then the "
                  "value. It uses the emitted key. A strict path needs both stopped calls correct "
                  "in all six views. Shifting adds one to the emitted key modulo twelve. "
                  "The shifted column scores the original final answers only.", "",
                  "| Seed | Panel | Native originals | Native strict | Supplied final | Supplied strict paths | Shifted final |",
                  "|---|---|---:|---:|---:|---:|---:|"])
    for row in report["readers"]:
        for panel in ("validation", "fresh"):
            f = row["panels"][panel]
            a, b = f["native"]["BA"], f["supplied"]["BA"]
            counts = [row["seed"], panel, a["original"], a["strict"], b["final"], b["strict"], b["shifted"]]
            lines.append("| "+" | ".join(map(str, counts))+" |")
    lines.extend(["", "## Replay cost", "",
                  "Times are seconds on a Tesla P4. Ingest includes setup of the network and loading the sealed weights. "
                  "Replay includes the complete original evaluation. The supplied-loop scores are joins "
                  "of recorded free calls. Online timings and learned control are separate experiments.", "",
                  "| Seed | Free calls | Setup | Ingest | Replay | Allocated peak MiB | Reserved peak MiB |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
    for row in report["readers"]:
        c = row["cost"]
        counts = [row["seed"], c["calls"], *(f"{c[k]:.2f}" for k in ("setup_s", "ingest_s", "replay_s")),
                  *(f"{c[k]/2**20:.2f}" for k in ("peak", "peak_reserved"))]
        lines.append("| "+" | ".join(map(str, counts))+" |")
    lines.extend(["", "[All instruction counts and fingerprints](controls.json) · [Replay steps](../REPRODUCE.md)"])
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replays", type=Path)
    parser.add_argument("delivery", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    report = summarize(args.replays, json.loads(args.delivery.read_bytes()))
    page = render(report).encode()
    args.destination.mkdir(mode=0o700, exist_ok=False)
    put(args.destination/"controls.json", report)
    publish(args.destination/"README.md", page)


if __name__ == "__main__":
    main()
