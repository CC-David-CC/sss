"""E6 disposable reader pilot. Every request requires an external, single-device allocation.

There is no scheduler here. The timed mixtures are cost probes, never transferable
parents. Standard SSS modules own the losses, optimizer, restart and evaluation.
"""

import argparse
from functools import partial
import gc
import json
import os
from pathlib import Path
import resource
from time import monotonic

import torch
from torch import nn

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import claim, existing, key, sha
from sss.suites.ascii_school.learned.sizes import (
    BATCH, PANEL, SEEDS, WIDTHS, bank_identity, estimate, footprint, geometry, orders,
)
from sss.suites.ascii_school.reader_compose import OMIT, training
from sss.suites.ascii_school.reader_substeps import panels
from ..dnpa_probe import identity
from ..reader_ba_long import restore
from ..reader_compose import Composer, encode, take
from ..reader_substeps import verify_step
from ..reader_substeps_compare import advance
from ..reader_substeps_eval import prepare_tests, probe
from ..reader_substeps_fields import field_bank
from ..structured_continuation import check_split
from ..structured_delayed import optimizer
from ..structured_horizon import snapshot, store
from ..structured_smoke import clock
from ..structured_teaching import Block
from .replay import check_grant, source_digest


WARMUP = 2
MEASURED = 8
TASKS = ("V", "F", "C")


class PacketPilot(Composer):
    """Separate experimental shapes. Keep the legacy Learner limit intact."""

    def __init__(self, size):
        spec = geometry(size)
        d, f = spec["width"], spec["ffn"]
        # Match the original module ordering and initialization, including RNG consumption.
        # Exercise the inherited Composer.forward and the original, unmodified Block.
        nn.Module.__init__(self)
        self.packet = True
        self.token = nn.Embedding(32, d)
        self.role = nn.Embedding(8, d)
        self.position = nn.Embedding(24, d)
        self.layers = nn.ModuleList(Block(d, f, spec["heads"]) for _ in range(spec["blocks"]))
        self.norm = nn.RMSNorm(d, eps=1e-5)
        self.trace = nn.Linear(d, 3, bias=False)
        for name, tensor in self.named_parameters():
            if tensor.ndim == 2:
                tail = name.endswith(("out.weight", "down.weight"))
                nn.init.normal_(tensor, std=.005 if tail else .02)
        need(sum(p.numel() for p in self.parameters()) == spec["parameters"]
             and all(p.requires_grad and p.dtype == torch.float32 for p in self.parameters()),
             "Different reader or precision")


def initialize(size, seed, device):
    need(seed in SEEDS, "Wrong reader seed")
    torch.manual_seed(seed)
    reader = PacketPilot(size).to(device)
    return reader, optimizer(reader)


def pilot_plan(size, seed, code, recompute):
    need(type(recompute) is bool and sha(code), "Protocol mismatch")
    # Use exact task prefixes. No native composition lesson contains B followed by A.
    plan = orders(seed)
    selected = {t: [idx for task, idx in plan["staged"] if task == t][:WARMUP+MEASURED]
                for t in TASKS}
    practice = bank_identity()
    controls = dict(version="pilot-only-v1", geometry=geometry(size), warmup=WARMUP,
                    measured=MEASURED, tasks=list(TASKS), recompute=recompute, batch=BATCH,
                    reader_seed=seed, code=code, torch=str(torch.__version__),
                    pilot=True, continuation_parent=False, device="cuda", bank=practice)
    record = key("E6-cost", digest(controls), digest(["scratch", seed, geometry(size)]), size,
                 geometry(size)["parameters"], seed, digest(selected), digest(practice))
    return record, controls, selected


def prepare(controls):
    data = panels()
    need(digest(data) == PANEL, "Unexpected reader panel")
    one, two = training(data, True), training(data, False, OMIT)
    need(len(two) == 2304 and all(r.ops != OMIT for r in two), "Withheld order")
    fields = field_bank(one)
    need(digest([fields[i].tolist() for i in (0, 2)]) == controls["bank"]["fields"],
         "Different field ordering")
    # Only a practice table for the timing probe. A probe is never a training batch.
    tests = prepare_tests({"practice": data["practice"][:1]})
    return dict(V=encode(one, "cpu"), F=fields, C=encode(two, "cpu")), tests


def bundle(banks, selected, device, t, i):
    indexes = torch.tensor(selected[t][i], dtype=torch.long)
    return t, tuple(x.to(device) if x is not None else None for x in take(banks[t], indexes))


def check_capacity(size, grant, free, total):
    """Reject even the payload-only bound before allocating parameters."""
    fraction = grant["fraction"]
    payload = footprint(size)["resident_with_gradients_B"]
    need(type(fraction) in (int, float) and 0 < fraction <= 1 and
         type(grant["reserve_gpu"]) is int and grant["reserve_gpu"] >= 0 and
         min(int(fraction*total), free-grant["reserve_gpu"]) > payload,
         "No space for reader, gradients and moments")


def scope(grant, rid, code, size, root):
    check_grant(grant, rid)
    payload = footprint(size)["adam_payload_B"]
    need(grant["code"] == code and grant["purpose"] == "E6-cost" and grant["profile"] == size
         and grant["pilot_only"] is True and grant["pipeline_checked"] is True
         and grant["max_parameters"] >= geometry(size)["parameters"]
         and grant["staging"] >= 2*payload+64_000_000
         and type(grant["max_pilot_s"]) in (int, float) and 0 < grant["max_pilot_s"] < float("inf")
         and not root.is_symlink() and root.is_dir()
         and os.stat(root).st_dev == os.stat(grant["volume"]).st_dev,
         "No matching pilot authorization or staging space")


