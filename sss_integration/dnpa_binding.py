"""Matched exact and semantic feedback for binding a query to a packet tag."""

import argparse
import json
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.dnpa_binding import ARMS, BUDGETS, SEEDS, STEPS, binding_data, schedule
from .dnpa_context import clock, step_optimizer
from .dnpa_field_train import Fields, address, encode, losses
from .dnpa_probe import identity, logp
from .dnpa_readers import ROUTERS, frozen
from .dnpa_regularization import full_match, minibatch, read, save, write


def tensors(rows, device):
    return dict(encode(rows, device), tags=torch.tensor([r["tags"] for r in rows], device=device),
                oracle=torch.tensor([r["oracle_tag"] for r in rows], device=device))


def inputs(net, data):
    values, row = address(net, data)
    tag = data["tags"].gather(1, row[:, None]).squeeze(1)
    return values, tag


class Binding(Fields):
    def __init__(self):
        super().__init__()
        self.gate = nn.Parameter(torch.zeros(4))

    def forward(self, values, tag, q, masked):
        slots = super().forward(values)
        key = 2*q + (0*tag if masked else tag)
        w = self.gate[key].sigmoid()
        late = torch.lerp(slots[:, 1], slots[:, 2], w[:, None, None])
        return torch.stack((slots[:, 0], late), 1), w


def derivative(net, packet, target):
    leaf = packet.detach().requires_grad_()
    nll = losses(net, leaf.sum(1), target)
    return torch.autograd.grad(nll.sum(), leaf)[0], nll.detach()


def local_credit(net, late, values, tag, query, permutation, arm):
    candidates = values[:16, 1:]
    refs = net.produce(torch.stack((0*candidates, 0*candidates, candidates), -1))
    use = (tag ^ query)[:16]
    if arm == "shuffle":
        use = use[permutation]
    target = refs[torch.arange(16, device=values.device), use]
    if arm == "uniform":
        target = refs.mean(1)
    leaf = late.detach().requires_grad_()
    local = (leaf[:16].sum(1) - target).square().mean(-1).sum()
    return torch.autograd.grad(local, leaf)[0], use


def labels(data, query):
    field = data["oracle"] ^ query
    b = torch.arange(len(query), device=query.device)
    return data["answer"][b, field+1], field


class Run:
    def __init__(self, net, seed, arm, device):
        self.net, self.device, self.arm = net, device, arm
        torch.manual_seed(3000+seed)
        self.model = Binding().to(device)
        self.opt = torch.optim.AdamW([dict(params=self.model.banks.parameters(), lr=.005),
                                      dict(params=[self.model.gate], lr=.2)], weight_decay=.01)
        self.step = 0

    def update(self, d, entry):
        arm, net = self.arm, self.net
        q, perm = [torch.tensor(entry[k], device=self.device) for k in ("query", "permutation")]
        start = clock(self.device)
        self.opt.zero_grad(set_to_none=True)
        values, tag = inputs(net, d)
        packet, w = self.model(values, tag, q, arm == "query")
        ready, _ = derivative(net, packet[:, 0], d["answer"][:, 0])
        signal, use = local_credit(net, packet[:, 1], values, tag, q, perm, arm)

        def apply(grad):
            packet.backward(torch.stack((ready / 32, grad / 16), 1))
            step_optimizer(self.opt, self.model.parameters())

        if arm not in ("exact", "query"):
            apply(signal * (arm != "ready"))
        release = clock(self.device)
        answer, field = labels(d, q)
        late, nll = derivative(net, packet[:, 1], answer)
        feedback = clock(self.device)
        if arm in ("exact", "query"):
            late = late.clone()  # The sum over slots can return an expanded gradient.
            late[16:] = 0
            apply(late)
        end = clock(self.device)
        self.step += 1
        if not torch.equal(tag, d["oracle"]):
            raise ValueError("Ineligible practice routing error")
        return dict(step=self.step, fields=field[:16].tolist(), use=use.tolist(),
                    nll=[float(nll[field == j].mean()) for j in (0, 1)],
                    lead=None if arm in ("exact", "query") else feedback-release, total=end-start)

    def state(self, spec):
        return dict(spec=spec, step=self.step, weights=self.model.state_dict(), opt=self.opt.state_dict(),
                    cpu=torch.get_rng_state(), cuda=torch.cuda.get_rng_state() if self.device == "cuda" else None)


