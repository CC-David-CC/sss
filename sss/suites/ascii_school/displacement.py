"""Paired key and row interventions on development tables. No lessons or blind data."""

from .chat import transcript
from .exercises import one
from .residual_report import require
from .retrieval import key_swaps

PARENTS = {
    4201: "ef23821222de5fd320ee6adfc09fec3384e1f6a4ecd611e8a925aff683b93ac8",
    4202: "1e1212e6d6ee1f53b803780a162bda4ae76fe1b5b01e025c702aaf10db20cfc5",
    4203: "8067b97b4aaf2ed111003e3fe5dbc5ceccb537d4bbb18b6253ac22ace9a4b2ed",
}
LATE = {
    4201: "83ef312c96f62978714a3488b02a1a31e949cbb81823e0fdb67aaadfcd784f98",
    4202: "702e67010bb50c881d9577f8308f7e53307c8887f14cbe750c1ef97e6ce810e7",
    4203: "f7dee6e7328f07f043423cdeac4b8e749a4231a17a202ad105488412db68671d",
}


def tables(count=48):
    """Preserve target order even when the six displayed rows move."""
    base = []
    for (index, tool, pos), pair in key_swaps(count):
        if tool:
            continue
        base.append(pair)
        if pos != 5:
            continue
        rows = []
        for data, mask in base:
            start = mask.index(1)
            key = data[:start].split(b"Read the value next to ")[-1].split(b".")[0]
            rows.append((key.decode("ascii"), data[start:-1].decode("ascii")))
        require(
            len({k for k, _ in rows}) == len({v[0] for _, v in rows}) == 6,
            "Need uniquely identifiable rows",
        )
        for width in (6, 1):
            for offset in (0, 3):
                shown = rows[offset:] + rows[:offset]
                body = "\n".join(k + "=" + v[:width] for k, v in shown)
                group = []
                for key, value in rows:
                    question = (
                        f"Read the value next to {key}. Give it exactly.\n" + body
                    )
                    group.append(transcript(one("lookup", question, value[:width], [])))
                if width == 6 and not offset:
                    require(group == base, "Lost the original control")
                yield index, width, offset, group
        base = []


def responses(predictions, targets, offset):
    """Store which value (if any) was chosen, without actual values."""
    require(
        len(predictions) == len(targets) == len(set(targets)) == 6 and offset in (0, 3),
        "Invalid answer set",
    )
    return [targets.index(p) if p in targets else -1 for p in predictions]


def movement(original, moved):
    """Compare the same requested keys after swapping opposite rows."""
    require(
        len(original) == len(moved) == 6
        and all(type(i) is int and -1 <= i < 6 for i in [*original, *moved]),
        "Invalid assignments",
    )
    pairs = list(zip(original, moved, strict=True))
    return {
        "both_in_table": sum(a >= 0 and b >= 0 for a, b in pairs),
        "same_value": sum(a == b >= 0 for a, b in pairs),
        "same_row": sum(a >= 0 and b == (a + 3) % 6 for a, b in pairs),
        "right_both": sum(a == b == i for i, (a, b) in enumerate(pairs)),
        "lost": sum(a == i != b for i, (a, b) in enumerate(pairs)),
        "gained": sum(a != i == b for i, (a, b) in enumerate(pairs)),
    }
