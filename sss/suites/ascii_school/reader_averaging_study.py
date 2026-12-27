"""Prespecified 24,576-update forks. Never select or teach from the scored panels."""

from random import Random

from sss.records import digest
from .reader_address import SEEDS, topology
from .reader_averaging import WIDTH, draws
from .reader_compose import KEYS, OMIT
from .reader_substeps import panels

PARENT_STEP = 24576
STEPS = 2304
READINGS = (0, 576, 1152, 1728, STEPS)
METHODS = ("mean_gradient", "mean_delta")
# Original checkpoint, model identity and file size from the sealed field run.
PARENTS = {
    7612: ("40dcfcca0467eea7f54ee8a435382f6d84ceb92eede5a513809e761031627267",
           "b1d0d995933b06ec9822257d47fccfa8bfe976fd7e62fb64c5e23f4ed609e1fe", 365808211),
    7613: ("e63bf9e80ea464fef65f34544a562667db8e02cf43064195aed9534fb00b279e",
           "fe5926ebee0627ecf6fee156f182472a6a7db1c3db385b7251af83d97ebb6646", 365808339),
    7614: ("06d74692a7c5f6dd2e286f583101b2e87fde97b71decb01aee03ef4b79047ac7",
           "412309a57b34cd721618c58ba3ddbd7e4f039f3d9222ff039b353fdcd596f280", 365808403),
}
SCHEMA = "sss.reader-update-averaging.v1"


def learning_rate(index):
    """Step index is zero based. Endpoints inclusive, no implicit warmup."""
    if type(index) is not int or not 0 <= index < STEPS:
        raise ValueError("Unknown update index")
    return (4*(STEPS-1-index)+index)*75/((STEPS-1)*1_000_000)


def order(seed):
    if seed not in SEEDS:
        raise ValueError("Unknown seed")
    rng = Random(f"sss-grouped-averaging-v1/{seed}")
    return [i for _ in range(WIDTH) for i in rng.sample(range(STEPS), STEPS)]


def practice(seed):
    views = draws(seed, complete=True)
    if len(views) != 3 or any(len(v) != STEPS or len(set(v)) != STEPS for v in views):
        raise ValueError("Expected three full and unique practice banks")
    held = {topology(t) for split in ("validation", "fresh") for t, _ in panels()[split]}
    used = {t.table for v in views for t in v}
    if any(topology(t) in held for t in used) or any(t.ops == OMIT for v in views for t in v):
        raise ValueError("Held-out practice request")
    return views


def treatment(seed):
    """Same bank and ordering hashes must appear under both update rules."""
    batch = practice(seed)
    pins = [digest([item.inputs() for item in v]) for v in batch]
    return batch, dict(views=pins, order=digest(order(seed)),
                       schedule=digest([learning_rate(i) for i in range(STEPS)]))


def evaluation_names(split, count):
    """Translate every original name independently of all training draws."""
    result = []
    for i in range(count):
        rng = Random(f"avg-test-only-v1/{split}/{i}")
        while True:
            mapping = rng.sample(KEYS, len(KEYS))
            if all(i != j for i, j in enumerate(mapping)):
                result.append(mapping)
                break
    return result
