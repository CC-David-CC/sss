"""Make paired aggregate curves for the one-million-example memory studies."""

import argparse
import csv
from io import StringIO
import json
from pathlib import Path

from .memory_plot import COLORS, MODES, STEPS


GRID = STEPS + (16384, 24576, 32768, 49152, 65536, 81920, 98304, 114688, 125000)
MILESTONES = {1250, 12500, 125000}
PANELS = ("atomic", "wording", "schema", "composition", "combined")
HEADER = (
    "reader,format,step,examples,tokens,labels,positions,train_s,practice,fresh,hidden,"
    "port_trios,wording,aliases,new_ops,combined,ops_first,ops_all_calls,ops_given_results,"
    "fresh_live,wording_live,aliases_live,new_ops_live,combined_live,new_ops_answers,"
    "new_ops_invalid,new_ops_premature,new_ops_calls"
).split(",")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def export(packet, sequence):
    """Only named aggregate counts and training cost leave the local reports."""
    stream = StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(HEADER)
    previous_design = previous_costs = None
    for arch, report in zip(COLORS, (packet, sequence), strict=True):
        d = dict(report["design"])
        require(d.pop("arch") == arch and d["mode"] in MODES, "Wrong reader or format")
        require((d["parameters"], d["batch"], d["seed"], d["repeat"]) == (30482944, 8, 7701, False),
                "Unexpected study")
        require(previous_design is None or previous_design == d, "Unmatched design")
        previous_design = d
        rows = report["rows"]
        require(tuple(r["step"] for r in rows) == GRID == tuple(d["grid"]), "Incomplete grid")
        costs = []
        for r in rows:
            s = r["scores"]
            for name in (*PANELS, "practice", "blind"):
                require(s[name]["n"] == (32 if name in ("composition", "combined") else 128),
                        "Changed panel size")
            require(s["port_edits"]["n"] == 8 and s["composition"]["requests"] == 32,
                    "Changed control size")
            c = s["composition"]
            step = r["step"]
            require(step*8 == r["examples"] == r["unique"], "Wrong exposure")
            cost = [r[k] for k in ("tokens", "labels", "positions")]
            costs.append(cost)
            require(("live" in r) == (step in MILESTONES), "Wrong live evaluation schedule")
            if "live" in r:
                live = r["live"]
                for name in PANELS:
                    a = live[name]
                    require(0 <= a["exact"] <= a["correct"] <= a["stopped"] <= a["n"]
                            and a["n"] == s[name]["n"], "Invalid live count")
                extra = [live[name]["exact"] for name in PANELS]
                extra += [live["composition"][k] for k in ("correct", "invalid", "premature", "queries")]
            else:
                extra = [""]*9
            out.writerow([arch, d["mode"], step, r["examples"], *cost, round(r["train_s"], 3),
                          s["practice"]["exact"], s["atomic"]["exact"], s["blind"]["exact"],
                          s["port_edits"]["all_three"], *[s[k]["exact"] for k in PANELS[1:]],
                          c["first"], c["actions"], c["given_results"], *extra])
        require(previous_costs is None or previous_costs == costs, "Unmatched exposure")
        previous_costs = costs
    return stream.getvalue()


def validate(text, earlier):
    """Require the same prefix as the 100k table and all three live milestones."""
    import math

    table = csv.DictReader(StringIO(text))
    require(table.fieldnames == HEADER, "Wrong columns")
    rows = list(table)
    require(len(rows) == 2*len(GRID), "Incomplete pair")
    mode = rows[0]["format"]
    require(mode in MODES, "Unknown format")
    prefix = [r for r in csv.DictReader(StringIO(earlier)) if r["format"] == mode]
    require(len(prefix) == 2*len(STEPS) and
            [r for r in rows if int(r["step"]) <= STEPS[-1]] == prefix, "Changed history")
    book = {}
    for r in rows:
        key = r["reader"], int(r["step"])
        arch, step = key
        require(None not in r and None not in r.values() and key not in book and
                arch in COLORS and step in GRID and r["format"] == mode, "Invalid point")
        require(int(r["examples"]) == step*8 and
                0 <= int(r["labels"]) <= int(r["tokens"]) <= int(r["positions"]),
                "Invalid count")
        require(math.isfinite(float(r["train_s"])) and float(r["train_s"]) >= 0, "Invalid time")
        for k, bound in zip(HEADER[8:19], (128, 128, 128, 8, 128, 128, 32, 32, 32, 32, 32), strict=True):
            require(0 <= int(r[k]) <= bound, "Invalid prefix score")
        require(int(r["new_ops"]) <= int(r["ops_all_calls"]) <= int(r["ops_first"]) and
                int(r["new_ops"]) <= int(r["ops_given_results"]), "Impossible prefix path")
        if step in MILESTONES:
            for k, bound in zip(HEADER[19:], (128, 128, 128, 32, 32, 32, 32, 32, 96), strict=True):
                require(0 <= int(r[k]) <= bound, "Invalid live count")
            require(int(r["new_ops_live"]) <= int(r["new_ops_answers"])
                    and int(r["new_ops_live"]) + max(int(r["new_ops_invalid"]),
                                                     int(r["new_ops_premature"])) <= 32,
                    "Impossible live path")
        else:
            require(not any(r[k] for k in HEADER[19:]), "Invented live reading")
        book[key] = r
    for step in GRID:
        a, b = [book[k, step] for k in COLORS]
        require(all(a[k] == b[k] for k in HEADER[3:7]), "Unequal exposure")
    return book


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path, help="Local packet reader run.json")
    parser.add_argument("sequence", type=Path, help="Local sequential reader run.json")
    args = parser.parse_args()
    earlier = Path(__file__).resolve().parents[2]/"docs/residual/episodic-memory/through100k.csv"
    text = export(json.loads(args.packet.read_bytes()), json.loads(args.sequence.read_bytes()))
    validate(text, earlier.read_text())
    print(text, end="")


if __name__ == "__main__":
    main()
