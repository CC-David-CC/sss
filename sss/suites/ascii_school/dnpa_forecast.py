"""Conditions for learning future use from settled practice examples."""

ARMS = ("ready", "exact", "rule", "uniform", "query", "learned", "shuffle",
        "lag8", "wait", "abstain")


def lag(arm):
    if arm not in ARMS:
        raise ValueError("Unknown feedback condition")
    return 8 if arm in ("lag8", "wait", "abstain") else 1
