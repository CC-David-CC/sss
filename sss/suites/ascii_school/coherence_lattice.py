"""Supervised phase-coupling fixture on SSS key tables. No fitted model or text scoring.

The local rule and all additional phase dynamics are specified in
docs/residual/coherence-lattice/METHOD.md. Time is measured in eta times t.
"""

import json
import math
from functools import lru_cache

from .reader_compose import KEYS

N = len(KEYS)
PULSES = 24
OPS = range(2)
R = 8.0
SEED = 0.1
LAMBDA = 2.0 / R


def bessel_ratio(x):
    """I1(x) / I0(x) from positive power series, for |x| <= 16."""
    if not abs(x) <= 16:
        raise ValueError("outside the range of the bounded power series implementation")
    z = 0.25 * x * x
    term = a = b = 1.0
    for m in range(1, 85):
        term *= z / (m * m)
        a += term
        b += term / (m + 1)
        if term < 2e-17 * a:
            return 0.5 * x * b / a
    raise ArithmeticError("series did not converge")


def drift(k, c, r=R):
    return bessel_ratio(k) * c - 2 * k / r


def equilibrium(c=1.0, r=R):
    if not (0 < r <= 32 and -1 <= c <= 1):
        raise ValueError("invalid parameters")
    if r * c <= 4:
        return 0.0
    lo, hi = 0.0, r / 2
    for _ in range(64):
        mid = (lo + hi) / 2
        if drift(mid, c, r) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


STEADY = equilibrium()


def _rk4(k, c, dt, r):
    a = drift(k, c, r)
    b = drift(k + dt * a / 2, c, r)
    d = drift(k + dt * b / 2, c, r)
    e = drift(k + dt * d, c, r)
    return k + dt * (a + 2 * (b + d) + e) / 6


def evolve(k, c, t, model="clr", max_dt=1 / 32, r=R):
    if not (
        0 <= k <= 16
        and -1 <= c <= 1
        and 0 <= t < math.inf
        and 0 < max_dt < math.inf
        and 0 < r <= 32
    ):
        raise ValueError("invalid evolution arguments")
    if model == "ema":
        if r != R or c < 0:
            raise ValueError("EMA comparator specified only for nonnegative drive at r=8")
        return STEADY * c + (k - STEADY * c) * math.exp(-LAMBDA * t)
    if model != "clr":
        raise ValueError("unknown model")
    if c == 0:
        return k * math.exp(-2 * t / r)
    n = max(1, math.ceil(t / min(max_dt, r / 4)))
    for i in range(n):
        k = _rk4(k, c, t / n, r)
    return k


def reversal(age, model, dt=1 / 64, prune=False):
    """Time to lead and time to reach half the full-agreement equilibrium."""
    if not (0 < age < math.inf and 0 < dt <= 1):
        raise ValueError("expected positive age and step at most one")
    old = evolve(SEED, 1, age, model, dt)
    new = evolve(SEED, 0, age, model, dt)
    if prune:
        new = 0.0
    return {
        "age": age,
        "model": model,
        "pruned": prune,
        "old": old,
        "new": new,
        **correction(old, new, model, dt),
    }


def correction(old, new, model="clr", dt=1 / 64):
    """Measure correction from independently chosen link strengths at the switch.

    A tie at the switch counts as a crossing at zero. Full evidence for the
    replacement starts there. Half strength is an absolute threshold.
    """
    if not (0 <= new <= old <= STEADY and 0 < dt <= 1 and model in ("clr", "ema")):
        raise ValueError("invalid starting strengths, model or timestep")
    row = {"cross": None, "half": None}
    if model == "clr" and new == 0:
        return row
    if old == new:
        row["cross"] = 0.0
    if new >= STEADY / 2:
        row["half"] = 0.0
    if all(t is not None for t in row.values()):
        return row
    a, b = old, new
    # Bracket each crossing, then refine inside the single integration step.
    for i in range(int(512 / dt)):
        prev_a, prev_b = a, b
        a = prev_a * math.exp(-LAMBDA * dt)
        b = evolve(prev_b, 1, dt, model, dt)
        for key in ("cross", "half"):
            if row[key] is not None or b < (a if key == "cross" else STEADY / 2):
                continue
            lo, hi = 0.0, dt
            for j in range(28):
                mid = (lo + hi) * 0.5
                target = prev_a * math.exp(-LAMBDA * mid) if key == "cross" else STEADY / 2
                if evolve(prev_b, 1, mid, model, dt) >= target:
                    hi = mid
                else:
                    lo = mid
            row[key] = dt * i + hi
        if row["cross"] is not None and row["half"] is not None:
            return row
    raise ArithmeticError("reversal did not finish in the verification horizon")


@lru_cache(maxsize=8)
def grid(c, resolution, subdivisions):
    return tuple(
        evolve(i * 4 / resolution, c, 1, "clr", 1 / subdivisions) for i in range(resolution + 1)
    )


class Pulse:
    """Cached deterministic one-unit flow. Only 0, 1/2 and 1 drives occur in writes."""

    def __init__(self, resolution=4096, subdivisions=8):
        if any(type(x) is not int or x < 1 for x in (resolution, subdivisions)):
            raise ValueError("positive integer grid dimensions required")
        self.n = resolution
        self.maps = {c: grid(c, resolution, subdivisions) for c in (0.5, 1.0)}
        self.decay = math.exp(-LAMBDA)

    def step(self, k, c):
        if not 0 <= k <= 4 or c not in (0.0, 0.5, 1.0):
            raise ValueError("pulse outside the write grid")
        if c == 0:
            return k * self.decay
        p = k * (self.n / 4)
        i = min(int(p), self.n - 1)
        f = self.maps[c]
        return f[i] + (p - i) * (f[i + 1] - f[i])


