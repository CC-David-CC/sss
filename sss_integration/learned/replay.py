"""Stream one independently allocated P4 or composition frame. No training, queue or networking."""

import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import socket
import time
from unittest.mock import patch

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.diagnose import analyze, edit_scores, need, probes
from sss.suites.ascii_school.learned.ledger import admit, claim, existing, key, regular, sha, stable
from sss.suites.ascii_school.reader_compose import OMIT, PROGRAMS, Request, training
from sss.suites.ascii_school.reader_substeps import FIELDS, batches, panels
from sss.suites.ascii_school.reader_substeps_extension import continued
from sss.suites.ascii_school.reader_substeps_long import field_plan
from sss.suites.ascii_school.structured_teaching import ASK, MASK, PAYLOAD, STOP

from .. import reader_compose_eval as native
from .. import reader_substeps_eval as legacy
from ..dnpa_probe import identity
from ..reader_ba_long import restore
from ..reader_compose import encode
from ..reader_substeps import PIN, initialized, verify_step
from ..reader_substeps_compare import read_report
from ..reader_substeps_fields import field_bank, read_frame

DOCS = Path(__file__).resolve().parents[2]/"docs/residual"
PARENTS = DOCS/"learned-composition/parents.json"
SOURCE = DOCS/"reader-transfer/paired/substeps"
TOKENIZER = dict(keys=list(range(12)), relations=[12, 13], payload=PAYLOAD, prompts=list(FIELDS),
                 stop=STOP, mask=MASK, length=99, fields=["value", "destination", "next_key"])
PROTOCOL = dict(version="composition-replay-v1", catalog="packet", size=30451712, tokenizer=TOKENIZER,
                views=6, batch=32, panels=PIN, probes=[317000, 317048], labels=["AA", "AB", "BA", "BB"])


def checked_index(index):
    entries = json.loads(PARENTS.read_bytes())
    need(type(index) is int and 0 <= index < len(entries) == 21, "Unknown history")
    entry = entries[index]
    raw = stable(SOURCE/entry["source"], entry["summary_sha256"])
    pub, = [json.loads(x) for x in raw.splitlines() if json.loads(x)["design"]["seed"] == entry["seed"]] \
        if entry["source"].endswith(".jsonl") else [json.loads(raw)]
    design, row = pub["design"], pub["rows"][-1]
    need(pub["sha256"] == entry["checkpoint"] == pub["archive"]["sha256"]
         and pub["archive"]["size"] == entry["size"] and row["model"] == entry["model"]
         and row["step"] == entry["step"] and design["initial"] == entry["initial"]
         and design["order"] == entry["order"] and design["schedule"] == entry["schedule"]
         and design["seed"] == entry["seed"] and design["panels"] == PIN == entry["panels"]
         and design["parameters"] == entry["parameters"] == 30451712 and design["arch"] == "packet"
         and design["torch"] == entry["runtime"] and design["device"] == "cuda" and not design["mini"],
         "Unexpected parent")
    return entry, design


def verify_bank(design, data):
    seed, schedule, end = design["seed"], design["schedule"], design["steps"][-1]
    if schedule == "p4_fields":
        stream = field_plan(seed)[:end]
        need(end == 49152 and Counter(t for t, _ in stream) == {"V": 12288, "F": 36864}, "Wrong P4")
    elif end > 49152:
        need(schedule == "staged", "Wrong extension")
        stream = continued(seed, end)
    else:
        stream = batches(seed, schedule, end)
    one, pair = training(data, True), training(data, False, OMIT)
    fields = field_bank(one)
    need(digest(data) == PIN and design["order"] == digest(stream) and len(stream) == end
         and design["practice"] == digest([r.inputs() for r in one])
         and design["fields"] == digest([fields[i].tolist() for i in (0, 2)])
         and (ASK, PAYLOAD, STOP, MASK, FIELDS, PROGRAMS) ==
         (26, 14, 27, 28, (26, 29, 30), ((0, 0), (0, 1), (1, 0), (1, 1)))
         and all(r.ops != OMIT for r in pair), "Wrong bank, tokens or stream")
    if schedule != "p4_fields":
        need(design["composition"] == digest([r.inputs() for r in pair])
             and design["omitted"] == list(OMIT), "Different practice exclusion")
    return {name: digest(items) for name, items in data.items()}


def read_parent(folder, meta, entry, design):
    path = folder/"run.json"
    stable(path, meta)
    before = regular(path)
    report = read_report(folder)
    need(before == regular(path) and file_sha256(path) == meta, "Metadata changed")
    row = report["rows"][-1]
    need(report["sha256"] == entry["checkpoint"] and report["design"] == design and
         row["model"] == entry["model"] and row["step"] == entry["step"], "Wrong parent")
    return report


