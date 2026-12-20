"""Deterministic, original ASCII exercises. No model completions or external sources."""

import hashlib
import random
import string
from itertools import product

from .chat import LOOK, WEATHER, call, chars, message, output, text

NAMES = "Amy Ben Cara Dan Eli Fay Gus Hope Ivy Jack Kit Lee May Nell Owen Pam Ray Sara Tom Uma Vic Will Zack".split()
NOUNS = "apple ball book box cap cat cup dog drum duck egg fish hat kite lemon map mug pen rock sock star toy tree van".split()
NOUNS2 = "pens balls books cats cups dogs ducks hats kites maps mugs rocks stars toys trees".split()
COLORS = "red blue green pink gray white brown black gold tan orange purple".split()
PLACES = (
    "park farm shop hill lake road beach yard gate creek pond barn tent field".split()
)
SYMBOLS = string.ascii_letters + string.digits + string.punctuation
CODE = string.ascii_letters + string.digits


def digest(s):
    return hashlib.sha256(chars(s)).hexdigest()


def rand(key):
    return random.Random("sss/ascii-school/v2/" + key)


def word(r, n=6, abc=CODE):
    return "".join(r.choices(abc, k=n))


def different(r, s, abc=CODE):
    i = r.randrange(len(s))
    return s[:i] + r.choice(abc.replace(s[i], "")) + s[i + 1 :]


def mix(r, seq):
    r.shuffle(seq)
    return " ".join(seq)


def U(s):
    return message("user", s)


def A(s):
    return message("assistant", s)


def row(skill, items, tools=None):
    # The first visible user question is unique even when tools and later turns differ.
    prompt = next(text(a) for a in items if a.get("role") == "user")
    return dict(id=digest(prompt), skill=skill, tools=tools or [], items=items)


def one(skill, prompt, answer, tools=None):
    # Terminate variable length lines so shorter complete questions cannot
    # also occur as literal prefixes of longer questions in another split.
    if skill in ("brackets", "repeat", "copy", "equal", "wildcard", "prefix_suffix"):
        prompt += "\n"
    return row(skill, [U(prompt), A(str(answer))], tools)


def labels(r, n):
    return r.sample([a + b for a in string.ascii_uppercase for b in string.digits], n)


