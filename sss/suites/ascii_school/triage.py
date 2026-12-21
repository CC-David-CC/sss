"""Read-only prioritization for ASCII School. No submission or promotion authority."""

import csv
import json
from collections import Counter
from pathlib import Path

from .research_map import parse
from .residual_history import import_history

# Ordered by first interpretable test, not by expected quality.
WAVES = (
    (
        "Replay",
        "Read completed results",
        (
            (
                "Batch phase",
                (1, 2, 9, 10),
                "Reconcile the archived cells and deliberately drop one seed.",
            ),
            (
                "Skill transitions",
                (6, 11, 16, 35),
                "Audit exposure and paired changes. Flag missing item-level evidence.",
            ),
            (
                "Architecture counts",
                (4, 5, 8),
                "Recount active, shared and stored weights in the pilot. Audit timing conditions.",
            ),
        ),
    ),
    (
        "CPU",
        "Reuse shared numerical checks",
        (
            (
                "Residuals",
                (3, 12, 13),
                "Compare one recorded step with decoded movement, carry, byte count and restart.",
            ),
            (
                "Protected projection",
                (56, 61, 65),
                "Check writable movement, violations and a corrupted decoder on one 30M layer.",
            ),
            (
                "Repeated blocks",
                (14, 71, 72, 73, 83, 84),
                "Match logits at fixed T. Inspect saved bytes and gradient disagreement.",
            ),
            (
                "Gradient pair",
                (37, 39, 40, 41, 43, 44, 46, 47),
                "One practice batch, two gradient vectors, five encodings and a small candidate grid.",
            ),
        ),
    ),
    (
        "Probe",
        "Build inexpensive tests first",
        (
            ("Digit sum", (89,), "Exhaust the decimal oracle and both nesting orders."),
            (
                "Packed logic",
                (103, 107, 114),
                "Check digits, individual lanes, tails and corrupt gates.",
            ),
            (
                "Rule evidence",
                (23, 24, 25, 30),
                "Give a baseline two ambiguous observations and one distinguishing case. Check on new inputs.",
            ),
            (
                "Delayed memory",
                (7, 20, 77, 85),
                "Generate renamed chains and length controls. Validate every target with a second traversal.",
            ),
            (
                "State and intervention",
                (15, 22, 51, 52, 64, 68, 69),
                "Probe reset, noise and one changed field on a copy. Restore and verify the original digest.",
            ),
            (
                "Subspace checks",
                (26, 48, 49, 80),
                "Compare one training-derived direction with an equal-cost random control and a numerical derivative.",
            ),
        ),
    ),
    (
        "Paired",
        "Use a short paired continuation or scratch run",
        (
            (
                "Adapter subsets",
                (87, 88, 91),
                "Test gradient ownership, inactive state and replacement rollback.",
            ),
            (
                "Adapter loops",
                (90,),
                "Measure simultaneous and successive orders on the same frozen core.",
            ),
            (
                "Attention supervision",
                (92, 93, 94, 95, 96, 97, 98, 100),
                "Compare key, value and per-loop source supervision with token-only and shuffled-target controls.",
            ),
            (
                "Depth transfer",
                (74, 75, 76, 82),
                "Hold tasks fixed. Vary depth with and without local supervision and a hard halt bound.",
            ),
            (
                "Learning budget",
                (32, 34, 38, 45),
                "Reuse one verified checkpoint and compare two predeclared practice policies. Log every call.",
            ),
            (
                "Correction allocation",
                (53, 54, 58, 63, 67),
                "Hold bytes fixed. Randomize placement of writable fields against a ranked policy.",
            ),
            (
                "Systems",
                (28, 29, 42),
                "Check one block against a decoded, stored or exact derivative reference before a full model.",
            ),
        ),
    ),
    (
        "Build",
        "A new mechanism is required",
        (
            (
                "Attention adapters",
                (99,),
                "Train retrieval and extraction adapters separately and check the original weights after each merge.",
            ),
            (
                "Alternative operators",
                (17, 18, 19, 21, 27),
                "Swap one block or local update at equal width. Test causality, derivatives and reset.",
            ),
            (
                "Compiled interfaces",
                (50, 60, 62, 66, 86),
                "Verify one bounded circuit in a 30M block and compare a correct route with bypass.",
            ),
            (
                "Refinement and cache",
                (55, 57, 59, 78, 79, 81),
                "Test one extra pass against recomputation. Verify cache isolation and convergence before an implicit solve.",
            ),
            (
                "Native instructions",
                (101, 109, 110),
                "Reconcile native binaries and verify resources per target.",
            ),
            (
                "Learned circuits",
                (102, 104, 105, 106, 108, 111, 112),
                "Verify the digital graph and fallback before replacement.",
            ),
            (
                "Shared device",
                (113, 115),
                "Use matched solo measurements before a dedicated overlap test.",
            ),
            (
                "Agent and world",
                (31, 33, 36, 70),
                "Build one shared observation trace and evaluate a route ablation and an interrupted goal.",
            ),
        ),
    ),
)
GATES = {
    20: "One diagnostic and an integrity check",
    40: "Short paired control and treatment",
    60: "Second seed, negative control and restart",
    80: "Third seed, matched resources and failure analysis",
}


