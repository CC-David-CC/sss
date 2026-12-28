"""Practice-only matched prompts for timing the protection of a two-call path."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from random import Random

from sss.records import digest
from .reader_coast import source as coast_source
from .reader_compose import KEYS, Request, functions
from .reader_key_rank import require
from .reader_signal import METRICS
from .reader_substeps import SEEDS, field
from .reader_switch_early import SPLITS
from .structured_teaching import ASK, PAYLOAD, STOP

PLAN = "47819d68527601947810c02fba6850448191f2e4d62012a39d4d4325c3222a73"
ARMS = ("sham", "early", "late", "swap_early", "swap_late")
OFFSETS = (0, 1, 8, 16, 32, 48, 64, 128)
LAGS = ((16, 32), (32, 48), (48, 64))
WINDOW = 16
FIELD_PINS = {
    7612: (
        "329ce1068b2a1b28a86421c087cb4d478c89496178e4fb384ea8b449e36ae6a5",
        "5d62e08c5f82f3a143a668e5f45ff71872d550965235855fe33a5a9d1d844592",
    ),
    7613: (
        "263e8d5278fe94763ed9ecaf412db48734cf98471f49ae6767bea629994c58ef",
        "ac85a03010a2484c7c8b33c6f74fc6c40252255b2ff4455132db22df6e68537d",
    ),
    7614: (
        "56f6291e8d25adf3cc6c9fd5553e06af128f7f3a610d4f9986949af650c89236",
        "37403ce100aa06aab9bd91ab84121d24c6695db444d09aab0f60ad0471e5c4cd",
    ),
}


def applied(name, step):
    require(name in ARMS and type(step) is int and 1 <= step <= 128, "Unknown rehearsal step")
    if name == "sham":
        return False
    return step <= WINDOW if name.endswith("early") else WINDOW < step <= 2*WINDOW


def contrasts():
    for (a, b), panel, k, metric in product(combinations(ARMS, 2), SPLITS, OFFSETS, METRICS):
        yield dict(before=a, after=b, panel=panel, offset=k, metric=metric)


def lag_contrasts():
    for (a, b), panel, (left, right), metric in product(
            (("early", "late"), ("swap_early", "swap_late")), SPLITS, LAGS, METRICS):
        yield dict(before=a, after=b, panel=panel, before_offset=left, after_offset=right, metric=metric)


def history_grid():
    for name, panel, metric in product(ARMS, SPLITS, METRICS):
        yield dict(arm=name, panel=panel, metric=metric)


def rehearsal(seed, practice):
    """Return two 16-batch banks of (tokens, target) with identical per-batch label counts."""
    require(seed in SEEDS and len(practice) == 64 and len({t for t, _ in practice}) == 64,
            "Expected distinct practice tables")
    rng = Random(f"prevention-1/{seed}")
    order = rng.sample(range(64), 64)
    values = rng.sample(KEYS, len(KEYS))
    banks = {"target": [], "swap": []}
    seen = {i: set() for i in order}
    for i in range(64):
        if i % 4 == 0:
            for bank in banks.values():
                bank.append([])
        code = values[i % len(values)]
        for op, position in ((1, i % 32), (0, 32+i % 32)):
            j = order[position]
            table = practice[j][0]
            start = functions(table)[op].index(code)
            request = Request(table, start, (op,))
            require(request.answer() == PAYLOAD+code and start not in seen[j], "Wrong field or duplicate")
            seen[j].add(start)
            for mode, bank in banks.items():
                key = bool(op) == (mode == "target")
                x, y = field(request, 30 if key else ASK)
                require(y == (code if key else PAYLOAD+code, STOP), "Unmatched prompt")
                bank[-1].append((x, y))
    require(all(len(v) == 2 for v in seen.values()), "Wrong table coverage")
    for a, b in zip(*banks.values(), strict=True):
        require(len(a) == len(b) == 8 and Counter(y for _, y in a) == Counter(y for _, y in b),
                "Wrong label histogram")
    return banks


def source(root, seed, data):
    require(sha256((root.parents[1]/"SUBSTEPS-PREVENTION.md").read_bytes()).hexdigest() == PLAN,
            "Different timing plan")
    pins, parent, child, cases, batches = coast_source(root, seed, data)
    banks = rehearsal(seed, data["practice"])
    require(tuple(digest(banks[k]) for k in ("target", "swap")) == FIELD_PINS[seed],
            "Different single-read window")
    pins.update(plan=PLAN, fields={name: digest(bank) for name, bank in banks.items()},
                field_examples=256, field_tokens=25600)
    return pins, parent, child, cases, batches, banks
