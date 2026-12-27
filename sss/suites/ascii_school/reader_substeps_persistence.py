"""Continue only the three verified staged histories past the first late rise."""

from random import Random

from .reader_substeps_extension import EXTENSIONS, PARENTS, continued

FOLLOWUP = (86016, 98304)
HORIZONS = EXTENSIONS + FOLLOWUP
AT_73728 = {
    7612: "1375847de2ce2f7fcb64ac4e3eef19a786069bf5369ede5c7b79d2897e85e09f",
    7613: "9a9d78844fedfb9004bd922a8988cdb67442e0466f534e6162f9eacfbf5ca4a1",
    7614: "6d0a6847e0e59747d9567462a108f6bbe09236c24f0adf771485ba3a45977b2a",
}


def anchored(seed, end, pin, parent):
    """Each pair of blocks must descend from its own registered endpoint."""
    if seed not in PARENTS or end not in HORIZONS:
        return False
    pair, anchors = (EXTENSIONS, PARENTS) if end in EXTENSIONS else (FOLLOWUP, AT_73728)
    return (pin if end == pair[0] else parent["design"]["parent"]) == anchors[seed]


def plan(seed, end):
    if end in EXTENSIONS:
        return continued(seed, end)
    if end not in FOLLOWUP or seed not in AT_73728:
        raise ValueError("Unregistered persistence block")
    prefix = continued(seed, 73728)
    # Recreate full epochs from the beginning. At 73,728 there are
    # 192 batches used and 96 left in the partially consumed epoch.
    rng = Random(seed)
    stream = []
    while len(stream) < end-24576:
        ids = rng.sample(range(2304), 2304)
        stream.extend(("C", tuple(ids[i:i+8])) for i in range(0, len(ids), 8))
    if stream[:49152] != prefix[24576:]:
        raise ValueError("Different composition prefix")
    return prefix + stream[49152:end-24576]