def question(r, k, i):
    if k == "primer":
        passage = primer(r, i)
        index = 1 + r.randrange(len(passage.split()))
        return one(
            k,
            f"Count the words from 1. Copy word {index} with punctuation.\n" + passage,
            passage.split()[index - 1],
        )
    if k == "copy":
        s = word(r, r.randint(3, 16), SYMBOLS)
        if i % 13 == 0:
            s = (
                r.choice(
                    ["<|user|>", "<|call|>", "[RESULT]", '{"a":1}', "x += 1", "a\tb"]
                )
                + s
            )
        return one(k, "Copy this line exactly.\n" + s, s)
    if k == "equal":
        s = word(r, r.randint(3, 11), SYMBOLS)
        t = s if i % 2 else different(r, s, SYMBOLS)
        return one(
            k,
            "Are these lines the same? Say yes or no.\n" + s + "\n" + t,
            "yes" if s == t else "no",
        )
    if k == "count":
        a, b, c = r.sample(NOUNS, 3)
        n = i % 7
        return one(
            k,
            f"How many times do you see {a}?\n"
            + mix(r, [a] * n + [r.choice([b, c]) for _ in range(10 - n)]),
            n,
        )
    if k == "alphabet":
        opts = r.sample(NOUNS, 4)
        return one(
            k,
            "Put the words in ABC order. Use spaces.\n" + " ".join(opts),
            " ".join(sorted(opts)),
        )
    if k == "math":
        x, y = r.sample(range(1, 100), 2)
        if i % 2:
            a, b = sorted([x, y])
            expr, out = f"{b} - {a}", b - a
        else:
            a = x
            b = r.randint(0, 100 - a)
            expr, out = f"{a} + {b}", a + b
        return one(k, f"What is {expr}? Give the number.", out)
    if k == "story":
        name, pal = r.sample(NAMES, 2)
        a = r.randint(3, 24)
        b = r.randint(1, a - 1)
        thing = r.choice(NOUNS2)
        action = f"gets {b} more from {pal}" if i % 2 else f"gives {b} to {pal}"
        return one(
            k,
            f"{name} has {a} {thing}. {name} {action}. How many does {name} have now?",
            a + b if i % 2 else a - b,
        )
    if k == "read":
        a, b = r.sample(NAMES, 2)
        c, d = r.sample(COLORS, 2)
        thing = r.choice(NOUNS)
        query = r.choice([a, b])
        return one(
            k,
            f"{a} has the {c} {thing}. {b} has the {d} one. What color is the {thing} that {query} has?",
            c if query == a else d,
        )
    if k == "repeat":
        pat = r.sample(list(CODE), 2 + i % 3)
        length = len(pat) * 3 + r.randrange(len(pat))
        return one(
            k,
            "What comes next? Give one sign.\n" + " ".join((pat * 4)[:length]),
            pat[length % len(pat)],
        )
    if k == "wildcard":
        abc = string.ascii_lowercase + string.digits
        s = word(r, r.randint(3, 8), abc)
        j = r.randrange(len(s))
        pat = s[:j] + "?" + s[j + 1 :]
        valid = s[:j] + r.choice(abc) + s[j + 1 :]
        bad = different(r, valid, abc)
        while bad[j] != valid[j]:
            bad = different(r, valid, abc)
        return one(
            k,
            "Which text fits? The ? stands for one sign.\n"
            + pat
            + "\n"
            + mix(r, [valid, bad, s + "x"]),
            valid,
        )
    if k == "prefix_suffix":
        tag = word(r, 3, string.ascii_lowercase)
        side = "starts" if i % 2 else "ends"
        tail = word(r, 4, string.ascii_lowercase)
        good = tag + tail if i % 2 else tail + tag
        bad = tail + tag if i % 2 else tag + tail
        while bad.startswith(tag) if i % 2 else bad.endswith(tag):
            tail = word(r, 4, string.ascii_lowercase)
            good = tag + tail if i % 2 else tail + tag
            bad = tail + tag if i % 2 else tag + tail
        return one(k, f"Which string {side} with {tag}?\n" + mix(r, [good, bad]), good)
    if k == "variable":
        a, b = r.sample(list(string.ascii_lowercase), 2)
        x, y = r.sample(range(100), 2)
        target = r.choice([a, b])
        return one(
            k,
            f"{a} = {x}\n{b} = {a}\n{a} = {y}\nWhat is {target} now?",
            y if target == a else x,
        )
    if k == "list_item":
        opts = r.sample(NOUNS, 6)
        idx = r.randrange(6)
        return one(
            k,
            f"The first word is number 1. Give word {idx + 1}.\n" + " ".join(opts),
            opts[idx],
        )
    if k == "brackets":
        opens = word(r, 6 + i % 3, "([{")
        closes = opens[::-1].translate(str.maketrans("([{", ")]}"))
        return one(k, "Close these brackets in order.\n" + opens, closes)
    if k == "revision":
        a, b = labels(r, 2)
        x, y, z = r.sample(COLORS, 3)
        target = r.choice([a, b])
        return row(
            k,
            [
                U(f"Box {a} is {x}. Box {b} is {y}. What color is {a}?"),
                A(x),
                U(f"Change {a} to {z}. What color is {target} now?"),
                A(z if target == a else y),
            ],
        )
    if k == "lookup":
        ks = labels(r, 6)
        table = {q: word(r, 6, SYMBOLS) for q in ks}
        key = r.choice(ks)
        lines = (
            mix(r, [q + "=" + v + "\n" for q, v in table.items()])
            .replace("\n ", "\n")
            .strip()
        )
        return one(
            k,
            "Read the value next to " + key + ". Give it exactly.\n" + lines,
            table[key],
            [LOOK] if i % 2 else [],
        )
    if k == "tool_box":
        lab = word(r, 5)
        if i % 4 == 0:
            s = word(r, 6)
            return one(k, f"Box {lab} holds {s}. What is in this box?", s, [LOOK])
        data = {"error": "missing"} if i % 4 == 1 else {"value": word(r, 6)}
        return row(
            k,
            [
                U(f"Read box {lab}. Give the value or MISSING."),
                call(1, "read_box", label=lab),
                output(1, **data),
                A(data.get("value", "MISSING")),
            ],
            [LOOK],
        )
    if k == "tool_pair":
        a, b = labels(r, 2)
        x, y = r.sample(NOUNS, 2)
        results = [output(1, value=x), output(2, value=y)]
        if i % 2:
            results.reverse()
        return row(
            k,
            [
                U(f"Read boxes {a} and {b}. Give both words in that order."),
                call(1, "read_box", label=a),
                call(2, "read_box", label=b),
                *results,
                A(x + " " + y),
            ],
            [LOOK],
        )
    if k == "weather":
        town = (
            r.choice(COLORS).title()
            + " "
            + r.choice(PLACES).title()
            + " "
            + word(r, 3, string.ascii_uppercase)
        )
        temp = r.randint(-8, 38)
        q = U(f"How warm is it in {town}? Use C.")
        first = call(1, "forecast", city=town)
        if i % 3 == 0:
            return row(
                k, [q, first, output(1, city=town, c=temp), A(f"{temp} C")], [WEATHER]
            )
        west, east = town + " West", town + " East"
        ask = A(f"Which place do you mean, {west} or {east}?")
        items = [q, first, output(1, choices=[west, east]), ask]
        if i % 3 == 2:
            chosen = r.choice([west, east])
            items += [
                U(chosen),
                call(2, "forecast", city=chosen),
                output(2, city=chosen, c=temp),
                A(f"{temp} C"),
            ]
        return row(k, items, [WEATHER])
    raise KeyError(k)


