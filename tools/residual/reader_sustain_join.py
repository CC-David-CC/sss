"""Bind the private binary records to the exact arm and export only counts."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import os
import stat

from sss.records import digest
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_sustain import ARMS, JOINT, METRICS, OFFSETS, SPLITS
from .reader_key_verify import PROGRAMS
from .reader_switch_early import N

ORDER = tuple(product(OFFSETS, SPLITS, METRICS))
SIZE = N*len(ORDER)


def binding(pins, name, raw):
    """Include the pinned two-panel census and the precise serialization order."""
    require(name in ARMS and type(raw) is bytes and len(raw) == SIZE and set(raw) <= {0, 1},
            "Invalid binary record")
    return digest((pins, name, ORDER, "table-major/key-minor", N, sha256(raw).hexdigest()))


def private_file(path, payload=None):
    """A single owner, no linked files. The outside guard checks the tmpfs mount."""
    path = Path(path)
    meta = path.parent.lstat()
    uid = os.geteuid()
    require(stat.S_ISDIR(meta.st_mode) and meta.st_uid == uid and stat.S_IMODE(meta.st_mode) == 0o700,
            "Expected a private directory")
    require(path.absolute() == path.resolve(), "Aliased path")
    writing = payload is not None
    if writing:
        require(type(payload) is bytes and len(payload) == SIZE and set(payload) <= {0, 1},
                "Invalid binary record")
    flags = os.O_CREAT | os.O_WRONLY | os.O_EXCL if writing else os.O_RDONLY
    fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, "wb" if writing else "rb") as stream:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o600
                and info.st_uid == uid and info.st_nlink == 1, "Unsafe binary record")
        if writing:
            require(stream.write(payload) == SIZE, "Short write")
            stream.flush()
        else:
            payload = stream.read(SIZE+1)
        end = path.lstat()
        require(os.path.samestat(info, end) and end.st_nlink == 1 and end.st_size == len(payload) == SIZE
                and set(payload) <= {0, 1}, "Record changed")
    return payload


def contrasts():
    for (a, b), panel, t, metric in product(combinations(ARMS, 2), SPLITS, OFFSETS, METRICS):
        yield dict(before=a, after=b, panel=panel, offset=t, metric=metric)


def pair(a, b):
    kept = sum(x & y for x, y in zip(a, b, strict=True))
    return dict(kept=kept, lost=sum(a)-kept, gained=sum(b)-kept)


def histogram(lines):
    codes = Counter(sum(bit << i for i, bit in enumerate(bits)) for bits in zip(*lines, strict=True))
    return [[code, n] for code, n in sorted(codes.items())]


def unpack(pins, name, raw, seal):
    require(binding(pins, name, raw) == seal, "Crossed or damaged record")
    grid = {key: raw[i*N:(i+1)*N] for i, key in enumerate(ORDER)}
    for t, panel in product(OFFSETS, SPLITS):
        r = {m: grid[t, panel, m] for m in METRICS}
        require(all(a & b == p >= strict for a, b, p, strict in
                    zip(r["b_returned"], r["true_a"], r["path"], r["strict"], strict=True)),
                "Unaligned external answers")
        for prog in PROGRAMS:
            require(all(x >= y for x, y in zip(r[prog], r[prog+"_strict"], strict=True)),
                    "Unaligned native answers")
    return grid


def combine(grids):
    """Require equal starting bits before admitting a matched comparison."""
    require(set(grids) == set(ARMS), "Incomplete reader")
    for p, m in product(SPLITS, METRICS):
        require(len({grids[a][0, p, m] for a in ARMS}) == 1, "Different starts")
    pairs, joint, histories, cohistories = [], [], [], []
    for key in contrasts():
        a, b, p, t, m = key.values()
        pairs.append(dict(**key, **pair(grids[a][t, p, m], grids[b][t, p, m])))
    for arm, panel in product(ARMS, SPLITS):
        lines = {m: [grids[arm][t, panel, m] for t in OFFSETS] for m in METRICS}
        for m in METRICS:
            histories.append(dict(arm=arm, panel=panel, metric=m, counts=histogram(lines[m])))
        for ext, native in JOINT:
            tag = dict(arm=arm, panel=panel, external=ext, native=native)
            both = []
            for t, a, b in zip(OFFSETS, lines[ext], lines[native], strict=True):
                joint.append(dict(**tag, offset=t, **pair(a, b)))
                both.append(bytes(x & y for x, y in zip(a, b, strict=True)))
            cohistories.append(dict(**tag, counts=histogram(both)))
    return dict(pairs=pairs, histories=histories, joint=joint, cohistories=cohistories)
