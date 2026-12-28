"""Check aggregate-only results of the eight-reading late switch replay."""

import argparse
import json
from math import isfinite
from pathlib import Path
import re

from sss.suites.ascii_school.reader_key_rank import beats_controls, require
from sss.suites.ascii_school.reader_switch_early import (
    ARMS, OFFSETS, PLAN, SPLITS, START, SUBSET, endpoints,
)
from .reader_compose import check_score
from .reader_key_verify import EDITS, EVENTS, PROGRAMS, counts, fields, verify as verify_key

N = 96
ROOT = Path("docs/residual/reader-transfer/paired/substeps")


def response(r, symbol, n=N):
    require(r["exact"] <= r[symbol] <= r["in_range"] and r["exact"] <= r["stop"]
            and r[symbol]-r["exact"] <= n-r["stop"], "Inconsistent symbol and stop")


def operation(item, split, name, n=N):
    # The early replay uses eight table pairs. The output swap uses all 48.
    populations = {96: {"validation": (4, 10, 84), "fresh": (9, 9, 87)},
                   576: {"validation": (52, 53, 527), "fresh": (53, 38, 536)}}
    require(n in populations, "Unknown table count")
    population = populations[n][split]
    fields(item, ("identity", "self", "value"))
    counts(item, ("identity",), n)
    require(item["identity"] == population[name == "B"],
            "Wrong shortcut population")
    value, key = item["value"], item["self"]
    fields(value, ("symbol", "exact", "stop", "in_range", "row"))
    counts(value, value, n)
    response(value, "symbol", n)
    numbers = ("n", "row", "key_ties", "type_ties", "fixed", "shifted", "shifted_stopped")
    fields(key, (*numbers, "identity_margin", "type_margin", "conflict", "full", "keys",
                 "beats_symbol", "beats_stopped"))
    counts(key, numbers, n)
    require(key["n"] == n and key["fixed"] == n//12 and all(
        type(key[k]) in (float, int) and isfinite(key[k]) for k in ("identity_margin", "type_margin")),
        "Wrong key census")
    c = key["conflict"]
    fields(c, ("n", "full", "keys"))
    require(c["n"] == population[2], "Wrong conflicts")
    for mode in ("full", "keys"):
        r, h = key[mode], c[mode]
        fields(r, ("correct", "stop", "in_range", "exact"))
        counts(r, r, n)
        response(r, "correct", n)
        fields(h, ("key", "destination"))
        counts(h, h, c["n"])
        require(sum(h.values()) <= min(c["n"], r["stop"], r["in_range"])
                and 0 <= r["exact"]-h["key"] <= n-c["n"], "Wrong conflict counts")
    full, chosen = key["full"], key["keys"]
    # All legal free responses must have exactly the same restricted symbol and stop.
    require(chosen["in_range"] == n and
            0 <= chosen["exact"]-full["exact"] <= chosen["correct"]-full["correct"] <= n-full["in_range"]
            and abs(chosen["stop"]-full["stop"]) <= n-full["in_range"]
            and key["shifted_stopped"] <= key["shifted"]
            and key["shifted_stopped"]+chosen["exact"] <= chosen["stop"]
            and key["beats_symbol"] is beats_controls(n, chosen["correct"], key["shifted"])
            and key["beats_stopped"] is beats_controls(n, chosen["exact"], key["shifted_stopped"]),
            "Inconsistent key restriction")


def arm(r, prior, n=N):
    numbers = ("n", "first", "valid", "both", "exact", "stop", "strict", "path_strict", "final_only")
    fields(r, (*numbers, "common", "edits") + (("change",) if prior is not None else ()))
    counts(r, numbers, n)
    fields(r["common"], ("families", "complete", "constant", "total", "exact", "distinct",
                         "most_common", "relevant", "nuisance"))
    counts(r["common"], ("families", "complete", "constant"), n)
    counts(r["common"], ("total", "exact", "distinct", "most_common"), 6*n)
    fields(r["edits"], EDITS)
    check_score(r, n, False)
    require(r["n"] == n and r["stop"] <= r["valid"] and r["both"]+r["final_only"] == r["exact"]
            and r["path_strict"] <= r["strict"] and r["path_strict"] <= r["both"] <= r["first"]
            and r["first"]+r["final_only"] <= r["valid"], "Bad caller counts")
    for e in r["edits"].values():
        fields(e, ("flips", "both", "path_both", "accepted", "accepted_flips"))
        counts(e, e, n)
        require(r["path_strict"] <= e["path_both"] <= min(r["both"], e["both"])
                and e["both"] <= e["accepted"] <= r["valid"]
                and e["accepted_flips"] <= min(e["accepted"], e["flips"]), "Bad edited caller")
    if prior is not None:
        fields(r["change"], EVENTS)
        for label, field in EVENTS.items():
            t = r["change"][label]
            fields(t, ("kept", "lost", "gained"))
            counts(t, t, n)
            require(t["kept"]+t["lost"] == prior[field] and t["kept"]+t["gained"] == r[field]
                    and sum(t.values()) <= n, "Unmatched transition")