def ordered(categories):
    by_id = {r["id"]: r for r in categories}
    ids = [n for _, _, groups in WAVES for _, ns, _ in groups for n in ns]
    if Counter(ids) != Counter(by_id.keys()) or len(by_id) != len(categories):
        raise ValueError("Each category requires exactly one initial test group")
    return [
        {**by_id[n], "wave": wave, "group": name, "probe": probe}
        for wave, _, groups in WAVES
        for name, ns, probe in groups
        for n in ns
    ]


def review(root):
    """Read protected summaries only. No blind scores, models or ingestion by age."""
    base = Path(root) / "docs"
    rows = ordered(
        parse((base / "residual/RESEARCH.md").read_text(), base / "residual")
    )
    history = import_history(base / "benchmarks")

    def read(name):
        return json.loads((base / "residual/fixture-v1" / (name + ".json")).read_text())

    depth = read("depth")
    arms = read("projection")["runs"]
    screens = read("directions")
    if [s["seed"] for s in screens] != [4201, 4202, 4203] or len(
        {s["batch"] for s in screens}
    ) != 1:
        raise ValueError("Missing or mismatched initializations")
    grid = read("screen")
    if (
        len({r["initial"] for r in arms}) != 1
        or [r["arm"] for r in arms] != ["dynamic", "fixed", "prefix"]
        or not all(r["restart"] for r in arms)
    ):
        raise ValueError("Unpaired projection controls")
    trace = arms[-1]["trace"]
    if len(trace) != 2 or any(
        t["protected_violations"]
        or t["scale_changes"]
        or not t["changed"]
        or not t["blocked"]
        for t in trace
    ):
        raise ValueError("Lock failure or inactive treatment")
    r8 = {r["k"]: r for r in depth["rows"] if r["t"] == 8}
    if set(r8) != {1, 2, 4, 8} or len({r["logits"] for r in r8.values()}) != 1:
        raise ValueError("Mismatch across gradient windows")
    if any(
        r["blocks"] != 8 * r["t"] or r["differentiated"] != 8 * r["k"]
        for r in depth["rows"]
    ):
        raise ValueError("Wrong loop counts")
    if grid["parent"] != depth["parent"] or grid["batch"] != depth["batch"]:
        raise ValueError("Different practice fixture")
    for trial in screens:
        if (
            abs(trial["axes"]["bb"] / trial["axes"]["aa"] - 1) > 1e-6
            or len({(r["sgd"], r["adam"]) for r in trial["grid"]}) != 25
            or trial["best_training"] != min(trial["grid"], key=lambda r: r["loss"])
            or trial["reconstruction_relative_error"] > 1e-5
        ):
            raise ValueError("Invalid candidate screen")
    with (base / "residual/fixture-v1/cpu.csv").open() as f:
        counts = list(csv.DictReader(f))
    return {
        "rows": rows,
        "steps": GATES,
        "depth": depth,
        "projection": arms,
        "directions": screens,
        "coverage": {
            "summaries": len(history["matrix"]),
            "cpu_rows": len(counts),
            "groups": len({r["group"] for r in rows}),
            "waves": Counter(r["wave"] for r in rows),
        },
    }
