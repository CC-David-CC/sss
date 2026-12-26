"""Two-query packet student. The oracle selector is an explicit intervention."""

import torch
from torch import nn
from torch.nn import functional as F

from sss.suites.ascii_school.chat import ASSISTANT, END_TURN
from .dnpa_credit import DependencyManifest

MANIFEST = DependencyManifest(("first", "second"))
WIDTH = 128


def batch(tables, device):
    width = max(3, max(len(p) for t in tables for p in t.paths))

    def tensor(x):
        return torch.tensor(x, dtype=torch.long, device=device)

    def pad(path):
        return path + (-1,) * (width - len(path))

    return dict(
        facts=tensor([t.facts for t in tables]),
        start=tensor([t.start for t in tables]),
        paths=tensor([[pad(p) for p in t.paths] for t in tables]),
        truth=tensor([[pad(t.trace(p)) for p in t.paths] for t in tables]),
        answer=tensor([[list(f"N{t.answer(p):03d}".encode()) + [END_TURN]
                        for p in t.paths] for t in tables]),
    )


class Student(nn.Module):
    def __init__(self, dropout=0.):
        super().__init__()
        self.digit = nn.Embedding(10, 32)
        self.producer = nn.Sequential(
            nn.Linear(96, 512), nn.GELU(), nn.Dropout(dropout),
            nn.Linear(512, 512), nn.GELU(), nn.Linear(512, WIDTH), nn.LayerNorm(WIDTH))
        self.entity = nn.Embedding(256, 64)
        self.rel = nn.Embedding(3, 64)
        self.match = nn.Linear(64, 64, bias=False)
        self.token = nn.Embedding(128, 64)
        self.position = nn.Embedding(5, 64)
        self.decoder = nn.Sequential(
            nn.Linear(WIDTH + 128, 768), nn.GELU(),
            nn.Linear(768, 1536), nn.GELU(), nn.Dropout(dropout),
            nn.Linear(1536, 768), nn.GELU(), nn.Linear(768, 128))

    def produce(self, facts):
        # A value-only packet aligned with the address table. No query or route.
        values = facts[..., 2]
        digits = torch.stack((values // 100, values // 10 % 10, values % 10), -1)
        return self.producer(self.digit(digits).flatten(-2))

    def route(self, facts, start, paths, mode, *, scores=None):
        src, rel, dest = facts.unbind(-1)
        node = start[:, None].expand(-1, paths.size(1))
        if mode == "ste":
            keys = self.entity(src) + self.rel(rel)
            state = self.entity(node)
            destinations = self.entity(dest)
        elif mode != "fixed":
            raise ValueError("Unknown selector")
        routes = []
        for relation in paths.unbind(-1):
            active = (relation >= 0).unsqueeze(-1)
            if mode == "fixed":
                w = ((node.unsqueeze(-1) == src[:, None])
                     & (relation.unsqueeze(-1) == rel[:, None])).float()
                node = (w * dest[:, None]).sum(-1).long()
            else:
                q = self.match(state + self.rel(relation.clamp_min(0)))
                logits = q @ keys.transpose(1, 2) / 8
                if scores is not None:
                    scores.append(logits)
                soft = logits.softmax(-1)
                hard = F.one_hot(soft.argmax(-1), src.size(1)).float()
                w = (hard + (soft - soft.detach())) * active
                state = w @ destinations
            routes.append(w)
        route = torch.stack(routes, 2)
        # A final read plus weaker earlier reads, shared by both queries.
        length = (paths >= 0).sum(-1, keepdim=True)
        time = torch.arange(paths.size(-1), device=paths.device)
        mix = torch.where(time == length - 1, 1., .10)
        return route, (route * mix.unsqueeze(-1)).sum(2)

    def logits(self, reads, previous, position):
        x = torch.cat((reads, self.token(previous), self.position(position)), -1)
        return self.decoder(x)

    def teacher(self, reads, answer):
        previous = F.pad(answer[..., :-1], (1, 0), value=ASSISTANT)
        pos = torch.arange(5, device=reads.device).expand_as(previous)
        return self.logits(reads.unsqueeze(-2).expand(*previous.shape, WIDTH), previous, pos)

    def greedy(self, reads):
        prev = torch.full(reads.shape[:-1], ASSISTANT, device=reads.device, dtype=torch.long)
        tokens = []
        for i in range(5):
            prev = self.logits(reads, prev, torch.full_like(prev, i)).argmax(-1)
            tokens.append(prev)
        return torch.stack(tokens, -1)


def observe(model, data, mode, train):
    """One downstream execution. Each leaf receives its own unaveraged derivative."""
    packet = model.produce(data["facts"])
    routes, weights = model.route(data["facts"], data["start"], data["paths"], mode)
    if weights.size(1) != len(MANIFEST.consumers):
        raise ValueError("Incomplete query pair")
    leaves = {name: packet.detach().clone().requires_grad_() for name in MANIFEST.consumers}
    reads = torch.stack([(w.unsqueeze(-1) * leaves[name]).sum(1) for name, w in
                         zip(MANIFEST.consumers, weights.unbind(1), strict=True)], 1)
    logits = model.teacher(reads, data["answer"])
    loss = F.cross_entropy(logits.flatten(0, -2), data["answer"].flatten())
    if train:
        loss.backward()
        grads = tuple(leaves[name].grad for name in MANIFEST.consumers)
    else:
        grads = torch.autograd.grad(loss, tuple(leaves.values()))
    # Undo the batch and consumer means, keeping the mean over tokens.
    parts = torch.stack(grads, 1).detach() * (packet.size(0) * len(grads))
    return packet, loss.detach(), parts, weights.detach(), routes.detach()


class Predictors(nn.Module):
    """Train online on single-query and averaged two-query packet credit."""
    def __init__(self):
        super().__init__()
        self.linear = nn.Linear(WIDTH, WIDTH)
        self.mlp = nn.Sequential(nn.Linear(WIDTH, 128), nn.GELU(), nn.Linear(128, WIDTH))
        self.task = nn.Sequential(nn.Linear(WIDTH, 128), nn.GELU(), nn.Linear(128, WIDTH))
        for last in (self.linear, self.mlp[-1], self.task[-1]):
            nn.init.zeros_(last.weight)
            nn.init.zeros_(last.bias)
        self.register_buffer("total", torch.zeros(WIDTH, dtype=torch.float64))
        self.register_buffer("count", torch.zeros((), dtype=torch.long))

    def forward(self, packet, weights):
        x = packet.detach()
        task = self.task(x) / 1000
        return dict(linear=self.linear(x) / 1000, dni=self.mlp(x) / 1000,
                    conditioned=task.unsqueeze(1) * weights.detach().unsqueeze(-1))

    def fit(self, predictions, parts):
        target = parts.detach()
        self.total.add_(target.sum((0, 1, 2), dtype=torch.float64))
        self.count.add_(target.numel() // WIDTH)
        shared = target.mean(1)
        return sum(((1000 * (value - (target if key == "conditioned" else shared))) ** 2).mean()
                   for key, value in predictions.items())
