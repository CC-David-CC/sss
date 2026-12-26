"""Read-only evaluation of frozen paired packet checkpoints."""

import argparse
from dataclasses import astuple
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import torch
from torch.nn import functional as F

from sss.records import digest, file_sha256
from sss.suites.ascii_school.dnpa_pairs import contrasts, panels, Table
from .dnpa_student import Predictors, Student, batch, observe
from .dnpa_train import schedule, score


def agreement(estimate, target):
    """Micro relative squared error, plus mean per-table cosine when defined."""
    x, y = estimate.expand_as(target).flatten(1).double(), target.flatten(1).double()
    error = (x - y).square().sum()
    ref = y.square().sum()
    lengths = x.norm(dim=1) * y.norm(dim=1)
    valid = lengths > 0
    signs = (x != 0) & (y != 0)
    return dict(mse=float(error / y.numel()), ratio=float(error / ref) if ref else None,
                cosine=float(((x * y).sum(1)[valid] / lengths[valid]).mean()) if valid.any() else None,
                defined=int(valid.sum()), nonzero=int(signs.sum()),
                opposite=int(((x * y < 0) & signs).sum()),
                slope=float((x * y).sum() / ref) if ref else None)


def independent(model, packet, weights, answer):
    """Direct reference for the mean objective with one or more consumers."""
    leaf = packet.detach().requires_grad_()
    logits = model.teacher(weights.detach() @ leaf, answer)
    loss = F.cross_entropy(logits.flatten(0, -2), answer.flatten())
    return torch.autograd.grad(loss, leaf)[0] * len(packet)


def credit_probe(model, heads, data, mode, extra):
    packet, _, parts, weights, _ = observe(model, data, mode, False)
    with torch.no_grad():
        _, third = model.route(extra["facts"], extra["start"], extra["paths"], mode)
        weights = torch.cat((weights, third), 1)
        answers = torch.cat((data["answer"], extra["answer"]), 1)
    references = [independent(model, packet, weights[:, :n], answers[:, :n]) for n in (1, 2, 3)]
    for n in (1, 2):
        torch.testing.assert_close(references[n - 1], parts[:, :n].mean(1), atol=2e-6, rtol=1e-4)
    with torch.no_grad():
        outputs = heads(packet, weights)
        routed = outputs.pop("conditioned")
        shuffled = heads(packet, weights.roll(1, 0))["conditioned"]
        outputs.update(zero=torch.zeros_like(packet), mean=(heads.total / heads.count).float())
        result = {}
        for name, count in (("single", 1), ("shared", 2), ("triple", 3)):
            target = references[count - 1]
            guesses = dict(outputs, gated=routed[:, :count].mean(1),
                           shifted=shuffled[:, :count].mean(1))
            result[name] = {k: agreement(v, target) for k, v in guesses.items()}
        result["query_change"] = agreement(routed[:, 0] - routed[:, 1], parts[:, 0] - parts[:, 1])
        result["opposing"] = int(((parts[:, 0] * parts[:, 1]).sum((1, 2)) < 0).sum())
        return result


def logp(model, read, answers):
    logits = model.teacher(read, answers)
    return logits.log_softmax(-1).gather(-1, answers.unsqueeze(-1)).squeeze(-1).sum(-1)


def development(tables, device):
    cases = [contrasts(t, i) for i, t in enumerate(tables)]
    groups = {"original": [Table(t.facts, t.start, t.paths[:1]) for t in tables]}
    groups.update({k: [row[k][0] for row in cases] for k in cases[0]})
    inverse = [row["ids"][1] for row in cases]
    return {k: batch(v, device) for k, v in groups.items()}, inverse


def inverse_tokens(tokens, maps):
    """Extend the node bijection deterministically. Preserve malformed strings."""
    result = []
    for row, ids in zip(tokens.tolist(), maps, strict=True):
        raw = bytes(row[1:4])
        remaining = sorted(set(range(256)) - set(ids.values()))
        extension = dict(zip(sorted(set(range(256)) - ids.keys()), remaining, strict=True))
        number = (ids | extension).get(int(raw)) if raw.isdigit() and row[0] == 78 else None
        if number is None:
            result.append(row)
        else:
            result.append([row[0], *f"{number:03d}".encode(), row[4]])
    return torch.tensor(result, device=tokens.device)


@torch.no_grad()
def intervene(model, mode, groups, inverse):
    report = {}
    for name, data in groups.items():
        packet = model.produce(data["facts"])
        path, weights = model.route(data["facts"], data["start"], data["paths"], mode)
        read = (weights @ packet)[:, 0]
        prediction = model.greedy(read)
        target = data["answer"][:, 0]
        hits = (prediction == target).all(-1)
        route = path[:, 0].argmax(-1)
        active = data["truth"][:, 0] >= 0
        retrieved = data["facts"][..., 2].gather(1, route)
        sources = data["facts"][..., 0].gather(1, route)
        relations = data["facts"][..., 1].gather(1, route)
        keys = 3 * sources + relations
        if name == "original":
            base, base_hits, base_read, base_target = prediction, hits, read, target
            base_keys, base_retrieved = keys, retrieved
            all_hits = hits.clone()
            report[name] = dict(count=len(hits), correct=int(hits.sum()))
            continue
        all_hits &= hits
        if name == "ids":
            prediction = inverse_tokens(prediction, inverse)
            back = torch.tensor([[m.get(i, -1) for i in range(256)] for m in inverse],
                                device=read.device)
            keys = 3 * back.gather(1, sources) + relations
            retrieved = back.gather(1, retrieved)
        item = dict(correct=int(hits.sum()), both=int((base_hits & hits).sum()),
                    flips=int((prediction != base).any(-1).sum()),
                    read_l2=float((read - base_read).norm(dim=1).mean()),
                    active=active.sum(0).tolist(),
                    route_changes=((keys != base_keys) & active).sum(0).tolist(),
                    retrieved_changes=((retrieved != base_retrieved) & active).sum(0).tolist())
        if name in ("key", "relation", "needed"):
            before = logp(model, base_read, base_target) - logp(model, base_read, target)
            after = logp(model, read, base_target) - logp(model, read, target)
            item.update(before=float(before.mean()), after=float(after.mean()),
                        directional=int(((before > 0) & (after < 0)).sum()))
        report[name] = item
    return report, all_hits