def primer(r, i):
    a, b = r.sample(NAMES, 2)
    c, d = r.sample(COLORS, 2)
    item = r.choice(NOUNS2)
    p = r.choice(PLACES)
    n, m = r.sample(range(2, 16), 2)
    x, y = r.sample(NOUNS, 2)
    label = r.choice(string.ascii_uppercase)
    passages = [
        f"{a} and {b} go to the {p}. {a} has {n} {c} {item}. {b} has {m} {d} {item}. They have {n + m} {item} in all.",
        f'The {x} is by the {y}. The {x} is {c}. The {y} is {d}.\n"What color is the {x}?" asks {a}.\n"It is {c}," says {b}.',
        f"{a} looks for the {x}. First, {a} goes to the {p}. Next, {a} sees {b}. They find the {x} under the {y}.",
        f"{a} puts {n} {item} in the box. {b} adds {m} more. Now the box has {n + m} {item}.\n{n} + {m} = {n + m}\n{n + m} - {n} = {m}",
        f"{label} and {label.lower()} are the same letter. The word {x} starts with {x[0]} and ends with {x[-1]}. The word {y} has {len(y)} letters.",
        f'Box {label} holds the word {x}. A card points to box {label}. Follow the card to find {x}.\ncard -> {label}\n{label} = "{x}"',
        f"Here is the list.\n1. {x}\n2. {y}\n3. {item}\nThe first word is {x}. The next word is {y}. The last word is {item}.",
        f"The {c} sign says {word(r, 7, SYMBOLS)}. The {d} sign says {word(r, 7, SYMBOLS)}. Read each sign from left to right.",
    ]
    return passages[i % len(passages)]


