"""Decode from saved packet keys and values. No full fresh table on the sparse path."""

from time import perf_counter

import torch
from torch.nn import functional as F

from .reader_exchange import decode
from .structured_teaching import Bank


def check(net, x):
    if net.training or not net.packet or len(net.layers) != 8 or x.shape != (8, 99):
        raise ValueError("Expected eight frozen packet requests")


def locate(net, x):
    check(net, x)
    roles = torch.tensor([0, 1]+[2, 3, 4, 5]*24+[6])
    h = net.token(x)+net.role(roles)
    h[:, 2:98] += net.position.weight[:24].repeat_interleave(4, dim=0)
    for layer in net.layers[:2]:
        h, _ = layer(h, 24, True, None)
    return net.trace(net.norm(h[:, 5:98:4]))[:, :, 2]


def prepare(net, x):
    """Capture one completed header's bank during free symbol generation."""
    check(net, x)
    memories = []

    def capture(_, inputs, out):
        if out.size(1) == 99:
            _, key, value = out.chunk(3, -1)
            memories.append(torch.stack((key[:, 3:98:4], value[:, 5:98:4]), 1))

    hooks = [layer.qkv.register_forward_hook(capture) for layer in net.layers]
    try:
        out, logits = decode(net, x)
    finally:
        for hook in hooks:
            hook.remove()
    if len(memories) != 8:
        raise ValueError("Missing block")
    return torch.stack(memories, 1), out, logits


def isolate(net, headers, table, pick):
    """Project two records independently, retaining the original row positions."""
    if (pick.shape != (8, 2) or (pick[:, 0] == pick[:, 1]).any() or pick.min() < 0 or pick.max() >= 24
            or table.shape != (8, 24, 4) or headers.shape != (8, 2)):
        raise ValueError("Invalid pair")
    records = table[torch.arange(8)[:, None], pick]
    x = torch.cat((headers.repeat_interleave(2, 0), records.flatten(0, 1)), 1)
    h = net.token(x)+net.role(torch.arange(6))
    h[:, 2:] += net.position(pick.flatten())[:, None]
    parts = []
    for j, layer in enumerate(net.layers):
        b, n, d = h.shape
        qkv = layer.qkv(layer.before(h))
        _, key, value = qkv.chunk(3, -1)
        parts.append(torch.stack([key[:, 3], value[:, 5]], 1).view(8, 2, 2, d).transpose(1, 2))
        if j == 7:
            break
        q, k, v = qkv.view(b, n, 3, layer.heads, -1).permute(2, 0, 3, 1, 4)
        update = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        h = h+layer.out(update.transpose(1, 2).reshape(b, n, d))
        a, z = layer.up(layer.post(h)).chunk(2, -1)
        h = h+layer.down(F.silu(a)*z)
    return torch.stack(parts, 1)


def renew(net, old, header, table, pick, kind):
    if kind not in ("pair", "single", "erase", "values", "keys"):
        raise ValueError("Unknown action")
    pair = isolate(net, header, table, pick)
    bank = old.clone()
    ix = torch.arange(8)
    for j in range(2):
        pos = pick[:, j]
        if j == 1 and kind == "single":
            continue
        if j == 1 and kind == "erase":
            bank[ix, :, 1, pos] = 0
            continue
        if kind != "values":
            bank[ix, :, 0, pos] = pair[:, :, 0, j]
        if kind != "keys":
            bank[ix, :, 1, pos] = pair[:, :, 1, j]
    return bank


def generate(net, memory, ask):
    """The prompt and stop positions attend only to the stored records."""
    d = net.token.embedding_dim
    if net.training or not net.packet or memory.shape != (8, 8, 2, 24, d) or ask.shape != (8,):
        raise ValueError("Invalid cache")

    def read(ids, role):
        h = net.token(ids[:, None])+net.role.weight[role]
        for j, layer in enumerate(net.layers):
            q = layer.qkv(layer.before(h)).chunk(3, -1)[0]
            heads = layer.heads

            def split(x):
                return x.reshape(8, -1, heads, d//heads).transpose(1, 2)

            y, _ = Bank(split(memory[:, j, 0]), split(memory[:, j, 1])).read(split(q))
            h = h+layer.out(y.transpose(1, 2).reshape(8, 1, d))
            a, z = layer.up(layer.post(h)).chunk(2, -1)
            h = h+layer.down(F.silu(a)*z)
        return F.linear(net.norm(h), net.token.weight)[:, 0]

    logits = read(ask, 6)
    first = logits.argmax(1)
    stop = read(first, 7).argmax(1)
    return torch.stack((first, stop), 1), logits


def choose(current, previous, offset=False):
    if (current.shape != (8, 24) or previous.shape != current.shape or
            not current.isfinite().all() or not previous.isfinite().all()):
        raise ValueError("Invalid lookup")
    a = current.argmax(1, keepdim=True)
    b = previous.scatter(1, a, -torch.inf).argmax(1, keepdim=True)
    if offset:
        b = (b+1) % 24
        b = (b+(b == a).long()) % 24
    return torch.cat((a, b), 1)


@torch.inference_mode()
def answer(net, old, previous, header, table, ask):
    """Only the new request, stored table and its previous cache and locator."""
    start = perf_counter()
    x = torch.cat((header, table.flatten(1), ask[:, None]), 1)
    scores = locate(net, x)
    pick = choose(scores, previous)
    found = perf_counter()
    bank = renew(net, old, header, table, pick, "pair")
    written = perf_counter()
    out = generate(net, bank, ask)
    return out, scores, pick, dict(locate=found-start, write=written-found, read=perf_counter()-written)
