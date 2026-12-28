"""Recover the number of usable stopped symbols from the public single-read census."""

import argparse
import csv
from io import StringIO
import json
import sys

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.ledger import stable
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, PROGRAMS, Request
from sss.suites.ascii_school.reader_substeps import SEEDS, panels
from sss.suites.ascii_school.reader_substeps_field_switch import END, FORKS, PINS, STRIDE
from sss.suites.ascii_school.structured_teaching import PAYLOAD
from .learned.anchors import ROOT as LEARNED, require_reference
from .learned.slot_live_tables import check as check_live
from .reader_substeps import SIZES, require
from .reader_substeps_field_switch import load as switch_history
from .reader_substeps_fields import ROOT
from .reader_substeps_long import load as field_history


def partition(n, hits, valid, stopped):
    """One original goes in exactly one category. No type inference after a bad stop."""
    require(all(type(x) is int for x in (n, hits, valid, stopped))
            and n > 0 and 0 <= hits <= valid <= stopped <= n, "Inconsistent stopped counts")
    return dict(correct=hits, wrong_id=valid-hits, outside=stopped-valid, no_stop=n-stopped)


def unique_first(familiar, omitted, n):
    """AA, AB, BB versus BA. The common first call is repeated once per successor."""
    require(type(n) is int and n > 0 and n % 2 == 0
            and tuple(PROGRAMS) == ((0, 0), (0, 1), (1, 0), (1, 1))
            and OMIT == (1, 0), "Expected complete AA, AB, BA, BB first reads")
    require(type(familiar) is type(omitted) is int
            and 0 <= omitted <= n//2 and 0 <= familiar <= 3*n//2
            and 0 <= familiar-omitted <= n and (familiar-omitted) % 2 == 0,
            "Inconsistent shared first reads")
    b = omitted
    a = (familiar-b)//2
    return a, b


