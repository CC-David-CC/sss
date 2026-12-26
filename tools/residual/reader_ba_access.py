"""Bound externally decomposed BA calls from existing one-operation responses."""

from collections import Counter

from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, SINGLE, Request, functions
from sss.suites.ascii_school.structured_teaching import PAYLOAD
from .audit_structured_replication import require
from .reader_ba_diagnostic import ADDRESS, address_controls, audit_address, original


def coverage(pairs):
    """Prove coverage using the actual prompts, including record order and operation."""
    single = Counter(Request(rows, k, op).inputs() for rows, _ in pairs for op in SINGLE for k in KEYS)
    require(len(single) == len(pairs)*24, "Repeated one-step original")
    total = Counter()
    moved = Counter()
    for rows, _ in pairs:
        maps = functions(rows)
        for a, b in PROGRAMS:
            expected = Counter(Request(rows, k, (b,)).inputs() for k in KEYS)
            right, wrong = Counter(), Counter()
            for key in KEYS:
                query = Request(rows, key, (a, b))
                z = rows[query.trace()[0]][-1]-PAYLOAD
                good = Request(rows, z, (b,))
                bad = Request(rows, (z+1) % len(KEYS), (b,))
                require(z == maps[a][key] and good.answer() == query.answer()
                        and bad.answer() != good.answer(), "Invalid intermediate")
                right[good.inputs()] += 1
                wrong[bad.inputs()] += 1
            require(right == expected == wrong, "Wrong second-operation multiset")
            total.update(right)
            moved.update(wrong)
    require(total == single+single == moved, "Changed panel coverage")
    return len(single)


def bounds(n, correct):
    """For one program, bound correct answers with right and wrong input codes."""
    require(type(n) is int and n > 0 and n % 2 == 0 and type(correct) is int
            and 0 <= correct <= n, "Invalid counts")
    half = n//2
    # Both sets of prompts are permutations of the same half panel.
    # A response correct for the shifted input cannot hit the original target.
    low, high = max(0, correct-half), min(half, correct)
    return dict(low=low, high=high, wrong_max=half-low, all_programs=2*correct)


def audit():
    runs = original(["address1.jsonl", *(f"rotation{i}.jsonl" for i in range(2, 11))], ADDRESS)
    audit_address(runs, 10)
    require(all(map(address_controls, runs)), "Control failure")
    n = coverage(tables()["validation"])
    require(n == 1152, "Wrong validation census")
    result = {}
    for r in runs:
        d = r["design"]
        if not d["cell"].endswith(("_route", "_route_shift")):
            continue
        v = r["rows"][-1]
        x = v["scores"]["validation"]["cells"]["familiar"]["stages"][-1]
        require(v["step"] == 2304 and x["common"]["families"] == n, "Wrong access panel")
        result[d["seed"], d["cell"]] = dict(correct=x["exact"], retained=sum(r["retention"]),
                                            **bounds(n, x["exact"]))
    require(len(result) == 4*len(SEEDS), "Incomplete controls")
    return result


if __name__ == "__main__":
    for key, row in sorted(audit().items()):
        print(*key, row)
