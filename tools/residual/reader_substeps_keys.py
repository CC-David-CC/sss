"""Audit block-six source restrictions against the recorded native histories."""

import json
from math import isfinite

from .reader_compose import check_score
from .reader_substeps_field_summary import table
from .reader_substeps_trajectories import ROOT, SEEDS, cohort, locations, require

PAIRS = (("native", "correct"), ("native", "swapped"), ("swapped", "correct"))
EDITS = ("key", "first", "second", "order", "alternative")


def transitions(arms, changes, n):
    require(set(changes) == {a+"_to_"+b for a, b in PAIRS}, "Missing contrast")
    for a, b in PAIRS:
        pair = changes[a+"_to_"+b]
        for kind in ("exact", "strict"):
            p = pair[kind]
            require(set(p) == {"kept", "lost", "gained"} and all(type(x) is int and x >= 0 for x in p.values())
                    and sum(p.values()) <= n and arms[a][kind] == p["kept"]+p["lost"]
                    and arms[b][kind] == p["kept"]+p["gained"], "Unmatched transition")
        require(pair["strict"]["kept"] <= pair["exact"]["kept"], "Strict overlap exceeds exact")
    for kind in ("exact", "strict"):
        # All three pairwise intersections must admit a joint set of n requests.
        ab, ac, bc = [changes[a+"_to_"+b][kind]["kept"] for a, b in PAIRS]
        a, b, c = [arms[k][kind] for k in ("native", "correct", "swapped")]
        require(max(0, ab+ac-a, ab+bc-b, ac+bc-c) <= min(ab, ac, bc, n-a-b-c+ab+ac+bc),
                "Incompatible overlaps")


def verify(data, run):
    r = run["rows"][-1]
    cfg = run["design"]
    require((cfg["arch"], cfg["schedule"], cfg["seed"], r["step"]) == ("packet", "staged", data["seed"], 49152)
            and (data["checkpoint"], data["model"], data["step"]) == (run["sha256"], r["model"], r["step"])
            and data["tables"] == 48 and len(bytes.fromhex(data["replay"])) == 32
            and all(isfinite(data[k]) and data[k] > 0 for k in ("replay_s", "diagnostic_s")),
            "Different reader or replay")
    ref = r["scores"]["fresh"]["native"]["cells"]
    require(set(data["cells"]) == {"familiar", "omitted"}, "Incomplete programs")
    for name, n in (("familiar", 1728), ("omitted", 576)):
        cell = data["cells"][name]
        arms = cell["arms"]
        require(set(arms) == {"native", "sham", "correct", "swapped"} and arms["native"] == arms["sham"],
                "Bad sham")
        original = ref[name]
        a = locations(original, "native")
        q = original["stages"][-1]
        native = arms["native"]
        require(all(native[k] == q[k] for k in ("exact", "strict", "common", "stop", "margin"))
                and all(native["edits"][e][k] == q["edits"][e][k] for e in EDITS for k in ("both", "flips"))
                and a["second"] == native["second"]
                and a["exact_both"] <= native["exact_there"] <= a["exact_both"]+a["second_only"],
                "Native mismatch")
        require(arms["correct"]["source"] == n and arms["swapped"]["source"] == 0, "Invalid key swap")
        for arm in arms.values():
            check_score(arm, n, False)
            require(arm["n"] == n and arm["first"] == a["first"] and isfinite(arm["margin"])
                    and 0 <= arm["followed_swap"] <= arm["stop"]-arm["exact"]
                    and 0 <= arm["exact_there"] <= arm["second"] <= arm["source"] <= n
                    and 0 <= arm["exact"]-arm["exact_there"] <= n-arm["second"], "Invalid decomposition")
        transitions(arms, cell["changes"], n)
    return data

def report(data):
    require(tuple(data) == SEEDS, "Missing paired seeds")
    routes, contrasts, edits, timing = [], [], [], []
    for seed, result in data.items():
        timing.append((seed, f'{result["replay_s"]:.2f}', f'{result["diagnostic_s"]:.2f}'))
        for family, scores in result["cells"].items():
            for mode, arm in scores["arms"].items():
                if mode == "sham":
                    continue
                routes.append((seed, family, mode, arm["first"], arm["source"], arm["second"],
                               arm["exact_there"], arm["exact"], arm["followed_swap"], arm["stop"],
                               arm["strict"], f'{arm["margin"]:.2f}'))
                edits.append((seed, family, mode, *(arm["edits"][e][k] for e in EDITS for k in ("both", "flips"))))
            for a, b in PAIRS:
                delta = scores["changes"][a+"_to_"+b]
                contrasts.append((seed, family, a, b, *(delta[k][m] for k in ("exact", "strict")
                                                         for m in ("kept", "lost", "gained"))))
    return dict(routes=table("Seed|Programs|Mode|Row 1|Source|Row 2|Exact there|Exact|Swap answer|Stop|Strict|Margin", routes),
                changes=table("Seed|Programs|From|To|Kept|Lost|Gained|Strict kept|Lost|Gained", contrasts),
                edits=table("Seed|Programs|Mode|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips", edits),
                timing=table("Seed|Load and replay|Diagnostic", timing))


def load():
    verified = {}
    for seed, runs in cohort("packet", "staged").items():
        blob = (ROOT/f"key-access-{seed}.json").read_bytes()
        require(not any(s in blob for s in (b'"groups"', b'"outputs"', b'/home/', b'/mnt/')), "Private data")
        verified[seed] = verify(json.loads(blob), runs[-1])
    return verified


if __name__ == "__main__":
    print("\n\n".join(report(load()).values()))
