"""Paired, aggregate-only reporting for the two grouped AdamW correction rules."""

import argparse
from functools import lru_cache
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.reader_averaging_study import (
    METHODS, PARENTS, PARENT_STEP, READINGS, SCHEMA, SEEDS, STEPS, WIDTH,
    evaluation_names, learning_rate, treatment,
)
from sss.suites.ascii_school.reader_substeps import panels
from .reader_averaging_chart import progress
from .reader_context_depth_report import hash_ok
from .reader_context_report import check, finite

ROOT = Path(__file__).resolve().parents[2]/"docs/residual/reader-transfer/paired/substeps"
COUNTS = {"practice": 64, "validation": 48, "fresh": 48}
TYPES = {"26": 24, "29": 24, "30": 24, "familiar": 36, "omitted": 12}
TOP = "design parameters agreement split setup_s proof_s resumes rows seals max_rss_KiB last_invocation_s"
PLAN = "schema method seed mini readings parent parent_model parent_design start panels rename enrollment torch cuda device"
ROW = "offset step train_s eval_s pins metrics peak_allocated_B peak_reserved_B"
STEP = "first_lr last_lr answer_loss gradient_norm clipped"


def valid_counts(row, names, n):
    return set(row) == set(names.split()) and all(type(x) is int and 0 <= x <= n for x in row.values())


def paired(change, before, after, n):
    check(valid_counts(change, "kept gained lost neither", n) and sum(change.values()) == n
          and change["kept"]+change["lost"] == before and change["kept"]+change["gained"] == after,
          "Inconsistent transitions")


def metric(data, n, named, prior):
    check(type(data['n']) is int and set(data) == {"n", "symbol_nll", "count", "transition" if prior else "source"}
          and data["n"] == n and finite(data["symbol_nll"]), "Wrong panel")
    now = data["count"]
    keys = "exact strict order key"+(" renamed" if named else "")
    check(valid_counts(now, keys, n) and now["strict"] <= min(now["key"], now["order"])
          and all(x <= now["exact"] for x in now.values()), "Invalid hit counts")
    if prior:
        check(set(data["transition"]) == set(now), "Missing retention")
        for k, val in now.items():
            paired(data["transition"][k], prior["count"][k], val, n)
    else:
        src = data["source"]
        check(set(src) == {"exact", "strict", "transition"}
              and 0 <= src["strict"] <= src["exact"] <= n, "Wrong parent count")
        paired(src["transition"], src["strict"], now["strict"], n)


def pins(data, method, initial=False):
    histories = data["histories"]
    check(set(data) == {"model", "rng", "histories"}
          and len(histories) == (3 if method == "mean_delta" else 1)
          and (not initial or len(set(histories)) == 1)
          and isinstance(histories, list)
          and all(hash_ok(v) for v in (data["model"], data["rng"], *histories)), "Missing state")


@lru_cache(maxsize=3)
def expected(seed):
    parent = json.loads((ROOT/f"fields-{seed}-packet-staged.json").read_text())
    sha, model, size = PARENTS[seed]
    end = parent["rows"][-1]
    check(parent["archive"]["sha256"] == parent["sha256"] == sha
          and parent["archive"]["size"] == size and end["step"] == PARENT_STEP
          and end["model"] == model, "Parent receipt mismatch")
    names = digest({key: digest(evaluation_names(key, n)) for key, n in COUNTS.items()})
    return digest(parent["design"]), treatment(seed)[1], digest(panels()), names


@lru_cache(maxsize=3)
def origins(seed):
    data = json.loads((ROOT/f"fields-{seed}-packet-staged.json").read_text())
    scores = data["rows"][-1]["scores"]
    source = {}
    for panel, cells in scores.items():
        for name in TYPES:
            bank = cells["fields"] if name.isdigit() else cells["native"]["cells"]
            score = bank[name]["stages"][-1]
            source[panel+"/"+name] = (score["exact"], score["strict"])
    return source


