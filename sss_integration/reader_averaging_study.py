"""Compare two synchronized, full-weight corrections from one pinned parent."""

import argparse
import json
import os
from pathlib import Path
import resource

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_averaging_study import (
    METHODS, PARENTS, PARENT_STEP, READINGS, SCHEMA, STEPS, WIDTH, learning_rate, order, treatment,
)
from sss.suites.ascii_school.reader_compose import training
from sss.suites.ascii_school.reader_substeps import panels
from .reader_averaging_eval import evaluate, prepare
from .reader_averaging_state import (
    advance, begin, capture, first_agreement, read_parent, resume, split_test, synced,
)
from .reader_ba_long import require
from .reader_compose import encode
from .reader_context_depth import write_new
from .reader_substeps import PIN
from .reader_substeps_fields import field_bank
from .structured_horizon import store
from .structured_smoke import clock


def setup(parent, seed, method, device, mini):
    data = panels()
    require(digest(data) == PIN and method in METHODS, "Different data or update")
    if mini:
        data = {name: pairs[:1] for name, pairs in data.items()}
    else:
        s = training(data, True)
        bank = field_bank(s)
        require(parent["cursor"] == PARENT_STEP
                and parent["design"]["practice"] == digest([r.inputs() for r in s])
                and parent["design"]["fields"] == digest([bank[i].tolist() for i in (0, 2)]),
                "Parent practice changed")
    tests, names = prepare(data)
    views, enrollment = treatment(seed)
    reads = [0, 2, 4] if mini else list(READINGS)
    indices = order(seed)[:reads[-1]*WIDTH]
    stream = torch.tensor(indices, device=device).reshape(-1, WIDTH)
    banks = [encode(view, device) for view in views]
    design = dict(schema=SCHEMA, method=method, seed=seed, mini=mini, readings=reads,
                  parent=PARENTS[seed][0] if not mini else "fixture", parent_model=parent["model"],
                  parent_design=digest(parent["design"]), start=parent["cursor"],
                  panels=PIN, rename=names, enrollment=enrollment, torch=str(torch.__version__),
                  cuda=torch.version.cuda, device=torch.cuda.get_device_name(0) if device == "cuda" else "CPU")
    return design, tests, stream, banks


def verify_flags(report):
    latest, flags = report["rows"][-1], report["flags"]
    require(set(latest["metrics"]) == set(flags), "Wrong panel keys")
    for k, saved in flags.items():
        metric = latest["metrics"][k]
        require(set(saved) == set(metric["count"]) and all(
            t.dtype == torch.bool and t.shape == (metric["n"],) and int(t.sum()) == metric["count"][name]
            for name, t in saved.items()), "Lost answer identities")


