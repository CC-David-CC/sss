"""Audit the frozen grouping comparison separately from learned allocation quality."""

import argparse
import json
from math import isfinite
from pathlib import Path

from sss.records import file_sha256
from .audit_structured_replication import require
from .reader_binding import references
from .reader_budget import INPUTS, change, check_score
from .reader_exchange import ROOT

PANEL = ["5a6d56c58df50d24e3de5bb920680bff72e40caabea6d1e067863cce21ed395c",
         "b88196aab6a0219d9e37074c75cb7202849ed33bc7b53c85fcfb9485d12136e4"]
COHERENT = ("bundle", "opposite", "random_table", "key", "relation", "request", "wrong", "best_bundle")
POLICIES = (*COHERENT, "local", "order", "false", "random", "best")
CONTROLS = ("request", "opposite", "random_table", "wrong")


def allocation(scores):
    require(set(scores) == {*POLICIES, "free", "same", "dual", "single"}, "Missing policy")
    for name in POLICIES:
        item = scores[name]
        r, swapped, slots = (item[k] for k in ("relation", "switched", "slots"))
        require(len(slots) == 4 and all(type(n) is int and n >= 0 for n in [r, swapped, *slots])
                and sum(slots) == 48 and swapped <= 4*(48-slots[0]) and r <= 384, "Invalid slot counts")
        if name in COHERENT:
            require(slots[0] == 48 and r % 8 == 0, "Split a bundle")
        if name == "order":
            require(swapped == 0 and r % 2 == 0, "Split an order pair")
        if name == "false":
            require(swapped == 192 and slots[1] == 48 and r % 8 == 0, "Bad false grouping")
        if name != "wrong":
            upper = "best_bundle" if name in COHERENT else "best"
            require(item["answers"] <= scores[upper]["answers"], "Exceeded hindsight")
        require(abs(item["answers"]-scores["single"]["answers"]) <= 384, "Exceeded rerun budget")
    require(scores["relation"]["relation"] == 384 and scores["key"]["relation"] == 0
            and all(scores[k]["relation"] == scores["bundle"]["relation"]
                    for k in ("opposite", "random_table", "wrong")), "Changed edit mix")


def decisions(scores, effects, controls):
    allocation(scores)
    require(set(effects) == set(scores)-{"bundle"}, "Incomplete comparisons")
    for name, effect in effects.items():
        require(set(effect) == {"answers", "groups"}, "Missing endpoint")
        for field, n in (("answers", 1536), ("groups", 96)):
            c = effect[field]
            left = scores["bundle"][field]
            change(c, left, scores[name][field])
            require(left+c["lost"] <= n and -n <= c["low"] <= c["high"] <= n, "Invalid turnover")
            if c["lost"] == c["gained"] == 0:
                require(c["low"] == c["high"] == 0, "Unchanged pairs have nonzero uncertainty")

    def beats(names, field, minimum):
        return all(effects[k][field]["delta"] >= minimum and effects[k][field]["low"] > 0 for k in names)

    eligible = controls and min(scores[k]["groups"] for k in ("free", "same", "dual")) >= 87
    coherent = beats(("local", "false"), "groups", 5) and effects["local"]["answers"]["low"] >= -32
    learned = beats(CONTROLS, "answers", 16) and effects["request"]["groups"]["delta"] >= 0
    room = scores["best_bundle"]["answers"]-scores["request"]["answers"]
    return dict(eligible=eligible, coordination=eligible and coherent, learned=eligible and learned,
                headroom=room, insufficient=room < 16)


def check(row, ref, prior):
    fields = ("cell", "mode", "seed", "endpoint", "model", "panel", "torch", "device", "batch")
    require(all(row[k] == ref[k] == prior[k] for k in fields), "Changed reader")
    require(row["inputs"] == dict(practice=INPUTS["practice"], validation=PANEL)
            and row["practice"] == prior["practice"], "Practice replay or panel mismatch")
    require(row["reruns"] == 384 and isfinite(row["max_deviation"]) and row["max_deviation"] >= 0,
            "Invalid execution")
    require(set(row["times"]) == {"location", "first", "decision", "extra"}, "Missing times")
    cost = [row[k] for k in ("prepare_s", "fit_s", "analysis_s")]+list(row["times"].values())
    require(min(cost) > 0 and sum(cost) <= row["probe_s"] <= row["total_s"] <= 3600, "Bad timing")
    loc = row["locations"]
    require(0 <= loc["complete"] <= 96 and 16*loc["complete"] <= loc["ordered"] <= 1440+loc["complete"]
            and loc["ordered"] <= loc["unordered"] <= 1536 and 0 <= loc["collisions"] <= 1536
            and all(loc["ordered"] <= loc[k] <= 1536 for k in ("current", "previous")), "Bad locations")
    scores = row["scores"]
    for item in scores.values():
        check_score(item)
        require(item["sources_correct"] == scores["free"]["sources_correct"]
                and 0 <= item["given_correct"] <= min(item["sources_correct"], item["answers"])
                and item["sources_correct"]+item["answers"]-item["given_correct"] <= 1536, "Source counts")
    require(all(scores["free"][k] == scores["same"][k] for k in ("groups", "answers", "stops", "edits")),
            "Recomputation changed answers")
    c = row["controls"]
    require(set(c) == {"scan", "blind", "own", "constant", "shifted", "diagonal"}
            and all(0 <= v <= 96 for v in c.values()), "Bad controls")
    ok = c["scan"] == 96 and max(c[k] for k in ("blind", "own", "constant", "shifted")) <= 4
    return decisions(scores, row["effects"], ok)


def audit(rows):
    path = ROOT/"budget1.json"
    require(file_sha256(path) == "3fe7b4cea6a8f6bc0763e451b48dd1941ad910e9fcec7fa402c060fd477244c2",
            "Changed practice reference")
    refs = [r for r in references() if r["cell"].startswith("packet")]
    prior = json.loads(path.read_bytes())
    require(len(rows) == len(refs) == 4, "Missing endpoint")
    return [check(*args) for args in zip(rows, refs, prior, strict=True)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    if a.source:
        runs = []
        for ref in references():
            if ref["cell"].startswith("packet"):
                path = a.source/"{seed}-{cell}-{mode}.json".format(**ref)
                require(path.stat().st_size <= 4_000_000, "Oversize result")
                runs.append(json.loads(path.read_bytes()))
        audit(runs)
        with a.path.open("x") as f:
            print(json.dumps(runs, allow_nan=False, separators=(",", ":")), file=f)
    rows = json.loads(a.path.read_bytes())
    for row, flags in zip(rows, audit(rows), strict=True):
        print(row["cell"], row["mode"], flags)
    print(file_sha256(a.path))


if __name__ == "__main__":
    main()