def validate(record):
    cfg, rows = record["design"], record["rows"]
    check(set(record) == set(TOP.split()) and set(cfg) == set(PLAN.split())
          and cfg["schema"] == SCHEMA and cfg["mini"] is False, "Unexpected schema or fixture")
    seed, method = cfg["seed"], cfg["method"]
    check(type(seed) is int and seed in SEEDS and method in METHODS and record["parameters"] == 30451712
          and (cfg["parent"], cfg["parent_model"]) == PARENTS[seed][:2]
          and (cfg["parent_design"], cfg["enrollment"], cfg["panels"], cfg["rename"]) == expected(seed)
          and cfg["readings"] == list(READINGS) and cfg["start"] == PARENT_STEP and hash_ok(cfg["rename"])
          and (cfg["device"], cfg["torch"], cfg["cuda"])
          == ("NVIDIA GeForce RTX 3070", "2.7.1+cu118", "11.8"), "Unregistered parent or cohort")
    check(all(finite(record[k]) and record[k] > 0 for k in
              ("setup_s", "proof_s", "max_rss_KiB", "last_invocation_s"))
          and finite(record["agreement"]) and record["agreement"] <= 2.e-7, "Invalid costs or agreement")
    pins(record["split"], method)
    check(len(rows) == len(READINGS) and len(record["seals"]) == len(rows)-1, "Incomplete readings")
    previous = None
    for index, (r, boundary) in enumerate(zip(rows, READINGS, strict=True)):
        check(set(r) == set((ROW+(" "+STEP if index else "")).split())
              and r["offset"] == boundary and r["step"] == PARENT_STEP+boundary
              and type(r["peak_allocated_B"]) is type(r["peak_reserved_B"]) is int
              and 0 < r["peak_allocated_B"] <= r["peak_reserved_B"]
              and finite(r["train_s"]) and finite(r["eval_s"]), "Clock or columns")
        pins(r["pins"], method, not index)
        if previous is None:
            check(r["train_s"] == 0 and r["eval_s"] > 0 and r["pins"]["model"] == cfg["parent_model"],
                  "Wrong initialization")
        else:
            gap = boundary-previous["offset"]
            check(r["train_s"] > previous["train_s"] and r["eval_s"] > previous["eval_s"]
                  and r["first_lr"] == learning_rate(previous["offset"])
                  and r["last_lr"] == learning_rate(boundary-1)
                  and len(r["gradient_norm"]) == len(r["clipped"]) == 3
                  and all(finite(n) for n in [r["answer_loss"], *r["gradient_norm"]])
                  and all(type(n) is int and 0 <= n <= gap for n in r["clipped"]), "Wrong update logs")
            seal = record["seals"][index-1]
            check(set(seal) == {"offset", "sha256", "bytes", "model", "save_s"} and
                  seal["offset"] == boundary and seal["model"] == r["pins"]["model"] and
                  hash_ok(seal["sha256"]) and finite(seal["save_s"])
                  and seal["bytes"] >= 30451712*4*(1+2*len(r["pins"]["histories"])),
                  "Unsealed restart")
        check(set(r["metrics"]) == {k+"/"+t for k in COUNTS for t in TYPES}, "Incomplete population")
        for key, fields in r["metrics"].items():
            panel, name = key.split("/")
            if not previous:
                saved = fields["source"]
                check(valid_counts({k: saved[k] for k in ("exact", "strict")}, "exact strict",
                                   COUNTS[panel]*TYPES[name]) and
                      (saved["exact"], saved["strict"]) == origins(seed)[key], "Source scores differ")
            metric(fields, COUNTS[panel]*TYPES[name], name in ("familiar", "omitted"),
                   previous["metrics"][key] if previous else None)
        previous = r
    resumed = [e["offset"] for e in record["resumes"]]
    check(resumed == sorted(set(resumed)) and all(set(e) == {"offset", "setup_s"}
          and e["offset"] in READINGS[1:-1] and finite(e["setup_s"]) for e in record["resumes"]),
          "Wrong resume step")
    return seed, method


