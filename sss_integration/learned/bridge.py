"""Supply one verified P4 four-operation census with real cross-table calls."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
from time import monotonic

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import claim, existing, key
from sss.suites.ascii_school.reader_substeps import panels
from .controller import Census
from .evaluate import evaluate, require_equal
from .online import Live
from .replay import (DOCS, TOKENIZER, check_grant, checked_index, open_frozen, read_parent,
                     source_digest, verify_bank, verify_frozen)
from .tapes import anchor, expand, expanded
from .train import SPLITS

CONTROL = dict(version=1, fields=[30, 26], max_calls=2, batch=32, method="free-symbol-and-stop",
               model="frozen", development=list(SPLITS), matched="all 16 orders, 12 keys and six views",
               online_check="first episode on each development panel")


def stream_options(parser):
    parser.add_argument("index", type=int, choices=range(18, 21))
    parser.add_argument("anchors", type=Path)
    parser.add_argument("--grant", type=Path)
    parser.add_argument("--folder", type=Path)
    parser.add_argument("--metadata")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--source-fd", type=int)
    parser.add_argument("--fraction", type=float, default=.12)
    parser.add_argument("--inspect", action="store_true")


@contextmanager
def allocated(args, record, parent):
    """The original owner provides the time/resource grant, live guard, and one immutable stream."""
    code, rid = source_digest(), digest(record)
    print("identity", rid, code, json.dumps(record), flush=True)
    if args.inspect:
        yield None
        return
    need(args.root and args.metadata and args.grant and args.folder, "Require private allocation")
    cached = existing(args.root, record)
    if cached:
        need(cached["reader"] == parent["entry"]["model"], "Prior result belongs to another parent")
        print("Already verified", rid)
        yield None
        return
    grant = json.loads(args.grant.read_bytes())
    def guard():
        check_grant(grant, rid)
    guard()
    need(grant["code"] == code and parent["metadata"] == args.metadata == grant["metadata"]
         and args.source_fd is not None and args.source_fd >= 3, "No authorized input")
    e, design = checked_index(args.index)
    need(e == parent["entry"], "Cross-seed parent")
    start = monotonic()
    with claim(args.root, record, grant, code) as job:
        report = read_parent(args.folder, args.metadata, e, design)
        need(digest(report) == parent["metadata_canonical"] and
             digest(report["rows"][-1]["scores"]) == parent["replay"], "Previous receipt drift")
        need(verify_bank(design, panels()) == parent["splits"], "Replayed split changed")
        torch.use_deterministic_algorithms(True)
        torch.set_num_threads(1)
        need(torch.cuda.device_count() == 1 and 0 < args.fraction <= .65, "One assigned device required")
        torch.cuda.set_per_process_memory_fraction(args.fraction)
        check_grant(grant, rid, gpu=True)
        with os.fdopen(args.source_fd, "rb") as source:
            net, rng = open_frozen(report, source, e, "cuda")
        job.record("FROZEN", "Verify control", step=e["step"], saved=e["checkpoint"])
        check_grant(grant, rid, gpu=True)
        torch.cuda.synchronize()
        now = monotonic()
        payload = {}
        yield net, guard, payload
        verify_frozen(net, e["model"], rng, "cuda")
        guard()
        torch.cuda.synchronize()
        end = monotonic()
        payload.update(reader=e["model"], source=code, setup_s=now-start, evaluation_s=end-now,
                       peak_B=torch.cuda.max_memory_allocated(), reserved_B=torch.cuda.max_memory_reserved(),
                       hardware=torch.cuda.get_device_name())
        need(end-now <= grant["max_evaluation_s"], "Insufficient evaluation allocation")
        read_parent(args.folder, args.metadata, e, design)
        job.complete(payload, e["step"])
        print("COMPLETE", rid, file_sha256(job.folder/"private.json"), round(end-now, 3), flush=True)


def exercise(net, episodes, reader, guard):
    subset = episodes[:1]
    tape = Census(reader.tokens[:1])
    ref = evaluate(None, tape, subset, "balanced", check=guard)
    live = evaluate(None, Live(net, subset), subset, "balanced", check=guard)
    require_equal(ref, live)
    need(live["scores"]["cross_table"]["groups"] == live["scores"]["same_table"]["groups"] == 96,
         "Incomplete join control")
    return dict(scores=live["scores"], cost=live["cost"], matched=live["decisions"])


def collect(net, parent, guard):
    out, controls, calls = {}, {}, 0
    for split in SPLITS:
        guard()
        data = expand(net, parent, split)
        cases, tape = expanded(parent, data, split)
        proof = exercise(net, cases, tape, guard)
        controls[split] = proof
        calls += data["reader"]["calls"] + proof["cost"]["calls"]
        out[split] = data
    return dict(panels=out, controls=dict(passed=True, reader=parent["entry"]["model"], panels=controls),
                calls=calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stream_options(parser)
    args = parser.parse_args()
    e, _ = checked_index(args.index)
    record = anchor(args.anchors, e["seed"])
    banks = json.loads((DOCS/"learned-composition/banks.json").read_bytes())
    identity = key("E3-census", digest(CONTROL), e["checkpoint"], "four", e["parameters"],
                   e["seed"], digest(TOKENIZER), digest({k: banks["2/"+k] for k in SPLITS}))
    with allocated(args, identity, record) as ctx:
        if ctx:
            net, guard, payload = ctx
            payload.update(collect(net, record, guard))


if __name__ == "__main__":
    main()
