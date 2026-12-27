"""Longer one-read trajectories on the same context arm and matched exposure."""

import argparse
import json
import os
from pathlib import Path
import resource

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.reader_context import ARMS, SEEDS
from sss.suites.ascii_school.reader_context_depth import (
    CELLS, END, PREFIX_STEPS, SAVES, STEPS, inputs, intermediate, schedule,
)
from sss.suites.ascii_school.structured_teaching import MASK
from .dnpa_probe import identity
from .reader_compose import encode, take
from .reader_context import advance, measure, packing
from .reader_substeps import initialized, verify_step
from .structured_horizon import restore, snapshot, store
from .structured_smoke import clock


@torch.inference_mode()
def census(net, bank, prior=None):
    """One standalone question per row. Inspect block four and the emitted answer."""
    net.eval()
    x, ops, y, loc, _ = bank
    if ops is not None or net.packet:
        raise ValueError("Expected causal one-read questions")
    position, logp, answers = [], [], []
    for query in x.split(32):
        mask = torch.full_like(query[:, 0], MASK)
        stages = net(query, None, mask)
        logits = stages[-1][0][:, 0]
        symbol = logits.argmax(-1)
        stop = net(query, None, symbol)[-1][0][:, 1].argmax(-1)
        position.append(stages[1][2])
        logp.append(logits.log_softmax(-1))
        answers.append(torch.stack((symbol, stop), 1))
    probs, logs, emitted = map(torch.cat, (position, logp, answers))
    top = probs.argmax(-1)
    query_ids = torch.arange(len(x), device=x.device)
    rows = x[:, 2:98].reshape(len(x), 24, 4)
    key, relation = (rows[query_ids, top, :2] == x[:, :2]).unbind(-1)
    right = top == loc[:, 0]
    symbol, stop = (emitted == y).unbind(-1)
    exact = symbol & stop
    if not torch.equal(key & relation, right):
        raise ValueError("Location disagrees with table")
    nll = F.nll_loss(logs, y[:, 0], reduction="none")
    score = dict(count=len(x), key=int(key.sum()), relation=int(relation.sum()),
                 row=int(right.sum()), exact=int(exact.sum()), symbol=int(symbol.sum()),
                 stop=int(stop.sum()), row_and_exact=int((right & exact).sum()),
                 top_ties=int(((probs == probs.max(-1, keepdim=True).values).sum(1) > 1).sum()),
                 row_mass=float(probs[query_ids, loc[:, 0]].mean()),
                 truth_mass=float((-nll).exp().mean()), symbol_nll=float(nll.mean()),
                 distinct=int(emitted[:, 0].bincount(minlength=32).gt(0).sum()))
    flags = torch.stack((right, exact)).cpu()
    if prior is not None:
        if prior.dtype != torch.bool or prior.shape != flags.shape:
            raise ValueError("Changed cohort")
        for name, a, b in zip(("location", "answers"), prior, flags, strict=True):
            score[name] = dict(kept=int((a & b).sum()), lost=int((a & ~b).sum()),
                               gained=int((~a & b).sum()), neither=int((~a & ~b).sum()))
    return score, flags


def write_new(path, payload):
    body = json.dumps(payload, sort_keys=True, allow_nan=False, separators=(",", ":"))+"\n"
    tmp = path.with_suffix(path.suffix+".partial")
    with tmp.open("x") as f:
        f.write(body)
        f.flush()
        os.fsync(f.fileno())
    os.link(tmp, path)
    tmp.unlink()


