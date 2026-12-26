"""Check scratch layout runs and reduce paired retention without releasing masks."""

import argparse
from dataclasses import asdict
import json
from math import isfinite
from pathlib import Path
from random import Random

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_layout import ARCH, COPY, SEEDS, STEPS, schedule
from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT, copy_group, panels
from .audit_structured_delayed import CONTROL, compact, read, require
from .structured_continuation import paired, present
from .structured_smoke import turnover

CONDITIONS = tuple(f"{a}_{t}" for a in ARCH for t in ("on", "off"))


def crossed(differences):
    """Resample whole paired seeds and whole families independently, retaining their crossing."""
    require(len(differences) == 3 and all(len(row) == 48 and set(row) <= {-1, 0, 1}
                                          for row in differences), "Missing layout pairs")
    rng = Random(7683)
    draws = []
    for _ in range(2000):
        seeds = rng.choices(range(3), k=3)
        families = rng.choices(range(48), k=48)
        draws.append(sum(differences[i][j] for i in seeds for j in families))
    draws.sort()
    return dict(delta=sum(map(sum, differences)), low=draws[49], high=draws[1949])


def effects(masks):
    result = {}
    for condition in CONDITIONS:
        pairs = [(masks[s, condition+"_fixed"], masks[s, condition+"_order"]) for s in SEEDS]
        changes = [turnover(a, b) for a, b in pairs]
        result[condition] = dict(changes=changes, **crossed([
            [y-x for x, y in zip(a, b, strict=True)] for a, b in pairs]))
    return result


def panels_and_orders():
    data = panels()
    for copy in (True, False):
        entries = [g["original"] for g in data["practice"]]
        val = data["validation"]
        if copy:
            entries = [copy_group(e)["original"] for e in entries]
            val = [copy_group(g["original"]) for g in val]
        practice = digest([asdict(e) for e in entries])
        validation = digest([{k: asdict(v) for k, v in g.items()} for g in val])
        for seed in SEEDS:
            rng = Random(seed)
            ids = [i for _ in range(1 if copy else 128) for i in rng.sample(range(768), 768)]
            yield (seed, copy), (practice, validation, digest(ids))


def reading(row, previous, copy, taught, changed):
    stages = row["stages"]
    require(len(stages) == 4 and stages[-1] == {k: row[k] for k in stages[-1]}, "Wrong final stage")
    for stage in stages:
        require(0 <= stage["groups"] <= stage["exact"] <= stage["stop"] <= 48
                and 0 <= stage["top_row"] <= 48 and 1 <= stage["unique"] <= 48
                and 0 <= stage["support_mass"] <= 1 and isfinite(stage["loss"]), "Invalid stage")
        names = {"needed", "ids"} if copy else set(RELEVANT+NUISANCE)
        require(set(stage["edits"]) == names, "Missing edits")
        for name, e in stage["edits"].items():
            bound = e["flips"] if name in RELEVANT else 48-e["flips"]
            require(0 <= bound <= 48 and 0 <= e["correct"] <= 48
                    and stage["groups"] <= e["both"] <= min(e["correct"], bound, stage["exact"])
                    and all(isfinite(v) for v in e.values()), "Impossible edit")
    require(row["taught"] is taught and 0 <= row["trace_groups"] <= row["trace"] <= 48
            and all(0 <= row[k] <= 768 for k in ("fit", "transformed"))
            and (changed or row["fit"] == row["transformed"]), "Invalid fit or supervision")
    require(0 < row["probe_s"] <= row["elapsed"] <= 1800 and row["peak"] > 0
            and row["train_s"]+row["prep_s"]+row["probe_s"] <= row["elapsed"], "Invalid timing")
    if previous:
        require(row["train_s"] > previous["train_s"] and row["prep_s"] >= previous["prep_s"]
                and row["elapsed"]-previous["elapsed"] >= row["train_s"]-previous["train_s"]+row["probe_s"]
                and len(row["practice"]) == 3 and all(isfinite(x) for x in row["practice"]), "Lost interval")
        for key in ("exact", "groups"):
            c = row[key+"_change"]
            require(c["retained"]+c["gained"] == row[key] and c["retained"]+c["lost"] == previous[key]
                    and min(c.values()) >= 0, "Changed transition")
    else:
        require(row["practice"] is None and row["train_s"] == row["prep_s"] == 0, "Not a fresh start")
    require(set(row["patches"]) == ({"closed", "uniform", "support"} | (set() if copy else {"wrong"})),
            "Missing forced read")
    for p in row["patches"].values():
        require(p["exact"] == row["exact"]+p["rescued"]-p["lost"] and 0 <= p["lost"] <= row["exact"]
                and 0 <= p["rescued"] <= 48-row["exact"], "Patch disagreement")
    c = row["controls"]
    require(set(c) == CONTROL and all(0 <= v["groups"] <= v["exact"] <= 48 for v in c.values())
            and row["wrong_flips"] == 48 and c["blind"]["unique"] == 1, "Invalid controls")
    return c["oracle"]["groups"] == 48 and max(c[k]["groups"] for k in
                                               ("constant", "dynamic_wrong", "blind", "permuted")) <= 2


