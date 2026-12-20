"""Elementary transfer panels for ASCII School. Separate from the v2 anchor."""

from math import gcd
from .exercises import NAMES, NOUNS, COLORS, PLACES, rand, one
from .chat import transcript, text
from .school import node
from sss.records import digest
from sss.skill_panels import partition

FAMILIES = {
    "letters": "uppercase lowercase initials last_letters vowels consonants spell reverse_letters word_length title_case",
    "words": "reverse_words shortest longest alphabetical_first alphabetical_last word_before word_after remove_word replace_word count_letters",
    "numbers": "sum_three difference product quotient remainder double half tens ones nearest_ten",
    "units": "minutes seconds cents dollars weeks pairs dozens meters fraction_reduce fraction_compare",
    "logic": "largest smallest middle range even_count positive_count multiple_of_three increasing consecutive equal_sum",
    "state": "current_place previous_place traveler current_owner prior_owner current_color previous_color balance moved left_behind",
    "code": "concat slice increment swap bool_and bool_or negate choose loop_sum index_update",
    "shapes": "rectangle_area rectangle_perimeter square_area square_perimeter box_volume east_west north_south grid_distance symmetry",
}
SKILLS = {k: family for family, names in FAMILIES.items() for k in names.split()}


def tasks(family, r):
    if family == "letters":
        a, b = r.sample(NOUNS, 2)
        s = a + " " + b
        v = sum(c in "aeiou" for c in a + b)
        return s, [
            ("Use all capital letters.", s.upper()),
            ("Use all lowercase letters.", s),
            ("Join the two first letters.", a[0] + b[0]),
            ("Join the two last letters.", a[-1] + b[-1]),
            ("Count the vowels a e i o u.", v),
            ("Count letters other than a e i o u.", len(a + b) - v),
            ("Space out every letter. Use / between words.", " ".join(a + "/" + b)),
            ("Reverse each word separately.", a[::-1] + " " + b[::-1]),
            ("Count letters without spaces.", len(a + b)),
            ("Capitalize each word.", s.title()),
        ]
    if family == "words":
        words = r.sample(NOUNS, 5)
        w = words[r.randint(1, 3)]
        i = words.index(w)
        new = r.choice(COLORS)
        c = r.choice(w)
        return " ".join(words), [
            ("Reverse word order.", " ".join(reversed(words))),
            ("Give the first shortest word.", min(words, key=len)),
            ("Give the first longest word.", max(words, key=len)),
            ("Give the alphabetically first word.", min(words)),
            ("Give the alphabetically last word.", max(words)),
            (f"Which word comes before {w}?", words[i - 1]),
            (f"Which word comes after {w}?", words[i + 1]),
            (f"Remove {w}.", " ".join(words[:i] + words[i + 1 :])),
            (f"Replace {w} with {new}.", " ".join(new if a == w else a for a in words)),
            (f"Count the letter {c}.", "".join(words).count(c)),
        ]
    if family == "numbers":
        a, b, c = r.randint(1, 99), r.randint(1, 12), r.randint(1, 12)
        return f"A={a} B={b} C={c}", [
            ("Add A, B and C.", a + b + c),
            ("Find the absolute difference of A and B.", abs(a - b)),
            ("Multiply B by C.", b * c),
            ("Give the whole part of A divided by B.", a // b),
            ("Give the remainder of A divided by B.", a % b),
            ("Double A.", 2 * a),
            ("Halve A. Use .5 for a half.", str(a // 2) + (".5" if a % 2 else "")),
            ("Give the tens digit of A.", a // 10),
            ("Give the ones digit of A.", a % 10),
            ("Round A to tens. Round 5 upward.", 10 * ((a + 5) // 10)),
        ]
    if family == "units":
        a, b, c, d = [r.randint(1, 12) for _ in range(4)]
        g = gcd(a, b)
        return f"A={a} B={b} C={c} D={d}", [
            ("Convert A hours and B minutes to minutes.", a * 60 + b),
            ("Convert B minutes and C seconds to seconds.", b * 60 + c),
            ("How many cents in A dollars and D cents?", 100 * a + d),
            ("Write A dollars and B cents as a decimal.", f"{a}.{b:02d}"),
            ("How many days in C weeks and D days?", 7 * c + d),
            ("How many socks in A pairs and B single socks?", 2 * a + b),
            ("How many eggs in B dozen and C loose eggs?", 12 * b + c),
            ("Convert A meters and C centimeters to centimeters.", 100 * a + c),
            (
                "Reduce A/B. Keep the slash even for denominator one.",
                f"{a // g}/{b // g}",
            ),
            (
                "Compare A/B to C/D. Give <, = or >.",
                "<" if a * d < c * b else ">" if a * d > c * b else "=",
            ),
        ]
    if family == "logic":
        a, b, c = r.sample(range(-9, 31), 3)
        if r.choice([0, 1]):
            b = a + r.choice([-1, 1])
        if r.choice([0, 1]):
            c = a + b
        values = [a, b, c]
        return f"A={a} B={b} C={c}", [
            ("Largest value?", max(values)),
            ("Smallest value?", min(values)),
            ("Middle value after sorting?", sorted(values)[1]),
            ("Largest minus smallest?", max(values) - min(values)),
            ("How many are even?", sum(i % 2 == 0 for i in values)),
            ("How many are positive?", sum(i > 0 for i in values)),
            ("Is A divisible by 3?", a % 3 == 0),
            ("Are A, B, C strictly increasing?", a < b < c),
            ("Are A and B one apart?", abs(a - b) == 1),
            ("Is A plus B equal to C?", a + b == c),
        ]
    if family == "state":
        a, b, c = r.sample(NAMES, 3)
        x, y, z = r.sample(PLACES, 3)
        u, v = r.sample(COLORS, 2)
        noun = r.choice(NOUNS)
        n = r.randint(2, 30)
        m = r.randint(1, n)
        return (
            f"{a} walks from the {x} to the {y} then the {z}. {a} gives a {u} {noun} to {b}. {b} paints it {v} and gives it to {c}. {a} moves {m} of {n} pens into a bag that held 2 pens.",
            [
                ("Where does the walk end? Give one word.", z),
                ("Which stop came just before the end? Give one word.", y),
                ("Who walked?", a),
                (f"Who has the {noun} now?", c),
                (f"Who gave the {noun} to {c}?", b),
                (f"What color is the {noun} now?", v),
                (f"What color was the {noun} before painting?", u),
                ("How many pens are in the bag now?", m + 2),
                ("How many pens were moved?", m),
                ("How many of the original pens were left outside?", n - m),
            ],
        )
    if family == "code":
        a, b = r.sample(NOUNS, 2)
        i, j = r.randint(1, 9), r.randint(1, 9)
        return f"X={a} Y={b} I={i} J={j}", [
            ("Join X then Y without spaces.", a + b),
            ("Take the first two letters of Y.", b[:2]),
            ("Increase I by one.", i + 1),
            ("Swap X and Y. Return X.", b),
            ("Is I even AND J odd?", i % 2 == 0 and j % 2 == 1),
            ("Is I even OR J odd?", i % 2 == 0 or j % 2 == 1),
            ("Is it false that I is greater than J?", not i > j),
            ("Return X if I exceeds J, otherwise Y.", a if i > j else b),
            ("Start at zero. Add J exactly I times.", i * j),
            ("Replace the first letter of X with the last letter of Y.", b[-1] + a[1:]),
        ]
    if family == "shapes":
        w, h, d = [r.randint(1, 15) for _ in range(3)]
        return f"W={w} H={h} D={d}", [
            ("Area of a rectangle with sides W and H?", w * h),
            ("Perimeter of a rectangle with sides W and H?", 2 * (w + h)),
            ("Area of a square of side W?", w * w),
            ("Perimeter of a square of side H?", 4 * h),
            ("Volume of a box with sides W, H and D?", w * h * d),
            ("Walk W east then D west. How far from start?", abs(w - d)),
            ("Walk H north then D south. How far from start?", abs(h - d)),
            ("Walk W east and H north. How many unit grid steps back?", w + h),
            (
                "Reflect (W,H) across the vertical axis at x=0. Give (x,y).",
                f"({-w},{h})",
            ),
        ]
    raise ValueError("Unknown family")


def generate(skill, seed):
    family = SKILLS[skill]
    context, choices = tasks(family, rand(f"subjects-v1/{family}/{seed}"))
    names = FAMILIES[family].split()
    if len(names) != len(choices):
        raise ValueError("Incomplete subject")
    question, answer = choices[names.index(skill)]
    if type(answer) == bool:
        answer = "yes" if answer else "no"
        question += " Answer yes or no."
    if skill == "lowercase":
        context = context.upper()
    return one(skill, question + "\n" + context, answer)


def bank(seed, counts=(128, 32, 32)):
    if len(counts) != 3 or any(type(n) != int or not 1 <= n <= 128 for n in counts):
        raise ValueError("Expected 1 to 128 examples per split")
    for family, keys in FAMILIES.items():
        seen = set()
        for split, count in zip(
            ("practice", "validation", "blind"), counts, strict=True
        ):
            for i in range(count):
                for attempt in range(1000):
                    key = f"{seed}/{split}/{i}/{attempt}"
                    context, _ = tasks(family, rand(f"subjects-v1/{family}/{key}"))
                    if context not in seen:
                        seen.add(context)
                        break
                else:
                    raise ValueError("Context space exhausted")
                for skill in keys.split():
                    yield split, generate(skill, key)


def build(seed, contract, counts=(128, 32, 32)):
    leaves = {k: node("subjects." + k, k.replace("_", " ")) for k in SKILLS}
    lessons = {}
    checks = {}
    for split, row in bank(seed, counts):
        leaf = leaves[row["skill"]]
        if split == "practice":
            lesson = dict(skill_id=leaf["id"], row=row)
            identity = digest(lesson)
            leaf["practice_lesson_ids"].append(identity)
            lessons[identity] = lesson
        else:
            identity = digest(row)
            checks[identity] = transcript(row)
            leaf[split].append(
                dict(
                    id=row["id"],
                    prompt=text(row["items"][0]),
                    checker=dict(name="subjects-exact", version=1, case_id=identity),
                )
            )
    return partition(leaves.values(), contract), lessons, checks


def prepare(folder):
    """Write a development bank once. Only aggregate metadata goes to stdout."""
    import secrets
    import gzip
    from sss.records import canonical, file_sha256
    from contextlib import ExitStack
    from collections import Counter

    folder.mkdir(mode=0o700, exist_ok=False)
    seed = secrets.token_hex(32)
    (folder / "seed").write_text(seed + "\n")
    paths = {k: folder / (k + ".jsonl.gz") for k in ("practice", "validation", "blind")}
    counts = Counter()
    seen = set()
    with ExitStack() as stack:
        out = {k: stack.enter_context(gzip.open(v, "xb")) for k, v in paths.items()}
        for split, row in bank(seed):
            if row["id"] in seen:
                raise ValueError("Duplicate prompt")
            seen.add(row["id"])
            transcript(row)
            out[split].write(canonical(row) + b"\n")
            counts[split] += 1
    manifest = dict(
        version=1,
        skills=len(SKILLS),
        counts=counts,
        sha256={k: file_sha256(v) for k, v in paths.items()},
    )
    (folder / "manifest.json").write_bytes(canonical(manifest))
    return manifest


def constant_control(folder):
    """Label-frequency control with privileged skill identity. No model input."""
    import gzip, json
    from collections import Counter, defaultdict
    from sss.records import file_sha256

    meta = json.loads((folder / "manifest.json").read_bytes())
    counts = defaultdict(Counter)
    hits = Counter()
    for split in ("practice", "validation"):
        path = folder / (split + ".jsonl.gz")
        if file_sha256(path) != meta["sha256"][split]:
            raise ValueError("Subject bank changed")
        with gzip.open(path, "rb") as f:
            for line in f:
                row = json.loads(line)
                skill = row["skill"]
                answer = text(row["items"][-1])
                if split == "practice":
                    counts[skill][answer] += 1
                else:
                    hits[skill] += int(counts[skill].most_common(1)[0][0] == answer)
    return dict(hits)


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    print(json.dumps(prepare(p.parse_args().directory)))
