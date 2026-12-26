"""Build private aligned practice streams without storing any SQL database."""

import argparse
from array import array
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

from sss.records import digest, file_sha256
from sss.suites.episodic_memory.algebra import MODES
from sss.suites.episodic_memory.game import lessons
from sss.suites.episodic_memory.lexicon import LABEL, LEX, PAD, WIDTH, packed
from sss.suites.episodic_memory.worlds import VERSION, world

SCALES = (10_000, 100_000, 1_000_000)


def build(folder, start, stop, seed=1701):
    if not 0 <= start < stop <= SCALES[-1] or start % 16 or stop % 16:
        raise ValueError("Use complete 16-lesson worlds")
    folder.mkdir(mode=0o700)
    begin = time.monotonic()
    totals = {k: dict(tokens=0, labels=0, longest=0) for k in MODES}
    h = sha256()
    files = {k: (folder/k).open("xb") for k in MODES}
    try:
        for index in range(start//16, stop//16):
            w = world("practice", index, seed)
            h.update(bytes.fromhex(w.identity))
            traces = lessons(w)
            if len(traces) != 16:
                raise ValueError("Changed world size")
            for mode in MODES:
                data = array("H")
                info = totals[mode]
                for trace in traces:
                    row = packed(trace, mode)
                    info["tokens"] += len(row)
                    info["labels"] += sum(t >= LABEL for t in row)
                    info["longest"] = max(info["longest"], len(row))
                    data.extend(row)
                    data.extend([PAD]*(WIDTH-len(row)))
                if sys.byteorder != "little":
                    data.byteswap()
                files[mode].write(data.tobytes())
            if (index+1) % 2000 == 0:
                print("through", (index+1)*16, flush=True)
    finally:
        for f in files.values():
            f.close()
    for k in MODES:
        if (folder/k).stat().st_size != 2*WIDTH*(stop-start):
            raise ValueError("Incomplete practice stream")
        totals[k]["sha256"] = file_sha256(folder/k)
    record = dict(version=VERSION, seed=seed, start=start, stop=stop, width=WIDTH, lex=digest(LEX),
                  worlds=h.hexdigest(), modes=totals, seconds=time.monotonic()-begin)
    with (folder/"receipt.json").open("x") as f:
        print(json.dumps(record, allow_nan=False), file=f)
    return record


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dest", type=Path)
    p.add_argument("--seed", type=int, default=1701)
    p.add_argument("--through", type=int, choices=SCALES, required=True)
    args = p.parse_args()
    args.dest.mkdir(mode=0o700)
    for a, b in zip((0, *SCALES), SCALES):
        print(json.dumps(build(args.dest/str(b), a, b, args.seed)), flush=True)
        if b == args.through:
            break
