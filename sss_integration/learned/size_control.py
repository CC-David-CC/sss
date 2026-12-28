"""Use the original caller and scoring path with a newly measured E6 field reader.

The historical P4 loader remains a separate reference. Only the actual frozen
reader sees tables. Repeated views, status and register choices are unchanged.
"""

import argparse
import json
import os
from pathlib import Path
import time

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.curriculum import MODES, READINGS
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import claim, existing, key, sha, stable
from sss.suites.ascii_school.learned.segments import END, STRIDE, VERSION
from sss.suites.ascii_school.learned.sizes import PANEL, SEEDS, bank_identity, geometry, orders
from sss.suites.ascii_school.reader_substeps import panels
from ..dnpa_probe import identity
from .bridge import CONTROL, collect
from .controller import SETTINGS, fresh_policy, lesson, optimizer
from .reader_segment import artifact, complete, read_seal, released, restore_reader
from .size_pilot import initialize
from .replay import DOCS, TOKENIZER, check_grant, source_digest, verify_frozen
from .screen import BUNDLES, REFERENCES, subpanel, validate
from .tapes import expanded, historical, planned
from .train import SPLITS, identify, reading, run_one


def field_source(meta):
    """Exclude native composition readers even if shape, seed and cursor match."""
    c, part, job = meta["config"], meta["segment"], meta["identity"]
    size, seed = c["profile"], c["reader_seed"]
    shape = geometry(size)
    need(meta["status"] == "COMPLETE" and c["version"] == VERSION and not c["pilot"]
         and c["geometry"] == shape and c["bank"] == bank_identity() and c["bank"]["panels"] == PANEL
         and seed in SEEDS and part["seed"] == seed and part["arm"] == "p4_fields"
         and part["task"] == "F" and part["start"] == END-STRIDE and job["bank"] == digest(c["bank"])
         and part["end"] == meta["step"] == meta["optimizer_step"] == END
         and job["experiment"] == "E6-reader" and job["arm"] == f"p4_fields-{END}"
         and job["size"] == shape["parameters"] and job["seed"] == seed
         and part["protocol"] == job["protocol"] == digest(c) and meta["run_id"] == digest(job)
         and part["order"] == job["order"] == digest(orders(seed)["p4_fields"])
         and all(sha(meta[name]) for name in ("checkpoint", "model", "initial", "observations"))
         and c["code"] == meta["code"] and meta["tokenizer"] == digest(TOKENIZER),
         "Different field-practice history")
    return dict(checkpoint=meta["checkpoint"], model=meta["model"], step=END, panels=PANEL,
                parameters=job["size"], seed=seed, schedule="p4_fields",
                initial=meta["initial"], order=part["order"], reader_run=meta["run_id"])


def measurements(path, meta, entry):
    raw = json.loads(stable(artifact(path, meta).parent/"measurements.json", meta["observations"]))
    row = raw["row"]
    need(raw["record"] == meta["identity"] and row["model"] == entry["model"]
         and row["step"] == END and set(row["scores"]) == set(SPLITS)
         and set(raw["evidence"]["census"]) == set(SPLITS), "Missing field replay")
    data = panels()
    need(digest(data) == PANEL, "Changed native bank")
    return dict(entry=entry, splits={s: digest(data[s]) for s in SPLITS},
                panels=raw["evidence"]["census"], replay=digest(row["scores"]))


def census_key(entry, code):
    return key("E6-census", digest([CONTROL, code, entry["reader_run"]]), entry["checkpoint"],
               "two_tables", entry["parameters"], entry["seed"], entry["order"], PANEL)


def expanded_sets(home, anchor, code):
    entry = anchor["entry"]
    rec = census_key(entry, code)
    data = existing(home, rec)
    need(data and data["source"] == code and data["reader"] == entry["model"]
         and data["controls"]["passed"] and data["controls"]["reader"] == entry["model"]
         and set(data["panels"]) == set(SPLITS), "Missing four-operation verification")
    return {s: expanded(anchor, data["panels"][s], s) for s in SPLITS}


def policy_record(entry, code, arm, parent, order, datasets, initial):
    seed = entry["seed"]
    original = identify(seed, arm, parent, order, datasets, initial)
    # The original experiment has a single registered size. Give new histories their own ID.
    return key("E6-controller", digest([original["protocol"], entry["reader_run"], code]),
               parent, arm, entry["parameters"], seed, order, original["bank"])


