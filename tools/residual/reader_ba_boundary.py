"""Join strict group flags across BA saves after both blocks have been verified."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from sss.suites.ascii_school.reader_ba_long import BLOCKS
from .audit_structured_replication import require
from .reader_ba_diagnostic import anchors
from .reader_ba_long import audit_block, load, sealed
from .reader_compose import turnover


def membership(folder, run, index):
    """Bind the private run to the original log, step readings and public reduction."""
    d = run["design"]
    seed, cell = str(d["seed"]), d["cell"]
    path = folder/seed/cell/"run.json"
    data = path.read_bytes()
    lines = (folder/f"{seed}-{cell}.log").read_text().splitlines()
    pin = sha256(data).hexdigest()
    receipts = [s for s in lines if s.endswith("/run.json")]
    require(len(receipts) == 1 and receipts[0].split()[:1] == [pin]
            and receipts[0].endswith(f"/{seed}/{cell}/run.json"), "Unverified private record")
    require(sealed(folder/seed, cell) == run and path.read_bytes() == data, "Changed reduction")
    return json.loads(data)["rows"][index]


def compare(before, after, step):
    """No family identities, hashes of small masks or individual rows leave this join."""
    require(before["step"] == step and after["step"] == BLOCKS[step][0], "Nonadjacent readings")
    out = {}
    for split, size in (("practice", 768), ("validation", 576)):
        out[split] = {}
        for group, n in (("familiar", 3*size), ("omitted", size)):
            pair = []
            for r in (before, after):
                part = r["scores"][split]["cells"][group]
                flags = part["groups"]
                require(len(flags) == n and all(type(v) is int and v in (0, 1) for v in flags)
                        and sum(flags) == part["stages"][-1]["strict"], "Invalid membership")
                pair.append(flags)
            out[split][group] = turnover(*pair)
    return out


def join(earlier, later, blocks):
    require(2 <= len(blocks) <= len(BLOCKS), "Need two consecutive continuation blocks")
    current, _ = anchors()
    for step, path in zip(BLOCKS, blocks):
        prior, current = current, load(path)
        audit_block(prior, current, step)
    for old, new in zip(prior[:len(current)], current, strict=True):
        d = new["design"]
        left, right = membership(earlier, old, -1), membership(later, new, 0)
        yield dict(seed=d["seed"], cell=d["cell"], start=step, end=right["step"],
                   parent=old["sha256"], child=new["sha256"], changes=compare(left, right, step))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("earlier", type=Path)
    p.add_argument("later", type=Path)
    p.add_argument("blocks", nargs="+", type=Path)
    a = p.parse_args()
    records = list(join(a.earlier, a.later, a.blocks))
    for row in records:
        print(json.dumps(row, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
