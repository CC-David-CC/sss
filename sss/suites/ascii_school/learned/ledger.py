"""Private run identity, admission, verified atomic publication. No scheduler here."""

from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import time

from sss.records import digest, file_sha256
from .diagnose import need


def sha(value):
    return isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value) is not None


def publish(path, raw):
    """No-clobber rename equivalent on a single private filesystem."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".writing-")
    try:
        with os.fdopen(fd, "wb") as h:
            h.write(raw)
            h.flush()
            os.fsync(h.fileno())
        pin = sha256(raw).hexdigest()
        need(file_sha256(tmp) == pin, "Failed staged readback")
        os.link(tmp, path)
        need(file_sha256(path) == pin, "Failed installed readback")
        return pin
    finally:
        os.unlink(tmp)
        fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def put(path, obj):
    return publish(path, json.dumps(obj, separators=(",", ":"), allow_nan=False).encode())


def regular(path):
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode), "Unsealed link or special file")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def stable(path, expected):
    stat0 = regular(path)
    raw = path.read_bytes()
    need(regular(path) == stat0 and sha256(raw).hexdigest() == expected, "Changing or mismatched input")
    return raw


def key(experiment, protocol, parent, arm, size, seed, order, bank):
    need(all(sha(x) for x in (protocol, parent, order, bank)) and size > 0 and seed > 0, "Missing identity")
    return dict(experiment=experiment, protocol=protocol, parent=parent, arm=arm, size=size,
                seed=seed, order=order, bank=bank)


def admit(grant, active, writing, disk, floor, staging, *, now=None):
    now = time.time() if now is None else now
    need(grant["start"] <= now < grant["until"] and grant["owner"] and not active, "WAITING_RESOURCE")
    need(not writing, "Active writer")
    need(floor > 0 and staging >= 0 and disk >= floor + staging, "Insufficient reserve")


class Attempt:
    def __init__(self, folder, meta):
        self.folder, self.meta = folder, meta
        self.step, self.last, self.seq = 0, None, 0

    def record(self, status, action, *, step=None, saved=None, summary=None):
        if step is not None:
            need(step >= self.step, "Step reversal")
            self.step = step
        if saved is not None:
            self.last = saved
        row = dict(self.meta, status=status, step=self.step, save=self.last,
                   summary=summary, next=action, time=time.time())
        path = self.folder / f"event-{self.seq:04d}.json"
        self.seq += 1
        put(path, row)
        return row

    def complete(self, payload, step):
        pin = put(self.folder/"private.json", payload)
        row = self.record("COMPLETE", "Review", step=step, summary=dict(file="private.json", sha256=pin))
        put(self.folder/"complete.json", row)


def existing(root, identity):
    folder = root/digest(identity)
    if not folder.exists():
        return None
    path = folder/"complete.json"
    need(path.is_file() and not path.is_symlink(), "Existing claim, reconcile owner and last save")
    receipt = json.loads(path.read_bytes())
    need(receipt["status"] == "COMPLETE" and receipt["identity"] == identity, "Mismatched claim")
    return json.loads(stable(folder/"private.json", receipt["summary"]["sha256"]))


@contextmanager
def claim(root, identity, grant, code):
    """Run only under an explicit single-worker allocation, keep failed attempts."""
    need(sha(code) and root.is_dir() and not root.is_symlink() and root.stat().st_mode & 0o077 == 0,
         "Need private ledger and build digest")
    rid = digest(identity)
    folder = root/rid
    folder.mkdir(mode=0o700)
    job = Attempt(folder, dict(run_id=rid, identity=identity, code=code, owner=grant["owner"],
                               allocation=grant["allocation"], pid=os.getpid()))
    job.record("RUNNING", "Verify inputs")
    try:
        yield job
        need((folder/"complete.json").exists(), "No verified end")
    except BaseException as exc:
        if not (folder/"complete.json").exists():
            job.record("INTERRUPTED", "Inspect "+type(exc).__name__+" and reconcile before resuming")
        raise