def emission(panel, prompt, n):
    """Use only original first calls. Do not pool edits or count a second answer as a key."""
    require(prompt in ("26", "30"), "Destinations are not next keys")
    field = panel["fields"][prompt]
    final = field["stages"][-1]
    paths = panel["reuse"][prompt]["free"]
    require(set(paths) == {"familiar", "omitted"}
            and field["membership"]["n"] == n
            and paths["familiar"]["membership"]["n"] == 3*n//2
            and paths["omitted"]["membership"]["n"] == n//2, "Changed denominators")

    def split(metric):
        return unique_first(*(paths[k][metric] for k in ("familiar", "omitted")), n)

    good, legal = split("first"), split("valid")
    require(all(a <= b for a, b in zip(good, legal)) and sum(good) == final["exact"],
            "First calls disagree with standalone prompt")
    row = field["block4"]
    require(all(type(row[k]) is int for k in ("right", "right_exact", "missed_exact"))
            and 0 <= row["right_exact"] <= row["right"] <= n
            and 0 <= row["missed_exact"] <= n-row["right"]
            and row["right_exact"]+row["missed_exact"] == sum(good), "Inconsistent row selection")
    ba = paths["omitted"]
    require(0 <= ba["membership"]["strict"] <= ba["both"] <= good[1] <= legal[1],
            "Incorrect path credit")
    return dict(n=n, row_first=row["right"], stopped=final["stop"], legal=sum(legal),
                **partition(n, final["exact"], sum(legal), final["stop"]),
                a_legal=legal[0], b_legal=legal[1], a_correct=good[0], b_correct=good[1],
                ba_both=ba["both"], ba_strict=ba["membership"]["strict"])


def destinations(table):
    """Check the BA composition and enumerate the exact A calls when B is correct."""
    keys = []
    for start in KEYS:
        bridge = Request(table, start, (1,)).answer()-PAYLOAD
        require(bridge in KEYS and
                Request(table, bridge, (0,)).answer() == Request(table, start, OMIT).answer(),
                "Wrong second lookup")
        keys.append(bridge)
    require(tuple(sorted(keys)) == KEYS, "Repeated or missing second key")
    return keys


def component_counts(n, first, second, both):
    """Both counts real complete paths on original BA. Second is A on the correct key."""
    require(all(type(x) is int for x in (n, first, second, both))
            and n > 0 and 0 <= both <= min(first, second)
            and first+second-both <= n, "Impossible BA intersection")
    return dict(ba_starts=n, a_at_true_key=second, b_only=first-both,
                a_only=second-both, neither=n-first-second+both)


def calls(panel, n):
    """Count each component on the same original, including the unvisited correct A call."""
    value = emission(panel, "26", n)
    for prompt, row in (("26", value), ("30", emission(panel, "30", n))):
        pieces = component_counts(n//2, row["b_correct"], value["a_correct"], row["ba_both"])
        require(pieces["b_only"] == panel["reuse"][prompt]["free"]["omitted"]["lost_after_first"],
                "Inconsistent loss after B")
        yield prompt, {**row, **pieces}


def match_parent(parent, registered, anchor, learned):
    """Link the supervised caller and the update branch by checkpoint AND weight identities."""
    cfg, end = parent["design"], parent["rows"][-1]
    seed = cfg["seed"]
    require(cfg["schedule"] == registered["schedule"] == "p4_fields"
            and registered["seed"] == anchor["seed"] == seed
            and end["step"] == registered["step"] == 49152
            and cfg["parameters"] == registered["parameters"] == 30451712
            and cfg["torch"] == registered["runtime"]
            and all(cfg[k] == registered[k] for k in ("initial", "panels", "order"))
            and registered["source"] == "p4-49152.jsonl"
            and registered["summary_sha256"] == file_sha256(ROOT/registered["source"])
            and parent["sha256"] == parent["archive"]["sha256"] == PINS[49152][seed]
            == registered["checkpoint"] == anchor["checkpoint"]
            and end["model"] == registered["model"] == anchor["model"], "Different field parent")
    require(set(end["scores"]) == set(anchor["panels"]) == set(SIZES), "Different panels")
    for name, scores in end["scores"].items():
        require_reference(anchor["panels"][name], scores)
        if name == "practice":
            continue
        log = learned[f"{seed}/{name}"]
        comp = log["comparison"]["BA"]
        require(log["seed"] == seed and log["config"]["reader"] == end["model"]
                and log["config"]["panel"] == name
                and comp["n"] == SIZES[name]//2
                and comp["supplied_single"] == anchor["panels"][name]["supplied"]["BA"]["strict"]
                and comp["taught"] == log["retention"]["unchanged"]["BA"]["strict"]["kept"],
                "Different caller or panel")


def references():
    registry = json.loads(stable(LEARNED/"parents.json",
        "af64d63c451618b8767d34cea22fc89b46bee0bee7f0d5fc7c380494358e9590"))[18:21]
    anchors = json.loads(stable(LEARNED/"E2-READERS/controls.json",
        "1df72ee7b129033673babd84fcfd240b9cc6972a84c6c34e6a04c8b9e15a70ab"))["readers"]
    live = json.loads(stable(LEARNED/"E2-SLOT-LIVE/scores.json",
        "c5a920cd6457454a2971827418f817ad134c61efa947307ac09400a4a763ef11"))
    check_live(live)
    return {s: (m, a, live["grid"]) for s, m, a in zip(SEEDS, registry, anchors, strict=True)}


def series():
    data = panels()
    signature = digest(data)
    for name, pairs in data.items():
        require(len(pairs)*len(KEYS)*2 == SIZES[name], "Different table count")
        for table, _ in pairs:
            destinations(table)
    refs = references()
    for fork in FORKS:
        parents, branches = field_history(fork), switch_history(fork, END)
        for seed in SEEDS:
            parent = parents[seed][-1]
            if fork == 49152:
                match_parent(parent, *refs[seed])
            previous = None
            for step, run in zip(range(fork, END+1, STRIDE), (parent, *branches[seed]), strict=True):
                row = run["rows"][-1]
                require(row["step"] == step and run["design"]["seed"] == seed
                        and run["design"]["panels"] == signature, "Changed reading")
                if previous is not None:
                    require(run["design"]["parent"] == previous
                            and run["design"]["field_parent"] == parent["sha256"], "Different update branch")
                previous = run["sha256"]
                for split, n in SIZES.items():
                    for prompt, result in calls(row["scores"][split], n):
                        yield dict(fork=fork, seed=seed, step=step, panel=split, prompt=prompt, **result)


def render(rows):
    records = list(rows)
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=tuple(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare to the published CSV")
    args = parser.parse_args()
    table = render(series()).encode("ascii")
    if args.check:
        require((ROOT/"key-emission.csv").read_bytes() == table, "Changed key comparison")
    else:
        sys.stdout.buffer.write(table)


if __name__ == "__main__":
    main()
