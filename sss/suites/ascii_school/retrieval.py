"""Matched table retrieval probes. Never inserted into the lesson bank."""

from .chat import LOOK, transcript
from .exercises import SYMBOLS, labels, one, rand, word


def panel(count=48):
    if count < 6 or count % 6:
        raise ValueError("Balance target positions in blocks of six")
    for index in range(count):
        rng = rand(f"retrieval-development-v1/{index}")
        keys = labels(rng, 6)
        first = rng.sample(SYMBOLS, 6)
        values = [c + word(rng, 5, SYMBOLS) for c in first]
        for size in (1, 2, 6):
            pos = index % size
            order = list(range(1, size))
            order.insert(pos, 0)
            for width in (1, 6):
                lines = "\n".join(keys[i] + "=" + values[i][:width] for i in order)
                question = (
                    f"Read the value next to {keys[0]}. Give it exactly.\n" + lines
                )
                for tool in (False, True):
                    case = one(
                        "lookup", question, values[0][:width], [LOOK] if tool else []
                    )
                    yield (
                        (size, width, tool, pos),
                        transcript(case),
                        set(map(ord, first[1:size])),
                    )


def key_swaps(count=48):
    """Change only the requested key across all six positions in one table."""
    for index in range(count):
        rng = rand(f"swap-development-v1/{index}")
        keys = labels(rng, 6)
        first = rng.sample(SYMBOLS, 6)
        values = [c + word(rng, 5, SYMBOLS) for c in first]
        for tool in (False, True):
            lines = "\n".join(k + "=" + v for k, v in zip(keys, values, strict=True))
            for pos, key in enumerate(keys):
                question = f"Read the value next to {key}. Give it exactly.\n" + lines
                case = one("lookup", question, values[pos], [LOOK] if tool else [])
                yield (index, tool, pos), transcript(case)
