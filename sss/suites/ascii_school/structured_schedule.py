"""Prepare a private packed stream of practice inputs for the long validation runs."""

import argparse
from hashlib import sha256
from pathlib import Path
from random import Random

from .dnpa_generalization import family
from .structured_teaching import ASK, Example, encode, graph_at

BLOCK = 768
BLOCKS = 128
WIDTH = 100
STEPS = (0, 96, 384, 768, 1536, 3072, 6144, 9216, 12288)


def stream(blocks=BLOCKS):
    if not 8 <= blocks <= BLOCKS:
        raise ValueError("Incomplete calibration prefix or over budget")
    # Reserve the full replication pool using graph structure only. The two
    # nonpractice splits contribute no payloads or queries to the stream.
    seen = set()
    schedule = (("practice", 0, BLOCK), ("validation", 0, 48), ("practice", BLOCK, 8*BLOCK),
                ("heldout", 0, BLOCK), ("practice", 8*BLOCK, blocks*BLOCK))
    for split, start, end in schedule:
        for i in range(start, end):
            for attempt in range(100):
                graph, codes = graph_at(split, i, attempt)
                try:
                    keys = family(graph, i, split != "practice")
                except ValueError as exc:
                    if str(exc) == "No degree-preserving swap":
                        continue
                    raise
                if seen.isdisjoint(keys):
                    break
            else:
                raise ValueError("Family exhaustion")
            seen.update(keys)
            if split == "practice":
                item = encode(graph, codes)
                yield bytes((*item.tokens(), item.value))


def unpack(row):
    if len(row) != WIDTH or row[-2] != ASK:
        raise ValueError("Malformed practice record")
    e = Example(tuple(row[:2]), tuple(tuple(row[i:i+4]) for i in range(2, 98, 4)), row[-1])
    e.support()
    return e


def indices(seed, new, blocks=BLOCKS):
    rng = Random(seed)
    return [i+(b*BLOCK if new else 0) for b in range(blocks) for i in rng.sample(range(BLOCK), BLOCK)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    with args.dest.open("xb") as f:
        for n, row in enumerate(stream(), 1):
            if len(row) != WIDTH:
                raise ValueError("Changed width")
            f.write(row)
            if n % (8*BLOCK) == 0:
                print(n, flush=True)
    data = args.dest.read_bytes()
    if len(data) != WIDTH*BLOCK*BLOCKS:
        raise ValueError("Incomplete schedule")
    print(sha256(data[:WIDTH*BLOCK*8]).hexdigest(), sha256(data).hexdigest())


if __name__ == "__main__":
    main()
