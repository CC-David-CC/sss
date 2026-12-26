"""Partial exact feedback on a shared table with two separately executed readers."""

from dataclasses import dataclass
import json

import torch
from torch import nn
from torch.nn import functional as F

from .dnpa_context import clock, step_optimizer
from .dnpa_probe import identity
from .dnpa_regularization import read
from .dnpa_route_train import parent
from .dnpa_student import MANIFEST, Student, WIDTH

ARMS = ("ready", "exact", "delayed", "whole", "edge", "shuffled", "edge24",
        "native", "native_shuffled", "uniform")
ROUTERS = {
    6201: "2cb67f19ade11c6c4abf4a88a8ab707980253c99f86e334f312052d342076073",
    6202: "22a71b625b0203c3a609dded7c23b4be36c027a7f64eb0cee793f45bf3832df2",
    6203: "95f8a8df21aefe7559aace32e3bf3c0cce1f7845d6ba3eefda1a15fe9d0b1d49",
}


def frozen(v2, v3, seed, device):
    base = parent(v2, seed)
    path = v3 / f"{seed}-router"
    receipt = json.loads((path / "curve.json").read_text())
    state = read(path / "end.pt", receipt["checksum"])
    if state["step"] != 384 or state["spec"]["arm"] != "router" or state["spec"]["seed"] != seed:
        raise ValueError("Wrong route parent")
    model = Student()
    model.load_state_dict({**base, **state["weights"]})
    if identity(model) != ROUTERS[seed]:
        raise ValueError("Changed frozen model")
    return model.eval().requires_grad_(False).to(device)


@dataclass(frozen=True)
class Edge:
    execution: str
    version: int
    packet: int
    consumer: str


class Reconciliation:
    """Diagnostic ledger of one batched packet. No optimizer side effects."""
    def __init__(self, key, estimate):
        if key.consumer not in MANIFEST.consumers:
            raise ValueError("Unknown reader")
        self.key = key
        self.value = estimate.detach().clone()
        self.closed = False

    def settle(self, key, actual):
        if (self.closed or key != self.key or actual.shape != self.value.shape
                or actual.dtype != self.value.dtype or actual.device != self.value.device):
            raise ValueError("Invalid feedback")
        delta = actual.detach() - self.value
        torch.testing.assert_close(self.value + delta, actual.detach(), atol=1e-6, rtol=1e-5)
        self.closed = True
        return delta


def consume(model, packet, facts, starts, path, answer):
    """Execute just one lookup and one token loss, using the original value."""
    routes, w = model.route(facts, starts, path[:, None], "ste")
    leaf = packet.detach().requires_grad_()
    logits = model.teacher(w @ leaf, answer[:, None])
    nll = F.cross_entropy(logits.flatten(0, -2), answer.flatten(), reduction="none")
    costs = nll.view(len(packet), -1).mean(1)
    gradient, = torch.autograd.grad(costs.sum(), leaf)
    return gradient, costs.detach(), routes[:, 0]


def terminal(path, routes, facts, start):
    length = (path >= 0).sum(-1)
    row = torch.arange(len(path), device=path.device)
    prefix = routes * (torch.arange(path.size(1), device=path.device) < (length - 1)[:, None])[..., None]
    last = routes[row, (length - 2).clamp_min(0)].argmax(-1)
    node = torch.where(length > 1, facts[row, last, 2], start)
    return node, prefix.sum(1), path[row, length - 1]


class Forecast(nn.Module):
    def __init__(self):
        super().__init__()
        self.address = nn.Linear(64, 64, bias=False)
        # Operation, task length, reader identity, degree, request and shared-prefix role.
        self.local = nn.Sequential(nn.Linear(WIDTH + 3 + 3 + 2 + 2 + 64 + 1, 192),
                                   nn.GELU(), nn.Linear(192, WIDTH))
        self.whole = nn.Sequential(nn.Linear(WIDTH, 128), nn.GELU(), nn.Linear(128, WIDTH))
        for head in (self.local, self.whole):
            nn.init.zeros_(head[-1].weight)
            nn.init.zeros_(head[-1].bias)

    def forward(self, model, packet, facts, start, path, ready_routes, reader, shuffle):
        x = packet.detach()
        src, rel, _ = facts.unbind(-1)
        node, prefix, op = terminal(path, ready_routes, facts, start)
        if shuffle:
            # Roll terminal requests across the batch, keeping the packet fixed.
            node, op = node.roll(1), op.roll(1)
        request = model.entity(node) + model.rel(op)
        keys = model.entity(src) + model.rel(rel)
        logits = (keys * self.address(request)[:, None]).sum(-1) / 8
        use = logits.softmax(-1)
        weights = use.detach() + .1 * prefix
        role = F.one_hot(torch.full_like(node, reader), 2)
        inputs = torch.cat(((weights[:, None] @ x).squeeze(1), F.one_hot(op, 3),
                            F.one_hot((path >= 0).sum(1) - 1, 3), role,
                            F.one_hot(rel.max(1).values - 1, 2), request, prefix.sum(1, keepdim=True)), 1)
        edge = weights.unsqueeze(-1) * self.local(inputs).unsqueeze(1) / 100
        return logits, edge, self.whole(x) / 1000


