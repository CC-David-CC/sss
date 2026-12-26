"""Deterministic graph-lookup exercises for a separate DNPA development pilot."""

import hashlib
import random
import re

from .chat import text, transcript
from .exercises import one
from .residual_report import require

NODE = re.compile(r"N[0-9]{3}\Z")
REL = re.compile(r"R[0-3]\Z")
PREFIX = "Follow relations from "


def solve(prompt, *, max_hops=3):
    """Independently parse and traverse the complete directed fact table."""
    header, *lines = prompt.split("\n")
    require(header.startswith(PREFIX) and ". Relations: " in header, "Bad query")
    start, relation_text = header[len(PREFIX):].split(". Relations: ", 1)
    relations = relation_text.rstrip(".").split(" ")
    require(NODE.fullmatch(start) and max_hops in (3, 5) and 1 <= len(relations) <= max_hops
            and all(REL.fullmatch(r) for r in relations), "Bad path")
    graph = {}
    for line in lines:
        parts = line.split(" ")
        require(len(parts) == 3 and NODE.fullmatch(parts[0]) and REL.fullmatch(parts[1])
                and NODE.fullmatch(parts[2]), "Bad fact")
        key = (parts[0], parts[1])
        require(key not in graph, "Ambiguous fact")
        graph[key] = parts[2]
    node = start
    for relation in relations:
        require((node, relation) in graph, "Missing path")
        node = graph[node, relation]
    return node


def generate(seed, split, index, hops, fanout, distractors):
    """Create one fact table; split affects RNG only, never the model prompt."""
    require(type(seed) is int and seed >= 0 and split in ("practice", "validation", "heldout")
            and type(index) is int and index >= 0, "Bad dataset identity")
    require(type(hops) is int and hops in (1, 2, 3) and type(fanout) is int
            and 1 <= fanout <= 4 and type(distractors) is int and 0 <= distractors <= 32,
            "Bad task difficulty")
    rng = random.Random(f"sss/dnpa-lookup/v1/{seed}/{split}/{index}/{hops}/{fanout}/{distractors}")
    path = rng.sample(range(256), hops + 1)
    facts = []
    relations = []
    for i in range(hops):
        chosen = rng.randrange(fanout)
        relations.append(f"R{chosen}")
        other_values = iter(rng.sample([n for n in range(256) if n not in path], fanout - 1))
        for relation in range(fanout):
            target = path[i + 1] if relation == chosen else next(other_values)
            facts.append((path[i], relation, target))
    available = [(node, relation) for node in range(256) if node not in path[:-1]
                 for relation in range(fanout)]
    for source, relation in rng.sample(available, distractors):
        facts.append((source, relation, rng.randrange(256)))
    rng.shuffle(facts)
    lines = [f"N{a:03d} R{r} N{b:03d}" for a, r, b in facts]
    prompt = f"{PREFIX}N{path[0]:03d}. Relations: {' '.join(relations)}.\n" + "\n".join(lines)
    answer = f"N{path[-1]:03d}"
    row = one("dnpa_lookup", prompt, answer)
    require(solve(prompt) == answer, "Generator and oracle disagree")
    row.update(split=split, hops=hops, fanout=fanout, distractors=distractors,
               fact_digest=hashlib.sha256("\n".join(sorted(lines)).encode("ascii")).hexdigest())
    return row


def verify(row):
    require(row["skill"] == "dnpa_lookup" and len(row["items"]) == 2, "Wrong exercise")
    prompt, answer = map(text, row["items"])
    require(hashlib.sha256(prompt.encode("ascii")).hexdigest() == row["id"], "Wrong prompt identity")
    require(solve(prompt) == answer, "Wrong answer")
    ids, mask = transcript(row)
    require(len(ids) == len(mask) and any(mask), "Wrong transcript")
    return ids, mask
