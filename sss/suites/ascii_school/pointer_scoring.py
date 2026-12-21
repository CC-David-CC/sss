"""Score answers, key changes and voluntary stopping as separate behaviors."""

from collections import Counter
from itertools import combinations
from .residual_report import require


def signed(correct, total):
    require(
        type(correct) is int
        and type(total) is int
        and 0 <= correct <= total
        and total > 0,
        "Invalid count",
    )
    return correct - (total - correct)


def audit(rows, learned):
    require(bool(rows) and len(rows) % 6 == 0, "Expected six keys per table")
    counts = Counter()
    for i in range(0, len(rows), 6):
        table = rows[i : i + 6]
        require(
            len({r["table"] for r in table}) == 1
            and len({r["key"] for r in table}) == 6,
            "Mixed or repeated keys",
        )
        require(
            sorted(Counter(r["target"] for r in table).values()) == [3, 3],
            "Unbalanced table",
        )
        counts["constant"] += len({r["initial"] for r in table}) == 1
        counts["all_correct"] += all(r["exact"] for r in table)
        counts["none_correct"] += not any(r["exact"] for r in table)
        for a, b in combinations(table, 2):
            if a["target"] == b["target"]:
                counts["same_target_changed"] += a["initial"] != b["initial"]
                continue
            counts["different_target_changed"] += a["initial"] != b["initial"]
            counts["both_correct"] += a["exact"] and b["exact"]
        if learned:
            counts["constant_depth"] += len({r["passes"] for r in table}) == 1
            counts["path_correct"] += sum(r["path"] == r["oracle"] for r in table)
            counts["path_and_answer"] += sum(
                r["path"] == r["oracle"] and r["exact"] for r in table
            )
            counts["exact_time"] += sum(
                len(r["oracle"]) == r["passes"] and r["path"][-1].islower()
                for r in table
            )
    n = len(rows) // 6
    exact = sum(r["exact"] for r in rows)
    return dict(
        counts,
        tables=n,
        total=len(rows),
        exact=exact,
        net_points=signed(exact, len(rows)),
        different_target_pairs=9 * n,
        same_target_pairs=6 * n,
    )