def compare(records):
    cells = {}
    for item in records:
        seed, method = validate(item)
        check((seed, method) not in cells, "Duplicate run")
        cells[seed, method] = item
    check(cells, "No results")
    for seed in SEEDS:
        if all((seed, name) in cells for name in METHODS):
            a, b = [cells[seed, name] for name in METHODS]
            left, right = a["design"], b["design"]
            x, y = a["rows"][0], b["rows"][0]
            check(dict(left, method=METHODS[1]) == right and x["metrics"] == y["metrics"]
                  and x["pins"]["rng"] == y["pins"]["rng"]
                  and x["pins"]["histories"]*3 == y["pins"]["histories"], "Unmatched forks")
    return cells



def endpoint(record, key, metric="strict"):
    return record["rows"][-1]["metrics"]["fresh/"+key]["transition"][metric]["kept"]


def new_retained(record, name):
    """Bounds from two marginal counts. No item flags leave the private checkpoints."""
    start = record["rows"][0]["metrics"]["fresh/"+name]
    before = start["count"]["strict"]
    kept = endpoint(record, name)
    return max(0, kept-before), min(kept, start["n"]-before)


def efficiency(cells):
    lines = ["## How much new learning per training second?", "",
             "Count strict fresh groups missed before training on this device and "
             "solved at both final readings. For each panel, B groups passed at "
             "entry and K passed at both readings out of N. Their overlap is "
             "unknown from these totals. The new count lies between max(0, K − B) "
             "and min(K, N − B). A single value means both limits coincide. "
             "The limits describe possible counts. They do not quantify sampling uncertainty.", "",
             "Each rate divides the new count by all 2,304 updates’ training "
             "seconds, including synchronization in training. Evaluation, proof and "
             "saving are excluded. Timing on a shared desktop can vary. Independent "
             "timing replications would be needed for "
             "a speed ranking.", "",
             "|Seed|Rule|Program|N|Entry|Kept|New|Train s|New/s|",
             "|---:|---|---|---:|---:|---:|---:|---:|---:|"]
    for (seed, method), run in sorted(cells.items()):
        seconds = run["rows"][-1]["train_s"]
        for name, program in (("familiar", "Familiar"), ("omitted", "BA")):
            start = run["rows"][0]["metrics"]["fresh/"+name]
            lo, hi = new_retained(run, name)
            raw = str(lo) if lo == hi else f"{lo}–{hi}"
            rate = f"{lo/seconds:.4f}" if lo == hi else f"{lo/seconds:.4f}–{hi/seconds:.4f}"
            lines.append(f'|{seed}|{method}|{program}|{start["n"]}|{start["count"]["strict"]}|'
                         f'{endpoint(run, name)}|{raw}|{seconds:.2f}|{rate}|')
    return lines


