"""Separate acquisition of familiar requests, BA transfer and lost single reads."""

from sss.suites.ascii_school.reader_substeps import SEEDS
from .reader_ba_diagnostic import locations
from .reader_substeps_field_summary import table
from .reader_substeps_trajectories import cohort, require, retained


def triggers(points):
    """Use original stopped answers, since edited familiar groups can include BA."""
    require(len(points) == 2, "Need two consecutive C boundaries")
    for practice, fresh in points:
        require(0 <= practice <= 2304 and 0 <= fresh <= 1728, "Count out of range")
    stalled = all(2*p < 2304 and 4*f < 1728 for p, f in points)
    acquired = all(20*p >= 19*2304 and 10*f >= 9*1728 for p, f in points)
    return stalled, acquired


def report(runs):
    require(tuple(runs) == SEEDS, "Incomplete comparison")
    gates, route, single, output = [], [], [], []
    for seed, blocks in runs.items():
        require([b["rows"][-1]["step"] for b in blocks] == [12288, 24576, 36864, 49152]
                and all((b["design"]["seed"], b["design"]["arch"], b["design"]["schedule"])
                        == (seed, "packet", "staged") for b in blocks), "Wrong trajectory")
        points = []
        for b in blocks:
            step = b["rows"][-1]["step"]
            scores = b["rows"][-1]["scores"]
            panel = scores["fresh"]
            v = panel["fields"]["26"]
            key = panel["reuse"]["30"]["free"]["omitted"]
            single.append((seed, step, v["block4"]["right"], v["stages"][-1]["exact"],
                           v["membership"]["strict"], key["first"], key["both"], key["membership"]["strict"]))
            if step <= 24576:
                continue
            points.append(tuple(scores[p]["native"]["cells"]["familiar"]["stages"][-1]["exact"]
                                for p in ("practice", "fresh")))
            for name in ("familiar", "omitted"):
                cell = panel["native"]["cells"][name]
                a, h = (locations(cell, k) for k in ("native", "helper"))
                q = cell["stages"][-1]
                route.append((seed, step, name, a["first"], a["second"], a["both"], a["exact_both"],
                              a["first_only"], a["exact_first_only"], h["first"], h["second"]))
                output.append((seed, step, name, q["stop"], q["exact"], q["strict"], q["edits"]["key"]["both"],
                               q["edits"]["order"]["both"], q["edits"]["order"]["flips"],
                               q["common"]["distinct"], q["common"]["most_common"]))
        stall, ready = triggers(points)
        gates.append((seed, *points[0], *points[1], stall, ready, retained(scores, "omitted")))
    return dict(gates=table("Seed|Practice 1|Fresh 1|Practice 2|Fresh 2|Stall|Acquired|BA retained gate", gates),
                route=table("Seed|Step|Programs|Row 1|Row 2|Both|Exact there|First only|Exact there|Trace 1|Trace 2", route),
                output=table("Seed|Step|Programs|Stop|Exact|Strict|Key pair|Order pair|Order flips|Distinct|Mode", output),
                single=table("Seed|Step|V row|V exact|V strict|First key|Both calls|Path strict", single))


if __name__ == "__main__":
    print("\n\n".join(report(cohort("packet", "staged")).values()))
