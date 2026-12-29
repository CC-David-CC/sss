"""Select between equivalent prompts using only the probability of two generated tokens."""

from collections import Counter
from math import exp, fsum, isfinite, log, log1p

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.structured_teaching import STOP
from .reader_relabel import NAMES, checked, choose, read, requests

TABLES, KEYS, N = 8, 12, 96
WIDTH = 2*len(NAMES)*KEYS
ROWS = TABLES*WIDTH
POLICIES = ("direct", "global", "to_ab", "prefer", "reverse")
BITS = (*POLICIES, "oracle")
FIELDS = ("symbol", "stop", "exact", "strict", "first", "second", "both_rows", "rows_and_exact")
SHIFTS = dict(table=TABLES-1, key=KEYS-1)
LIMIT = 2*log(32)+1e-12


def token_cost(row, emitted):
    """Compute negative log P(greedy token), retaining small residuals near probability one."""
    require(len(row) == 32 and all(type(x) is float and isfinite(x) for x in row),
            "Expected a finite vocabulary row")
    require(type(emitted) is int and emitted == max(range(32), key=row.__getitem__),
            "Different greedy output")
    return log1p(fsum(exp(x-row[emitted]) for j, x in enumerate(row) if j != emitted))


def costs(replies, first, second):
    """The second distribution is conditioned on the actual first output, even on errors."""
    require(0 < len(replies) == len(first) == len(second), "Mismatched decoding lengths")
    out = []
    for pair, left, right in zip(replies, first, second, strict=True):
        require(len(pair) == 2, "Expected two generated tokens")
        out.append(token_cost(left, pair[0])+token_cost(right, pair[1]))
    return out


def decisions(left, right):
    """A positive vote selects the renamed prompt. Zero is a tie. No task metadata."""
    require(len(left) == len(right) == ROWS, "Missing confidence values")
    require(all(type(x) is float and isfinite(x) and 0 <= x <= LIMIT
                for scores in (left, right) for x in scores), "Invalid cost")
    return tuple((b < a)-(a < b) for a, b in zip(left, right, strict=True))


def rotate(flags, kind, distance):
    """Move a decision across tables or keys, keeping operation and row order fixed."""
    require(len(flags) == ROWS and kind in SHIFTS and type(distance) is int
            and 1 <= distance <= SHIFTS[kind], "Invalid rotation")
    if kind == "table":
        return flags[distance*WIDTH:]+flags[:distance*WIDTH]
    return tuple(flags[i-i % KEYS+(i+distance) % KEYS] for i in range(ROWS))


def policies(bank, direct_costs, renamed_costs):
    require(len(bank) == ROWS, "Incomplete paired requests")
    vote = decisions(direct_costs, renamed_costs)
    picks = {
        "direct": (False,)*ROWS,
        "global": (True,)*ROWS,
        "to_ab": tuple(choose("to_ab", r.ops) for r in bank),
        "prefer": tuple(v > 0 for v in vote),
        "reverse": tuple(v < 0 for v in vote),
    }
    shifts = {k: [rotate(picks["prefer"], k, i+1) for i in range(n)] for k, n in SHIFTS.items()}
    return vote, picks, shifts


def masks(ids, flags, hit):
    original = hit[ids[0]][flags[ids[0]]]
    return original, original and all(hit[i][flags[i]] for i in ids[1:])


def sparse(c):
    return [[*key, n] for key, n in sorted(c.items())]


def summarize(records, outputs, votes, picks, shifts, target, position, hit):
    totals = {k: Counter(dict.fromkeys(FIELDS, 0)) for k in POLICIES}
    joint, choices = Counter(), Counter()
    controls = {k: [[0, 0, 0, 0] for _ in shifts[k]] for k in SHIFTS}
    for ids in records:
        j = ids[0]
        choices[votes[j], int(hit[j][0])+2*int(hit[j][1]),
                int(outputs[j][0][0] == outputs[j][1][0])] += 1
        ok = {k: masks(ids, picks[k], hit) for k in POLICIES}
        for k in POLICIES:
            reply, (one, two), _ = outputs[j][picks[k][j]]
            a, b = position[j]
            both = (one, two) == (a, b)
            exact, strict = ok[k]
            totals[k].update(symbol=reply[0] == target[j][0], stop=reply[1] == STOP,
                             exact=exact, strict=strict, first=one == a, second=two == b,
                             both_rows=both, rows_and_exact=both and exact)
        # This is a ceiling for a label-aware selector with the same two replies per request.
        ok["oracle"] = any(hit[j]), all(any(hit[i]) for i in ids)
        joint[tuple(sum(int(ok[k][m]) << bit for bit, k in enumerate(BITS)) for m in range(2))] += 1
        for kind, rotations in shifts.items():
            for branch, row in zip(rotations, controls[kind], strict=True):
                x, y = masks(ids, branch, hit)
                row[0] += x
                row[1] += y
                row[2] += x and ok["prefer"][0]
                row[3] += y and ok["prefer"][1]
    return dict(n=N, scores={k: dict(v) for k, v in totals.items()}, paired=sparse(joint),
                choices=sparse(choices), rotated=controls)


def measure(pairs, direct, renamed, direct_costs, renamed_costs, native, assisted):
    """Freeze all choices before grading. Retain no request, logits or per-start flags."""
    from .reader_prefer_checks import verify_panel

    require(len(pairs) == TABLES, "Expected eight table pairs")
    bank = requests(pairs)
    lookup = {r: i for i, r in enumerate(bank)}
    require(len(bank) == len(lookup) == ROWS, "Repeated or missing input")
    votes, picks, shifts = policies(bank, direct_costs, renamed_costs)
    left, right = read(bank, direct), read(bank, renamed)
    outputs = [(left[r], right[r]) for r in bank]
    target = [(r.answer(), STOP) for r in bank]
    position = [r.trace() for r in bank]
    hit = [(a[0] == y, b[0] == y) for (a, b), y in zip(outputs, target, strict=True)]
    grouped = {k: [] for k in NAMES}
    for _, name, group, _ in checked(pairs):
        grouped[name].append(tuple(lookup[r] for r in group))
    require(all(len(g) == N for g in grouped.values()), "Unexpected program census")
    panel = {name: summarize(rows, outputs, votes, picks, shifts, target, position, hit)
             for name, rows in grouped.items()}
    return verify_panel(panel, native, assisted)