def check(run, seed, cell, pins):
    copy = cell in COPY
    steps = (0, 32, 96) if copy else STEPS
    rows, proof, seal = run["rows"], run["restart"], run["receipt"]
    require((run["seed"], run["cell"], run["device"], run["parameters"]) == (seed, cell, "cuda", 30451712)
            and (run["practice"], run["validation"], run["order"]) == pins[seed, copy]
            and tuple(run["steps"]) == tuple(r["step"] for r in rows) == steps
            and run["train_tokens"] == steps[-1]*8*(8 if copy else 100), "Wrong schedule, panel or size")
    require((proof["split"], proof["step"]) == (1, 2) and proof["model"] != run["initial"] == rows[0]["model"]
            and seal["model"] == rows[-1]["model"] and seal["cursor"] == steps[-1]
            and 365000000 < seal["size"] < 400000000 and all(len(bytes.fromhex(v)) == 32 for v in
            [proof["model"], seal["sha256"], *(r["model"] for r in rows)]), "Invalid checkpoint")
    require(all(isfinite(t) and t > 0 for t in (run["setup_s"], run["restart_s"], seal["archive_s"],
                                                seal["prepare_s"], seal["write_s"])), "Invalid cost")
    checks = [reading(r, rows[i-1] if i else None, copy, "_on_" in cell, cell.endswith("_order"))
              for i, r in enumerate(rows)]
    return all(checks) and (not copy or rows[-1]["groups"] >= 44)


def classify(effect, pairs, controls):
    deltas = []
    for (fixed, order), c in zip(pairs, effect["changes"], strict=True):
        a, b = [r["rows"][-1]["groups_change"]["retained"] for r in (fixed, order)]
        require(c["retained"]+c["lost"] == a and c["retained"]+c["gained"] == b
                and min(c.values()) >= 0 and c["gained"]+a <= 48, "Wrong paired retention")
        deltas.append(b-a)
    require(len(deltas) == 3 and sum(deltas) == effect["delta"]
            and -144 <= effect["low"] <= effect["high"] <= 144, "Invalid estimate")
    fit = all(min(r["fit"], r["transformed"]) >= 730 for pair in pairs for run in pair for r in run["rows"][-2:])
    gain = min(deltas) > 0 and sum(deltas) >= 8 and effect["low"] > 0
    return dict(controls=controls, matched_fit=fit, deltas=deltas, gain=controls and fit and gain)


def audit(data):
    pins = dict(panels_and_orders())
    runs, valid = {}, {}
    for run, key in zip(data["runs"], schedule(), strict=True):
        valid[key] = check(run, *key, pins)
        runs[key] = run
    require(len({r["torch"] for r in runs.values()}) == 1, "Different runtime")
    starts = []
    for s in SEEDS:
        start, = {r["initial"] for (seed, _), r in runs.items() if seed == s}
        starts.append(start)
    require(len(set(starts)) == 3 and set(data["effects"]) == set(CONDITIONS), "Missing crossing")
    report = {}
    for name, effect in data["effects"].items():
        cells = [name+"_fixed", name+"_order"]
        controls = all(valid[s, c] for s in SEEDS for c in [*COPY, *cells])
        report[name] = classify(effect, [[runs[s, c] for c in cells] for s in SEEDS], controls)
    return report


def reduce_reading(row, previous):
    for field in ("correct", "groups"):
        present(row, field)
    item = compact(row, previous)
    for key in ("transformed", "prep_s", "probe_s"):
        item[key] = row[key]
    keys = ("exact", "groups", "unique", "stop", "top_row", "loss", "edits", "support_mass")
    item["stages"] = [{k: stage[k] for k in keys} for stage in row["stages"]]
    return item


def reduce_all(source):
    runs, masks = [], {}
    for seed, cell in schedule():
        name = f"{seed}-{cell}"
        path = source/"results"/f"{name}.jsonl"
        info, raw = read(path)
        receipt = json.loads(path.with_suffix(".receipt.json").read_bytes())
        pin, size, seconds = (source/f"{name}.archive").read_text().split()
        require(pin == receipt["sha256"] and int(size) == receipt["size"], "Unsealed endpoint")
        rows = []
        for i, row in enumerate(raw):
            rows.append(reduce_reading(row, raw[i-1] if i else None))
        runs.append(dict(info, rows=rows, receipt=dict(receipt, archive_s=float(seconds))))
        masks[seed, cell] = paired(*raw[-2:])
    return dict(runs=runs, effects=effects(masks))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    if a.source:
        data = reduce_all(a.source)
        audit(data)
        with a.path.open("x") as f:
            print(json.dumps(data, allow_nan=False, separators=(",", ":")), file=f)
    print(audit(json.loads(a.path.read_bytes())))
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
