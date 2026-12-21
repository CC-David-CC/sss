"""Residual precision protocol. Standard library only, no device or queue authority."""

from sss.records import digest

from .interventions import multiplier

PIN = "94cff2d1627d32c3d024682adfe67ed45f74f505"
VERSION = "sss-residual-1"
SEEDS = (4201, 4202, 4203)
GROUP = 32
BLOCK = 2048  # groups per residual work tile
ARMS = {"D": "none", "F": "fp32", "H": "fp16", "P8": "q8", "P4": "q4", "P2": "q2"}
RATE = 0.00055 * multiplier("q4-direct", 256 * 64 + 1)
BITS = {"none": 0, "fp32": 32, "fp16": 16, "q8": 8, "q4": 4, "q2": 2}


def layout(arm, n):
    if arm not in ARMS or type(n) != int or n <= 0:
        raise ValueError("Unknown arm or invalid element count")
    kind = ARMS[arm]
    bits = BITS[kind]
    packed = kind.startswith("q")
    groups = (n + GROUP - 1) // GROUP if packed else 0
    size = groups * GROUP if packed else n
    return {
        "format": kind,
        "bits": bits,
        "effective_levels": (1 << bits) - 1 if packed else None,
        "padding": size - n,
        "payload": size * bits // 8,
        "scales": groups * 4,
    }


def protocol():
    return {
        "version": VERSION,
        "base": PIN,
        "study": "post-update rounding feedback",
        "question": "How much fresh exact accuracy and retention does persistent correction buy per byte?",
        "stage": "continuation",
        "categories": [3, 8, 9, 10, 12, 13],
        "treatment": ["residual"],
        "seeds": list(SEEDS),
        "order": list(ARMS),
        "parent_round": 256,
        "first": 257,
        "last": 272,
        "round_examples": 2048,
        "batch": 32,
        "forward": "direct Q4",
        "group": GROUP,
        "scale": "fp32 absmax",
        "rounding": "stochastic after conversion",
        "correction_rounding": "nearest even",
        "carry_at_conversion": "zero",
        "schedule": "quarter",
        "lr": RATE,
        "optimizer": {
            "name": "fused AdamW",
            "betas": [0.9, 0.95],
            "epsilon": 1e-8,
            "weight_decay": 0.1,
            "norm_clip": 1.0,
            "moments": "fp32",
            "gradients": "fp32",
        },
        "matched": [
            "parent",
            "conversion",
            "seed",
            "data_order",
            "masks",
            "update_boundaries",
            "probe_ids",
            "horizon",
            "device",
            "timing",
            "optimizer",
            "rounding_stream",
        ],
        "primary": "per-seed paired difference in mean fresh whole-answer fraction over 16 rounds, then equal seed weights",
        "decision": "Exploratory. No equivalence margin. Keep repeated observations paired. Report incomplete seeds separately.",
        "gate": "Smoke D and F first, then all formats. Independent allocation and measured end-to-end round time required before expansion.",
        "blind": "sealed",
    }


def plan():
    p = protocol()
    n = 30482944
    matrix = 30474240
    slots = (matrix // GROUP) * 20 + (n - matrix) * 4 + 2 * n * 4
    r = p["last"] - p["first"] + 1
    jobs = []
    for seed in SEEDS:
        for arm in ARMS:
            storage = layout(arm, matrix)
            size = slots + storage["payload"] + storage["scales"]
            jobs.append(
                {
                    "seed": seed,
                    "arm": arm,
                    "residual": storage,
                    "slot_tensor_bytes_lower_bound": size,
                    "config": digest([p, seed, arm, storage]),
                    "status": "pending",
                }
            )
    count = len(jobs) * r
    return {
        "protocol": p,
        "jobs": jobs,
        "resources": {
            "rounds": count,
            "updates": count * p["round_examples"] // p["batch"],
            "presentations": count * p["round_examples"],
            "matrix_elements": matrix,
            "parameters": n,
            "two_slots_lower_bound_bytes": 2
            * sum(job["slot_tensor_bytes_lower_bound"] for job in jobs),
            "weights_and_dense_bytes": slots - 8 * n,
            "gradient_bytes": 4 * n,
            "moment_bytes": 8 * n,
            "expanded_parameter_bytes": 4 * n,
            "seconds_per_round": None,
            "gpu_seconds": None,
            "gpu_peak_bytes": None,
            "headroom": "Unknown until isolated measurement including checkpoint and evaluation. Excludes logs, metadata, buffer, RNG, transient staging and filesystem overhead.",
        },
        "allocation": None,
        "submitted": False,
    }


def validate_plan(doc):
    if digest(doc) != digest(plan()):
        raise ValueError("Unrecognized study or resource plan")
    return digest(doc)
