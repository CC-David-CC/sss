"""Development branch using the SSS generators. No access to frozen questions."""

from itertools import combinations_with_replacement
import re

from .chat import text
from .exercises import question, rand
from .oracle import expected

WORDS = "zero one two three four five six seven eight nine".split()
SKILLS = ("addition", "words", "subtraction", "math", "count", "story")
RESERVED = ((2, 2), (1, 3), (0, 6), (1, 8), (3, 5), (4, 7),
            (2, 9), (0, 0), (3, 9), (5, 9), (7, 8), (6, 6))
PRACTICE = tuple(p for p in combinations_with_replacement(range(10), 2) if p not in RESERVED)
READINGS = (0, 1, 8, 16, 32, 64, 96, 128, 192, 256, 384, 512, 768, 1024,
            1536, 2048, 3072, 4096, 6144, 8192, 9216, 12288)


def display(skill, pair, form):
    a, b = pair
    if skill == "subtraction":
        a, b = max(a, b), min(a, b)
        expr, answer = f"{a}-{b}", a-b
    elif skill == "words":
        expr, answer = f"{WORDS[a]} plus {WORDS[b]}", a+b
    elif skill == "addition":
        expr, answer = f"{a}+{b}", a+b
    else:
        raise ValueError("Unknown arithmetic")
    return (f"What is {expr}?", f"How much is {expr}?", f"{expr} is", f"{expr} =")[form], str(answer)


def bank():
    # Split by commutative pair before formatting or sampling. Four forms per pair.
    practice, validation = {}, {}
    seen = set()
    for skill in SKILLS[:3]:
        practice[skill] = [display(skill, p, form) for pair in PRACTICE
                           for p in sorted({pair, pair[::-1]} if skill != "subtraction" else {pair})
                           for form in range(4)]
        validation[skill] = [display(skill, pair, form) for pair in RESERVED for form in range(4)]
    for skill in SKILLS[3:]:
        rng = rand("number-stories-v1/"+skill)
        rows = []
        while len(rows) < 1152+48:
            item = question(rng, skill, len(rows))
            prompt, answer = map(text, item["items"])
            if expected(item) != answer:
                raise ValueError("Oracle disagreement")
            if skill != "count" and tuple(sorted(map(int, re.findall(r"\d+", prompt)))) in RESERVED:
                continue
            if prompt not in seen:
                rows.append((prompt, answer))
                seen.add(prompt)
        practice[skill], validation[skill] = rows[:1152], rows[1152:]
    return practice, validation


def order(practice, seed, steps, per_skill=2):
    rng = rand(f"number-stories-v1/{seed}")
    starts, sizes = {}, {}
    for k in SKILLS:
        starts[k], sizes[k] = sum(sizes.values()), len(practice[k])
    return [[starts[k]+rng.randrange(sizes[k]) for k in SKILLS for _ in range(per_skill)]
            for _ in range(steps)]
