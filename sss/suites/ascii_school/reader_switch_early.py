"""Frozen sample and switch identities for a replay without checkpoint writes."""

from hashlib import sha256

from sss.records import digest
from .reader_key_rank import readings, require
from .reader_substeps_field_switch import plan

START = 49152
OFFSETS = (0, 1, 8, 32, 128, 512, 1536, 3072)
END = START+OFFSETS[-1]
SPLITS = ("validation", "fresh")
PLAN = "2b8620542c5f90ed57d6f1fa95d86e749b3238eb9331a7ecb2f9ba9f39125727"
SUBSET = "9577ca3fec50993e29323728f9977932141d688552cc4169a36c72151d317019"
ARMS = ("value", "self_full", "self_keys", "toggled", "true", "swap")


def subset(data):
    sample = {k: data[k][:8] for k in SPLITS}
    require(digest(sample) == SUBSET, "Different development subset")
    return sample


def endpoints(root, seed):
    require(sha256((root.parents[1]/"SUBSTEPS-SWITCH-EARLY.md").read_bytes()).hexdigest() == PLAN,
            "Changed replay design")
    sources = readings(root)
    parent, child = (sources[step, seed] for step in (START, END))
    order = plan(seed, START)[:END]
    for r, step in ((parent, START), (child, END)):
        cfg = r["design"]
        require(cfg["order"] == digest(order[:step]) and cfg["torch"] == "2.7.1+cu118"
                and cfg["device"] == "cuda" and cfg["steps"] == [step], "Different execution")
    c = child["design"]
    require(c["restart"]["split"] == START+1 and c["restart"]["step"] == START+2
            and c["objective"] == "both" and c["omitted"] == [1, 0] and c["tokens"] == 2457600
            and all(t == "C" and len(ids) == 8 for t, ids in order[START:]), "Different switch")
    return parent, child, order
