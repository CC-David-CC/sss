"""Optional second-row supervision using the state after the first read.

Use with an eight-block Composer on two-operation requests. This functions
only as a training or measurement head. It never writes to an answer slot.
"""

import torch
from torch.nn import functional as F

MODES = ("local", "offset", "zero", "linked", "detached", "shift")


def second_trace(net, stages, mode="local"):
    """Return new auxiliary scores at blocks six and eight, leaving the input intact.

    Inputs are ordinary forward outputs. No example labels or locations enter.
    The shift is a deliberately wrong association between examples in a batch.
    It requires a fixed order and should never be used for deployed prediction.
    """
    if mode not in MODES or len(stages) != 4:
        raise ValueError("Expected four readings and a known trace mode")
    batch, length, width = stages[1][3].shape
    if (batch == 0 or length not in (99, 100) or net.trace.weight.shape != (3, width)
            or net.trace.bias is not None
            or any(h.shape != (batch, length, width) or trace.shape != (batch, 24, 3)
                   for _, trace, _, h in stages)):
        raise ValueError("Unexpected composer state")
    if mode == "local":
        return stages
    if mode == "shift" and batch < 2:
        raise ValueError("Shift requires multiple requests")
    # The prompt is position 98. A teacher-forced output, if present, is at 99.
    state = stages[1][3][:, 98]
    prompt = net.norm(state)
    if mode == "zero":
        prompt = torch.zeros_like(prompt)
    elif mode == "shift":
        prompt = prompt.roll(1, 0)
    elif mode == "detached":
        prompt = prompt.detach()
    direction = net.trace.weight[2:3]
    result = list(stages[:2])
    for logits, trace, routes, states in stages[2:]:
        context = prompt[:, None]
        if mode != "offset":
            context = context * net.norm(states[:, 5:98:4])
        extra = F.linear(context, direction)
        scores = torch.cat((trace[:, :, :2], trace[:, :, 2:] + extra), dim=-1)
        result.append((logits, scores, routes, states))
    return result
