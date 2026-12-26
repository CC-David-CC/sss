"""Structured equality diagnostic. No changes to the historical school bank."""

from sss.evidence_controls import score_groups
from sss.records import digest
from .chat import ASSISTANT, END_TURN, EOM, USER
from .exercises import SYMBOLS, different, one, rand, word
from .school import verify

YES = b"yes" + bytes([END_TURN])
NO = b"no" + bytes([END_TURN])
RELEVANT = ((0, 1), (1, 2), (2, 3), (3, 0))
NUISANCE = ((0, 2), (1, 3))
HEADER = "Are these lines the same? Say yes or no.\n"


def panel(split):
    if split not in ("practice", "development"):
        raise ValueError("Unknown control split")
    rng = rand(f"paired-equality-v1/{split}")
    result = []
    for i in range(12):
        pos = i % 6
        a = word(rng, 6, SYMBOLS)
        b = a[:pos] + different(rng, a[pos], SYMBOLS) + a[pos+1:]
        family = []
        for x, y in ((a, a), (a, b), (b, b), (b, a)):
            target = "yes" if x == y else "no"
            tokens, mask = verify(one("equal", HEADER+x+"\n"+y, target))
            prefix = tokens[:mask.index(1)]
            if prefix[-1] != ASSISTANT or tokens[len(prefix):] != (YES if x == y else NO):
                raise ValueError("Invalid answer boundary")
            family.append(prefix)
        result.append(tuple(family))
    return tuple(result)


def parse(prefix):
    start = prefix.index(USER)+1
    body = prefix[start:prefix.index(EOM, start)].decode("ascii")
    if not body.startswith(HEADER) or not prefix.endswith(bytes([EOM, ASSISTANT])):
        raise ValueError("Expected the user question alone")
    x, y = body[len(HEADER):].splitlines()
    if len(x) != 6 or len(y) != 6:
        raise ValueError("Wrong length")
    return x, y


def answer(prefix):
    x, y = parse(prefix)
    return YES if x == y else NO


def identity(families):
    return digest([[list(x) for x in family] for family in families])


def score(families, replies):
    truth = [[answer(x) for x in family] for family in families]
    return score_groups(truth, replies, relevant=RELEVANT, nuisance=NUISANCE)


def controls():
    bank = panel("practice")
    dev = panel("development")

    def strings(rows):
        return {s for family in rows for p in family for s in parse(p)}

    if strings(bank) & strings(dev) or len(strings(dev)) != 24:
        raise ValueError("Overlapping strings")

    def mismatch(x, y):
        return tuple(i for i, (a, b) in enumerate(zip(x, y, strict=True)) if a != b)

    # A supervised table gets a deliberately privileged feature. It tests
    # the scorer and the practice split, not the student architecture.
    learned = {mismatch(*parse(p)): answer(p) for family in bank for p in family}
    outputs = {k: [] for k in ("oracle", "learned_table", "constant", "left_only",
                               "permuted_right", "inverted")}
    for i, family in enumerate(dev):
        oracle = [answer(p) for p in family]
        fields = [parse(p) for p in family]
        other = [parse(p)[1] for p in dev[(i+1) % len(dev)]]
        outputs["oracle"].append(oracle)
        outputs["learned_table"].append([learned[mismatch(x, y)] for x, y in fields])
        outputs["constant"].append([YES]*4)
        outputs["left_only"].append([YES if x == fields[0][0] else NO for x, _ in fields])
        outputs["permuted_right"].append(
            [YES if x == z else NO for (x, _), z in zip(fields, other, strict=True)])
        outputs["inverted"].append([NO if y == YES else YES for y in oracle])
    results = {k: score(dev, v) for k, v in outputs.items()}
    # complete groups, individual hits, relevant flips, nuisance flips
    expected = dict(oracle=(12, 48, 48, 0), learned_table=(12, 48, 48, 0),
                    constant=(0, 24, 0, 0), left_only=(0, 24, 24, 24),
                    permuted_right=(0, 24, 0, 0), inverted=(0, 0, 48, 0))
    for name, row in results.items():
        if (row["complete"], row["exact"], row["relevant"]["flips"],
                row["nuisance"]["flips"]) != expected[name]:
            raise ValueError(f"Control failed for {name}")
    return results
