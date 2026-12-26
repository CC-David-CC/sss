"""Practice order and label controls for the extended block-six comparison."""

from random import Random

from .reader_address import SEEDS, order as prefix
from .structured_teaching import PAYLOAD, VALUES

STEPS = (0, 96, 288, 576, 1152, 1728, 2304, 2880, 3456, 4032, 4608)
SIGNALS = ("baseline", "correct", "shift", "uniform", "random", "smooth")
CELLS = tuple(arch+"_"+name for name in SIGNALS for arch in ("packet", "sequence"))


def rotation(seed):
    k = 2*SEEDS.index(seed)
    return CELLS[k:]+CELLS[:k]


def schedule(seed):
    if seed not in SEEDS:
        raise ValueError("Unknown seed")
    rng, labels = Random(seed), Random(10000+seed)
    order = [i for _ in range(24) for i in rng.sample(range(1536), 1536)]
    if len(order) != 8*STEPS[-1] or order[:18432] != prefix(seed):
        raise ValueError("Incorrect order")
    return order, [PAYLOAD+labels.randrange(VALUES) for _ in order]
