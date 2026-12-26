"""Full-credit scratch models sharing parameters, inputs and teaching targets."""

from dataclasses import dataclass

import torch
from torch import nn
from torch.nn import functional as F

from sss.suites.ascii_school.structured_teaching import STOP


def batch(items, device):
    tokens = torch.tensor([e.tokens() for e in items], device=device)
    targets = torch.tensor([[e.value, STOP] for e in items], device=device)
    support = torch.tensor([e.support() for e in items], device=device)
    matches = tokens[:, 2:-1].reshape(len(items), -1, 4)[:, :, :2] == tokens[:, None, :2]
    if not torch.equal(matches.all(-1), F.one_hot(support, matches.size(1)).bool()):
        raise ValueError("Wrong evidence")
    return tokens, targets, support, matches


@dataclass
class Bank:
    """One row per packet. A reader can address the key and retrieve the bound value."""

    keys: torch.Tensor
    values: torch.Tensor

    def read(self, query):
        weights = ((query @ self.keys.transpose(-2, -1))*query.size(-1)**-.5).softmax(-1)
        return weights @ self.values, weights


class Block(nn.Module):
    def __init__(self, d, f, heads):
        super().__init__()
        self.heads = heads
        self.before = nn.RMSNorm(d, eps=1e-5)
        self.qkv = nn.Linear(d, 3*d, bias=False)
        self.out = nn.Linear(d, d, bias=False)
        self.post = nn.RMSNorm(d, eps=1e-5)
        self.up = nn.Linear(d, 2*f, bias=False)
        self.down = nn.Linear(f, d, bias=False)

    def packets(self, q, k, v, n):
        b, h, _, d = q.shape
        stop = 2+4*n

        def slots(x):
            return x[:, :, 2:stop].reshape(b, h, n, 4, d)

        def context(x):
            return torch.cat((x[:, :, None, :2].expand(-1, -1, n, -1, -1), slots(x)), dim=3)

        header = F.scaled_dot_product_attention(q[:, :, :2], k[:, :, :2], v[:, :, :2], is_causal=True)
        # Writes depend on the request and earlier fields of this record only.
        mask = torch.ones(4, 6, dtype=torch.bool, device=q.device).tril(2)
        updated = F.scaled_dot_product_attention(slots(q), context(k), context(v), attn_mask=mask)
        bank = Bank(slots(k)[:, :, :, 1], slots(v)[:, :, :, 3])
        read, weights = bank.read(q[:, :, stop:])
        return torch.cat((header, updated.flatten(2, 3), read), dim=2), weights[:, :, 0], bank.values

    def sequence(self, q, k, v, n):
        b, h, length, d = q.shape
        stop = 2+4*n
        mask = torch.ones(length, length, dtype=torch.bool, device=q.device).tril()
        scores = (q @ k.transpose(-2, -1))*d**-.5
        weight = scores.masked_fill(~mask, -torch.inf).softmax(-1)
        read = weight @ v
        # For diagnostics sum ordinary token attention within each fact.
        routes = weight[:, :, stop, 2:stop].reshape(b, h, n, 4).sum(-1)
        return read, routes, v[:, :, 5:stop:4]

    def forward(self, x, n, packet, patch):
        b, t, d = x.shape
        q, k, v = self.qkv(self.before(x)).view(b, t, 3, self.heads, d//self.heads).permute(2, 0, 3, 1, 4)
        y, routes, values = (self.packets if packet else self.sequence)(q, k, v, n)
        if patch is not None:
            # Replace just the answer-prompt read at this layer. Keep all learned
            # values, weights and residuals. Patch rows never enter practice.
            if self.training or patch.shape != (b, n):
                raise ValueError("Diagnostic intervention only")
            pos = 2+4*n
            forced = patch[:, None, None] @ values
            y = torch.cat((y[:, :, :pos], forced, y[:, :, pos+1:]), dim=2)
        x = x + self.out(y.transpose(1, 2).reshape(b, t, d))
        a, b = self.up(self.post(x)).chunk(2, -1)
        return x+self.down(F.silu(a)*b), routes.mean(1)


class Learner(nn.Module):
    def __init__(self, packet, d=512, f=1792, heads=8, blocks=8):
        super().__init__()
        self.packet = packet
        self.token = nn.Embedding(32, d)
        self.role = nn.Embedding(8, d)
        self.position = nn.Embedding(24, d)
        self.layers = nn.ModuleList(Block(d, f, heads) for _ in range(blocks))
        self.norm = nn.RMSNorm(d, eps=1e-5)
        self.trace = nn.Linear(d, 3, bias=False)
        for name, p in self.named_parameters():
            if p.ndim == 2:
                nn.init.normal_(p, std=.005 if name.endswith(("out.weight", "down.weight")) else .02)
        if sum(p.numel() for p in self.parameters()) > 30482944:
            raise ValueError("Above reference size")

    def forward(self, tokens, previous=None, patch=None):
        n = (tokens.size(1)-3)//4
        stop = 2+4*n
        if previous is not None:
            tokens = torch.cat((tokens, previous[:, None]), dim=1)
        roles = [0, 1]+[2, 3, 4, 5]*n+([6] if previous is None else [6, 7])
        x = self.token(tokens)+self.role(torch.tensor(roles, device=tokens.device))
        order = self.position.weight[:n].repeat_interleave(4, dim=0)
        x = torch.cat((x[:, :2], x[:, 2:stop]+order, x[:, stop:]), dim=1)
        stages = []
        for i, layer in enumerate(self.layers):
            x, route = layer(x, n, self.packet, patch)
            if i % 2:
                logits = F.linear(self.norm(x[:, stop:]), self.token.weight)
                facts = self.trace(self.norm(x[:, 5:stop:4]))
                stages.append((logits, facts, route, x))
        return stages


def objective(stages, targets, support, matches, taught):
    logits = stages[-1][0]
    answer = F.cross_entropy(logits.flatten(0, 1), targets.flatten())
    # Both arms compute the same practice targets. Off gives zero auxiliary gradient.
    signals = []
    for _, facts, _, _ in stages:
        parts = F.binary_cross_entropy_with_logits(facts[:, :, :2], matches.float())
        where = F.cross_entropy(facts[:, :, 2], support)
        signals.append(parts+where)
    trace = torch.stack(signals).mean()
    return answer+(.25 if taught else 0.)*trace, answer.detach(), trace.detach()
