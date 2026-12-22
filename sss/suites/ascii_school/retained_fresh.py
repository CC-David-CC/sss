"""Aggregate repeated fresh-panel transitions without exposing question IDs."""

import math
from collections import Counter

from . import SKILLS
from .residual_report import require


def report(panel, parent, middle, later, elapsed_seconds):
    """Measure whole-answer gains retained at a later observed checkpoint.

    `panel` maps opaque question IDs to skills. Each score mapping must contain
    every panel ID with an explicit boolean. The elapsed boundary is supplied
    by the caller and must include the work charged to the arm. Correctness
    between the two observed checkpoints is unknown.
    """
    require(type(panel) is dict and len(panel) == 168, "Expected a 168-question panel")
    require(all(type(k) is str and k for k in panel), "Invalid question identity")
    require(Counter(panel.values()) == Counter({s: 8 for s in SKILLS}), "Incomplete skill coverage")
    for scores in (parent, middle, later):
        require(type(scores) is dict and scores.keys() == panel.keys()
                and all(type(value) is bool for value in scores.values()),
                "Missing or invalid panel outcomes")
    require(type(elapsed_seconds) in (float, int) and math.isfinite(elapsed_seconds)
            and elapsed_seconds > 0, "Missing elapsed cost")
    for skill in (*sorted(SKILLS), "__all__"):
        items = {k for k, value in panel.items() if skill == "__all__" or value == skill}
        a, b, c = [{k for k in items if scores[k]} for scores in (parent, middle, later)]
        acquired = b - a
        retained_new = acquired & c
        net = len(c) - len(a)
        yield {
            "skill": skill, "cases": len(items), "parent_correct": len(a),
            "middle_correct": len(b), "later_correct": len(c),
            "middle_gained": len(acquired), "middle_lost": len(a - b),
            "later_gained": len(c - b), "later_lost": len(b - c),
            "new_retained_at_later": len(retained_new),
            "parent_correct_at_both": len(a & b & c),
            "later_net": net, "elapsed_seconds": elapsed_seconds,
            "new_retained_per_second": len(retained_new) / elapsed_seconds,
            "later_net_per_second": net / elapsed_seconds,
        }


def compare(panel, parent, control_middle, control_later, treatment_middle,
            treatment_later, control_seconds, treatment_seconds):
    """Compare the same panel and parent; return per-skill paired counts only."""
    control = list(report(panel, parent, control_middle, control_later, control_seconds))
    treatment = list(report(panel, parent, treatment_middle, treatment_later, treatment_seconds))
    for left, right in zip(control, treatment, strict=True):
        skill = left["skill"]
        items = {k for k, value in panel.items() if skill == "__all__" or value == skill}
        c = {k for k in items if not parent[k] and control_middle[k] and control_later[k]}
        t = {k for k in items if not parent[k] and treatment_middle[k] and treatment_later[k]}
        yield {
            "skill": skill, "cases": len(items),
            "control_only_new_retained": len(c - t),
            "treatment_only_new_retained": len(t - c),
            "both_new_retained": len(c & t),
            "neither_new_retained": len(items - c - t),
            "control_new_retained": len(c), "treatment_new_retained": len(t),
            "control_seconds": control_seconds, "treatment_seconds": treatment_seconds,
            "control_new_retained_per_second": left["new_retained_per_second"],
            "treatment_new_retained_per_second": right["new_retained_per_second"],
            "difference_per_second": right["new_retained_per_second"] - left["new_retained_per_second"],
            "control_later_net": left["later_net"], "treatment_later_net": right["later_net"],
        }
