"""Equal work, partial credit and a demand reversal on separate payload fields."""

import argparse
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.chat import END_TURN
from sss.suites.ascii_school.dnpa_fields import ARMS, SEEDS, STEPS, fields, plan
from .dnpa_context import clock, step_optimizer
from .dnpa_probe import identity
from .dnpa_readers import ROUTERS, frozen
from .dnpa_regularization import full_match, minibatch, read, save, write


def encode(rows, device):
    def tensor(items):
        return torch.tensor(items, device=device)
    return dict(facts=tensor([r["facts"] for r in rows]), start=tensor([r["start"] for r in rows]),
                paths=tensor([[r["path"] + (-1,) * (3-len(r["path"]))] for r in rows]),
                values=tensor([r["values"] for r in rows]),
                answer=tensor([[list(f"N{x:03d}".encode())+[END_TURN] for x in r["targets"]] for r in rows]))


def address(net, data):
    path = data["paths"]
    routes, _ = net.route(data["facts"], data["start"], path, "ste")
    b = torch.arange(len(path), device=path.device)
    last = (path[:, 0] >= 0).sum(1) - 1
    index = routes[b, 0, last].argmax(-1)
    return data["values"][b, index], index


class Fields(nn.Module):
    def __init__(self):
        super().__init__()
        self.banks = nn.ModuleList(nn.Sequential(nn.Linear(30, 256), nn.GELU(),
                                                 nn.Linear(256, 256)) for _ in range(3))

    def forward(self, values):
        digits = torch.stack((values // 100, values // 10 % 10, values % 10), -1)
        code = F.one_hot(digits, 10).flatten(-2).float()
        slots = torch.stack([bank(code[:, i]) for i, bank in enumerate(self.banks)], 1)
        return slots.view(len(code), 3, 2, 128)


def losses(net, read, labels):
    logits = net.teacher(read, labels)
    return F.cross_entropy(logits.flatten(0, -2), labels.flatten(), reduction="none").view_as(labels).mean(-1)


def reader(net, packet, request, answer):
    leaf = packet.detach().requires_grad_()
    b = torch.arange(len(packet), device=packet.device)
    costs = losses(net, leaf[b, request].sum(1), answer[b, request])
    return costs.detach(), torch.autograd.grad(costs.sum(), leaf)[0]


def choose(arm, request, uniform, gains):
    # Fixed order breaks ties and is independent of table identity.
    rows = torch.arange(16, device=request.device)
    chosen = request
    if arm == "adaptive":
        rows = torch.argsort(gains[request - 1], descending=True, stable=True)[:16]
    if arm == "uniform":
        return rows, uniform
    if arm == "shifted":
        chosen = request.roll(16)
    return rows, chosen[rows]


def forecast(net, packet, values, rows, chosen):
    # The reference encoder sees only observed input payloads at a free read.
    # Any decomposition (a + d, b - d) has the same local objective.
    value = values[rows, chosen]
    target = net.produce(torch.stack((value * 0, value * 0, value), -1))
    leaf = packet.detach().requires_grad_()
    loss = (leaf[rows, chosen].sum(1) - target).square().mean(-1).sum()
    return torch.autograd.grad(loss, leaf)[0]


class Run:
    def __init__(self, net, seed, arm, device):
        self.net, self.arm, self.device = net, arm, device
        torch.manual_seed(seed + 2000)
        self.model = Fields().to(device)
        self.opt = torch.optim.AdamW(self.model.parameters(), lr=.005, weight_decay=.01)
        self.gains = torch.zeros(2, device=device)
        self.step = 0

    def update(self, data, entry):
        net, device = self.net, self.device
        request = torch.tensor(entry["request"], device=device)
        uniform = torch.tensor(entry["uniform"], device=device)
        now = lambda: clock(device)
        start = now()
        self.opt.zero_grad(set_to_none=True)
        values, _ = address(net, data)
        packet = self.model(values)
        ready, exact = reader(net, packet, request * 0, data["answer"])
        rows, selected = choose(self.arm, request, uniform, self.gains)
        provisional = forecast(net, packet, values, rows, selected)
        mask = torch.zeros_like(request).scatter_(0, rows, 1).view(-1, 1, 1, 1)
        def apply(signal):
            packet.backward(exact / 32 + signal / 16)
            step_optimizer(self.opt, self.model.parameters())
        if self.arm != "exact":
            apply(provisional * (self.arm != "ready"))
        release = now()
        late, target = reader(net, packet, request, data["answer"])
        feedback = now()
        if self.arm == "exact":
            apply(target * mask)
        with torch.no_grad():
            after = self.model(values).sum(2)
            b = torch.arange(32, device=device)
            settled = losses(net, after[b, request], data["answer"][b, request])
            # This observation can affect only later steps. All 32 outcomes
            # are included even when a request did not get one of the 16 writes.
            gain = late - settled
            by_field = torch.stack([gain[request == j].mean() for j in (1, 2)])
            self.gains.lerp_(by_field, .25)
        end = now()
        self.step += 1
        return dict(version=self.step-1, chosen=selected.tolist(), rows=rows.tolist(),
                    nll=float(late.mean()), ready_nll=float(ready.mean()), after=float(settled.mean()),
                    gains=self.gains.tolist(), released=release-start if self.arm != "exact" else None,
                    feedback=feedback-start, total=end-start)

    def snapshot(self, spec):
        return dict(spec=spec, step=self.step, weights=self.model.state_dict(), opt=self.opt.state_dict(),
                    gains=self.gains, cpu=torch.get_rng_state(),
                    cuda=torch.cuda.get_rng_state() if self.device == "cuda" else None)


@torch.no_grad()
def score(run, data):
    values, _ = address(run.net, data)
    read = run.model(values).sum(2)
    nll = losses(run.net, read, data["answer"])
    hits = (run.net.greedy(read) == data["answer"]).all(-1)
    return dict(correct=hits.sum(0).tolist(), nll=nll.mean(0).tolist())


def trajectory(run, order, practice, validation):
    for step in STEPS:
        history = []
        while run.step < step:
            entry = order[run.step]
            idx = torch.tensor(entry["indices"], device=run.device)
            history.append(run.update(minibatch(practice, idx), entry))
        yield dict(step=step, model=identity(run.model), validation=score(run, validation),
                   practice=score(run, {k: v[:192] for k, v in practice.items()})), history


def main(probe=None):
    p = argparse.ArgumentParser()
    for name in ("v2", "v3", "root"):
        p.add_argument(name, type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    if probe is None:
        p.add_argument("--reserve", type=int, required=True)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    data, ids = fields()
    print(ids, flush=True)
    if probe is None:
        if args.reserve < 0:
            p.error("Invalid disk reserve")
        args.root.mkdir()
    inputs = [encode(data[k]["original"], args.device) for k in ("practice", "validation")]
    heldout = {k: encode(x, args.device) for k, x in data["heldout"].items()} if probe else None
    for i, seed in enumerate(SEEDS):
        net = frozen(args.v2, args.v3, seed, args.device)
        order = plan(seed)
        for arm in ARMS[2*i:] + ARMS[:2*i]:
            spec = dict(panels=ids, parent=ROUTERS[seed], arm=arm, seed=seed, order=digest(order),
                        torch=str(torch.__version__), device=args.device)
            path = args.root / f"{seed}-{arm}"
            if probe:
                probe(path, spec, Run(net, seed, arm, args.device), order, inputs, heldout)
                continue
            path.mkdir()
            warm = Run(net, seed, arm, args.device)
            for e in order[:2]:
                warm.update(minibatch(inputs[0], torch.tensor(e["indices"], device=args.device)), e)
            del warm
            if args.device == "cuda":
                torch.cuda.reset_peak_memory_stats()
            start = clock(args.device)
            run = Run(net, seed, arm, args.device)
            history, rows = [], []
            for row, events in trajectory(run, order, *inputs):
                history.extend(events)
                rows.append(dict(row, wall=clock(args.device)-start))
            checksum = save(path / "end.pt", run.snapshot(spec), args.reserve)
            write(path / "history.json", history)
            seconds = clock(args.device) - start
            if not full_match(run.snapshot(spec), read(path / "end.pt", checksum)):
                raise ValueError("Save mismatch")
            write(path / "curve.json", dict(spec=spec, rows=rows, checksum=checksum, seconds=seconds,
                                            peak=torch.cuda.max_memory_allocated() if args.device == "cuda" else None))
            print(seed, arm, [r["validation"]["correct"] for r in rows], flush=True)


if __name__ == "__main__":
    main()
