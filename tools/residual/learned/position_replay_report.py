"""Verify the public aggregates for the E2 reader replay and render its tables."""

import csv
from io import StringIO
import json
from itertools import product
from math import isfinite

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import stable
from .position_report import FOLDER as EARLIER, MODES, ORDERS, SEEDS, STEPS, load as decisions


FOLDER = EARLIER.parent/"E2-POSITION-REPLAY"
PLAN = "ff609d41ca24bcf53c61c46384cf7d5a5a3016f5ec91d3a5fd955e2f7425fc65"
READERS = "1df72ee7b129033673babd84fcfd240b9cc6972a84c6c34e6a04c8b9e15a70ab"
ONLINE = "641eb859f1f04a5a46b6280d740218478a646c93464cd751e113e8f62c57fbca"
POLICIES = "b79196dc89ddde232d53fc33eb0214d0e4137740372b14c52f460d9d3da17d75"
PINS = {
    7612: "b835b41b99ce06fea53855300b696f735d6ed0e7c67c2bacdf54626eb05f5941",
    7613: "1e53772bc11ea705641c883493124064573ad7f56aa43df945d2641cf9328dae",
    7614: "b44b2d40e9f412513db1061846e2aeb34cf5b6a5d663eaf8ae51b1a030de9cdf",
}
PANELS = ("validation", "fresh")
SETTINGS = (*MODES, "both_shift")
NOT_BA = ("AA", "AB", "BB")
METRICS = ("original", "endpoint", "strict", "in_family")
N = 48*12


def count(k, n=N):
    return type(k) is int and 0 <= k <= n


def movement(d, old, new, *, paired=False):
    kept = d["retained" if paired else "kept"]
    need(all(count(v) for v in (kept, d["lost"], d["gained"], d["neither"]))
         and kept+d["lost"] == old and kept+d["gained"] == new
         and old+d["gained"]+d["neither"] == N, "Broken pairing")
    if paired:
        delta = d["delta"]
        lo, hi = delta["interval"]
        need(delta["tables"] == 48 and delta["n"] == N and delta["numerator"] == new-old
             and delta["mean"] == (new-old)/N and -1 <= lo <= hi <= 1, "Bad table interval")


def audit_view(r, supplied, benchmark=None):
    need(r["requests"] == N*4*6 and count(r["differences"], r["requests"])
         and count(r["lookups"], r["requests"]*2) and r["lookups"] >= r["requests"], "Invalid request or call count")
    need(isfinite(r["elapsed_s"]) and 0 <= r["execution_s"] <= r["elapsed_s"],
         "Invalid timing")
    need(set(r["orders"]) == set(ORDERS), "Wrong order set")
    for c in r["orders"].values():
        need(set(c) == {*METRICS, "first", "groups"} and all(count(n) for n in c.values())
             and c["groups"] == N and c["strict"] <= c["in_family"] <= c["original"]
             <= min(c["endpoint"], c["first"]), "Invalid order counts")
    if not r["differences"]:
        need(r["orders"] == supplied["orders"] and r["lookups"] == supplied["lookups"],
             "Reported identical traces have different outcomes")
    if benchmark is not None:
        need(benchmark["costs"]["calls"] == r["lookups"], "Different online call count")
        for q, keys in (("all", ORDERS), ("familiar", NOT_BA), ("BA", ("BA",))):
            scores = benchmark["counts"][q]
            for k in (*METRICS, "first", "groups"):
                value = scores.get("survived_1" if k == "first" else k, 0)
                need(value == sum(r["orders"][x][k] for x in keys), "Mismatch with online result")


def audit_panel(seed, key, data, online):
    expected = online[f"{seed}/{key}"]
    ref = data["supplied"]
    need(data["panel"] == key and ref["differences"] == 0, "Wrong development panel")
    audit_view(ref, ref, expected["supplied"]["binary"]["plain"])
    total = ref["lookups"]
    rows = data["checkpoints"]
    need(set(rows) == {str(t) for t in STEPS}, "Need two checkpoints")
    for step in map(str, STEPS):
        need(set(rows[step]) == set(SETTINGS), "Missing condition")
        native = rows[step]["native"]["orders"]
        for mode, view in rows[step].items():
            check = expected["controller"]["binary"]["panels"][step]["plain"] if mode == "native" else None
            audit_view(view, ref, check)
            total += view["lookups"]
            need(set(view["from_native"]) == set(ORDERS), "Missing native pairs")
            for order in ORDERS:
                movement(view["from_native"][order], native[order]["original"],
                         view["orders"][order]["original"])
            if mode == "native":
                need(all(v["lost"] == v["gained"] == 0 for v in view["from_native"].values()),
                     "Different native identities")
            if mode == "both":
                need(set(view["ba_change"]) == {"original", "strict"}, "Missing paired effect")
                for k, pair in view["ba_change"].items():
                    movement(pair, native["BA"][k], view["orders"]["BA"][k], paired=True)
                need(pairing(view["ba_change"]["original"]) == view["from_native"]["BA"],
                     "Inconsistent BA contrasts")
    need(total == data["lookups"] and isfinite(data["elapsed_s"]) and
         data["elapsed_s"] >= ref["elapsed_s"]+sum(x["elapsed_s"] for row in rows.values() for x in row.values()),
         "Missing evaluation cost")
    need(set(data["retention"]) == set(SETTINGS), "Missing checkpoint pairs")
    for mode, paired in data["retention"].items():
        need(set(paired) == set(ORDERS), "Wrong retention labels")
        for order, entry in paired.items():
            need(set(entry) == set(METRICS), "Wrong retention metrics")
            for k in METRICS:
                movement(entry[k], *(rows[str(s)][mode]["orders"][order][k] for s in STEPS))


