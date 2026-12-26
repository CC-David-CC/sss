"""Fixed continuations for every original BA arm. Never reset an epoch at a save."""

from random import Random

from .reader_address import SEEDS
from .reader_ordered import CELLS, order, rotation

BLOCKS = {
    2304: (2400, 2592, 2880, 3456, 4608, 6144, 8192, 10240, 12288),
    12288: (15360, 18432, 21504, 24576),
    24576: (27648, 30720, 33792, 36864),
    36864: (39936, 43008, 46080, 49152),
}
ARMS = CELLS[:8]
REFERENCE = "313fb34d05f15bacf1400d35884e3fb719ef6f58148ca1f7f80c86291300407e"


def schedule():
    return [(seed, rotation(seed)[i]) for i in range(8) for seed in SEEDS]


def indices(seed, end):
    if seed not in SEEDS or end not in (2304, 12288, 24576, 36864, 49152):
        raise ValueError("Unregistered trajectory")
    rng = Random(seed)
    ids = []
    while len(ids) < end*8:
        ids.extend(rng.sample(range(2304), 2304))
    if ids[:18432] != order(seed):
        raise ValueError("Original order drift")
    return ids[:end*8]
