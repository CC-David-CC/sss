"""Exact on-device comparison of two frozen 7614 controllers, validation only."""

from argparse import ArgumentParser
import json
from pathlib import Path
from time import monotonic

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import key, stable
from ..dnpa_probe import identity
from .bridge import allocated, stream_options
from .controller import Census
from .evaluate import evaluate, require_equal
from .online import Live, census
from .position_replay import SETTINGS, one
from .position_replay_run import FOLDER, PLAN, ONLINE, READERS, _controllers
from .replay import checked_index
from .tapes import anchor, historical


SEED = 7614
SPLIT = "validation"
STEPS = (9216, 12288)
DESIGN = "ceffd5ba52ada5519b4cf769833edf7c76366a61caa1f9cdb8dcf9cddd7f0ce9"
OFFLINE = "b44b2d40e9f412513db1061846e2aeb34cf5b6a5d663eaf8ae51b1a030de9cdf"
BUNDLES = {
    "reference": (("native", "both"), ("supplied", 0)),
    "partial": (("first", "second"), ("reverse", 9216)),
    "contrast": (("equal", "both_shift"), ("reverse", 12288)),
}


def tasks(bundle):
    need(bundle in BUNDLES, "Unknown allocation")
    modes, fifth = BUNDLES[bundle]
    return [(mode, step) for mode in modes for step in STEPS]+[fifth]


def selection(index, offline):
    need(index == 20 and offline["design"] == "position-replay-v1" and offline["seed"] == SEED
         and offline["plan"] == PLAN and offline["online"] == ONLINE
         and set(offline["panels"]) == {"validation", "fresh"}, "Unregistered history")
    data = offline["panels"][SPLIT]
    need(data["panel"] == SPLIT and set(data["checkpoints"]) == set(map(str, STEPS))
         and all(set(o) == set(SETTINGS) for o in data["checkpoints"].values()), "Incomplete replay")
    return data


def retape(net, graphs, original, guard):
    """Recheck all primitive symbols and stops on the assigned device in short chunks."""
    start = monotonic()
    pin = identity(net)
    work = []
    calls = 0
    for i in range(0, len(graphs), 8):
        guard()
        batch, receipt = census(net, graphs[i:i+8])
        need(receipt["reader"] == pin and torch.equal(batch.tokens, original.tokens[i:i+8]),
             "Device does not match sealed field census")
        work.append(batch.tokens)
        calls += receipt["calls"]
    guard()
    data = torch.cat(work)
    need(calls == 96*len(graphs) and torch.equal(data, original.tokens),
         "Incomplete comparison census")
    return Census(data), dict(calls=calls, pin=digest(data.tolist()), elapsed_s=monotonic()-start)


def check_aggregate(row, reference):
    need(row["cost"]["calls"] == reference["lookups"] and len(row["events"]) == reference["requests"],
         "Changed request or call count")
    counted = {}
    for label in ("AA", "AB", "BA", "BB"):
        scores = row["scores"][label]
        fields = {k: scores[k] for k in ("groups", "original", "strict", "endpoint", "in_family")}
        fields["first"] = scores.get("survived_1", 0)
        need(fields == reference["orders"][label], "Changed "+label+" scores")
        counted[label] = fields
    return counted


@torch.inference_mode()
def live_pair(net, tape, graphs, policies, mode, step, guard, expected):
    """The fresh execution knows the question and receives only its own reader outputs."""
    given = mode == "supplied"
    need((given and step == 0) or (mode in SETTINGS and step in STEPS), "Unexpected condition")
    guard()
    live = Live(net, graphs)
    before = tape.lookups
    if given:
        actual = evaluate(None, live, graphs, "binary", check=guard)
        cached = evaluate(None, tape, graphs, "binary", check=guard)
    else:
        policy = policies[step]
        model = identity(policy)
        actual = one(policy, live, graphs, mode, check=guard)
        cached = one(policy, tape, graphs, mode, check=guard)
        need(identity(policy) == model, "Controller changed")
    guard()
    require_equal(actual, cached)
    need(actual["cost"]["method"] == "online" and cached["cost"]["method"] == "offline_join"
         and live.calls == tape.lookups-before == actual["cost"]["calls"]
         and not actual["assisted"] and not cached["assisted"]
         and actual["shifted"] == cached["shifted"] == (mode == "both_shift"), "Incorrect handoff")
    measured = check_aggregate(actual, expected)
    return dict(setting=mode, step=step, ids=actual["ids"], decisions=actual["decisions"],
                groups=digest(actual["groups"]), calls=live.calls, lookups=tape.lookups-before,
                online=actual["cost"], cached=cached["cost"], scores=measured)


def run(bundle, net, graphs, tape, policies, baseline, guard):
    need(len(graphs) == 48 and set(policies) == set(STEPS) and baseline["panel"] == SPLIT,
         "Require both checkpoints and one full panel")
    fresh, proof = retape(net, graphs, tape, guard)
    results = []
    for mode, step in tasks(bundle):
        ref = baseline["checkpoints"][str(step)][mode] if step else baseline["supplied"]
        results.append(live_pair(net, fresh, graphs, policies, mode, step, guard, ref))
    need(fresh.lookups == sum(r["calls"] for r in results) <= 138240,
         "Incorrect live or cached total")
    return dict(census=proof, pairs=results, lookups=fresh.lookups,
                calls=fresh.lookups+proof["calls"])


def main():
    p = ArgumentParser(description=__doc__)
    stream_options(p)
    p.add_argument("bundle", choices=BUNDLES)
    p.add_argument("--controllers", nargs=2, type=Path, required=True)
    p.add_argument("--offline", type=Path, default=FOLDER/"E2-POSITION-REPLAY/7614.json")
    args = p.parse_args()
    stable(FOLDER/"E2-POSITION-REPLAY/ONLINE-PLAN.md", DESIGN)
    stable(FOLDER/"E2-POSITION-REPLAY/PLAN.md", PLAN)
    offline = json.loads(stable(args.offline, OFFLINE))
    baseline = selection(args.index, offline)
    entry, _ = checked_index(args.index)
    readers = json.loads(stable(FOLDER/"E2-READERS/controls.json", READERS))
    reader, = [r for r in readers["readers"] if r["seed"] == SEED]
    need(entry["seed"] == SEED and entry["parameters"] == 30451712 and
         entry["model"] == offline["reader"] == reader["model"] and
         entry["checkpoint"] == reader["checkpoint"], "Wrong reader")
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    parent = anchor(args.anchors, SEED)
    need(parent["entry"] == entry and parent["code"] == readers["replay_code"], "Wrong tape")
    graphs, tape = historical(parent, SPLIT)
    policies, ref = _controllers(args.controllers, SEED)
    need(ref["parent"] == entry["checkpoint"] and
         {str(s): identity(m) for s, m in policies.items()} == offline["policies"], "Wrong policies")
    config = dict(version="E2-position-live-v1", plan=DESIGN, offline=OFFLINE,
                  models=offline["policies"], reader=entry["model"], bundle=args.bundle,
                  tape=digest(tape.tokens.tolist()), panel=SPLIT, schedule=tasks(args.bundle))
    mark = key("position-live", digest(config), entry["checkpoint"], "binary", entry["parameters"],
               SEED, digest(config["schedule"]), digest(graphs))
    with allocated(args, mark, parent) as ctx:
        if ctx:
            net, guard, result = ctx
            reply = run(args.bundle, net, graphs, tape, policies, baseline, guard)
            need(config["tape"] == reply["census"]["pin"], "Census changed")
            result.update(config=config, **reply)


if __name__ == "__main__":
    main()
