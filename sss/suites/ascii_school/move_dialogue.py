"""Fixed conversational moves. Whole stories stay in one development split."""

from random import Random

from sss.records import digest

NAMES = "sam mia kim lee tom pat jo ben".split()
TOYS = "ball kite car doll bear book hat drum".split()
PLACES = "box bag tub bin tent cart shed van cup pot".split()
WORDS = ("<user> <bot> <end> . ? put the in moved to where is now was before "
         "why because from move").split() + NAMES + TOYS + PLACES
VOCAB = {word: i for i, word in enumerate(WORDS)}
KINDS = ("base", "other", "time", "destination", "distractor", "order", "speaker", "origin")
PIVOT = 640
FINAL = 1152
STEPS = (0, 128, 256, 384, 512, PIVOT, 641, 644, 656, 704, 768, 896, 1024, FINAL)
ARMS = ("early", "always", "never", "late", "fade", "alternate", "return", "reset")
LONG = STEPS + (1536, 2048, 3072, 4096, 6144, 8192, 12288, 16384, 24576, 32768, 49152)


def weight(arm, update):
    """One-based training update. Every arm receives answer supervision."""
    if arm not in ARMS or update < 1:
        raise ValueError("Unknown condition or invalid update")
    x = update - 128
    if x <= 0 or arm == "never":
        return 0.
    if arm in ("early", "reset"):
        return float(x <= 512)
    if arm == "late":
        return float(x > 512)
    if arm == "alternate":
        return float(x <= 1024 and (x-1)//128 % 2 == 0)
    if arm == "return":
        return float(x <= 256 or 768 < x <= 1024)
    if arm == "fade":
        return max(0., min(1., (768.5-x)/512))
    return 1.


def ids(words):
    return tuple(VOCAB[w] for w in words.split())


def episode(names, things, places, target, past, order, edit):
    a, b = names[:2]
    u, v = things
    old, new, start, end, extra = places
    if edit == "other":
        target = 1-target
    elif edit == "time":
        past = not past
    elif edit == "order":
        order = tuple(1-i for i in order)
    elif edit == "destination":
        if target:
            end = extra
        else:
            new = extra
    elif edit == "distractor":
        if target:
            new = extra
        else:
            end = extra
    elif edit == "origin":
        if target:
            start = extra
        else:
            old = extra
    elif edit == "speaker":
        a, b = (a, names[2]) if target else (names[2], b)
    elif edit != "base":
        raise ValueError("Unknown edit")
    events = [(a, u, old, new), (b, v, start, end)]
    text = []
    for time, first in enumerate(order):
        for i in (first, 1-first):
            who, toy, source, dest = events[i]
            verb = f"moved the {toy} to the {dest}" if time else f"put the {toy} in the {source}"
            text.append(f"{who} {verb} .")
    who, toy, source, dest = events[target]
    question = f"was the {toy} before" if past else f"is the {toy} now"
    answer = source if past else dest
    reason = (f"{who} put the {toy} in the {source} before the move" if past else
              f"{who} moved the {toy} from the {source} to the {dest}")
    return ids(" ".join(text) + f" <user> where {question} ? <bot> in the {answer} . <end> "
               f"<user> why ? <bot> because {reason} . <end>")


def check(tokens):
    """Independent replay of the four statements against both generated labels."""
    w = [WORDS[i] for i in tokens]
    if len(w) != 62 or w[32:34] != ["<user>", "where"] or w[45:49] != ["<user>", "why", "?", "<bot>"]:
        raise ValueError("Bad format")
    facts = {}
    for j in range(0, 32, 8):
        name, verb, _, thing, _, _, place, _ = w[j:j+8]
        facts.setdefault(thing, {})[verb] = name, place
    toy = w[36]
    who, old = facts[toy]["put"]
    actor, new = facts[toy]["moved"]
    now = w[37] == "now"
    if who != actor or len(facts) != 2 or old == new:
        raise ValueError("Bad story")
    why = (f"because {who} moved the {toy} from the {old} to the {new} . <end>" if now else
           f"because {who} put the {toy} in the {old} before the move . <end>")
    if w[40:45] != f"in the {new if now else old} . <end>".split() or w[49:] != why.split():
        raise ValueError("Bad solution")
    return toy, now, old, new


def panel(split, count, seed=7310):
    """Partition each actor and object pairing by its cyclic distance, including foils."""
    if split not in ("practice", "validation") or count < 8 or count % 8:
        raise ValueError("Expected a balanced development split")
    rng = Random(f"moves-1/{seed}/{split}")
    groups = []
    seen = set()
    for j in range(count):
        target, past = j % 2, bool((j//2) % 2)
        # Two offsets per evaluation split leave every individual word familiar.
        offsets = range(4) if split == "practice" else (4, 5)
        while True:
            u, v = rng.sample(range(8), 2)
            a, b = [(t+rng.choice(offsets)) % 8 for t in (u, v)]
            spare = [((u, v)[target]+i) % 8 for i in offsets]
            spare = [i for i in spare if i not in (a, b)]
            if a != b and spare:
                break
        names = [NAMES[k] for k in (a, b, rng.choice(spare))]
        places = rng.sample(PLACES, 5)
        order = (rng.randrange(2), rng.randrange(2))
        kinds = ("base",) if split == "practice" else KINDS
        items = [episode(names, [TOYS[u], TOYS[v]], places, target, past, order, k) for k in kinds]
        for row in items:
            check(row)
            prompt = row[:40]
            if prompt in seen:
                raise ValueError("Duplicate prompt")
            seen.add(prompt)
        groups.append(items)
    return groups


def stream(seed, steps):
    rng = Random(seed)
    return [rng.sample(range(768), 768) for _ in range((steps+95)//96)]


def source():
    practice = [g[0] for g in panel("practice", 768)]
    validation = panel("validation", 48)
    return practice, validation, [digest(s) for s in (practice, validation)]