def transfer(cells):
    lines = ["## What happens to the skills learned before the fork?", "",
             "This breakdown was added after the first 576-update reading. It changes "
             "no training or decisions. A cell shows originals / strict groups out "
             "of 1,152 on fresh tables. Strict requires all five views. Value asks "
             "for a payload, ID asks for the destination, and next key asks for the "
             "payload expressed as a lookup key. Gains and losses track strict value "
             "groups since the preceding reading on the same device.", "",
             "|Seed|Rule|Updates|Value|ID|Next key|Value gained|Value lost|",
             "|---:|---|---:|---:|---:|---:|---:|---:|"]
    for (seed, method), record in sorted(cells.items()):
        for row in record["rows"]:
            fields = [row["metrics"]["fresh/"+k] for k in ("26", "29", "30")]
            values = [f'{m["count"]["exact"]} / {m["count"]["strict"]}' for m in fields]
            transition = fields[0].get("transition", {}).get("strict")
            changes = f'{transition["gained"]}|{transition["lost"]}' if transition else "—|—"
            lines.append(f'|{seed}|{method}|{row["offset"]}|'+
                         "|".join(values)+f"|{changes}|")
    lines += ["", "## Do both answers survive the edit?", "",
              "Each entry counts original requests answered correctly with a stop "
              "at the last reading. Order, key and rename require a correct response "
              "to both original and edited versions. A key change requires a different "
              "answer. An order change keeps the target fixed. Renaming consistently "
              "changes the alphabet of the whole table and question. The rename probe "
              "is additional to the original six-view test. These columns overlap.", "",
              "|Seed|Rule|Program|N|Original|Order|Key|Rename|All six|",
              "|---:|---|---|---:|---:|---:|---:|---:|---:|"]
    for (seed, method), record in sorted(cells.items()):
        metrics = record["rows"][-1]["metrics"]
        for name, program in (("familiar", "Familiar"), ("omitted", "BA")):
            panel = metrics["fresh/"+name]
            counts = [panel["count"][k] for k in ("exact", "order", "key", "renamed", "strict")]
            lines.append(f'|{seed}|{method}|{program}|{panel["n"]}|'+
                         "|".join(map(str, counts))+"|")
    return lines