def open_frozen(report, source, entry, device):
    cfg = report["design"]
    need(cfg["torch"] == str(torch.__version__) and cfg["device"] == device, "Different runtime")
    net, opt = initialized(entry["seed"], True, device, False)
    need(identity(net) == entry["initial"] and sum(p.numel() for p in net.parameters()) == entry["parameters"],
         "Initialization drift")
    state = read_frame(source, entry["checkpoint"], entry["size"], report, False)
    need(source.read(1) == b"", "Trailing data")
    restore(net, opt, state, device)
    verify_step(net, opt, entry["step"])
    net.eval().requires_grad_(False)
    return net, (state["cpu"], state["gpu"])


def verify_frozen(net, pin, rng, device):
    need(identity(net) == pin and all(p.grad is None and not p.requires_grad for p in net.parameters())
         and not any(layer.training for layer in net.modules()) and torch.equal(torch.get_rng_state(), rng[0])
         and (torch.equal(torch.cuda.get_rng_state(), rng[1]) if device == "cuda" else rng[1] is None),
         "Reader or RNG changed")


@torch.inference_mode()
def capture(net, data, device, expected):
    """Observe the legacy scorer's actual final free outputs, including its independent stop call."""
    prepared = legacy.prepare_tests(data)
    original, packet, fields = native.infer, [], {p: [] for p in FIELDS}

    def observe(model, x, op):
        result = original(model, x, op)
        if len(x) != 1:  # masked singleton is a scorer control, never sampled as an observation
            tokens = result["outputs"][:, -1].cpu()
            if op is not None:
                packet.append(tokens)
            else:
                prompt = int(x[0, -1])
                need(bool((x[:, -1] == prompt).all()), "Mixed fields")
                fields[prompt].append(tokens)
        return result

    with ExitStack() as stack:
        for module in (native, legacy):
            stack.enter_context(patch.object(module, "infer", observe))
        actual = legacy.probe(net, prepared, device, True)
    need(actual == expected, "REPLAY_MISMATCH in native, primitive or supplied controls")
    lengths = [len(p) for p in data.values()]
    packet = torch.cat(packet).reshape(sum(lengths), 2, 4, 12, 2).split(lengths)
    calls = {p: torch.cat(v).reshape(sum(lengths), 2, 2, 12, 2).split(lengths)
             for p, v in fields.items()}
    result = {}
    for i, (name, pairs) in enumerate(data.items()):
        raw = packet[i].tolist()
        block, masks, _ = analyze(pairs, raw)
        for family in ("familiar", "omitted"):
            ref = expected[name]["native"]["cells"][family]
            last = ref["stages"][-1]
            hits = block["scores"][family]
            flags = [int(r["strict"]) for (_, _, ops), r in masks.items()
                     if (ops == "BA") == (family == "omitted")]
            need(hits["original"] == last["exact"] and hits["strict"] == last["strict"]
                 and flags == ref["groups"], "Group identities disagree")
        result[name] = dict(native=raw, single={str(p): values[i].tolist() for p, values in calls.items()},
                            summary=block)
    return result


@torch.inference_mode()
def paired_edits(net, device, items):
    calls = [Request(rows, k, OMIT) for _, k, _, _, x, y in items for rows in (x, y)]
    x, op, *_ = encode(calls, "cpu")
    parts = [native.infer(net, u.to(device), v.to(device))["outputs"][:, -1].cpu()
             for u, v in zip(x.split(32), op.split(32), strict=True)]
    return torch.cat(parts).reshape(len(items), 2, 2).tolist()


def check_anchor(entry, fresh, expected):
    block = fresh["summary"]["scores"]
    supplied = expected["fresh"]["reuse"]["30"]
    need((block["familiar"]["original"], block["omitted"]["original"], block["omitted"]["strict"]) ==
         (entry["fam"], entry["ba"], entry["strict"]), "Wrong development anchors")
    if entry["schedule"] == "p4_fields":
        need(sum(supplied["free"]["omitted"]["groups"]) == entry["supplied"]
             and supplied["shift"]["omitted"]["exact"] == entry["shift"] == 0, "Bad P4 control")


def source_digest():
    root = Path(__file__).resolve().parents[2]
    files = [f for name in ("sss", "sss_integration") for f in (root/name).rglob("*.py")]
    return digest({str(f.relative_to(root)): file_sha256(f) for f in files})


def identity_of(entry):
    arm = entry["schedule"]+"-"+str(entry["step"])
    return key("E2-baseline" if entry["schedule"] == "p4_fields" else "E1", digest(PROTOCOL),
               entry["checkpoint"], arm, entry["parameters"], entry["seed"], entry["order"], PIN)


