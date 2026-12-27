"""E6 reader widths, fixed exposure and pre-allocation cost accounting.

This is a design record. It cannot start a job or qualify a checkpoint.
"""

from collections import Counter

from sss.records import digest
from ..reader_address import SEEDS
from ..reader_compose import OMIT, training
from ..reader_substeps import FIELDS, SIZES, batches, field, panels
from ..reader_substeps_long import field_plan
from .diagnose import need
from .ledger import sha


WIDTHS = {
    # hidden width, feed-forward width, heads, expected trainable parameter count
    "3M": (192, 384, 3, 2965248),
    "30M": (512, 1792, 8, 30451712),
    "100M": (896, 3456, 14, 100083200),
}
EXPOSURE = {
    "p4_fields": dict(V=12288, F=36864),
    "staged": dict(V=12288, F=12288, C=24576),
    "direct": dict(C=49152),
}
END = 49152
TWIN = 24576
BATCH = 8
TOKENS = 100
PANEL = "8bf63e4620ab4e5770d10b668e86cea0bc38cbaa62693000005603eda595610e"


def geometry(size):
    need(size in WIDTHS, "Unregistered reader")
    d, f, heads, expected = WIDTHS[size]
    blocks = 8
    # QKV and O, gated FFN, then two RMS norms. The classifier reuses token weights.
    block = 4*d*d + 3*d*f + 2*d
    outer = d*(32+8+24+1+3)
    count = blocks*block + outer
    need(d == heads*64 and count == expected, "Parameter count drift")
    return dict(width=d, ffn=f, heads=heads, head_width=64, blocks=blocks, packet=True,
                per_block=block, outside_blocks=outer, parameters=count, trainable_reader=count)


def footprint(size):
    """Lower bounds before activations, staging, allocator, buffers and metadata."""
    n = geometry(size)["parameters"]
    return dict(weights_B=n*4, gradients_B=n*4, moments_B=n*8,
                adam_payload_B=n*12, resident_with_gradients_B=n*16)


def exposure(*, shared):
    """Count physical updates separately from the three effective trajectories."""
    need(type(shared) is bool, "Specify whether both stages have the same execution")
    logical = len(EXPOSURE)*END
    unique = logical - (TWIN if shared else 0)
    return dict(per_history=END, histories=len(EXPOSURE), logical=logical, physical=unique,
                shared_updates=logical-unique, presentations=unique*BATCH,
                teacher_forced_positions=unique*BATCH*TOKENS, all_seeds=unique*len(SEEDS))


def bank_identity():
    data = panels()
    need(digest(data) == PANEL, "Different task graphs")
    one, two = training(data, True), training(data, False, OMIT)
    need(len(one) == SIZES["V"] and len(two) == SIZES["C"] and
         all(r.ops != OMIT for r in two), "Held instruction in practice")
    # The field adapter groups by prompt, then request. Include the required stop.
    bank = [field(r, prompt) for prompt in FIELDS for r in one]
    need(len(bank) == SIZES["F"], "Changed field bank")
    x, y = zip(*bank, strict=True)
    return dict(panels=PANEL, practice=digest([r.inputs() for r in one]),
                fields=digest([x, y]), composition=digest([r.inputs() for r in two]),
                omitted=list(OMIT))


def orders(seed):
    need(seed in SEEDS, "Unregistered reader seed")
    out = {arm: field_plan(seed) if arm == "p4_fields" else batches(seed, arm, END)
           for arm in EXPOSURE}
    need(out["p4_fields"][:TWIN] == out["staged"][:TWIN], "Different field prefixes")
    need([v for t, v in out["staged"] if t == "C"] ==
         [v for t, v in out["direct"][:END-TWIN] if t == "C"], "Different composition prefixes")
    return out


def histories(parents, seed):
    """Check the new input order against the three original cohorts, including the two predecessors."""
    entries = {(item["schedule"], item["step"]): item for item in parents
               if item["seed"] == seed and item["step"] <= END}
    need(len(entries) == sum(row["seed"] == seed and row["step"] <= END for row in parents) == 5,
         "Missing or duplicate historical reader")
    result = {}
    for arm, data in orders(seed).items():
        need(Counter(t for t, _ in data) == EXPOSURE[arm] and
             all(len(ids) == BATCH and min(ids) >= 0 and max(ids) < SIZES[t] for t, ids in data),
             "Exposure drift")
        readings = {}
        for step in ([END] if arm == "p4_fields" else [36864, END]):
            pin = entries.get((arm, step))
            stream = digest(data[:step])
            need(pin and stream == pin["order"] and pin["panels"] == PANEL
                 and pin["parameters"] == WIDTHS["30M"][-1] and sha(pin["checkpoint"]) and
                 sha(pin["model"]) and sha(pin["initial"]), "Wrong historical control")
            readings[step] = dict(order=stream, history_checkpoint=pin["checkpoint"],
                                  history_model=pin["model"], history_runtime=pin["runtime"])
        result[arm] = dict(exposure=EXPOSURE[arm], reference=readings, prefix=digest(data[:TWIN]))
    need(len({pin["initial"] for pin in entries.values()}) == 1, "Different initial weights within seed")
    return result


def estimate(pilot, size, *, shared):
    """Project from measured training-only seconds for each task on the same allocation."""
    need(size in WIDTHS and pilot["size"] == size and pilot["status"] == "VERIFIED" and
         pilot["geometry"] == geometry(size) and sha(pilot["receipt"]) and pilot["device"] and
         pilot["peak_B"] >= footprint(size)["resident_with_gradients_B"] and
         pilot["save_B"] >= footprint(size)["adam_payload_B"], "Missing matched pilot")
    physical = exposure(shared=shared)
    by_task = Counter()
    for row in EXPOSURE.values():
        by_task.update(row)
    if shared:
        by_task.subtract(dict(V=12288, F=12288))
    need(sum(by_task.values()) == physical["physical"], "Wrong common prefix")
    times = {}
    for t, count in by_task.items():
        data = pilot["training"][t]
        n, sec = data["updates"], data["seconds"]
        need(type(n) is int and n > 0 and type(sec) in (int, float) and 0 < sec < float("inf"),
             "Training duration missing")
        times[t] = count*sec/n
    return dict(train_only_seconds_per_seed=sum(times.values()), training_by_task=times,
                pilot_peak_B=pilot["peak_B"], pilot_save_B=pilot["save_B"],
                excludes=["evaluations", "restart checks", "saves", "transfers", "queue"])