def report(cells):
    out = ["# Which corrections survive a change of view?", "",
           "[Design and replay](../AVERAGING-STUDY.md) · [Original proposal](../../../UPDATE-AVERAGING.md)", "",
           f"{len(cells)} of six 30,451,712-parameter forks. Each child starts at step "
           "24,576 and processes 55,296 presentations in 2,304 updates. Each seed is "
           "one independent parent. Three synchronized replicas form one update.", "",
           "![Practice, fresh answers and strict BA retention by update rule](progress.svg)", "",
           "Mean update in the plot is mean delta in the tables. It averages three separate "
           "AdamW changes. Mean gradient averages three clipped gradients before one AdamW step.", "",
           "## Primary comparison", "",
           "Count BA groups solved under all six views at **both** 1,728 and 2,304 new "
           "updates on fresh tables, out of 576. BA never enters practice. Difference "
           "equals mean-delta count minus mean-gradient count. Compare only complete pairs. "
           "These exploratory results cannot establish equivalence.", "",
           "|Parent|Mean gradient|Mean delta|Difference|", "|---:|---:|---:|---:|"]
    for seed in SEEDS:
        values = [endpoint(cells[seed, m], "omitted") if (seed, m) in cells else None for m in METHODS]
        delta = "Pending" if None in values else f"{values[1]-values[0]:+d}"
        out.append(f"|{seed}|"+ "".join(f"{n if n is not None else 'Pending'}|" for n in values)+delta+"|")
    out += ["", "## What was retained?", "",
            "Each entry counts successes at both final readings. Single, destination ID and "
            "next key require five views per question out of 1,152. Familiar originals "
            "and six-view groups are out of 1,728. A familiar group can contain a BA "
            "edit. The two BA columns use the same 576 requests as above. Named requires "
            "both the original answer and a separately renamed equivalent. All require a stop.", "",
            "|Seed|Rule|Single|ID|Next key|Familiar original|Familiar group|BA original|BA named|",
            "|---:|---|"+"---:|"*7]
    for (seed, method), cell in sorted(cells.items()):
        values = [endpoint(cell, k) for k in ("26", "29", "30")]
        values += [endpoint(cell, "familiar", "exact"), endpoint(cell, "familiar"),
                   endpoint(cell, "omitted", "exact"), endpoint(cell, "omitted", "renamed")]
        out.append(f'|{seed}|[{method}]({seed}-{method}.json)|'+"".join(f"{v}|" for v in values))
    out += ["", *efficiency(cells)]
    out += ["", "## Development trajectory", "",
            "Familiar originals count 2,304 practice and 1,728 fresh questions. "
            "BA original and BA group count 576 fresh questions. New and lost describe "
            "changes since the previous reading on the full BA group. NLL measures "
            "mean negative log probability in nats of the correct first BA symbol.", "",
            "|Seed|Rule|New steps|Practice|Fresh|BA original|BA group|New|Lost|NLL|Train s|Eval s|",
            "|---:|---|"+"---:|"*10]
    for (seed, method), run in sorted(cells.items()):
        for row in run["rows"]:
            data = row["metrics"]
            task = data["fresh/omitted"]
            changes = task.get("transition", {}).get("strict")
            gain = f'{changes["gained"]}|{changes["lost"]}' if changes else "—|—"
            out.append(f'|{seed}|{method}|{row["offset"]}|{data["practice/familiar"]["count"]["exact"]}|'
                       f'{data["fresh/familiar"]["count"]["exact"]}|{task["count"]["exact"]}|'
                       f'{task["count"]["strict"]}|{gain}|{task["symbol_nll"]:.4f}|'
                       f'{row["train_s"]:.2f}|{row["eval_s"]:.2f}|')
    out += ["", *transfer(cells)]
    out += ["", "## Device transfer and costs", "",
            "Old and new use the same saved weights, before any new updates. Changes count "
            "fresh strict groups gained or lost when replaying on the new runtime. "
            "Hosts differ in both hardware and software.", "",
            "|Parent|Rule|Skill|Old exact|New exact|Old strict|New strict|Gained|Lost|",
            "|---:|---|---|"+"---:|"*6]
    for (seed, method), run in sorted(cells.items()):
        for name in TYPES:
            now = run["rows"][0]["metrics"]["fresh/"+name]
            old = now["source"]
            out.append(f'|{seed}|{method}|{name}|{old["exact"]}|{now["count"]["exact"]}|'
                       f'{old["strict"]}|{now["count"]["strict"]}|{old["transition"]["gained"]}|'
                       f'{old["transition"]["lost"]}|')
    out += ["", "Training speed uses 24 presentations per update. Clipped counts each view "
            "separately across 6,912 gradient norms. Setup includes input construction. "
            "Proof includes the same-view and exact restart checks. Save includes local "
            "readbacks. Peak measures allocated device memory at sampled boundaries. "
            "Archive time is excluded.", "",
            "|Seed|Rule|Presentations/s|Clipped|Setup s|Proof s|Saves s|Peak MiB|Final file MiB|",
            "|---:|---|"+"---:|"*7]
    for (seed, method), run in sorted(cells.items()):
        speed = STEPS*WIDTH*3/run["rows"][-1]["train_s"]
        clips = sum(sum(r["clipped"]) for r in run["rows"][1:])
        peak = max(r["peak_allocated_B"] for r in run["rows"])/2**20
        saved = sum(r["save_s"] for r in run["seals"])
        out.append(f'|{seed}|{method}|{speed:.1f}|{clips}|{run["setup_s"]:.1f}|{run["proof_s"]:.1f}|'
                   f'{saved:.1f}|{peak:.1f}|{run["seals"][-1]["bytes"]/2**20:.1f}|')
    out += ["", "See each linked record for verification digests, runtime versions, "
            "separate clipping counts, validation scores and remaining transitions.", ""]
    return "\n".join(out)


def render(folder, verify=True):
    rows = []
    for path in sorted(folder.glob("*.json")):
        data = json.loads(path.read_text())
        cfg = data["design"]
        check(path.name == f'{cfg["seed"]}-{cfg["method"]}.json', "Changed run identity")
        rows.append(data)
    cells = compare(rows)
    files = {"README.md": report(cells), "progress.svg": progress(cells)}
    for name, body in files.items():
        dest = folder/name
        if verify:
            check(dest.read_text() == body, f"Published report disagrees with {name}")
        else:
            with dest.open("x") as f:
                f.write(body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    render(args.folder, args.check)
