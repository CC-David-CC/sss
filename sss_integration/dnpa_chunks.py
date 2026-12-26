"""Synchronous recurrent adjoints. Keep parameters fixed through one backward call."""

import torch
from torch.utils.checkpoint import checkpoint


def backward(transition, read_loss, initial, steps, width, mode, *, future=None, capture=False):
    """Accumulate parameter gradients for a deterministic, shared transition.

    read_loss(state, end) includes every *local* reader at that boundary.
    future(state.detach(), end) supplies only the missing contribution from
    subsequent chunks. The final boundary never receives future credit.
    External differentiable inputs should be leaves or produced inside the
    transition. Zero gradients before entry and step the optimizer only after
    return. Capture is a full-graph diagnostic for checking separated credit.
    """
    if (type(steps) is not int or type(width) is not int or width < 1
            or steps < width or steps % width or mode not in
            ("full", "checkpoint", "chunk", "suffix", "inject")):
        raise ValueError("Invalid recurrence schedule")
    if (mode == "inject") != callable(future) or (capture and mode != "full"):
        raise ValueError("Invalid future-credit source")
    state = initial
    boundaries = {}
    joint = mode in ("full", "checkpoint")
    total = initial.new_zeros(())
    for end in range(width, steps+1, width):
        def block(x, stop=end):
            for t in range(stop-width, stop):
                x = transition(x, t)
            return x

        with torch.set_grad_enabled(mode != "suffix" or end == steps):
            if mode == "checkpoint":
                state = checkpoint(block, state, use_reentrant=False)
            else:
                state = block(state)
            cost = read_loss(state, end)
            if cost.ndim:
                raise ValueError("Expected a scalar local objective")
            if joint:
                total = total + cost
                if capture and end < steps:
                    # Only the next chunk sees this identity. Local losses
                    # already use its parent and must stay out of this VJP.
                    state = state.clone()
                    state.retain_grad()
                    boundaries[end] = state
            else:
                total = total + cost.detach()
                if mode == "inject" and end < steps:
                    credit = future(state.detach(), end)
                    if (credit.requires_grad or credit.shape != state.shape
                            or credit.device != state.device or credit.dtype != state.dtype):
                        raise ValueError("Invalid boundary credit")
                    torch.autograd.backward((cost, state), (None, credit))
                elif mode != "suffix" or end == steps:
                    cost.backward()
                state = state.detach()
    if joint:
        total.backward()
    return total.detach(), {i: h.grad.detach() for i, h in boundaries.items()}