def caller(entry, code, arm, datasets, root):
    seed = entry["seed"]
    data, order = lesson(seed, arm)
    if arm == "curriculum":
        origin, *_ = caller(entry, code, "balanced", datasets, root)
        model, _, _, receipt = reading(root, origin, READINGS[-1])
        token = receipt["sha256"]
        opt = optimizer(model)
        torch.manual_seed(SETTINGS["seed_offset"]+seed)
    else:
        model, opt = fresh_policy(seed)
        token = entry["checkpoint"]
    model.eval()
    return policy_record(entry, code, arm, token, order, datasets, identity(model)), data, model, opt


def online_record(entry, arm, bundle, step, length, split, state_pin, banks):
    validate(bundle, arm, length, step)
    need(split in ("validation", "fresh") and (state_pin is None if bundle in REFERENCES else sha(state_pin)),
         "No partial confirmation or unverified controller")
    config = dict(version="frozen-comparison-v1", arm=arm, bundle=bundle,
                  step=step, panel=split, length=length, controller=state_pin,
                  reader=entry["model"], settings=SETTINGS)
    bank_id = banks[f"{'binary' if arm == 'binary' else length}/{split}"]
    return key("online-"+bundle, digest(config), entry["checkpoint"], arm, entry["parameters"],
               entry["seed"], digest([split, length, step]), bank_id), config


def screen_case(args, entry, datasets, code):
    validate(args.bundle, args.arm, args.length, args.step)
    pin = model = prior = None
    if args.bundle not in REFERENCES:
        need(args.policies, "Missing controller copy")
        record, *_ = caller(entry, code, args.arm, datasets, args.policies)
        model, _, earlier, meta = reading(args.policies, record, args.step)
        pin = meta["sha256"]
        if not args.bundle.startswith("depth"):
            prior = earlier["panels"][args.split]
    hashes = json.loads((DOCS/"learned-composition/banks.json").read_bytes())
    spec, config = online_record(entry, args.arm, args.bundle, args.step, args.length,
                                 args.split, pin, hashes)

    def measure(net, guard):
        graphs = planned(args.split, length=args.length, binary=args.arm == "binary")
        stamp = identity(model) if model is not None else None
        tape = None if args.bundle.startswith("depth") else datasets[args.split][1]
        results = subpanel(net, model, graphs, args.arm, args.bundle, args.length, guard,
                           discrete=tape, earlier=prior)
        need(model is None or identity(model) == stamp, "Controller changed during testing")
        return dict(config=config, policy=stamp, results=results,
                    calls=sum(r["cost"]["calls"] for r in results.values()))

    return spec, measure