def semantic(packet, reference, usage):
    """Local consistency with a frozen input encoding, weighted by forecast use."""
    leaf = packet.detach().requires_grad_()
    loss = ((leaf - reference.detach()).square().mean(-1) * usage.detach()).sum()
    return torch.autograd.grad(loss, leaf)[0]


class Experiment:
    def __init__(self, seed, arm, anchor, device):
        if arm not in ARMS:
            raise ValueError("Unknown arm")
        self.arm, self.device, self.anchor = arm, device, anchor
        self.name = f"{seed}-{arm}"
        torch.manual_seed(seed + 1000)
        self.net = Student().to(device)
        for name in ("entity", "rel", "match", "decoder", "token", "position"):
            setattr(self.net, name, getattr(anchor, name))
        self.up = [p for p in self.net.parameters() if p.requires_grad]
        self.head = Forecast().to(device)
        self.opt = torch.optim.AdamW(self.up, lr=.001, weight_decay=.01)
        self.fit = torch.optim.AdamW(self.head.parameters(), lr=.003, weight_decay=.01)
        self.step, self.queue = 0, None

    def update(self, data):
        model, arm, v = self.net, self.arm, self.step
        first, last = v % 2, 1 - v % 2
        facts, start, paths = data["facts"], data["start"], data["paths"]
        if paths.size(1) != 2:
            raise ValueError("Missing reader")
        tick = lambda: clock(self.device)
        begin = tick()
        self.opt.zero_grad(set_to_none=True)
        self.fit.zero_grad(set_to_none=True)
        packet = model.produce(facts)
        ready, a, routes = consume(model, packet, facts, start, paths[:, first], data["answer"][:, first])
        available = tick()
        logits, edge, whole = self.head(model, packet, facts, start, paths[:, last], routes,
                                        last, arm in ("shuffled", "native_shuffled"))
        use = logits.detach().softmax(-1)
        if arm in ("native", "native_shuffled", "uniform"):
            if arm == "uniform":
                use = torch.full_like(use, 1 / use.size(1))
            signal = semantic(packet, self.anchor.produce(facts), use)
        elif arm in ("edge", "shuffled", "edge24"):
            signal = edge.detach()
        elif arm == "whole":
            signal = whole.detach()
        else:
            signal = torch.zeros_like(ready)
        key = Edge(self.name, v, v, MANIFEST.consumers[last])
        ledger = Reconciliation(key, signal)
        predicted = tick()
        early = arm not in ("exact", "delayed")
        scale = 2 * len(packet)
        if early:
            packet.backward((ready + signal) / scale)
            step_optimizer(self.opt, self.up)
        released = tick()
        late, b, used = consume(model, packet, facts, start, paths[:, last], data["answer"][:, last])
        feedback = tick()
        if arm == "exact":
            packet.backward((ready + late) / scale)
            step_optimizer(self.opt, self.up)
        elif arm == "delayed":
            # Store a VJP at its own version. Never apply it to another packet's graph.
            current = torch.autograd.grad(packet, self.up, late / scale, retain_graph=True)
            packet.backward(ready / scale)
            if self.queue is not None:
                for p, g in zip(self.up, self.queue, strict=True):
                    p.grad.add_(g)
            step_optimizer(self.opt, self.up)
            self.queue = current
        settled = ledger.settle(key, late)
        row = torch.arange(len(packet), device=self.device)
        index = (paths[:, last] >= 0).sum(1) - 1
        target = used[row, index].argmax(-1)
        # Fit only on completed earlier-version observations. The native head
        # sees observed use, never the pending gradient or answer as a target.
        objective = None
        if arm in ("edge", "shuffled", "edge24", "native", "native_shuffled"):
            objective = F.cross_entropy(logits, target)
            if arm in ("edge", "shuffled") or (arm == "edge24" and v < 24):
                objective = objective + ((edge - late) * 1000).square().mean()
        elif arm == "whole":
            objective = ((whole - late) * 1000).square().mean()
        if objective is not None:
            objective.backward()
            step_optimizer(self.fit, self.head.parameters())
        self.step += 1
        end = tick()
        def norm(x):
            return x.flatten(1).norm(dim=1)
        trace = torch.stack((a, b, norm(ready), norm(signal), norm(late), norm(settled),
                             (late * signal).flatten(1).sum(1), use.argmax(1), target), 1)
        return dict(version=v, ready=MANIFEST.consumers[first], pending=key.consumer,
                    early=early, ready_s=available-begin, prediction_s=predicted-available,
                    release_s=released-begin, feedback_s=feedback-begin, end_s=end-begin,
                    rows=trace.tolist())
