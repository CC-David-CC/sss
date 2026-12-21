"""Public experiment design. All training alignments come from the prompt alone."""

import gzip
import json
from collections import Counter
from functools import lru_cache

from sss.records import digest, file_sha256

from .chat import ASSISTANT, EOM
from .displacement import tables
from .exercises import SYMBOLS, labels, one, rand, word
from .residual_report import read, require
from .school import School, verify

ARMS = {
    "A": "Tokens",
    "B": "Key",
    "C": "Value",
    "D": "Key and value",
    "E": "Learned head assignment",
    "F": "Key then value across loops",
    "G": "Shuffled key and value",
    "H": "Two loops, tokens",
    "I": "Two loops, both on last pass",
}
CONTRAST_ARMS = {"M": "Centered initial", "N": "Shifted centered initial"}
ROW_ARMS = {
    "J": "Value among six rows",
    "K": "Shifted value among six rows",
    "L": "Shifted value position",
}
LAYER = 4
RATE = 0.0001375
WEIGHT = 0.10
STEPS = 24
BATCH = 24
HORIZON = 2
MATRIX = tuple((i, j) for i in range(8) for j in range(8) if i != j)
INTRO = b"Read the value next to "
SUFFIX = b". Give it exactly."
TRAIN = SUFFIX + b" Practice."


def depth(arm):
    require(
        arm in ARMS or arm in ROW_ARMS or arm in CONTRAST_ARMS,
        "Unknown attention treatment",
    )
    return 2 if arm in ("F", "H", "I") else 1


@lru_cache(maxsize=8192)
def source(prefix, shifted=False):
    """Return the two key positions and the first byte of the associated value."""
    require(
        prefix.endswith(bytes([EOM, ASSISTANT])) and prefix.count(INTRO) == 1,
        "Expected one lookup prefix",
    )
    header, *lines = prefix[:-2].split(b"\n")
    q = header.split(INTRO)[1]
    require(q[2:] in (SUFFIX, TRAIN) and len(lines) == 6, "Unexpected lookup layout")
    names = [line[:2] for line in lines]
    require(
        len(set(names)) == 6
        and q[:2] in names
        and all(len(row) == 9 and row[2] == 61 for row in lines),
        "Missing or ambiguous key",
    )
    pos = names.index(q[:2])
    if shifted:
        # Within a table the same cyclic derangement applies to every question.
        pos = (pos + rand(digest([s.hex() for s in lines])).randrange(1, 6)) % 6
    i = len(header) + 1 + 10 * pos
    return i, i + 1, i + 3


def annotations(pair, shifted=False):
    data, mask = pair
    n = mask.index(1)
    require(
        len(data) == len(mask) == n + 7 and mask[n:] == b"\x01" * 7,
        "Lookup supervision shifted",
    )
    return n - 1, source(data[:n], shifted)


def lessons(round_id):
    require(type(round_id) is int and 1 <= round_id <= HORIZON, "Invalid screen round")
    records = []
    for idx in range(STEPS * BATCH // 6):
        r = rand(f"attention-lookup-practice-v1/{round_id}/{idx}")
        keys = labels(r, 6)
        values = [c + word(r, 5, SYMBOLS) for c in r.sample(SYMBOLS, 6)]
        table = "\n".join(f"{k}={v}" for k, v in zip(keys, values, strict=True))
        order = list(range(6))
        r.shuffle(order)
        for i in order:
            prompt = INTRO.decode() + keys[i] + TRAIN.decode() + "\n" + table
            row = one("lookup", prompt, values[i])
            pair = verify(row)
            pos = annotations(pair)[1][2]
            require(
                pair[0][pos : pos + 6] == values[i].encode(),
                "Oracle and source disagree",
            )
            lesson = {"skill_id": "ascii.lookup", "row": row}
            records.append(School.example(lesson, digest(lesson)))
    require(
        len({e["lesson_id"] for e in records}) == STEPS * BATCH, "Duplicate practice ID"
    )
    return records


def probes():
    return [group for _, width, off, group in tables() if width == 6 and off == 0]


def validation(bank):
    # No blind file or case is opened.
    manifest = read(bank / "manifest.json")
    path = bank / "validation.jsonl.gz"
    require(file_sha256(path) == manifest["sha256"]["validation"], "Validation changed")
    items = {}
    with gzip.open(path, "rb") as stream:
        for line in stream:
            row = json.loads(line)
            items[row["id"]] = (row["skill"], verify(row))
    require(
        len(items) == 675
        and Counter(v[0] for v in items.values()) == manifest["counts"]["validation"]
        and len(manifest["counts"]["validation"]) == 21,
        "Invalid coverage",
    )
    return items


def verify_splits(practices, panels, frozen):
    # Match on the underlying table too, even across different prompt templates.
    def table(data):
        return data.split(INTRO, 1)[1].split(b"\n", 1)[1].split(bytes([EOM]), 1)[0]

    dev = {table(g[0][0]) for g in panels}
    blocked = dev | {
        table(pair[0]) for skill, pair in frozen.values() if skill == "lookup"
    }
    seen = set()
    for practice in practices:
        now = Counter(table(e["tokens"]) for e in practice)
        require(
            not (set(now) & (blocked | seen))
            and set(now.values()) == {6}
            and len(now) * 6 == STEPS * BATCH,
            "Repeated or protected table",
        )
        seen.update(now)
    require(len(dev) == 48, "Missing development table")
