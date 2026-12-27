"""Longer isolated field practice from the three sealed original P4 readers."""

from random import Random

from .reader_substeps import SIZES, batches

ANCHORS = {
    7612: "e8ea06565d230fa7a482002e1e0f200bea552dffa0044fe88d79f067570ae2be",
    7613: "434229d9ac0ec6d02d5d7194fcffec1e210e85a9f7c3fdd6a5aad0c8ff187954",
    7614: "cd793d585432f042112927a24a96ce8cd5d1f76be7d016baa5de30a2f5030ac6",
}
FIELD_STEPS = {s: (s+3072,) for s in range(12288, 49152, 3072)}


def field_plan(seed):
    reference = batches(seed, "staged", 24576)
    plan = reference[:12288]
    rng = Random(seed)
    for _ in range(64):
        epoch = rng.sample(range(SIZES["F"]), SIZES["F"])
        plan.extend(("F", tuple(epoch[i:i+8])) for i in range(0, len(epoch), 8))
    if len(plan) != 49152 or plan[:24576] != reference:
        raise ValueError("Field order changed")
    return plan