def check_grant(grant, rid, *, gpu=False):
    need(grant["run_id"] == rid and grant["host"] == socket.gethostname() and grant["allocation"]
         and grant["exclusive"] is True and grant["sealed"] is True, "Wrong grant")
    usage = shutil.disk_usage(grant["volume"])
    floor = max(55_000_000_000 if grant["tier"] == "LL" else 10_000_000_000, grant["floor"])
    admit(grant, grant["busy"], grant["writer"], usage.free, floor, grant["staging"])
    mem = next(int(line.split()[1])*1024 for line in Path("/proc/meminfo").read_text().splitlines()
               if line.startswith("MemAvailable:"))
    need(mem >= grant["reserve_ram"]+2_500_000_000, "RAM reserve")
    if gpu:
        need(torch.cuda.mem_get_info()[0] >= grant["reserve_gpu"]+850_000_000, "GPU reserve")


def run(args):
    entry, design = checked_index(args.index)
    request = identity_of(entry)
    rid, code = digest(request), source_digest()
    print("identity", rid, code, entry["checkpoint"], entry["size"], flush=True)
    if args.inspect:
        print("Verified deterministic inputs", verify_bank(design, panels()), flush=True)
        return
    need(args.root and args.metadata and args.folder and args.grant and sha(args.metadata), "Need private receipt")
    previous = existing(args.root, request)
    if previous is not None:
        need(previous["metadata"] == args.metadata and previous["entry"] == entry, "Previous input mismatch")
        print("Verified completed replay", rid)
        return
    grant = json.loads(args.grant.read_bytes())
    check_grant(grant, rid)
    need(code == grant["code"] and grant["metadata"] == args.metadata, "Unexpected revision")
    need(args.source_fd is not None and args.source_fd >= 3, "Need independent input stream")
    before = time.monotonic()
    with claim(args.root, request, grant, code) as job:
        parent = read_parent(args.folder, args.metadata, entry, design)
        data = panels()
        splits = verify_bank(design, data)
        expected = parent["rows"][-1]["scores"]
        torch.use_deterministic_algorithms(True)
        need(torch.cuda.device_count() == 1 and 0 < args.fraction <= .12, "Single allocated device required")
        torch.cuda.set_per_process_memory_fraction(args.fraction)
        check_grant(grant, rid, gpu=True)
        frame = time.monotonic()
        job.record("STREAMING", "Verify SHA-256, cursor, AdamW, RNG, identity")
        with os.fdopen(args.source_fd, "rb") as source:
            net, rng = open_frozen(parent, source, entry, "cuda")
        check_grant(grant, rid, gpu=True)
        torch.cuda.synchronize()
        ready = time.monotonic()
        job.record("FROZEN", "Reproduce archived probe", step=entry["step"], saved=entry["checkpoint"])
        result = capture(net, data, "cuda", expected)
        check_anchor(entry, result["fresh"], expected)
        verify_frozen(net, entry["model"], rng, "cuda")
        torch.cuda.synchronize()
        replayed = time.monotonic()
        check_grant(grant, rid)
        job.record("REPLAYED", "Verify registered interventions")
        pairs, rejected = probes()
        edits = [] if entry["schedule"] == "p4_fields" else paired_edits(net, "cuda", pairs)
        table = edit_scores(pairs, edits) if edits else {}
        verify_frozen(net, entry["model"], rng, "cuda")
        torch.cuda.synchronize()
        end = time.monotonic()
        need(end-ready <= (660 if entry["schedule"] == "p4_fields" else 180), "Exceeded scoring budget")
        check_grant(grant, rid)
        read_parent(args.folder, args.metadata, entry, design)
        counts = 240*sum(map(len, data.values()))+4*len(data)
        cost = dict(setup_s=frame-before, ingest_s=ready-frame, replay_s=replayed-ready,
                    edits_s=end-replayed, calls=counts+len(edits)*2, edits=2*len(edits),
                    peak=torch.cuda.max_memory_allocated(), peak_reserved=torch.cuda.max_memory_reserved(),
                    hardware=torch.cuda.get_device_name(), torch=str(torch.__version__))
        job.complete(dict(entry=entry, metadata=args.metadata, metadata_canonical=digest(parent),
                          replay=digest(expected), code=code, protocol=digest(PROTOCOL),
                          tokenizer=digest(TOKENIZER), splits=splits, panels=result,
                          interventions=dict(bank=digest(pairs), outputs=edits, rejected=rejected, table=table),
                          cost=cost), entry["step"])
        print("COMPLETE", rid, file_sha256(job.folder/"private.json"), cost, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("index", type=int, choices=range(21))
    p.add_argument("--inspect", action="store_true")
    for name in ("grant", "folder", "root"):
        p.add_argument("--"+name, type=Path)
    p.add_argument("--metadata")
    p.add_argument("--source-fd", type=int)
    p.add_argument("--fraction", type=float, default=.0081)
    run(p.parse_args())
