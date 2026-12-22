"""Training-only lookup distractor variation with a fixed target and layout."""

from sss.records import digest

from .chat import text
from .exercises import SYMBOLS, digest as prompt_digest, labels, one, rand, word
from .residual_report import require
from .school import verify

PREFIX = "Read the value next to "
SUFFIX = ". Give it exactly."


def vary(lesson, round_number, excluded):
    """Change five distractors, retaining the source target and answer bytes.

    The caller supplies all protected and already-used prompt IDs. This helper
    does not read a bank, choose lessons, score a model or inspect evaluations.
    """
    require(type(round_number) is int and round_number > 0, "Bad round")
    require(lesson.get("skill_id") == "ascii.lookup", "Expected lookup lesson")
    row = lesson["row"]
    require(row.get("skill") == "lookup" and len(row["items"]) == 2, "Bad lookup row")
    old_ids, old_mask = verify(row)
    prompt = text(row["items"][0])
    require(row["id"] == prompt_digest(prompt), "Wrong source prompt identity")
    answer = text(row["items"][1])
    header, *lines = prompt.split("\n")
    require(header.startswith(PREFIX) and header.endswith(SUFFIX), "Bad lookup header")
    target = header[len(PREFIX) : -len(SUFFIX)]
    require(len(target) == 2 and len(lines) == 6, "Bad lookup layout")
    pairs = [line.split("=", 1) for line in lines]
    require(
        all(len(pair) == 2 and len(pair[0]) == 2 and len(pair[1]) == 6 for pair in pairs)
        and len({pair[0] for pair in pairs}) == 6,
        "Ambiguous lookup table",
    )
    positions = [i for i, pair in enumerate(pairs) if pair == [target, answer]]
    require(len(positions) == 1, "Target does not match answer")
    position = positions[0]
    rng = rand("lookup-distractors-v1/" + digest([row["id"], round_number]))
    names = [key for key in labels(rng, 6) if key != target][:5]
    require(len(names) == 5, "Missing distractor keys")
    values = [word(rng, 6, SYMBOLS) for _ in range(5)]
    replacement = iter(zip(names, values, strict=True))
    updated = [
        (target, answer) if i == position else next(replacement) for i in range(6)
    ]
    generated = one("lookup", header + "\n" + "\n".join(k + "=" + v for k, v in updated), answer, row["tools"])
    new_ids, new_mask = verify(generated)
    require(
        generated["id"] != row["id"] and generated["id"] not in excluded,
        "Protected or repeated prompt",
    )
    require(
        len(new_ids) == len(old_ids)
        and new_mask == old_mask
        and new_ids[new_mask.index(1) :] == old_ids[old_mask.index(1) :],
        "Changed target or transcript length",
    )
    return {**lesson, "row": generated}
