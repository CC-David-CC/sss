"""Train a tied stop readout on the state before the outer decoder, never on the answer."""

import torch
from torch.nn import functional as F
from .ascii_recurrent import segments
from sss.suites.ascii_school.pointer_steps import STATES
from sss.suites.ascii_school.residual_report import require


def vote(net, h, pos):
    # Same 12 rows of the existing alphabet at each recurrent depth.
    rows = torch.cat([net.embed.weight[65:71], net.embed.weight[97:103]])
    return F.linear(F.rms_norm(h[:, pos], (h.shape[-1],), eps=1e-5), rows)


def answer(net, h, c, s, suffix):
    for block in suffix:
        h = block(h, c, s)
    return F.linear(net.final(h.float()), net.embed.weight)


def forward(net, tokens, scope, loops, query, mode="fixed", taps=None):
    """For adaptive execution remove finished samples before each new traversal."""
    require(
        mode in ("fixed", "adaptive") and type(loops) is int and 1 <= loops <= 8,
        "Illegal policy",
    )
    adaptive = mode == "adaptive"
    require(
        not adaptive or (not net.training and not torch.is_grad_enabled()),
        "Adaptive inference only",
    )
    prefix, core, suffix = segments(net, scope)
    angle = torch.arange(tokens.shape[1], device=tokens.device)[:, None] * net.omega
    c, s = angle.cos(), angle.sin()
    x = net.embed(tokens)
    for layer in prefix:
        x = layer(x, c, s)
    if adaptive:
        order = torch.arange(len(x), device=x.device)
        used = torch.empty_like(order)
        capped = torch.empty_like(order, dtype=torch.bool)
        final = torch.empty_like(x)
    h = None
    for i in range(loops):
        h = x if h is None else h + x
        for layer in core:
            h = layer(h, c, s)
        if not adaptive and taps is None:
            continue
        choice = vote(net, h, query)
        if taps is not None:
            taps.append(choice)
        if adaptive:
            ready = choice.argmax(-1) >= 6
            finish = ready | (i + 1 == loops)
            idx = order[finish]
            final[idx] = h[finish]
            used[idx] = i + 1
            capped[idx] = ~ready[finish]
            if i + 1 == loops or bool(finish.all()):
                break
            keep = ~finish
            h, x, order = h[keep], x[keep], order[keep]
    if adaptive:
        return answer(net, final, c, s, suffix), used, capped
    return answer(net, h, c, s, suffix)


class Progress:
    def __init__(self, net, scope, loops, labels, query):
        self.net, self.scope, self.loops = net, scope, loops
        self.labels, self.query = labels, query
        self.taps = []
        self.losses = []

    def run(self, tokens):
        require(not self.taps, "Stale votes")
        return forward(
            self.net, tokens, self.scope, self.loops, self.query, taps=self.taps
        )

    def __call__(self, batch, count):
        require(
            len(self.taps) == self.loops
            and all(
                pair[1].index(1) - 1 == self.query and sum(pair[1]) == 2
                for _, pair in batch
            ),
            "Wrong alignment",
        )
        paths = [self.labels[k] for k, _ in batch]
        target = [
            [STATES.index(s[min(i, len(s) - 1)]) for s in paths]
            for i in range(self.loops)
        ]
        logits = torch.stack(self.taps)
        self.taps.clear()
        aux = (
            F.cross_entropy(
                logits.flatten(0, 1),
                torch.tensor(target, device=logits.device).flatten(),
                reduction="sum",
            )
            / self.loops
        )
        self.losses.append(aux.detach())
        return aux * 2 / count