def run(args):
    code = source_digest()
    meta = read_seal(args.reader, args.reader_pin)
    terminal = released(args.reader.parent, meta)
    entry = field_source(meta)
    need(entry["reader_run"] == args.reader.parent.name and meta["code"] == code
         and str(torch.__version__) == meta["config"]["torch"], "Unmatched source or runtime")
    parent = measurements(args.reader, meta, entry)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    if args.stage == "census":
        record = census_key(entry, code)

        def measure(net, guard):
            return collect(net, parent, guard)
    else:
        need(args.arm in MODES and args.step in READINGS, "Missing registered arm and step")
        if args.arm == "binary":
            datasets = {s: historical(parent, s) for s in SPLITS}
        else:
            need(args.censuses, "Require cross-table controls")
            datasets = expanded_sets(args.censuses, parent, code)
        if args.stage == "controller":
            need(os.environ.get("CUDA_VISIBLE_DEVICES") == "" and args.policies,
                 "Controller requires a private CPU allocation")
            record, data, model, opt = caller(entry, code, args.arm, datasets, args.policies)
        else:
            need(args.split in ("validation", "fresh"), "Only open development panels")
            record, measure = screen_case(args, entry, datasets, code)
    rid = digest(record)
    print("identity", rid, code, json.dumps(record), flush=True)
    if args.inspect:
        return
    need(args.grant, "No grant")
    grant = json.loads(args.grant.read_bytes())
    check_grant(grant, rid)
    need(grant["code"] == code and grant["purpose"] == "E6-"+args.stage
         and grant["profile"] == meta["config"]["profile"]
         and grant["reader_receipt"] == args.reader_pin and grant["reader_run"] == entry["reader_run"]
         and grant["max_parameters"] >= entry["parameters"] and grant["pipeline_checked"] is True,
         "Wrong size or stage")
    if args.stage == "controller":
        need(grant["through"] == args.step and (args.arm != "curriculum" or
             (grant["zero_shot_complete"] is True and sha(grant["depth_review"]))),
             "Horizon or curriculum gate")
        need(args.policies.stat().st_dev == Path(grant["volume"]).stat().st_dev, "Ungranted volume")
        stable(args.reader, args.reader_pin)
        need(terminal == released(args.reader.parent, meta), "Writer changed")
        run_one(model, opt, args.policies, record, data, datasets, grant, code,
                args.step, args.closed_previous)
        return

    root = args.censuses if args.stage == "census" else args.screens
    need(root and root.is_dir() and root.stat().st_dev == Path(grant["volume"]).stat().st_dev,
         "Private result volume required")
    result = existing(root, record)
    if result:
        need(result["reader"] == entry["model"] and result["source"] == code, "Conflicting receipt")
        print("already complete", rid)
        return
    need(torch.cuda.device_count() == 1 and torch.cuda.get_device_name() == meta["config"]["device_name"]
         and str(torch.__version__) == meta["config"]["torch"]
         and 0 < grant["fraction"] <= 1 and 0 < grant["max_evaluation_s"] < float("inf"),
         "Unmatched device, runtime or allocation")
    free, total = torch.cuda.mem_get_info()
    need(min(total*grant["fraction"], free-grant["reserve_gpu"]) >= meta["cost"]["reserved_B"],
         "Insufficient headroom for measured restore")
    torch.cuda.set_per_process_memory_fraction(grant["fraction"])
    start = time.monotonic()

    def guard():
        check_grant(grant, rid, gpu=True)
        need(json.loads(args.grant.read_bytes()) == grant and
             time.monotonic()-start < grant["max_evaluation_s"], "Allocation ended")

    guard()
    with claim(root, record, grant, code) as job:
        need(complete(args.reader, args.reader_pin) == meta, "Reader changed")
        job.record("RESTORE", "Load verified field reader", step=END, saved=entry["checkpoint"])
        net, opt = initialize(meta["config"]["profile"], entry["seed"], "cuda")
        need(identity(net) == entry["initial"], "Initialization drift")
        row, rng = restore_reader(artifact(args.reader, meta), entry["checkpoint"], net, opt,
                                  meta["config"], meta["segment"], "cuda", entry["model"])
        need(digest(row["scores"]) == parent["replay"], "Archived evaluation changed")
        del opt
        net.eval().requires_grad_(False)
        verify_frozen(net, entry["model"], rng, "cuda")
        guard()
        torch.cuda.synchronize()
        ready = time.monotonic()
        payload = measure(net, guard)
        verify_frozen(net, entry["model"], rng, "cuda")
        torch.cuda.synchronize()
        elapsed = time.monotonic()-ready
        payload.update(reader=entry["model"], source=code, setup_s=ready-start, evaluation_s=elapsed,
                       peak_B=torch.cuda.max_memory_allocated(), reserved_B=torch.cuda.max_memory_reserved(),
                       hardware=torch.cuda.get_device_name(), reader_run=entry["reader_run"])
        need(complete(args.reader, args.reader_pin) == meta and source_digest() == code,
             "Post-measurement source drift")
        guard()
        job.complete(payload, END)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("census", "controller", "screen"))
    parser.add_argument("reader", type=Path)
    parser.add_argument("reader_pin")
    parser.add_argument("--inspect", action="store_true")
    for name in ("grant", "policies", "censuses", "screens"):
        parser.add_argument("--"+name, type=Path)
    parser.add_argument("--arm", choices=MODES)
    parser.add_argument("--step", type=int, choices=READINGS)
    parser.add_argument("--bundle", choices=BUNDLES)
    parser.add_argument("--length", type=int, choices=(2, 3, 4, 8))
    parser.add_argument("--split", choices=("validation", "fresh"))
    parser.add_argument("--closed-previous")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