def pairing(pair):
    return dict(kept=pair["retained"], gained=pair["gained"], lost=pair["lost"], neither=pair["neither"])


def load(folder=FOLDER):
    stable(folder/"PLAN.md", PLAN)
    readers = json.loads(stable(EARLIER.parent/"E2-READERS/controls.json", READERS))
    online = json.loads(stable(EARLIER.parent/"E2-ONLINE/scores.json", ONLINE))
    records = json.loads(stable(EARLIER.parent/"E2-POLICIES/scores.json", POLICIES))["runs"]
    cells = {}
    for seed in SEEDS:
        data = json.loads(stable(folder/f"{seed}.json", PINS[seed]))
        reader, = [r for r in readers["readers"] if r["seed"] == seed]
        models = records[f"{seed}-binary"]["models"]
        need(data["seed"] == seed and data["design"] == "position-replay-v1"
             and data["reader"] == reader["model"] and data["plan"] == PLAN and data["online"] == ONLINE
             and data["policies"] == {str(j): models[str(j)]["model"] for j in STEPS}, "Different source")
        need(set(data["panels"]) == set(PANELS), "Wrong panel set")
        for name in PANELS:
            panel = data["panels"][name]
            audit_panel(seed, name, panel, online)
            cells[seed, name] = panel
    return cells


def cases(cells):
    for seed in SEEDS:
        for panel in PANELS:
            data = cells[seed, panel]
            for step in STEPS:
                for mode in SETTINGS:
                    yield seed, panel, step, mode, data["checkpoints"][str(step)][mode]


def table(rows):
    f = StringIO()
    out = csv.writer(f, lineterminator="\n")
    out.writerows(rows)
    return f.getvalue().encode()


def artifacts(cells):
    need(set(cells) == set(product(SEEDS, PANELS)), "Expected six replays")
    choices = decisions()
    scores = [["reader", "panel", "step", "setting", "program", "groups", "first", *METRICS]]
    runs = [["reader", "panel", "step", "setting", "requests", "lookups", "trace_differences",
             "execution_s", "elapsed_s"]]
    changes = [["reader", "panel", "setting", "program", "metric", "kept", "gained", "lost", "neither"]]
    paired = [["reader", "panel", "step", "metric", "retained", "gained", "lost", "neither",
               "delta_groups", "mean", "lo", "hi"]]
    prediction = [["reader", "panel", "step", "correct_actions_BA", "perfect_reader_paths",
                   "actual_paths", "all_orders_actions_correct", "mismatched_traces"]]

    def add(seed, panel, step, mode, row):
        key = [seed, panel, step, mode]
        runs.append(key+[row[k] for k in ("requests", "lookups", "differences", "execution_s", "elapsed_s")])
        for order in ORDERS:
            scores.append(key+[order]+[row["orders"][order][m] for m in scores[0][5:]])

    for seed, panel in product(SEEDS, PANELS):
        data = cells[seed, panel]
        add(seed, panel, "", "supplied", data["supplied"])
        for mode in SETTINGS:
            for order in ORDERS:
                for k in METRICS:
                    row = data["retention"][mode][order][k]
                    changes.append([seed, panel, mode, order, k]+[row[m] for m in changes[0][5:]])
    for seed, panel, step, mode, row in cases(cells):
        add(seed, panel, step, mode, row)
        if mode == "both":
            actions = choices[seed, step][mode]["orders"]
            ok = actions["BA"]["both"]
            prediction.append([seed, panel, step, ok, ok*48, row["orders"]["BA"]["original"],
                               int(all(x["both"] == 12 for x in actions.values())), row["differences"]])
            for name in ("original", "strict"):
                x = row["ba_change"][name]
                d = x["delta"]
                paired.append([seed, panel, step, name]+[x[k] for k in paired[0][4:8]]+
                              [d["numerator"], d["mean"], *d["interval"]])
    return {name+".csv": table(rows) for name, rows in (
        ("outcomes", scores), ("calls", runs), ("changes", changes), ("effects", paired),
        ("predictions", prediction))}


def main():
    import argparse
    from sss.suites.ascii_school.learned.ledger import publish
    from .position_replay_chart import chart
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    records = load()
    files = {**artifacts(records), "paths.svg": chart(records)}
    for name, raw in files.items():
        path = FOLDER/name
        if args.write:
            publish(path, raw)
        need(path.read_bytes() == raw, "Different "+name)
    print("Verified", len(records), "panels,", sum(r["lookups"] for r in records.values()), "recorded calls")


if __name__ == "__main__":
    main()
