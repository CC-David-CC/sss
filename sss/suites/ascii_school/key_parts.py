"""Paired development-only lookup probes. Never use in a lesson bank."""

import string

from .exercises import SYMBOLS, one, rand, word
from .school import verify


def panel(count=48):
    if type(count) is not int or count <= 0 or count % 6:
        raise ValueError("Need complete six-position blocks")
    for index in range(count):
        rng = rand(f"lookup-parts-development-v1/{index}")
        letters = rng.sample(string.ascii_uppercase, 6)
        digits = rng.sample(string.digits, 6)
        base = [a + b for a, b in zip(letters, digits, strict=True)]
        values = [x + word(rng, 5, SYMBOLS) for x in rng.sample(SYMBOLS, 6)]
        target = index % 6
        left, right = rng.sample([j for j in range(6) if j != target], 2)
        for letter, digit in [
            (False, False),
            (True, False),
            (False, True),
            (True, True),
        ]:
            keys = base.copy()
            if letter:
                keys[left] = letters[target] + digits[left]
            if digit:
                keys[right] = letters[right] + digits[target]
            body = "\n".join(k + "=" + v for k, v in zip(keys, values, strict=True))
            question = (
                f"Read the value next to {keys[target]}. Give it exactly.\n" + body
            )
            data = verify(one("lookup", question, values[target], []))
            yield (
                (index, letter, digit),
                data,
                tuple(ord(values[i][0]) for i in (target, left, right)),
            )
