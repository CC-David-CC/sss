"""Common composition lessons and counterbalanced reminders on the field parents."""

from hashlib import sha256
import json

from sss.records import digest
from .reader_key_rank import require
from .reader_substeps import batches
from .reader_substeps_field_switch import plan
from .reader_sustain import (
    ARMS, JOINT, METRICS, SEEDS, SPLITS, START, WITHDRAW as PERIOD, assigned, source as original,
)

PLAN = "51b8291348ce7d5699afd51c78fe789dcf76756c1109d9a83f5e1e97c6c4e795"
GATES = "8281f80736edea4f0f951a29445e79f89007c296992f978b91ce57a21f12f541"
WITHDRAW = 24576
OFFSETS = (0, 8, 16, 128, 512, 1536, 2944, 3072, 6144, 9216, 12288, 15360,
           18432, 21504, 24448, 24576, 24577, 24584, 24592, 24608, 24704, 25088, 26112, 27648)
ASSISTED = (WITHDRAW, OFFSETS[-1])
SWITCH = (
    "1a342a4d186d92e9af9a2e80a7bdb96983b8d6f36079c71decadf77016271c05",
    "73a81a61a8c42c14385a98ed989f835426e1750e0011320d285b0785fc6d10cd",
    "9e2393fb69f7bb24e6c242868252e372e28b2b9ce71e43bbbaebd670048e4d83",
    "e4d23d9f6b5f4f90a9617c634ab5804a668e6c51fe594da8d98c7fc340ba1260",
    "29f76eab7f0f8c295bd7c8089dbc99ae6c77da9b65164b431ccad63110f7bd20",
    "80f88c5f5dfda820eaca1dba2454768cbec31f8bcde2a6c2d289a7bb9d0afdb9",
    "cab305cfb940b146d14dafefbf313802e04059d599b4d4c89392f4c5c526f942",
    "620c9f3a2f6ad594136cf061e37a4e7d4eead1ad0f7870d1ad13efdb6e80dfa9",
)


def reminder(name, offset):
    """One-based update to zero-based bank index and gradient decision."""
    require(name in ARMS and type(offset) is int and 1 <= offset <= OFFSETS[-1],
            "Unknown reminder update")
    if offset > WITHDRAW:
        return None, False
    return (offset-1) % PERIOD, name != "sham"


def references(root, seed, parent, order):
    prior = parent["sha256"]
    models = {}
    for j, sha in enumerate(SWITCH, 1):
        t = j*PERIOD
        step = START+t
        raw = (root/f"switch-{START}-{step}.jsonl").read_bytes()
        require(sha256(raw).hexdigest() == sha, "Changed SWITCH reference")
        record = json.loads(raw.splitlines()[SEEDS.index(seed)])
        cfg, last = record["design"], record["rows"][-1]
        require(cfg["seed"] == seed and cfg["fork"] == START and cfg["parent"] == prior
                and cfg["field_parent"] == parent["sha256"] and cfg["objective"] == "both"
                and cfg["order"] == digest(order[:step]) and step == last["step"],
                "Unmatched composition history")
        models[str(t)] = last["model"]
        prior = record["sha256"]
    return models


def source(root, seed, data):
    """Preserve the original input order through the unseen final interval."""
    for suffix, pin in (("", PLAN), ("-GATES", GATES)):
        require(sha256((root.parents[1]/f"SUBSTEPS-REHEARSE{suffix}.md").read_bytes()).hexdigest() == pin,
                "Different rehearsal protocol")
    pins, parent, child, cases, first, banks = original(root, seed, data)
    order = plan(seed, START)
    stream = batches(seed, "direct", 49152)[:OFFSETS[-1]]
    ids = [indices for task, indices in stream if task == "C"]
    require(len(ids) == OFFSETS[-1] and ids[:len(first)] == first
            and stream[:WITHDRAW] == order[START:] and all(len(b) == 8 for b in ids)
            and all(len(b) == PERIOD for b in banks.values()), "Different practice stream")
    pins.update(plan=PLAN, gates=GATES, prefix=digest(stream), objective="both",
                switch=references(root, seed, parent, order), repeats=WITHDRAW//PERIOD,
                examples=len(ids)*8, tokens=len(ids)*800, field_examples=WITHDRAW*8,
                field_tokens=WITHDRAW*800)
    return pins, parent, child, cases, ids, banks
