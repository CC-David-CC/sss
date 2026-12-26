"""Check the original two-address panel against the entire changing practice stream."""

import argparse
from hashlib import sha256
from pathlib import Path

from sss.suites.ascii_school.reader_address import topology
from sss.suites.ascii_school.reader_relay import PRACTICE, WIDTH, unpack
from sss.suites.ascii_school.reader_retarget import cases, panel
from sss.suites.ascii_school.structured_replication import fingerprint


def overlap(items, stream):
    if len(stream) != WIDTH*98304 or sha256(stream).hexdigest() != PRACTICE:
        raise ValueError("Changed practice stream")
    queries = {x.tokens() for x in items}
    graphs = {topology(x.rows) for x in items}
    matched, tokens, repeated = set(), set(), set()
    for i in range(0, len(stream), WIDTH):
        e = unpack(stream[i:i+WIDTH])
        key = topology(e.rows)
        if key in graphs:
            matched.add(key)
            if i < 768*WIDTH:
                repeated.add(key)
        if e.tokens() in queries:
            tokens.add(e.tokens())
    return dict(graphs=len(graphs), matched=len(matched), first_epoch=len(repeated), exact=len(tokens))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stream", type=Path)
    a = p.parse_args()
    groups = panel()
    if fingerprint(groups) != "ff39ffdabb93b894387476a1593938860084c0438f7739957433ec2e3831b571":
        raise ValueError("Wrong rewrite panel")
    result = overlap(cases(groups), a.stream.read_bytes())
    print(result)


if __name__ == "__main__":
    main()