def panel(scores, split, previous, n=N):
    fields(scores, ("operations", "programs"))
    ops, paths = scores["operations"], scores["programs"]
    fields(ops, ("A", "B"))
    fields(paths, PROGRAMS)
    for name, item in ops.items():
        operation(item, split, name, n)
    for name, item in paths.items():
        fields(item, ("arms", "joint"))
        a, h = item["arms"], item["joint"]
        fields(a, ARMS)
        for mode, r in a.items():
            prior = None if previous is None else previous["programs"][name]["arms"][mode]
            arm(r, prior, n)
        first, second = (ops[k] for k in name)
        key = first["self"]
        for mode, single in (("value", first["value"]), ("self_full", key["full"]), ("self_keys", key["keys"])):
            r = a[mode]
            require(r["first"] == single["exact"] and
                    single["in_range"]+single["stop"]-n <= r["valid"] <= min(single["in_range"], single["stop"]),
                    "Wrong first response")
        require(a["true"]["first"] == a["swap"]["valid"] == n and a["swap"]["first"] == 0
                and a["true"]["both"] == second["value"]["exact"]
                and a["toggled"]["first"] == key["shifted_stopped"]
                and a["toggled"]["valid"] == a["self_keys"]["valid"]
                and all(0 <= r["first"]-r["both"] <= n-a["true"]["both"] and
                        r["both"] <= a["true"]["both"] and r["path_strict"] <= a["true"]["path_strict"]
                        for r in a.values()), "Wrong true or shifted path")
        require(isinstance(h, list) and len(h) == 16 and sum(h) == n
                and all(type(v) is int and v >= 0 for v in h), "Invalid joint census")

        def hits(mask):
            return sum(v for i, v in enumerate(h) if i & mask == mask)
        require(hits(8) == key["row"] and hits(4) == key["keys"]["correct"]
                and hits(2) == key["keys"]["stop"] and hits(6) == key["keys"]["exact"]
                and hits(7) == a["self_keys"]["both"] and hits(3) == a["self_keys"]["exact"],
                "Wrong joint path")


def verify(report, parent, child):
    fields(report, ("plan", "seed", "start", "parent", "child", "subset", "panels", "order",
                    "restart", "timing", "elapsed", "peak", "rows"))
    cfg, rows = child["design"], report["rows"]
    require(report["plan"] == PLAN and report["subset"] == SUBSET and report["start"] == START
            and report["parent"] == parent["sha256"] == cfg["parent"] and report["child"] == child["sha256"]
            and all(report[k] == cfg[k] for k in ("seed", "panels", "order", "restart"))
            and len(rows) == len(OFFSETS) and rows[0]["model"] == parent["rows"][-1]["model"]
            and rows[-1]["model"] == child["rows"][-1]["model"], "Changed endpoint or design")
    timing = report["timing"]
    fields(timing, ("setup", "restore", "boundary", "split", "training", "extra", "final", "verify"))
    require(all(type(t) in (int, float) and isfinite(t) and t > 0 for t in timing.values())
            and sum(timing.values()) <= report["elapsed"] <= 1800 and type(report["peak"]) is int
            and report["peak"] > 0 and timing["training"] == rows[-1]["train_s"]
            and timing["extra"] == sum(r["probe_s"] for r in rows), "Unbound times")
    previous, train = {}, 0.
    for offset, row in zip(OFFSETS, rows, strict=True):
        fields(row, ("step", "offset", "model", "scores", "probe_s", "train_s"))
        require(row["offset"] == offset and row["step"] == START+offset
                and re.fullmatch("[a-f0-9]{64}", row["model"])
                and (row["train_s"] > train if offset else row["train_s"] == 0.)
                and row["probe_s"] > 0, "Wrong reading")
        fields(row["scores"], SPLITS)
        for split in SPLITS:
            panel(row["scores"][split], split, previous.get(split))
        previous, train = row["scores"], row["train_s"]
    return report


def check_prefix(row, source, replay):
    """Compare endpoint counts only. The short probe does not export memberships."""
    masks = replay["private_masks"]
    fields(masks, SPLITS)
    frozen = verify_key(replay["report"], source, masks)
    require(row["model"] == frozen["model"] and row["step"] == frozen["step"],
            "Different frozen endpoint")
    checked = 0
    # Each program preserves table order and the twelve starts within each table.
    for split in SPLITS:
        for name in PROGRAMS:
            arms = row["scores"][split]["programs"][name]["arms"]
            for mode in ARMS:
                for event, field in EVENTS.items():
                    hits = masks[split][name][mode][event]
                    require(sum(hits[:N]) == arms[mode][field],
                            f"Endpoint prefix mismatch for {split} {name} {mode} {event}")
                    checked += 1
    return checked


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--key-replays", type=Path, nargs=2, metavar=("PARENT", "CHILD"),
                        help="Verify first-eight table counts against two private frozen replays")
    args = parser.parse_args()
    result = json.loads(args.report.read_bytes())
    before, after, _ = endpoints(ROOT, result["seed"])
    verify(result, before, after)
    if args.key_replays:
        checked = sum(check_prefix(result["rows"][i], source, json.loads(path.read_bytes()))
                      for i, source, path in zip((0, -1), (before, after), args.key_replays, strict=True))
        print("Frozen endpoint counts", checked)
    print("Verified", result["seed"], len(result["rows"]), result["child"])
