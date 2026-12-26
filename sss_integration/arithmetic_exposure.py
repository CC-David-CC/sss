"""Count arithmetic expressions in exactly the sampled language training windows."""

import argparse
import json
from pathlib import Path

import numpy as np

from sss.records import digest, file_sha256
from .story_dialogue import SCHEDULE, windows
from .story_dialogue_corpus import encode


def scan(data, part, seed, budget):
    vocab = {bytes.fromhex(w): i for i, w in enumerate(json.loads((data/"lex.json").read_text()))}
    total = dict(zip(("stories", "dialogue"), SCHEDULE[budget], strict=True))[part]
    source, starts = windows(data/part, total, seed)
    targets = {query: np.asarray(encode(query.encode(), vocab)[:-1])
               for query in ("What is 2+2?", "2+2", "two plus two", "plus", "+")}
    counts = dict.fromkeys(targets, 0)
    digits = np.array([encode(str(i).encode(), vocab)[0] for i in range(10)])
    expressions = 0
    for chunk in range(0, len(starts), 256):
        rows = source[starts[chunk:chunk+256].reshape(-1, 1)*256+np.arange(257)]
        # The final token is a target. Do not join independent training windows.
        for name, ids in targets.items():
            r, c = np.nonzero(rows[:, :258-len(ids)] == ids[0])
            counts[name] += int((rows[r[:, None], c[:, None]+np.arange(len(ids))] == ids).all(1).sum())
        r, c = np.nonzero(rows[:, 1:-1] == targets["+"][0])
        expressions += int((np.isin(rows[r, c], digits) & np.isin(rows[r, c+2], digits)).sum())
    return dict(part=part, seed=seed, budget=budget, corpus=file_sha256(data/part),
                order=digest(starts.tolist()), windows=starts.size,
                occurrences=counts, digit_plus_digit=expressions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    args = parser.parse_args()
    for seed in (7310, 7311, 7312):
        for part in ("stories", "dialogue"):
            print(json.dumps(scan(args.data, part, seed, "pilot")), flush=True)
