"""Seal aggregate-only lookup study contracts without overwriting prior receipts."""

import json
import os
import re
import stat
from pathlib import Path

from sss.records import canonical, file_sha256
from sss.suites.ascii_school.residual_report import require


def validate(receipt):
    keys = {"schema", "source_revision", "rounds", "parent_end", "parents",
            "protected_ids_digest", "practice_exclusion_digest", "panel_digests"}
    require(type(receipt) is dict and set(receipt) == keys
            and type(receipt["schema"]) is int and receipt["schema"] == 1, "Invalid contract")
    sha = lambda value, n=64: isinstance(value, str) and re.fullmatch(r"[0-9a-f]{%d}" % n, value)
    require(sha(receipt["source_revision"], 40), "Invalid revision")
    rounds = receipt["rounds"]
    require(type(rounds) is list and rounds and len(rounds) <= 64
            and all(type(n) is int and n > 0 for n in rounds)
            and rounds == list(range(rounds[0], rounds[0] + len(rounds)))
            and type(receipt["parent_end"]) is int and receipt["parent_end"] == rounds[0] - 1, "Invalid rounds")
    parents = receipt["parents"]
    require(type(parents) is list and len(parents) == 3
            and [p["seed"] for p in parents] == [4201, 4202, 4203], "Invalid parents")
    for parent in parents:
        require(set(parent) == {"seed", "candidate", "checkpoint", "manifest", "policy", "plan"}
                and all(sha(parent[k]) for k in ("candidate", "checkpoint", "manifest", "policy", "plan")),
                "Invalid parent receipt")
    require(len({p["candidate"] for p in parents}) == 3, "Repeated parent")
    require(sha(receipt["protected_ids_digest"]) and sha(receipt["practice_exclusion_digest"]), "Invalid exclusions")
    panels = receipt["panel_digests"]
    require(type(panels) is dict
            and set(panels) == {"lookup-diversity-retained-v1", *(str(n) for n in rounds)}
            and all(sha(value) for value in panels.values()), "Invalid panels")


def seal(path, receipt):
    """Write a new private receipt once; preserve any interrupted partial file."""
    path = Path(path)
    require(path.is_absolute() and path.parent.resolve() == path.parent.absolute(), "Unsafe receipt path")
    parent = path.parent.stat()
    require(stat.S_ISDIR(parent.st_mode) and parent.st_uid == os.getuid()
            and not parent.st_mode & 0o077, "Private receipt directory required")
    validate(receipt)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags, 0o600)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(canonical(receipt))
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(0o400)
    return file_sha256(path)


def read(path, pin):
    path = Path(path)
    require(path.is_absolute() and path.resolve() == path.absolute(), "Unsafe receipt path")
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and not st.st_mode & 0o222,
            "Receipt must be independent and read-only")
    require(file_sha256(path) == pin, "Receipt digest mismatch")
    receipt = json.loads(path.read_bytes())
    validate(receipt)
    require(file_sha256(path) == pin, "Receipt changed")
    return receipt
