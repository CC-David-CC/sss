"""Internal two-read computation with an ordered pair of request embeddings."""

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.structured_teaching import STOP
from .structured_teaching import Learner


class Composer(Learner):
    def forward(self, tokens, second=None, previous=None):
        if tokens.size(1) != 99 or (second is not None and second.shape != tokens[:, 0].shape):
            raise ValueError("Wrong request format")
        if previous is not None:
            tokens = torch.cat((tokens, previous[:, None]), 1)
        x = self.token(tokens)
        if second is not None:
            instruction = (x[:, 1]+self.token(second).roll(x.size(-1)//2, dims=-1))*(2**-.5)
            x = torch.cat((x[:, :1], instruction[:, None], x[:, 2:]), 1)
        roles = [0, 1]+[2, 3, 4, 5]*24+([6] if previous is None else [6, 7])
        x = x+self.role(torch.tensor(roles, device=x.device))
        x = torch.cat((x[:, :2], x[:, 2:98]+self.position.weight.repeat_interleave(4, dim=0), x[:, 98:]), 1)
        stages = []
        for i, layer in enumerate(self.layers):
            x, route = layer(x, 24, self.packet, None)
            if i % 2:
                logits = F.linear(self.norm(x[:, 98:]), self.token.weight)
                trace = self.trace(self.norm(x[:, 5:98:4]))
                stages.append((logits, trace, route, x))
        return stages


def encode(requests, device):
    tokens, ops = zip(*(r.inputs() for r in requests), strict=True)
    if len({v is None for v in ops}) != 1:
        raise ValueError("Mixed program lengths")
    x = torch.tensor(tokens, device=device)
    second = None if ops[0] is None else torch.tensor(ops, device=device)
    paths = [r.trace() for r in requests]
    target = torch.tensor([[r.answer(), STOP] for r in requests], device=device)
    loc = torch.tensor([[p[0], p[-1]] for p in paths], device=device)
    rows = x[:, 2:98].reshape(len(x), 24, 4)
    wanted = rows[torch.arange(len(x), device=device)[:, None], loc, :2]
    match = rows[:, None, :, :2] == wanted[:, :, None, :]
    if not torch.equal(match.all(-1), F.one_hot(loc, 24).bool()):
        raise ValueError("Ambiguous teacher")
    return x, second, target, loc, match


def take(bank, index):
    return tuple(t[index] if t is not None else None for t in bank)


def loss(stages, targets, loc, match, condition):
    if condition not in ("correct", "shuffled", "off"):
        raise ValueError("Unknown intervention")
    answer = F.cross_entropy(stages[-1][0].flatten(0, 1), targets.flatten())
    moved = loc.roll(1, 0)
    overlap = (moved == loc).float().mean(0)
    if condition == "shuffled":
        loc, match = moved, match.roll(1, 0)
    signals = []
    for i, (_, facts, _, _) in enumerate(stages):
        j = int(i >= len(stages)//2)
        where = F.cross_entropy(facts[:, :, 2], loc[:, j])
        fields = F.binary_cross_entropy_with_logits(facts[:, :, :2], match[:, j].float())
        signals.append(where+fields)
    hints = torch.stack(signals).mean()
    return answer+(.0 if condition == "off" else .25)*hints, answer.detach(), hints.detach(), overlap


def update(net, opt, data, condition):
    net.train()
    opt.zero_grad(set_to_none=True)
    x, op, targets, loc, match = data
    value, answer, hints, overlap = loss(net(x, op, targets[:, 0]), targets, loc, match, condition)
    value.backward()
    norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
    opt.step()
    opt.zero_grad(set_to_none=True)
    return torch.cat((torch.stack((answer, hints, norm)), overlap)).detach()
