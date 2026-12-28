"""Fixed-budget continuations beyond the four original lag readings."""

from random import Random

from .reader_substeps_lag import BLOCKS as LAG, STEP, plan as prior

BASE = LAG[-1]
BLOCKS = tuple(range(BASE+STEP, 245_760+1, STEP))


def _registered(seed, end):
    if type(seed) is not int or seed not in (7612, 7613, 7614) or type(end) is not int or end not in BLOCKS:
        raise ValueError("Unregistered continuation")


def plan(seed, end):
    """Continue through partial epochs without reseeding at a checkpoint."""
    _registered(seed, end)
    prefix = prior(seed, BASE)
    rng = Random(seed)
    order = prefix[:24576]
    while len(order) < end:
        ids = rng.sample(range(2304), 2304)
        order.extend(("C", batch) for batch in zip(*[iter(ids)]*8, strict=True))
    if order[:BASE] != prefix:
        raise ValueError("Different original minibatches")
    return order[:end]


def lineage(seed, end, parent, pin):
    """The registered prefix binds every checkpoint from 98,304 through 147,456."""
    from .reader_substeps_longer_pins import CHAINS, MODELS

    _registered(seed, end)
    d = parent["design"]
    earlier = d.get("lag_parents")
    if (type(earlier) is not list or len(earlier) != len(LAG)+BLOCKS.index(end)
            or d.get("mini") is not False or d.get("seed") != seed
            or d.get("arch") != "packet" or d.get("schedule") != "staged"
            or d.get("stream", seed) != seed or d.get("phase", 0) != 0
            or d.get("start") != end-2*STEP or parent["rows"][-1]["step"] != end-STEP
            or pin != parent["sha256"] or d.get("parent") != earlier[-1]):
        raise ValueError("Wrong continuation parent")
    if end == BLOCKS[0] and parent["rows"][-1]["model"] != MODELS[seed][-1]:
        raise ValueError("Different model at the lag boundary")
    chain = earlier+[pin]
    if (tuple(chain[:len(LAG)+1]) != CHAINS[seed] or any(type(k) is not str or len(k) != 64
            or any(c not in "0123456789abcdef" for c in k) for k in chain)
            or len(set(chain)) != len(chain)):
        raise ValueError("Changed continuation history")
    return chain
