"""Materialize the matched continuation streams outside the repository."""

import json
import sys
from argparse import ArgumentParser
from array import array
from contextlib import ExitStack
from pathlib import Path

from sss.records import digest, file_sha256
from sss.suites.episodic_memory.algebra import MODES
from sss.suites.episodic_memory.field_practice import (
    ARMS,
    BATCH,
    UPDATES,
    VERSION,
    cost,
    encoded,
)
from sss.suites.episodic_memory.lexicon import LEX, PAD, WIDTH


def prepare(folder, mode="compact", updates=UPDATES):
    if mode not in MODES:
        raise ValueError("Invalid mode")
    folder.mkdir(mode=0o700)
    totals = {k: [0, 0, 0] for k in ARMS}
    with ExitStack() as stack:
        handles = {k: stack.enter_context((folder / k).open("xb")) for k in ARMS}
        for batch in encoded(updates, mode):
            for k, rows in batch.items():
                totals[k] = [a + b for a, b in zip(totals[k], cost(rows), strict=True)]
                buf = array("H")
                for row in rows:
                    buf.extend(row)
                    buf.extend([PAD] * (WIDTH - len(row)))
                if buf.itemsize != 2 or len(buf) != WIDTH * BATCH:
                    raise ValueError("Nonportable input")
                if sys.byteorder != "little":
                    buf.byteswap()
                buf.tofile(handles[k])
    receipt = dict(
        version=VERSION,
        mode=mode,
        updates=updates,
        batch=BATCH,
        width=WIDTH,
        lex=digest(LEX),
        bytes_per_arm=2 * BATCH * WIDTH * updates,
        totals=totals,
        pins={k: file_sha256(folder / k) for k in ARMS},
    )
    with (folder / "receipt.json").open("x") as f:
        print(json.dumps(receipt, sort_keys=True), file=f)
    return receipt


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--mode", choices=MODES, default="compact")
    print(json.dumps(prepare(**vars(p.parse_args())), sort_keys=True))
