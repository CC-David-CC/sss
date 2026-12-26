"""Practice-only routing supervision on a shared, verified copy checkpoint."""

import argparse
import json
from pathlib import Path

import torch
from torch.nn import functional as F

from sss.records import digest
from sss.suites.ascii_school.dnpa_generalization import panel_ids
from sss.suites.ascii_school.dnpa_routes import routing_panels
from .dnpa_context import clock
from .dnpa_probe import identity
from .dnpa_regularization import full_match, minibatch, read, save, write
from .dnpa_student import Student, batch
from .dnpa_train import schedule, score

PARENTS = {
    6201: "030252a3b6f992815fd356cee38a206a2a4c7c6e59efc511fef67fe36c7b03d0",
    6202: "8ccbbd55f29b77ca11189d1fcbb5999c56f076e14d508e5701662f1c97cf8c10",
    6203: "d17deb4e8e2aafc69cea6e7d9fc82bb46fbde4839d00bbf8edffd5ec63d089d3",
}
ARMS = ("router", "decoder", "producer", "joint", "router_ce0", "joint_ce0")
STEPS = (0, 48, 96, 192, 288, 384)


def parent(root, seed):
    path = root / f"{seed}-zero"
    receipt = json.loads((path / "receipt-384.json").read_text())
    state = read(path / "step-384.pt", receipt["sha256"])
    if (state["cursor"] != 384 or state["contract"]["seed"] != seed
            or state["contract"]["arm"] != "zero"):
        raise ValueError("Wrong copy parent")
    model = Student()
    model.load_state_dict(state["model"])
    if identity(model) != PARENTS[seed]:
        raise ValueError("Parent weights changed")
    return state["model"]


def route_weight(arm, step):
    if arm not in ARMS or not 1 <= step <= 384:
        raise ValueError("Invalid routing treatment")
    return 0. if arm.endswith("_ce0") else max(0., min(1., (192 - step) / 96))


class Routing:
    def __init__(self, seed, arm, base, device):
        torch.manual_seed(seed)
        model = Student()
        model.load_state_dict(base)
        self.model = model.to(device)
        self.arm, self.device, self.step = arm, device, 0
        kind = arm.split("_")[0]
        addresses, values = [], []
        for name, p in model.named_parameters():
            module = name.split(".")[0]
            if module in ("entity", "rel", "match"):
                addresses.append(p)
                continue
            is_value = module in ("digit", "producer")
            active = kind == "joint" or kind == ("producer" if is_value else "decoder")
            p.requires_grad_(active)
            if active:
                values.append(p)
        self.opt = torch.optim.AdamW([dict(params=addresses, lr=.005),
                                      dict(params=values, lr=.0002)], weight_decay=.01)

    def update(self, data):
        self.opt.zero_grad(set_to_none=True)
        net = self.model.train()
        aux = route_weight(self.arm, self.step + 1)
        scores = []
        _, w = net.route(data["facts"], data["start"], data["paths"], "ste", scores=scores)
        logits = net.teacher(w @ net.produce(data["facts"]), data["answer"])
        token = F.cross_entropy(logits.flatten(0, -2), data["answer"].flatten())
        loss = token
        if aux:
            choices = torch.stack(scores, 2)
            loss = loss + aux * F.cross_entropy(choices.flatten(0, -2),
                                                data["truth"].flatten(), ignore_index=-1)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
        self.opt.step()
        self.step += 1
        return float(token.detach())

    def snapshot(self, spec):
        return dict(spec=spec, step=self.step, weights={n: p.detach() for n, p in
                    self.model.named_parameters() if p.requires_grad}, optimizer=self.opt.state_dict(),
                    cpu_rng=torch.get_rng_state(),
                    cuda_rng=torch.cuda.get_rng_state() if self.device == "cuda" else None)


def trajectory(run, practice, validation, indices):
    seconds = 0.
    for step in STEPS:
        costs = []
        start = clock(run.device)
        while run.step < step:
            costs.append(run.update(minibatch(practice, indices[run.step])))
        seconds += clock(run.device) - start
        metrics, _ = score(run.model, validation, "ste")
        yield dict(step=step, student=identity(run.model), validation=metrics, train_s=seconds,
                   nll=sum(costs) / len(costs) if costs else None)


def train(root, seed, arm, base, inputs, ids, device, reserve):
    path = root / f"{seed}-{arm}"
    path.mkdir()
    order = schedule(seed, 1536, 384)
    indices = torch.tensor(order, device=device)
    warm = Routing(seed, arm, base, device)
    for idx in indices[:3]:
        warm.update(minibatch(inputs[0], idx))
    score(warm.model, inputs[1], "ste")
    del warm
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    start = clock(device)
    run = Routing(seed, arm, base, device)
    spec = dict(seed=seed, arm=arm, parent=PARENTS[seed], panels=ids, order=digest(order),
                trainable=sum(p.numel() for p in run.model.parameters() if p.requires_grad),
                torch=str(torch.__version__), device=device)
    rows = list(trajectory(run, *inputs, indices))
    checksum = save(path / "end.pt", run.snapshot(spec), reserve)
    wall = clock(device) - start
    if not full_match(read(path / "end.pt", checksum), run.snapshot(spec)):
        raise ValueError("Endpoint save changed state")
    write(path / "curve.json", dict(spec=spec, rows=rows, checksum=checksum, wall_s=wall,
                                    peak=torch.cuda.max_memory_allocated() if device == "cuda" else None))
    print(seed, arm, [(r["validation"]["routes"], r["validation"]["correct"]) for r in rows],
          round(wall, 3), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("parent", type=Path)
    p.add_argument("root", type=Path)
    p.add_argument("--seed", type=int, choices=PARENTS, nargs="+", required=True)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--reserve", type=int, required=True)
    p.add_argument("--arms", nargs="+", choices=ARMS)
    args = p.parse_args()
    if args.reserve < 0:
        p.error("Invalid reserve")
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    groups = routing_panels()
    ids = panel_ids(groups)
    print(ids, flush=True)
    inputs = tuple(batch(groups[k], args.device) for k in ("practice", "validation"))
    args.root.mkdir(exist_ok=True)
    for seed in args.seed:
        base = parent(args.parent, seed)
        offset = 2 * (seed - 6201)
        for arm in args.arms or ARMS[offset:] + ARMS[:offset]:
            train(args.root, seed, arm, base, inputs, ids, args.device, args.reserve)


if __name__ == "__main__":
    main()