def run(root, parent, seed, method, device, *, until=STEPS, pin=None, mini=False):
    start = clock(device)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    cfg, tests, stream, banks = setup(parent, seed, method, device, mini)
    horizon = cfg["readings"][-1]
    require(until in cfg["readings"][1:], "Expected a registered checkpoint boundary")
    file = root/"restart.pt"
    if pin is None:
        root.mkdir()
        setup_time = clock(device)-start
        agreement = first_agreement(parent, cfg, banks, stream[0], device)
        proof = split_test(root, parent, cfg, banks, stream, device)
        nets, opts, state = begin(parent, seed, method, device, mini)
        count = sum(p.numel() for p in nets[0].parameters())
        require((mini or count == 30451712) and state["model"] == cfg["parent_model"]
                and all(p.requires_grad and p.dtype == torch.float32 for p in nets[0].parameters()),
                "Expected all FP32 parameters")
        report = dict(design=cfg, parameters=count, agreement=agreement, split=proof,
                      setup_s=setup_time, proof_s=clock(device)-start-setup_time,
                      rows=[], flags=None, resumes=[])
        elapsed = eval_s = 0.
        last = -1
    else:
        require(not (root/"run.json").exists(), "Already complete")
        nets, opts, report = resume(file, pin, cfg, device)
        verify_flags(report)
        row = report["rows"][-1]
        last = row["offset"]
        require(last in cfg["readings"][1:-1] and last < until and row["step"] == last+cfg["start"]
                and [r["offset"] for r in report["rows"]] == [s for s in cfg["readings"] if s <= last]
                and json.loads((root/f"seal-{last}.json").read_text())["sha256"] == pin,
                "Not a committed boundary")
        elapsed, eval_s = row["train_s"], row["eval_s"]
        report["resumes"].append(dict(offset=last, setup_s=clock(device)-start))
    for boundary in cfg["readings"]:
        if boundary <= last or boundary > until:
            continue
        step = cfg["start"]+boundary
        row = dict(offset=boundary, step=step)
        if boundary:
            values = []
            mark = clock(device)
            for j in range(last, boundary):
                values.append(advance(nets, opts, method, banks, stream[j], j))
                if j == 1:
                    elapsed += clock(device)-mark
                    require(synced(nets, opts, step=cfg["start"]+2, device=device) == report["split"],
                            "Measured run diverged from the two-step proof")
                    mark = clock(device)
            elapsed += clock(device)-mark
            stats = torch.stack(values)
            row.update(first_lr=learning_rate(last), last_lr=learning_rate(boundary-1),
                       answer_loss=float(stats[:, :, 0].mean()),
                       gradient_norm=stats[:, :, 1].mean(0).tolist(),
                       clipped=(stats[:, :, 1] > 1).sum(0).tolist())
        pins = synced(nets, opts, step, device)
        mark = clock(device)
        source = parent["run"]["rows"][-1]["scores"] if not boundary and not mini else None
        metrics, flags = evaluate(nets[0], tests, device, report["flags"], source)
        eval_s += clock(device)-mark
        require(synced(nets, opts, step, device) == pins, "Evaluation changed the model or RNG")
        row.update(train_s=elapsed, eval_s=eval_s, pins=pins, metrics=metrics)
        if device == "cuda":
            row.update(peak_allocated_B=torch.cuda.max_memory_allocated(),
                       peak_reserved_B=torch.cuda.max_memory_reserved())
        report["rows"].append(row)
        report["flags"] = flags
        verify_flags(report)
        last = boundary
        print(seed, method, step, "fresh exact/strict", *(tuple(
            metrics["fresh/"+k]["count"][c] for c in ("exact", "strict"))
            for k in ("26", "familiar", "omitted")), "train", round(elapsed, 2),
            "eval", round(eval_s, 2), flush=True)
        if boundary:
            mark = clock(device)
            pin = store(file, capture(nets, opts, report, device), mutable=True)
            seal = dict(offset=last, sha256=pin, bytes=file.stat().st_size, model=pins["model"],
                        save_s=clock(device)-mark)
            write_new(root/f"seal-{last}.json", seal)
    require(last == until, "Incomplete screen")
    if until == horizon:
        seals = [json.loads((root/f"seal-{k}.json").read_text()) for k in cfg["readings"][1:]]
        result = {k: v for k, v in report.items() if k != "flags"}
        result.update(seals=seals, max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      last_invocation_s=clock(device)-start)
        write_new(root/"run.json", result)
    return report, pin


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("parent", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("--seed", type=int, required=True, choices=PARENTS)
    parser.add_argument("--method", choices=METHODS, required=True)
    parser.add_argument("--until", type=int, choices=READINGS[1:], default=STEPS)
    parser.add_argument("--resume-sha")
    a = parser.parse_args()
    if (torch.cuda.device_count() != 1 or os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8"
            or a.parent.resolve().is_relative_to(a.root.resolve()) or a.root.is_symlink()):
        parser.error("Need an isolated run directory and one allocated GPU")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.cuda.set_per_process_memory_fraction(.55)
    parent = read_parent(a.parent, a.seed)
    run(a.root, parent, a.seed, a.method, "cuda", until=a.until, pin=a.resume_sha)


if __name__ == "__main__":
    main()