@torch.no_grad()
def controls(model, data, mode):
    packet = model.produce(data["facts"])
    _, w = model.route(data["facts"], data["start"], data["paths"], mode)
    _, forced = model.route(data["facts"], data["start"], data["paths"], "fixed")
    _, shuffled = model.route(data["facts"], data["start"].roll(6), data["paths"].roll(6, 0), mode)
    generator = torch.Generator(device="cpu").manual_seed(3201)
    order = torch.rand(len(packet), packet.size(1), generator=generator).argsort(1).to(packet.device)
    random_read = w @ packet.gather(1, order.unsqueeze(-1).expand_as(packet))
    reads = dict(no_input=torch.zeros_like(w @ packet), no_memory=w @ packet.mean(1, keepdim=True).expand_as(packet),
                 shuffled_query=shuffled @ packet, forced=forced @ packet,
                 swapped=w.flip(1) @ packet, random=random_read)
    return {k: int((model.greedy(v) == data["answer"]).all(-1).sum()) for k, v in reads.items()}


@torch.no_grad()
def passes(model, data, mode):
    packet = model.produce(data["facts"])
    routes, _ = model.route(data["facts"], data["start"], data["paths"], mode)
    lengths = (data["paths"] >= 0).sum(-1)
    previous = torch.zeros_like(lengths, dtype=torch.bool)
    result = []
    for depth in range(routes.size(2)):
        active = lengths > depth
        partial = routes[:, :, depth] + .1 * routes[:, :, :depth].sum(2)
        reads = partial @ packet
        generated = model.greedy(reads)
        hits = (generated == data["answer"]).all(-1)
        confidence = logp(model, reads, generated).exp()
        correct_route = (routes[:, :, depth].argmax(-1) == data["truth"][:, :, depth])
        result.append(dict(active=int(active.sum()), route=int((correct_route & active).sum()),
                           correct=int((hits & active).sum()), retained=int((previous & hits & active).sum()),
                           lost=int((previous & ~hits & active).sum()), gained=int((~previous & hits & active).sum()),
                           brier=float(((confidence - hits.float()) ** 2)[active].mean())))
        previous = hits
    return result


def identity(module):
    h = sha256()
    for name, value in sorted(module.state_dict().items()):
        h.update(name.encode())
        h.update(value.detach().contiguous().cpu().numpy().tobytes())
    return h.hexdigest()


def probe(root, device, groups, tasks, pairs):
    curve = [json.loads(line) for line in (root / "curve.jsonl").read_text().splitlines()]
    config, *measurements = curve
    mode = config["selector"]
    if config["panels"] != {k: digest([astuple(t) for t in v]) for k, v in groups.items()}:
        raise ValueError("Split mismatch")
    if config["order"] != digest(schedule(config["seed"], len(groups["practice"]), config["steps"])):
        raise ValueError("Order mismatch")
    if [m["step"] for m in measurements] != list(range(0, config["steps"] + 1, 24)):
        raise ValueError("Incomplete observations")
    model, heads = Student().to(device).eval(), Predictors().to(device).eval()
    validation = batch(groups["validation"], device)
    results = []
    for m in measurements:
        start = perf_counter()
        step = m["step"]
        path = root / "states" / f"step-{step}.pt"
        if file_sha256(path) != m["sha256"]:
            raise ValueError("Wrong checkpoint")
        state = torch.load(path, map_location=device, weights_only=True)
        if state["contract"] != config or state["step"] != step:
            raise ValueError("Wrong contract")
        model.load_state_dict(state["model"])
        heads.load_state_dict(state["heads"])
        if int(heads.count) != step * 32 * 2 * 24:
            raise ValueError("Training mean count")
        check, _ = score(model, validation, mode)
        if any(check[k] != m["validation"][k] for k in ("both", "correct", "routes", "by_hop")):
            raise ValueError("Validation replay changed")
        row, hits = score(model, tasks, mode)
        edits, families = intervene(model, mode, *pairs)
        row.update(step=step, edits=edits, controls=controls(model, tasks, mode),
                   student=identity(model), predictor=identity(heads),
                   passes=passes(model, tasks, mode),
                   all_correct=int(families.sum()))
        if step:
            row["credit"] = credit_probe(model, heads, tasks, mode, pairs[0]["key"])
        for label, value in (("answers", hits), ("groups", families)):
            row[label + "_mask"] = value.flatten().int().tolist()
        row["probe_s"] = perf_counter() - start
        results.append(row)
    return dict(config=config, curve=measurements, heldout=results)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("roots", type=Path, nargs="+")
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    groups = panels()
    tasks = batch(groups["heldout"], args.device)
    pairs = development(groups["heldout"], args.device)
    for root in args.roots:
        data = probe(root, args.device, groups, tasks, pairs)
        with (root / "probe.json").open("x") as out:
            json.dump(data, out, allow_nan=False)
        print(root.name, [(r["step"], r["correct"], r["all_correct"])
                          for r in data["heldout"]], flush=True)


if __name__ == "__main__":
    main()
