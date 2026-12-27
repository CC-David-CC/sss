"""Join stopped E2 outcomes to exact reversed-program answers on the same original keys."""

import argparse
from itertools import product
import json
from pathlib import Path

from sss.suites.ascii_school.learned.curriculum import SEEDS
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import put, regular, sha, stable
from sss.suites.ascii_school.reader_compose import KEYS, functions
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP
from .instructions import validated_bank
from .online import load_panel, PANELS, READ, ROOT
from .shift_reference import right_shift


# Only the original, already published E2 cohort can enter this join.
PARENTS = "af64d63c451618b8767d34cea22fc89b46bee0bee7f0d5fc7c380494358e9590"
BANKS = "d0dac4d66ca41fbee0599b61407c18fe7b244bde8cb464982626429dd8003f68"
POLICIES = "b79196dc89ddde232d53fc33eb0214d0e4137740372b14c52f460d9d3da17d75"


def _overlap(left, right):
    need(len(left) == len(right) and left, "Incomplete matched set")
    return dict(both=sum(a and b for a, b in zip(left, right)),
                left_only=sum(a and not b for a, b in zip(left, right)),
                right_only=sum(b and not a for a, b in zip(left, right)),
                neither=sum(not a and not b for a, b in zip(left, right)))


def match(episodes, plain, shifted):
    """Pair every table-key, even if its two correct endpoints happen to coincide."""
    ids = [(t, k, p, p) for t in range(len(episodes)) for p in ("AA", "AB", "BA", "BB") for k in KEYS]
    data = [plain, shifted]
    need(plain["ids"] == shifted["ids"] and plain["intervention"] == "unchanged"
         and shifted["intervention"] == "shift", "Unpaired intervention")
    for row in data:
        need(not row["assisted"] and list(row.members) == ids and len(row.endings) == 6*len(ids),
             "Missing or mismatched table-key")
    refs, hits, correct_symbols = [[], []], [[], []], [0, 0]
    tables, changed = [set(), set()], 0
    panel = []
    for ((rows, _),) in episodes:
        panel.append((functions(rows), right_shift(rows, (1, 0))))
    for i, gid in enumerate(ids):
        t, k, order, _ = gid
        if order != "BA":
            continue
        (a, b), offsets = panel[t]
        target = (1, PAYLOAD+a[b[k]], STOP)
        changed += plain.endings[6*i] != shifted.endings[6*i]
        for delta, row in enumerate(data):
            reverse = (1, PAYLOAD+b[(a[k]+delta) % len(KEYS)], STOP)
            observed = row.endings[6*i]
            ref, hit = offsets[k] == delta, observed == target
            need(ref == (reverse == target) and hit is row.members[gid]["endpoint"],
                 "Stopped answer mismatch")
            refs[delta].append(ref)
            hits[delta].append(hit)
            correct_symbols[delta] += observed == reverse
            if ref != hit:
                tables[delta].add(t)
    out = dict(n=len(hits[0]), tables=len(episodes), changed_ending=changed,
               exact_turnover=_overlap(*refs), observed_turnover=_overlap(*hits))
    for delta, label in enumerate(("plain", "shifted")):
        need(sum(hits[delta]) == data[delta]["scores"]["BA"]["endpoint"], "Wrong hit count")
        out[label] = dict(exact_vs_observed=_overlap(refs[delta], hits[delta]),
                          same_ending=correct_symbols[delta], tables_with_hit_mismatch=len(tables[delta]))
    return out


def indexed(records):
    expected = set(product(SEEDS, PANELS, READ))
    by_key = {}
    seen = set()
    for row in records:
        need(set(row) == {"seed", "panel", "step", "id", "sha256"}, "Wrong manifest columns")
        label = row["seed"], row["panel"], row["step"]
        need(label in expected and label not in by_key and sha(row["id"]) and sha(row["sha256"])
             and row["id"] not in seen, "Wrong or repeated comparison")
        by_key[label] = row
        seen.add(row["id"])
    need(set(by_key) == expected, "Require all 12 development readings")
    return by_key


def collect(root, records):
    entries = indexed(records)
    need(root.is_dir() and root.resolve() == root, "Require direct absolute path to sealed root")
    stable(ROOT/"banks.json", BANKS)
    parents = {p["seed"]: p for p in json.loads(stable(ROOT/"parents.json", PARENTS))
               if p["schedule"] == "p4_fields" and p["step"] == 49152}
    policies = json.loads(stable(ROOT/"E2-POLICIES/scores.json", POLICIES))["runs"]
    results = []
    for (seed, name, step), entry in sorted(entries.items()):
        home = root/entry["id"]
        marker = home/"complete.json"
        need(home.resolve() == home and regular(marker)[2] < 16384, "Invalid completion record")
        ref = json.loads(marker.read_bytes())["summary"]
        need(ref == dict(file="private.json", sha256=entry["sha256"])
             and regular(home/"private.json")[2] < 8*1024*1024, "Wrong data pin")
        rows, costs = load_panel([home], parents[seed], name, policies)
        tag = ("binary", step, "learned", 2)
        need(set(rows) == {tag} and set(costs) == {entry["id"]}
             and costs[entry["id"]]["receipt"] == entry["sha256"], "Wrong online cohort")
        score = rows[tag]
        result = match(validated_bank(name, True), score["plain"], score["shifted"])
        need(result["n"] == 576 and result["tables"] == 48, "Incomplete panel")
        results.append(dict(seed=seed, panel=name, step=step, **result))
    return dict(design="E2-shift-match-v1", policies=POLICIES, banks=BANKS, rows=results)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("manifest", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    print(put(args.destination, collect(args.root, json.loads(args.manifest.read_bytes()))))


if __name__ == "__main__":
    main()
