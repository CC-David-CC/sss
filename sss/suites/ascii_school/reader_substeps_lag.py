"""Composition practice after the pinned 98,304-update staged packet readings."""

from random import Random

from .reader_substeps_persistence import plan as original

STEP = 12_288
BASE = 98_304
BLOCKS = (110_592, 122_880, 135_168, 147_456)
AT_BASE = {
    7612: "2e62a1f1e9b7dedfbc967d7ed755e3969b02089e831bfe038de50f40e285fdcb",
    7613: "a1279be7c5b168d4b81ddd65128792bfae101c3b441250bc21d5da436215fcb5",
    7614: "9e5285ea34bee908346dfc5eb5cd0a783d264a77e2ad9265f81ef67b8d1a2783",
}


def plan(seed, end):
    """Regenerate the complete minibatch stream from the original task-local seed."""
    if type(seed) is not int or seed not in AT_BASE or type(end) is not int or end not in BLOCKS:
        raise ValueError("Unregistered lag block")
    prefix = original(seed, BASE)
    rng = Random(seed)
    order = prefix[:24576]
    while len(order) < end:
        ids = rng.sample(range(2304), 2304)
        order.extend(("C", group) for group in zip(*[iter(ids)]*8, strict=True))
    if order[:BASE] != prefix:
        raise ValueError("Changed practice prefix")
    return order[:end]


def lineage(seed, end, parent, pin):
    """Bind the stream, ordered checkpoint ancestry and immediate predecessor."""
    if type(seed) is not int or seed not in AT_BASE or type(end) is not int or end not in BLOCKS:
        raise ValueError("Unregistered lag block")
    cfg = parent["design"]
    earlier = cfg.get("lag_parents", [])
    if (type(earlier) is not list or len(earlier) != BLOCKS.index(end)
            or cfg.get("mini") is not False or cfg.get("seed") != seed
            or cfg.get("arch") != "packet" or cfg.get("schedule") != "staged"
            or cfg.get("start") != end-2*STEP or parent["rows"][-1]["step"] != end-STEP
            or pin != parent["sha256"] or (earlier and cfg["parent"] != earlier[-1])):
        raise ValueError("Wrong lag parent")
    chain = earlier+[pin]
    if (chain[0] != AT_BASE[seed] or any(type(k) is not str or len(k) != 64
            or any(c not in "0123456789abcdef" for c in k) for k in chain)
            or len(set(chain)) != len(chain)):
        raise ValueError("Changed lag ancestry")
    return chain
