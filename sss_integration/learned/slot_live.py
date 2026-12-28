"""Verify one frozen reader and both E2 slot-loss checkpoints on one development panel."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import key, regular, sha, stable
from sss.suites.ascii_school.learned.slot_learning import LABEL, identify
from ..dnpa_probe import identity
from .bridge import allocated, stream_options
from .evaluate import evaluate, require_equal
from .online import Live
from .position_live import retape
from .position_replay import METRICS, ORDERS, flags, paired
from .position_replay_run import FOLDER, PANELS, READERS
from .replay import checked_index
from .saves import restore
from .slot_learning import AttentionCounts
from .train import bootstrap, load_data

PLAN = "fee9dcaedc8a6bc3e06d1acf2a1a492471951ccc4b38e0f6a1e17debf3743a16"
STUDY = "f9b85b32c8b5fafeeaa7cecd521a4145f39b8ba74501c4b0f5de48fbfa6b3ee1"
TRAINING = "669b7f9137492c9e0f90bdfbacf49201ef107e54a8666bc257da727a9e47d3cf"
STEPS = (9216, 12288)


def receipts(root, record, pins):
    """Bind both externally witnessed commits before opening either snapshot."""
    rid = digest(record)
    base = root/rid
    need(record["experiment"] == LABEL and len(pins) == 2 and all(map(sha, pins))
         and base.is_absolute() and base.resolve() == base, "Invalid treatment or ledger")
    rows = {}
    for step, pin in zip(STEPS, pins, strict=True):
        path = base/f"step-{step}.json"
        need(0 < regular(path)[2] < 16384, "Bad receipt size")
        r = json.loads(stable(path, pin))
        need(r["identity"] == record and r["run_id"] == rid and r["code"] == TRAINING
             and r["status"] == "COMPLETE" and r["step"] == r["requested_step"] == step
             and r["cursor"] == 8*step and r["prior"]["step"] == step-3072
             and all(sha(r[k]) for k in ("model", "sha256", "observations"))
             and sha(r["prior"]["sha256"]), "Different controller history")
        folder = base/r["folder"]
        need(folder.parent == base and folder.name.startswith(f"attempt-{step}-")
             and folder.resolve() == folder, "Wrong candidate directory")
        rows[step] = r
    need(rows[12288]["prior"]["sha256"] == rows[9216]["sha256"], "Broken controller lineage")
    return rows


def checkpoints(root, record, rows, panel):
    need(panel in PANELS and set(rows) == set(STEPS), "Incomplete panel")
    result = {}
    for step, r in rows.items():
        folder = root/digest(record)/r["folder"]
        model_path, summary = folder/"controller.pt", folder/"observations.json"
        need(0 < regular(model_path)[2] < 1048576 and 0 < regular(summary)[2] < 32000000,
             "Unexpected controller inputs")
        obs = json.loads(stable(summary, r["observations"]))
        with torch.random.fork_rng(devices=[]):
            model, _, stamp = restore(model_path, r["sha256"], record, step)
        need(digest(obs) == stamp and obs["model"] == identity(model) == r["model"]
             and obs["step"] == step and obs["arm"] == "binary"
             and obs["controller_parameters"] == sum(p.numel() for p in model.parameters()) == 24648,
             "Wrong controller assessment")
        result[step] = model.requires_grad_(False), obs["panels"][panel], obs["attention"][panel]
    return result


@torch.inference_mode()
def measure(net, graphs, tape, policy, shifted, guard):
    """Run without a pointer. The key intervention acts before lookup in both executions."""
    model, earlier, attention = policy
    need(not model.training and not any(p.requires_grad for p in model.parameters()), "Mutable policy")
    pin = identity(model)
    observer = AttentionCounts()
    live = Live(net, graphs)
    guard()
    actual = evaluate(model, live, graphs, "binary", token_shift=shifted, observer=observer, check=guard)
    before = tape.lookups
    check = AttentionCounts()
    cached = evaluate(model, tape, graphs, "binary", token_shift=shifted, observer=check, check=guard)
    guard()
    require_equal(actual, cached)
    need(actual["cost"]["method"] == "online" and cached["cost"]["method"] == "offline_join"
         and actual["cost"]["calls"] == live.calls == tape.lookups-before
         and not actual["assisted"] and not cached["assisted"]
         and actual["shifted"] == cached["shifted"] == shifted
         and len(actual["events"]) == len(graphs)*12*4*6
         and identity(model) == pin, "Wrong execution or policy drift")
    observed = observer.summary()
    need(observed == check.summary(), "Changed instruction preferences")
    if not shifted:
        require_equal(actual, earlier)
        need(not earlier["shifted"] and not earlier["assisted"]
             and earlier["cost"]["method"] == "offline_join"
             and observed == attention, "Changed sealed assessment")
    groups = flags(actual)
    need(all(len(groups[o]["strict"]) == 12*len(graphs) for o in ORDERS), "Incomplete orders")
    return dict(ids=actual["ids"], decisions=actual["decisions"], groups=digest(actual["groups"]),
                model=pin, shifted=shifted, scores=actual["scores"], attention=observed,
                online=actual["cost"], cached=cached["cost"]), groups


def run(net, graphs, tape, policies, guard):
    need(len(graphs) == 48 and set(policies) == set(STEPS), "Incomplete comparison")
    fresh, proof = retape(net, graphs, tape, guard)
    readings, retention = {}, {}
    for condition in ("unchanged", "shift"):
        cells, observations = {}, []
        for step in STEPS:
            cells[str(step)], flags_at_step = measure(net, graphs, fresh, policies[step],
                                                    condition == "shift", guard)
            observations.append(flags_at_step)
        earlier, later = observations
        retention[condition] = {
            o: {metric: paired(earlier[o][metric], later[o][metric]) for metric in METRICS}
            for o in ORDERS}
        readings[condition] = cells
    all_cells = [cell for pair in readings.values() for cell in pair.values()]
    need(len({r["ids"] for r in all_cells}) == 1 and proof["calls"] == 4608
         and fresh.lookups == sum(r["online"]["calls"] for r in all_cells) <= 110592,
         "Changed groups or calls")
    return dict(census=proof, results=readings, retention=retention, lookups=fresh.lookups,
                calls=fresh.lookups+proof["calls"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stream_options(parser)
    parser.add_argument("panel", choices=PANELS)
    parser.add_argument("--policies", type=Path, required=True)
    parser.add_argument("--receipts", nargs=2, required=True)
    args = parser.parse_args()
    stable(FOLDER/"E2-SLOT-ONLINE.md", PLAN)
    stable(FOLDER/"E2-SLOT-LEARNING.md", STUDY)
    readers = json.loads(stable(FOLDER/"E2-READERS/controls.json", READERS))
    entry, _ = checked_index(args.index)
    seed = entry["seed"]
    expected, = [x for x in readers["readers"] if x["seed"] == seed]
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    parent, panels = load_data(args.anchors, seed, "binary")
    need(parent["entry"] == entry and parent["code"] == readers["replay_code"]
         and expected["model"] == entry["model"] and expected["checkpoint"] == entry["checkpoint"],
         "Different frozen reader")
    control, *_ = bootstrap(seed, "binary", panels, args.policies, entry)
    record = identify(control)
    rows = receipts(args.policies, record, args.receipts)
    policies = checkpoints(args.policies, record, rows, args.panel)
    graphs, tape = panels[args.panel]
    config = dict(plan=PLAN, study=STUDY, training=TRAINING, history=digest(record),
                  receipts=args.receipts, reader=entry["model"], panel=args.panel,
                  models={str(s): rows[s]["model"] for s in STEPS}, tape=digest(tape.tokens.tolist()))
    mark = key("E2-slot-live", digest(config), entry["checkpoint"], "binary", entry["parameters"],
               seed, record["order"], digest(graphs))
    with allocated(args, mark, parent) as ctx:
        if ctx:
            net, guard, result = ctx
            reply = run(net, graphs, tape, policies, guard)
            need(reply["census"]["pin"] == config["tape"]
                 and receipts(args.policies, record, args.receipts) == rows, "Changed inputs")
            result.update(config=config, **reply)


if __name__ == "__main__":
    main()
