"""Bounded matched packet training. No held-out scoring or adaptive selection."""

import argparse
from dataclasses import astuple
import json
from pathlib import Path
from random import Random
from time import perf_counter

import torch
from torch.nn import functional as F

from sss.records import digest, file_sha256
from sss.suites.ascii_school.dnpa_pairs import panels
from .dnpa_student import Predictors, Student, batch, observe

ARMS = ("bp", "dni", "conditioned", "zero", "scale", "noise", "drop10", "drop30")


def credit(arm, parts, estimates):
    exact = parts.mean(1)
    if arm == "zero":
        return None
    if arm == "dni":
        return estimates["dni"].detach()
    conditioned = estimates["conditioned"].detach().mean(1)
    if arm == "conditioned":
        return conditioned
    if arm in ("scale", "noise"):
        # Match the instantaneous RMS of this student's shadow predictor.
        # Noise preserves the projection onto exact and randomizes the residual.
        denom = exact.square().sum().clamp_min(1e-30)
        if arm == "scale":
            return exact * (conditioned.norm() / denom.sqrt())
        parallel = exact * ((conditioned * exact).sum() / denom)
        noise = torch.randn_like(exact)
        noise -= exact * ((noise * exact).sum() / denom)
        return parallel + noise * ((conditioned - parallel).norm() / noise.norm().clamp_min(1e-15))
    if arm not in ("bp", "drop10", "drop30"):
        raise ValueError("Unknown boundary treatment")
    return exact


@torch.no_grad()
def score(model, data, selector):
    model.eval()
    packet = model.produce(data["facts"])
    routes, weights = model.route(data["facts"], data["start"], data["paths"], selector)
    reads = weights @ packet
    answers = data["answer"]
    nll = F.cross_entropy(model.teacher(reads, answers).flatten(0, -2), answers.flatten())
    hits = (model.greedy(reads) == answers).all(-1)
    active = data["paths"] >= 0
    right = ((routes.argmax(-1) == data["truth"]) | ~active).all(-1)
    return dict(nll=float(nll), correct=int(hits.sum()), both=int(hits.all(-1).sum()),
                routes=int(right.sum()), count=hits.numel(),
                by_hop=[int(hits[active.sum(-1) == h].sum()) for h in range(1, active.size(-1) + 1)]), hits


def schedule(seed, size, steps):
    rng = Random(f"dnpa-schedule-v1/{seed}")
    ids = []
    while len(ids) < steps * 32:
        ids.extend(rng.sample(range(size), size))
    return [ids[i:i + 32] for i in range(0, steps * 32, 32)]


def run(out, seed, selector, arm, steps, device):
    out.mkdir(parents=True, exist_ok=False)
    torch.manual_seed(seed)
    model = Student({"drop10": .1, "drop30": .3}.get(arm, 0.)).to(device)
    heads = Predictors().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=.001, weight_decay=.01)
    reg = torch.optim.AdamW(heads.parameters(), lr=.001, weight_decay=.01)
    groups = panels()
    ids = schedule(seed, len(groups["practice"]), steps)
    contract = dict(seed=seed, selector=selector, arm=arm, steps=steps,
                    params=sum(p.numel() for p in model.parameters()),
                    extra=sum(p.numel() for p in heads.parameters()),
                    torch=str(torch.__version__), device=device, order=digest(ids),
                    panels={k: digest([astuple(t) for t in v]) for k, v in groups.items()})
    print(json.dumps(contract), flush=True)
    practice = batch(groups["practice"], device)
    validation = batch(groups["validation"], device)
    seen = {k: v[:192] for k, v in practice.items()}
    train_time = head_time = 0.
    losses = []
    previous = initial = None

    def now():
        if device == "cuda":
            torch.cuda.synchronize()
        return perf_counter()

    start = now()
    for step in range(steps + 1):
        if step:
            tick = now()
            model.train()
            idx = torch.tensor(ids[step - 1], device=device)
            data = {k: v.index_select(0, idx) for k, v in practice.items()}
            opt.zero_grad(set_to_none=True)
            reg.zero_grad(set_to_none=True)
            packet, loss, parts, weights, _ = observe(model, data, selector, True)
            begin = now()
            estimates = heads(packet, weights)
            update = credit(arm, parts, estimates)
            heads.fit(estimates, parts).backward()
            torch.nn.utils.clip_grad_norm_(heads.parameters(), 1., error_if_nonfinite=True)
            reg.step()
            head_time += now() - begin
            if update is not None:
                packet.backward(update / len(idx))
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
            opt.step()
            losses.append(float(loss))
            train_time += now() - tick
        if step % 24 and step != steps:
            continue
        fit, _ = score(model, seen, selector)
        val, hits = score(model, validation, selector)
        if initial is None:
            initial = previous = hits
        receipt = dict(step=step, fit=fit, validation=val, train_s=train_time,
                       head_s=head_time, window_nll=sum(losses) / len(losses) if losses else None,
                       acquired_retained=int((~initial & previous & hits).sum()),
                       lost=int((previous & ~hits).sum()), gained=int((hits & ~previous).sum()))
        previous = hits
        losses.clear()
        path = out / f"step-{step}.pt"
        torch.save(dict(contract=contract, step=step, model=model.state_dict(),
                        heads=heads.state_dict()), path)
        receipt.update(sha256=file_sha256(path), wall_s=now() - start)
        if device == "cuda":
            receipt["peak"] = torch.cuda.max_memory_allocated()
        print(json.dumps(receipt, allow_nan=False), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("selector", choices=("fixed", "ste"))
    p.add_argument("arm", choices=ARMS)
    p.add_argument("--steps", type=int, default=192, choices=(24, 48, 96, 192, 384))
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    run(**vars(args))


if __name__ == "__main__":
    main()
