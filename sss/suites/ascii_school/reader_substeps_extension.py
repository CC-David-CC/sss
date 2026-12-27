"""Preserve the registered staged prefix and continue its composition stream."""

from .reader_ba_long import indices
from .reader_substeps import SEEDS, batches

PARENTS = {
    7612: "a60f990aac1aefaf577e86e86960a4bb44e3bbfce8af35adee008b61b75c97dd",
    7613: "ad5d605b8003f5c1171e66cd11140e38ddbd4ee23d72009cfef7183e8cf48184",
    7614: "aedb1c3ce02c99aedd2e3a4b9ce5c83017ea632f906588baacb4f79b653fd8bf",
}
EXTENSIONS = (61440, 73728)


def continued(seed, end):
    """C starts after 24,576 updates. No reshuffling at save boundaries."""
    if seed not in SEEDS or end not in EXTENSIONS:
        raise ValueError("Unregistered continuation")
    prefix = batches(seed, "staged", 49152)
    draws = indices(seed, end-24576)
    stream = [("C", tuple(draws[i:i+8])) for i in range(0, len(draws), 8)]
    if prefix[24576:] != stream[:24576] or len(stream) != end-24576:
        raise ValueError("Changed composition order")
    return prefix[:24576]+stream