@torch.no_grad()
def evaluate(run, panel):
    net = run.net
    start = clock(run.device)
    cases = {}
    for name in (*panel, "query_flip", "tag_flip", "joint_flip"):
        d = panel.get(name, panel["original"])
        values, tag = inputs(net, d)
        b = torch.arange(len(tag), device=tag.device)
        q = (b // 12) % 2
        switch = int(name in ("tag_flip", "joint_flip"))
        q = q ^ int(name in ("query_flip", "joint_flip"))
        packet, w = run.model(values, tag ^ switch, q, run.arm == "query")
        target, field = labels(d, q ^ switch)
        code = packet[:, 1].sum(1)
        output = net.greedy(code)
        hits = (output == target).all(-1)
        likelihood = logp(net, code, target)
        cases[name] = (code, output, hits, target, likelihood, w)
        if name == "original":
            ready = packet[:, 0].sum(1)
            ready_hits = (net.greedy(ready) == d["answer"][:, 0]).all(-1)
            confidence = logp(net, code, output).exp()
            result = dict(ready=int(ready_hits.sum()), ready_nll=float(losses(net, ready, d["answer"][:, 0]).mean()),
                          correct=int(hits.sum()), nll=float(-likelihood.mean()/5),
                          nll_fields=[float(-likelihood[field == j].mean()/5) for j in (0, 1)],
                          gate=int(((w > .5) == field.bool()).sum()),
                          brier=float(((confidence-hits.float())**2).mean()), edits={})
            groups = hits.clone()
            continue
        state, original, base, truth, before, gate = cases["original"]
        groups &= hits
        row = dict(correct=int(hits.sum()), both=int((base & hits).sum()),
                   flips=int((original != output).any(-1).sum()),
                   gate_delta=float((gate-w).abs().mean()), state_delta=float((state-code).norm(dim=1).mean()))
        changed = name in ("key", "relation", "needed", "query_flip", "tag_flip")
        if not bool(((target != truth).any(-1) == changed).all()):
            raise ValueError("Wrong intervention")
        if changed:
            a = before - logp(net, state, target)
            z = logp(net, code, truth) - likelihood
            row.update(before=float(a.mean()), after=float(z.mean()), directional=int(((a > 0) & (z < 0)).sum()))
        result["edits"][name] = row
    result.update(groups=int(groups.sum()), mask=groups.int().tolist(),
                  answer_mask=cases["original"][2].int().tolist(), probe_s=clock(run.device)-start)
    return result


def trajectory(run, practice, valid, order):
    for step in STEPS:
        history = []
        while run.step < step:
            e = order[run.step]
            history.append(run.update(minibatch(practice, torch.tensor(e["order"], device=run.device)), e))
        scores = evaluate(run, valid)
        yield dict(step=step, model=identity(run.model), validation={k: scores[k] for k in
                   ("ready", "correct", "groups", "gate", "nll", "nll_fields")}), history


def select(curves):
    for step in (16, 24, 32):
        counts = {k: next(r["validation"]["groups"] for r in rows if r["step"] == step)
                  for k, rows in curves.items()}
        if counts["exact"] >= 48 and counts["exact"] - max(counts["uniform"], counts["query"]) >= 20:
            return step, True
    return 24, False


def main(run_type=Run, *, arms=ARMS, forecast=False):
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("pilot", "train", "probe"))
    for name in ("v2", "v3", "root"):
        p.add_argument(name, type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--reserve", required=True, type=int)
    args = p.parse_args()
    if args.reserve < 0:
        p.error("Invalid reserve")
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    pilot = args.mode == "pilot"
    probe = args.mode == "probe"
    splits = ("practice", "validation") + (("heldout",) if probe else ())
    data, ids = binding_data(splits, forecast=forecast)
    print(ids, flush=True)
    practice = tensors(data["practice"]["original"], args.device)
    def panel(key):
        return {k: tensors(v, args.device) for k, v in data[key].items()}
    valid = panel("validation")
    if pilot:
        args.root.mkdir()
        net = frozen(args.v2, args.v3, 6201, args.device)
        curves = {}
        for arm in ("exact", "uniform", "query"):
            run = run_type(net, 6199, arm, args.device)
            rows = [r for r, _ in trajectory(run, practice, valid, schedule(6199, "balanced"))]
            curves[arm] = rows
            print(arm, [r["validation"]["groups"] for r in rows], flush=True)
        middle, passed = select(curves)
        write(args.root / "pilot.json", dict(curves=curves, panels=ids, middle=middle, passed=passed))
        print(middle, passed)
        return
    calibration = json.loads((args.root / "pilot.json").read_text())
    if probe:
        held = panel("heldout")
        held_id = ids.pop("heldout")
    if (calibration["panels"] != ids or
            select(calibration["curves"]) != (calibration["middle"], calibration["passed"])):
        raise ValueError("Invalid calibration")
    for i, seed in enumerate(SEEDS):
        net = frozen(args.v2, args.v3, seed, args.device)
        for budget in BUDGETS:
            order = schedule(seed, budget)
            for arm in arms[2*i:] + arms[:2*i]:
                path = args.root / f"{seed}-{budget}-{arm}"
                spec = dict(arm=arm, budget=budget, seed=seed, parent=ROUTERS[seed], panels=ids,
                            order=digest(order), pilot=digest(calibration), torch=str(torch.__version__))
                if not probe:
                    path.mkdir()
                    warm = run_type(net, seed, arm, args.device)
                    for e in order[:2]:
                        warm.update(minibatch(practice, torch.tensor(e["order"], device=args.device)), e)
                    evaluate(warm, valid)
                    del warm
                run = run_type(net, seed, arm, args.device)
                start = clock(args.device)
                rows, events, observations = [], [], []
                for row, trace in trajectory(run, practice, valid, order):
                    rows.append(row)
                    events.extend(trace)
                    if probe:
                        observations.append(evaluate(run, held))
                if not probe:
                    checksum = save(path / "end.pt", run.state(spec), args.reserve)
                    write(path / "events.json", events)
                    seconds = clock(args.device)-start
                    if not full_match(run.state(spec), read(path / "end.pt", checksum)):
                        raise ValueError("Invalid save")
                    write(path / "curve.json", dict(spec=spec, rows=rows, seconds=seconds, checksum=checksum))
                    print(path.name, [x["validation"]["groups"] for x in rows], flush=True)
                else:
                    curve = json.loads((path / "curve.json").read_text())
                    trace = json.loads((path / "events.json").read_text())
                    replay_keys = ("step", "fields", "use", "nll") + (("settled", "prediction", "decision", "actual", "correction") if forecast else ())
                    if (curve["spec"] != spec or rows != curve["rows"]
                            or any(a[k] != b[k] for a, b in zip(events, trace, strict=True)
                                   for k in replay_keys)
                            or not full_match(run.state(spec), read(path / "end.pt", curve["checksum"]))):
                        raise ValueError("Practice replay mismatch")
                    write(path / "replay.json", dict(heldout=held_id, observations=observations))
                    print(path.name, [x["groups"] for x in observations], flush=True)


if __name__ == "__main__":
    main()