def group(split, n, depth):
    tag = f"path-v2/{split}/{n}"
    rng = random.Random(tag)
    ids = iter(labels(rng, 4 * (depth + 1)))
    cols = [[next(ids) for _ in range(4)] for _ in range(depth + 1)]
    a, b = word(rng, 5), word(rng, 5)
    assert a != b
    ends = [a, b, "LOOP", "MISSING"]
    rng.shuffle(ends)
    change = rng.randrange(depth)
    offset = rng.choice([1, 2, 3])
    items = [(i, c) for i, c in product(range(depth), range(4))]
    items.extend([(depth, c) for c in range(4) if ends[c] != "MISSING"])
    rng.shuffle(items)
    for revision in (0, 1):
        records = []
        for i, c in items:
            key = cols[i][c]
            if i < depth:
                next_c = (c + offset) % 4 if revision and i == change else c
                records.append(key + "->" + cols[i + 1][next_c])
            elif ends[c] == "LOOP":
                records.append(key + "->" + key)
            else:
                records.append(key + "=" + ends[c])
        for c, start in enumerate(cols[0]):
            prompt = (
                f"Start at {start}. Follow the arrows. Give the value. "
                "Say LOOP for a circle or MISSING for a lost link.\n"
                + " ".join(records)
            )
            answer = ends[(c + revision * offset) % 4]
            r = one("path_check", prompt, answer)
            r.update(graph=digest(tag), variant=revision, hops=depth)
            yield r


# ASCII table rows are 9 characters of key, '=', 16 of value and a newline.
# Different values keep identical byte lengths. The unused rows are searchable too.
def memory(limit, repeats, split="stress"):
    import base64

    if not 512 <= limit <= 1_048_576 or not 1 <= repeats <= 1024:
        raise ValueError("Unsupported needle size or repeat count")
    for trial in range(repeats):
        for pos in ["early", "middle", "late", "absent"]:
            code = f"{split}/{limit}/{trial}/{pos}"
            r = rand(code)
            intro = "Read the key at the end. Give its exact value. If it is not here, say MISSING.\n"
            room = limit - 32 - 4 - len(intro) - len("\nKey K00000000?")
            lines, pad = divmod(room, 27)
            keys = r.sample(range(100000000), lines + 1)

            def key(j):
                return "K" + format(keys[j], "08d")

            target = key(-1)
            end = "\nKey " + target + "?"
            assert room == limit - 32 - 4 - len(intro) - len(end)
            raw = base64.b64encode(r.randbytes(lines * 12)).decode("ascii")

            def tag(s):
                return (
                    r.choice(string.ascii_uppercase)
                    + r.choice(string.ascii_lowercase)
                    + r.choice(string.digits)
                    + r.choice("+/")
                    + s[4:]
                )

            table = [
                key(j) + "=" + tag(raw[16 * j : 16 * j + 16]) + "\n"
                for j in range(lines)
            ]
            spot = {"early": 1, "middle": lines // 2, "late": lines - 3, "absent": 0}[
                pos
            ]
            offset = r.randint(0, max(0, min(lines // 12, 6)))
            spot += -offset if pos == "late" else offset
            # Match a key that differs by exactly one digit from a distractor.
            existing = {line[:9] for line in table}
            near = next(
                target[:z] + digit + target[z + 1 :]
                for z in range(8, 0, -1)
                for digit in string.digits
                if digit != target[z]
                and (target[:z] + digit + target[z + 1 :]) not in existing
            )
            values = [tag(word(r, 16, CODE + "+/")) for _ in range(2)]
            assert values[0] != values[1]
            j = spot + 1 if r.randrange(2) else max(0, spot - 1)
            if j == spot:
                j = spot + 1
            n = 1 if pos == "absent" else 2
            for variant in range(n):
                if pos != "absent":
                    table[spot] = target + "=" + values[variant] + "\n"
                table[j] = near + "=" + values[1 - variant] + "\n"
                prompt = intro + "".join(table) + " " * pad + end
                expected = values[variant] if pos != "absent" else "MISSING"
                v = one("needle", prompt, expected)
                v.update(context=limit, position=pos, pair=digest(code))
                assert len(prompt) == limit - 36
                yield v
