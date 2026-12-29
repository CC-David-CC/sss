"""Finite controls for the SSS whole-answer score, independent of a model or training bank."""

from itertools import product
import json
from typing import NamedTuple

from sss.evidence_controls import score_groups


# Four views in this order. The first bit is the requested answer in every domain.
BITS = ((0, 0), (1, 0), (0, 1), (1, 1))
RELEVANT = ((0, 1), (2, 3))
NUISANCE = ((0, 2), (1, 3))
HORIZONS = (1, 2, 4, 8)


def reply(bit):
    if type(bit) is not int or bit not in (0, 1):
        raise ValueError("Expected exactly one binary answer")
    return f"{bit}\n"


def measure(families, reader):
    """Give a stateless reader one immutable observation at a time, without the answer."""
    truth, outputs = [], []
    for group in families:
        if len(group) != len(BITS):
            raise ValueError("Need the whole four-view group")
        truth.append([reply(bit) for bit, _ in BITS])
        outputs.append([reader(view) for view in group])
    return score_groups(truth, outputs, relevant=RELEVANT, nuisance=NUISANCE)


def phase_groups():
    """A quarter-cycle tone. Reverse time to edit its label or invert all samples as a nuisance."""
    for a, b in product(range(1, 5), repeat=2):
        group = []
        for reverse, invert in BITS:
            x = -a if invert else a
            y = -b if reverse != invert else b
            group.append((x, y, -x, -y))
        yield tuple(group)


def phase(signal):
    return reply(int(signal[0] * signal[1] < 0))


def power_only(signal):
    # Energy is constant within each quartet, so the best possible accuracy is half.
    return reply(int(sum(x*x for x in signal) > 32))


class Delivery(NamedTuple):
    request: int
    services: tuple


def queue_groups():
    """Two streams get one service each per tick. Ask for the requested stream's final payload."""
    for length, stream in product(range(1, 5), (0, 1)):
        group = []
        for bit, reverse in BITS:
            services = []
            for tick in range(length):
                payload = bit if tick == length - 1 else tick % 2
                for name in ((1, 0) if reverse else (0, 1)):
                    services.append((name, payload if name == stream else 1-payload))
            group.append(Delivery(stream, tuple(services)))
        yield tuple(group)


def deliver(item, *, swap=False):
    destination = item.request ^ int(swap)
    return reply(next(value for name, value in reversed(item.services) if name == destination))


class State(NamedTuple):
    current: int
    replacement: int
    remaining: int


def advance(state):
    """A deterministic finite Markov chain. Merge states differing only in the initial bit at H."""
    if state.remaining == 0:
        return state
    visible = state.replacement if state.remaining == 1 else state.current
    return State(visible, state.replacement, state.remaining-1)


def memory_groups(horizon, step, objective):
    if (type(horizon) is not int or horizon not in HORIZONS or type(step) is not int
            or not 0 <= step <= horizon+1 or objective not in ("recall", "latest")):
        raise ValueError("Outside the finite panel")
    # The latest task asks about the replacement once due. Swap the intervention axes
    # using the requested time, independently of what the transition actually produced.
    due = objective == "latest" and step >= horizon
    group = []
    for bit, nuisance in BITS:
        old, new = (nuisance, bit) if due else (bit, nuisance)
        state = State(old, new, horizon)
        for _ in range(step):
            state = advance(state)
        group.append(state)
    return (tuple(group),)


def reference(n, profile):
    """Per-family counts derived directly from the four truth-table rows."""
    # exact, complete, constant, distinct, most common, relevant both/flips, nuisance both/flips
    counts = {
        "correct": (4, 1, 0, 2, 2, 2, 2, 2, 0),
        "opposite": (0, 0, 0, 2, 2, 0, 2, 0, 0),
        "energy": (2, 0, 1, 2, 2, 0, 0, 1, 0),
        "order": (2, 0, 0, 2, 2, 1, 2, 0, 2),
        "forgot": (2, 0, 0, 2, 2, 0, 0, 0, 2),
    }
    exact, complete, constant, distinct, top, rb, rf, nb, nf = counts[profile]
    return dict(families=n, total=4*n, exact=n*exact, complete=n*complete,
                constant=n*constant, distinct=distinct, most_common=n*top,
                relevant=dict(pairs=2*n, both=n*rb, flips=n*rf),
                nuisance=dict(pairs=2*n, both=n*nb, flips=n*nf))


def audit():
    """Return aggregate counts only. A discrepancy fails the entire control battery."""
    rows = []

    def check(domain, policy, families, reader, n, profile, horizon=None, step=None):
        seen = measure(families, reader)
        if seen != reference(n, profile):
            raise ValueError(f"Unexpected {domain} score for {policy} at {horizon}/{step}")
        rows.append(dict(domain=domain, policy=policy, horizon=horizon, step=step, **seen))

    check("phase", "relative", phase_groups(), phase, 16, "correct")
    check("phase", "opposite", phase_groups(), lambda s: reply(int(s[0]*s[1] > 0)), 16, "opposite")
    check("phase", "power", phase_groups(), power_only, 16, "energy")
    check("queue", "tagged", queue_groups(), deliver, 8, "correct")
    check("queue", "swapped", queue_groups(), lambda x: deliver(x, swap=True), 8, "opposite")
    check("queue", "last", queue_groups(), lambda x: reply(x.services[-1][1]), 8, "order")
    for h in HORIZONS:
        for t, task in product(range(h+2), ("recall", "latest")):
            expected = "forgot" if task == "recall" and t >= h else "correct"
            check("memory", task, memory_groups(h, t, task), lambda s: reply(s.current), 1, expected, h, t)
    return rows


if __name__ == "__main__":
    print(json.dumps(audit(), allow_nan=False, indent=2))
