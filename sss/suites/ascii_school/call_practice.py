"""Disentangle prompt length from parallel-call count in isolated practice."""

from sss.records import digest

from .chat import LOOK, call, output
from .exercises import NOUNS, A, U, labels, rand, row
from .residual_report import require
from .school import School, verify


def panel(seed, groups, policy):
    require(
        type(seed) is int
        and type(groups) is int
        and 0 < groups <= 65
        and policy in ("correlated", "balanced", "reversed", "explicit", "noun"),
        "Bad call design",
    )
    r = rand(f"call-length-v1/{seed}")
    keys = labels(r, groups * 4)
    for i in range(groups):
        # Four examples per group. Fix count, order, outputs and marginal lengths.
        block = []
        for j, a in enumerate(keys[4 * i : 4 * i + 4]):
            dual = j % 2 == 1
            long = {
                "correlated": dual,
                "balanced": j >= 2,
                "explicit": j >= 2,
                "noun": j >= 2,
                "reversed": not dual,
            }[policy]
            b = keys[(4 * i + j + 2) % len(keys)]
            x, y = r.sample(NOUNS, 2)
            prompt = f"Read boxes {a} and {b}." if dual else f"Read box {a}."
            if policy in ("explicit", "noun"):
                link = "and" if dual else "not"
                plural = policy == "noun" and (long ^ bool((i // 2) % 2))
                noun = "boxes" if plural else "box"
                prompt = f"Read {noun} {a} {link} {b}."
            suffix = " Return the text."
            prompt = prompt.ljust((52 if long else 40) - len(suffix)) + suffix
            calls = [call(1, "read_box", label=a)]
            results = [output(1, value=x)]
            if dual:
                calls.append(call(2, "read_box", label=b))
                results.append(output(2, value=y))
                if i % 2:
                    results.reverse()
            item = row(
                "tool_pair" if dual else "tool_box",
                [U(prompt), *calls, *results, A(x + " " + y if dual else x)],
                [LOOK],
            )
            verify(item)
            block.append(item)
        r.shuffle(block)
        yield from block


def lessons(seed, groups, excluded):
    seen = set(excluded)
    plans = {}
    for policy in ("correlated", "balanced", "reversed", "explicit", "noun"):
        records = []
        ids = set()
        for item in panel(seed, groups, policy):
            require(
                item["id"] not in seen and item["id"] not in ids, "Practice overlap"
            )
            ids.add(item["id"])
            lesson = {"skill_id": "ascii." + item["skill"], "row": item}
            records.append(School.example(lesson, digest(lesson)))
        plans[policy] = records
    return plans


POLICIES = {
    "X": "correlated",
    "Y": "balanced",
    "Z": "reversed",
    "V": "explicit",
    "W": "noun",
}


def mix(planned, arm, seed, exclude):
    require(
        len(planned) == 2 and all(len(x) == 576 for x in planned),
        "Unexpected replay size",
    )
    fresh = lessons(seed, 48, exclude)[POLICIES[arm]]
    result = []
    for i, existing in enumerate(planned):
        batch = []
        for j in range(24):
            start = (i * 24 + j) * 4
            batch.extend(existing[j * 24 : j * 24 + 20])
            batch.extend(fresh[start : start + 4])
        result.append(batch)
    return result
