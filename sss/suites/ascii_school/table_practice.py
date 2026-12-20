"""Matched interventions on how often a table is reused with a different key."""

from sss.records import digest
from .chat import LOOK
from .exercises import SYMBOLS, labels, one, rand, word
from .school import verify


def practice(round_number, mode):
    if (
        mode not in ("reuse", "independent")
        or type(round_number) != int
        or round_number < 1
    ):
        raise ValueError("Invalid practice request")
    for size in (2, 6):
        for width in (1, 6):
            for group in range(24 // size):
                seed = f"practice-lookup-v1/{round_number}/{size}/{width}/{group}"
                rng = rand(seed)
                keys = labels(rng, size)
                first = rng.sample(SYMBOLS, size)
                values = [v + word(rng, width - 1, SYMBOLS) for v in first]
                for pos, key in enumerate(keys):
                    pairs = list(zip(keys, values, strict=True))
                    if mode == "independent":
                        other = rand(f"{seed}/distractors/{pos}")
                        names = [k for k in labels(other, size) if k != key]
                        chars = other.sample(SYMBOLS.replace(first[pos], ""), size - 1)
                        for j in range(size):
                            if j != pos:
                                pairs[j] = (
                                    names.pop(),
                                    chars.pop() + word(other, width - 1, SYMBOLS),
                                )
                    lines = "\n".join(k + "=" + v for k, v in pairs)
                    prompt = (
                        f"Read the value next to {key}. Give it exactly. Practice.\n"
                        + lines
                    )
                    row = one(
                        "lookup", prompt, values[pos], [LOOK] if group % 2 else []
                    )
                    verify(row)
                    yield dict(skill_id="ascii.lookup", row=row)


def replace_tables(ids, lessons, excluded, round_number, mode):
    selected = [
        i for i, k in enumerate(ids) if lessons[k]["skill_id"] == "ascii.lookup"
    ]
    new = list(practice(round_number, mode))
    if len(selected) < len(new):
        raise ValueError("Insufficient lookup allocation")
    prompts = {v["row"]["id"] for v in new}
    if len(prompts) != len(new) or prompts & excluded:
        raise ValueError("Overlapping practice")
    result = list(ids)
    extra = {}
    for i, v in zip(selected[: len(new)], new, strict=True):
        k = digest(v)
        result[i] = k
        extra[k] = v
    return result, extra