def run(root, cell, seed, device="cuda", *, resume=None, until=None, mini=False, cue=None):
    """Resume only this sealed trajectory with the same schedule and device."""
    begin = clock(device)
    steps = (0, 1, 2, 4) if mini else STEPS
    saves = (2, 4) if mini else SAVES
    prefixes = ((2, 4) if cue is not None else (4,)) if mini else PREFIX_STEPS
    if until is None:
        until = steps[-1]
    if until not in saves or cell not in CELLS or seed not in SEEDS:
        raise ValueError("Unknown boundary or treatment")
    if cue is not None and (cue not in ("explicit", "latent") or cell != "grouped-open8"):
        raise ValueError("Cue study requires grouped-open8")
    if resume is None:
        root.mkdir()
    elif not root.is_dir() or (root/"run.json").exists():
        raise ValueError("No unfinished study")
    path = root/"restart.pt"
    practice, fresh, probes, pins = inputs()
    stream = schedule(seed, cell)
    extended = intermediate(probes)
    design = dict(extra={k: digest([r.inputs() for r in v]) for k, v in extended.items()},
                  schema="sss.reader-context-depth.v1", seed=seed, cell=cell,
                  horizon=steps[-1], order=digest(stream), inputs=pins,
                  census=digest([r.inputs() for r in fresh]), mini=mini,
                  hardware=torch.cuda.get_device_name(0) if device == "cuda" else "CPU",
                  torch=str(torch.__version__), cuda=torch.version.cuda)
    practice_all = practice
    if mini:
        practice = practice[:32]
        stream = stream[:steps[-1]]
        if cue is None:
            stream = [[j % len(practice) for j in b] for b in stream]
        fresh = fresh[:16]
        extended = {k: v[:len(v)//24] for k, v in extended.items()}
        probes = {k: v[:len(v)//24] for k, v in probes.items()}
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    train_data = encode(practice, device)
    fresh_data = encode(fresh, device)
    banks = {k: encode(v, device) for k, v in probes.items()}
    extra = {k: encode(v, device) for k, v in extended.items()}
    batches = torch.tensor(stream, device=device)
    teaching, elapsed = train_data, 0.
    if cue is not None:
        from .reader_context_cues import evaluate, setup
        plans, teaching, batches = setup(design, cue, practice_all, batches, device)
    net, opt = initialized(seed, False, device, mini)
    count = sum(x.numel() for x in net.parameters())
    if not mini and (count != 30451712 or len(stream) != END):
        raise ValueError("Unexpected budget")
    run = dict(design=design, parameters=count, rows=[], flags={})
    if resume is not None:
        run = restore(path, resume, net, opt, design, False, device)
        prior = run["rows"][-1]["step"]
        verify_step(net, opt, prior)
        evidence = json.loads((root/f"seal-{prior}.json").read_text())
        if cue is not None:
            elapsed = evidence.pop("elapsed_s", 0)
            if not 0 < evidence.pop("save_s", 0) <= elapsed:
                raise ValueError("Invalid restart cost")
        if evidence != dict(step=prior, sha256=resume, model=identity(net)):
            raise ValueError("Checkpoint and seal disagree")
        if prior not in saves or prior >= until or [r["step"] for r in run["rows"]] != [
                s for s in steps if s <= prior]:
            raise ValueError("Invalid resume cursor")
        expected = {"practice", "fresh"}
        if cue is not None and prior >= prefixes[0]:
            expected.add("cue")
            check = run["flags"]["cue"]
            end = next(r for r in reversed(run["rows"]) if "cue" in r)
            if (check.dtype != torch.bool or check.shape != (len(plans["same"]),)
                    or int(check.sum()) != end["cue"]["7"]["strict"]):
                raise ValueError("Wrong cue flags")
        if set(run["flags"]) != expected:
            raise ValueError("Missing transition flags")
    rows = run["rows"]
    last = rows[-1]["step"] if rows else -1
    train_s = rows[-1]["train_s"] if rows else 0.
    eval_s = rows[-1]["eval_s"] if rows else 0.
    for step in steps:
        if step <= last or step > until:
            continue
        row = dict(step=step)
        if step:
            started = clock(device)
            with packing(net, *ARMS[cell.split("-")[1]], local=cue is not None):
                values = torch.stack([advance(net, opt, take(teaching, batches[i]))
                                      for i in range(last, step)])
            train_s += clock(device)-started
            verify_step(net, opt, step)
            row.update(dict(zip(("answer_loss", "hint_loss", "route_loss", "grad_norm",
                                 "objective"), values.mean(0).tolist(), strict=True)))
        started = clock(device)
        for group, bank in (("practice", train_data), ("fresh", fresh_data)):
            row[group], run["flags"][group] = census(net, bank, run["flags"].get(group))
        if step in prefixes:
            selected = {**banks, **extra} if step == steps[-1] else banks
            row["probes"], row["pairs"], _ = measure(net, selected, True, local=cue is not None)
            if cue is not None:
                row["cue"], run["flags"]["cue"] = evaluate(
                    net, plans, device, run["flags"].get("cue"), final=step == steps[-1])
                print("strict triples at seven", row["cue"]["7"]["strict"], flush=True)
        eval_s += clock(device)-started
        row.update(train_s=train_s, eval_s=eval_s, model=identity(net))
        if device == "cuda":
            row["peak_allocated_B"] = torch.cuda.max_memory_allocated()
            row["peak_reserved_B"] = torch.cuda.max_memory_reserved()
        rows.append(row)
        last = step
        print(design["cell"], seed, step, "key relation row exact",
              *(row["fresh"][k] for k in ("key", "relation", "row", "exact")),
              "train s", round(train_s, 2), "eval s", round(eval_s, 2), flush=True)
        if step in saves:
            if cue is not None:
                mark = clock(device)
            seal = store(path, snapshot(net, opt, design, run, device), mutable=True)
            evidence = dict(step=step, sha256=seal, model=row["model"])
            if cue is not None:
                end = clock(device)
                evidence.update(save_s=end-mark, elapsed_s=elapsed+end-begin)
            write_new(root/f"seal-{step}.json", evidence)
    if last != until:
        raise ValueError("Unfinished training")
    result = dict(design=design, parameters=count, rows=rows, checkpoint=seal,
                  resumed_at=None if resume is None else prior,
                  last_invocation_s=clock(device)-begin,
                  max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    if last == steps[-1]:
        if cue is not None:
            result["seals"] = [json.loads((root/f"seal-{s}.json").read_text()) for s in saves]
        write_new(root/"run.json", result)
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--seed", type=int, required=True, choices=SEEDS)
    p.add_argument("--cell", required=True, choices=CELLS)
    p.add_argument("--until", type=int, choices=SAVES, default=END)
    p.add_argument("--resume-sha")
    p.add_argument("--cue", choices=("explicit", "latent"), help="Separate locality study on grouped-open8")
    a = p.parse_args()
    if torch.cuda.device_count() != 1 or os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8":
        p.error("Expected one allocated GPU and CUBLAS_WORKSPACE_CONFIG=:4096:8")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.cuda.set_per_process_memory_fraction(min(.55, 5*2**30/torch.cuda.get_device_properties(0).total_memory))
    run(a.folder, a.cell, a.seed, resume=a.resume_sha, until=a.until, cue=a.cue)


if __name__ == "__main__":
    main()