def feedback_trial(force, self_pull, dt=1 / 64, age=64, horizon=96, floor=0.0):
    """Exploratory receiver dynamics, separate from fixed-agreement reversal."""
    if not (
        0 <= force <= 8
        and 0 < dt <= 1 / 16
        and 0 <= floor <= SEED
        and 0 < horizon < math.inf
        and (horizon / dt).is_integer()
    ):
        raise ValueError("invalid feedback experiment")

    # Both receivers are driven by a single phase reference. They do not compete for resources.
    def run(k, angle, goal):
        def velocity(a, w):
            return (force * math.sin(goal - a) - self_pull * w * math.sin(a), drift(w, math.cos(a)))

        result = []
        for _ in range(round(horizon / dt)):
            a, b = velocity(angle, k)
            c, d = velocity(angle + a * dt / 2, k + b * dt / 2)
            e, f = velocity(angle + c * dt / 2, k + d * dt / 2)
            g, h = velocity(angle + e * dt, k + f * dt)
            angle += dt * (a + 2 * c + 2 * e + g) / 6
            k = max(floor, k + dt * (b + 2 * d + 2 * f + h) / 6)
            result.append(k)
        return result, angle

    old, theta = run(evolve(SEED, 1, age), 0.0, math.pi / 2)
    new, _ = run(max(floor, evolve(SEED, 0, age)), math.pi / 2, 0.0)

    def first(margin):
        return next(
            ((i + 1) * dt for i, (a, b) in enumerate(zip(old, new)) if b - a >= margin), None
        )

    return {
        "force": force,
        "self_pull": self_pull,
        "age": age,
        "horizon": horizon,
        "minimum": floor,
        "takeover": first(0.0),
        "half_margin": first(STEADY / 2),
        "old": old[-1],
        "new": new[-1],
        "old_agreement": math.cos(theta),
    }


def new_bank():
    return [[SEED] * N for _ in KEYS]


def write(facts, rng, pulse):
    """Only the pair of one-step maps enters the clamped write stage."""
    if len(facts) != 2 or any(sorted(m) != list(KEYS) for m in facts):
        raise ValueError("expected two permutations of the key alphabet")
    clr = [new_bank(), new_bank()]
    ema = [new_bank(), new_bank()]
    mixed = [new_bank(), new_bank()]
    merged = new_bank()
    # Index which presynaptic phase should drive each target during teaching.
    inv = [[mapping.index(out) for out in KEYS] for mapping in facts]
    decay = math.exp(-LAMBDA)
    unit = STEADY * (1 - decay)
    step = pulse.step
    for t in range(PULSES):
        source = [[rng.getrandbits(1) for x in KEYS] for op in OPS]
        dest = [[source[o][inv[o][j]] for j in KEYS] for o in OPS]
        for x in KEYS:
            row0, row1 = clr[0][x], clr[1][x]
            ma0, ma1 = ema[0][x], ema[1][x]
            alt0, alt1 = mixed[t % 2][x], mixed[1 - t % 2][x]
            shared = merged[x]
            for j in KEYS:
                c0 = int(source[0][x] == dest[0][j])
                c1 = int(source[1][x] == dest[1][j])
                row0[j] = step(row0[j], c0)
                row1[j] = step(row1[j], c1)
                ma0[j] = decay * ma0[j] + unit * c0
                ma1[j] = decay * ma1[j] + unit * c1
                alt0[j] = step(alt0[j], c0)
                alt1[j] = step(alt1[j], c1)
                shared[j] = step(shared[j], 0.5 * (c0 + c1))
    return {"clr": clr, "ema": ema, "mixed": mixed, "shared": [merged, merged]}


def read(row, noise=None, scale=1.0):
    """Reset receivers to pi/2, clamp one source at zero and read after scale units.

    The analytic solution to theta_dot = -k sin(theta) ranks links by strength
    for a positive duration without noise. Tied receivers abstain.
    """
    if not row or not 0 <= scale < math.inf:
        raise ValueError("empty row or invalid duration")
    phases = [2 * math.atan(math.exp(-k * scale)) for k in row]
    if noise is not None:
        phases = [abs(math.remainder(a + n, math.tau)) for a, n in zip(phases, noise, strict=True)]
    best = min(phases)
    if phases.count(best) != 1:
        return None
    return phases.index(best)


def responses(mem):
    return tuple(tuple(read(row) for row in layer) for layer in mem)


def compare(facts, answers):
    return sum(facts[o][x] == answers[o][x] for o in OPS for x in KEYS)


def trajectory(maps, key, ops, shift=0):
    """Apply each supplied operation to the previous emitted key, including errors."""
    path = []
    for pos, op in enumerate(ops):
        if key is None:
            return None
        key = maps[op][key]
        if key is None:
            return None
        if pos == 0 and shift:
            key = (key + shift) % N
        path.append(key)
    return tuple(path)


def remap(mem, p):
    if sorted(p) != list(KEYS):
        raise ValueError("invalid coordinate map")
    out = [new_bank(), new_bank()]
    for op in OPS:
        for i in KEYS:
            for j in KEYS:
                out[op][p[i]][p[j]] = mem[op][i][j]
    return out


def recipient(mem, p):
    return tuple(
        tuple(None if v is None else p.index(v) for v in (read(mem[o][p[x]]) for x in KEYS))
        for o in OPS
    )


def frozen_copy(mem):
    # No cue or teacher data survives this boundary.
    return json.loads(json.dumps(mem, allow_nan=False))