def measure(job, size, seed, controls, selected, guard):
    device = "cuda"
    guard()
    start = clock(device)
    banks, tests = prepare(controls)
    guard()
    step = partial(advance, recompute=controls["recompute"])
    batch = partial(bundle, banks, selected, device)
    model, opt = initialize(size, seed, device)
    initial = identity(model)

    def split_step(reader, state, data):
        guard()
        return step(reader, state, data)

    restart = check_split(model, opt, [batch("V", i) for i in range(2)], device, advance=split_step)
    need(restart["model"] != initial, "No parameter movement on restart test")
    del model, opt
    gc.collect()
    torch.cuda.empty_cache()
    guard()
    model, opt = initialize(size, seed, device)
    need(identity(model) == initial and not opt.state, "Initialization drift")
    training_time, cursor = {}, 0
    begin = clock(device)
    for task in TASKS:
        for offset, n in ((0, WARMUP), (WARMUP, MEASURED)):
            samples = []
            for i in range(n):
                guard()
                mark = clock(device)
                result = step(model, opt, batch(task, offset+i))
                samples.append(clock(device)-mark)
                need(bool(torch.isfinite(result).all()), "Non-finite training observation")
                cursor += 1
            if offset:
                training_time[task] = dict(seconds=sum(samples), updates=n, seconds_per_update=samples)
            verify_step(model, opt, cursor)
            job.record("PILOT", "Continue cost probe", step=cursor)
    training_end = clock(device)
    guard()
    training_peak = torch.cuda.max_memory_allocated()
    token = digest(probe(model, tests, device, True))
    stop = clock(device)
    report = dict(rows=[dict(step=cursor, practice_probe=token)], restart=restart,
                  order=digest(selected), disposable=True)
    path = job.folder/"pilot-only.pt"
    guard()
    before_save = clock(device)
    saved = store(path, snapshot(model, opt, controls, report, device), mutable=False)
    saved_at = clock(device)
    fingerprint = identity(model)
    del model, opt
    gc.collect()
    torch.cuda.empty_cache()
    guard()
    need(file_sha256(path) == saved, "Changed pilot save")
    replay = torch.load(path, weights_only=True, map_location="cpu")
    need(replay["cursor"] == cursor and replay["design"] == controls and replay["run"] == report,
         "Different pilot")
    net, opt = initialize(size, seed, device)
    restore(net, opt, replay, device)
    del replay
    need(identity(net) == fingerprint and digest(probe(net, tests, device, True)) == token
         and file_sha256(path) == saved, "Pilot replay drift")
    guard()
    verify_step(net, opt, cursor)
    end = clock(device)
    job.record("CHECKED", "Cost estimates only", step=cursor, saved=saved)
    return dict(status="VERIFIED", receipt=saved, geometry=geometry(size), size=size, initial=initial,
                through_training_peak_B=training_peak, restore_s=end-saved_at,
                timed_updates=MEASURED*len(TASKS), updates=cursor, split_test_updates=3,
                reader=fingerprint, seed=seed, observations_for_quality=0, control=controls,
                training=training_time, setup_restart_s=begin-start, training_with_guards_s=training_end-begin,
                practice_probe_s=stop-training_end, save_s=saved_at-before_save, total_s=end-start,
                device=torch.cuda.get_device_name(), save_B=path.stat().st_size,
                peak_B=torch.cuda.max_memory_allocated(), peak_reserved_B=torch.cuda.max_memory_reserved(),
                host_peak_B=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", choices=tuple(WIDTHS))
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("--recompute", action="store_true")
    parser.add_argument("--inspect", action="store_true")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--grant", type=Path)
    args = parser.parse_args()
    code = source_digest()
    record, controls, selected = pilot_plan(args.size, args.seed, code, args.recompute)
    rid = digest(record)
    print("identity", rid, code, json.dumps(record), flush=True)
    if args.inspect:
        return
    need(args.root is not None and args.grant is not None, "No allocation")
    grant = json.loads(args.grant.read_bytes())
    scope(grant, rid, code, args.size, args.root)
    previous = existing(args.root, record)
    if previous is not None:
        path = args.root/rid/"pilot-only.pt"
        need(previous["control"] == controls and previous["status"] == "VERIFIED" and
             not path.is_symlink() and path.is_file() and file_sha256(path) == previous["receipt"],
             "Missing or damaged completed pilot")
        print("already complete", rid)
        return
    with claim(args.root, record, grant, code) as job:
        torch.set_num_threads(1)
        torch.use_deterministic_algorithms(True)
        need(torch.cuda.device_count() == 1 and 0 < grant["fraction"] <= 1, "One allocated device required")
        check_capacity(args.size, grant, *torch.cuda.mem_get_info())
        torch.cuda.set_per_process_memory_fraction(grant["fraction"])
        started = monotonic()

        def guard():
            check_grant(grant, rid, gpu=True)
            need(monotonic()-started < grant["max_pilot_s"], "Pilot limit reached")

        result = measure(job, args.size, args.seed, controls, selected, guard)
        need(result["total_s"] <= grant["max_pilot_s"] and source_digest() == code,
             "Pilot limit or source changed")
        result["training_estimates"] = {
            "independent": estimate(result, args.size, shared=False),
            "shared_if_identical_prefix": estimate(result, args.size, shared=True),
        }
        guard()
        job.complete(result, result["updates"])


if __name__ == "__main__":
    main()
