"""Matched answer-only practice with isolated changes to inherited AdamW state."""

from hashlib import sha256
from itertools import combinations, product

from .reader_key_rank import require
from .reader_signal import METRICS, OFFSETS, source as signal_source
from .reader_switch_early import SPLITS, START


PLAN = "e96af436a9dfc0e9c341f5c49779487028bc79514361c231f5aa1a94396d33e6"
PINS = {
    7612: "1c9947263b6e7742b5e36cb89ff8de8aa56c98c2de77cacc76339318f0e81899",
    7613: "7e2226dee9179ebf68ddeecc0906968c2ecb148c094692d9bfdc5fd6269d9dfb",
    7614: "dc64cd939cc70fd1a33bc02ac10d0db24d697d9ff06fae110513c123408cf3f9",
}
ARMS = ("answer", "coast", "decay", "no_first", "reset", "frozen")
PARAMETERS = 30451712


def optimizer_step(name, offset, start=START):
    require(name in ARMS and type(offset) is int and offset >= 0, "Unknown optimizer schedule")
    if name == "frozen":
        return start
    return offset if name == "reset" else start+offset


def contrasts():
    for (before, after), panel, offset, metric in product(
            combinations(ARMS, 2), SPLITS, OFFSETS, METRICS):
        yield dict(before=before, after=after, panel=panel, offset=offset, metric=metric)


def source(root, seed, data):
    require(seed in PINS and sha256((root.parents[1]/"SUBSTEPS-COAST.md").read_bytes()).hexdigest() == PLAN,
            "Changed optimizer plan or seed")
    pins, parent, child, cases, batches = signal_source(root, seed, data)
    # SIGNAL's split proof is for the taught fork. This study checks a new answer split.
    del pins["restart"]
    pins.update(plan=PLAN, signal=PINS[seed])
    return pins, parent, child, cases, batches
