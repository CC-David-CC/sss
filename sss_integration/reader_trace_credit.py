"""Apply a training-only second-row trace to the unchanged composition update."""

from .reader_substeps_compare import advance
from .reader_trace_link import MODES, second_trace


def step(net, opt, item, mode, *, recompute=True):
    """Run one supervised composition update, then remove the auxiliary transformation."""
    task, data = item
    if mode not in MODES or task != "C" or data[1] is None or not net.packet:
        raise ValueError("Expected a packet composition batch and a registered trace mode")
    if mode == "shift" and len(data[0]) < 2:
        raise ValueError("Shift needs more than one example")
    if mode == "local":
        return advance(net, opt, item, recompute=recompute)

    # Transform one top-level forward. Recomputed layers do not call the model
    # again. Neither a new module nor an extra parameter enters the checkpoint.
    def score(model, inputs, stages):
        return second_trace(model, stages, mode)

    with net.register_forward_hook(score):
        return advance(net, opt, item, recompute=recompute)
