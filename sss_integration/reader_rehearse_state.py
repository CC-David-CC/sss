"""Exact continuation states for a rehearsal boundary or final reading."""

import os
from pathlib import Path
import stat
from tempfile import NamedTemporaryFile

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_rehearse import ARMS, ASSISTED, SEEDS, START
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_ba_long import restore
from .reader_substeps import verify_step
from .structured_horizon import snapshot
from .structured_smoke import clock

LIMIT = 370_000_000


def destination(directory, offset):
    """Temporary storage only. Guard reserves space for other simultaneous writers."""
    require(offset in ASSISTED, "Unscheduled checkpoint")
    directory = Path(directory)
    mode = directory.lstat()
    require(directory.is_absolute() and directory.resolve() == directory
            and stat.S_ISDIR(mode.st_mode) and mode.st_uid == os.getuid()
            and stat.S_IMODE(mode.st_mode) == 0o700, "Expected a private directory")
    for mount, floor in ((Path("/dev/shm"), 15_800_000_000), (Path("/run/user")/str(os.getuid()), 10**10)):
        if mount in directory.parents and directory.stat().st_dev == mount.stat().st_dev:
            v = os.statvfs(directory)
            require(v.f_bavail*v.f_frsize > floor+LIMIT, "Insufficient checkpoint space")
            path = directory/f"step-{START+offset}.pt"
            require(not os.path.lexists(path), "Existing snapshot")
            return path
    raise ValueError("Unknown staging mount")


def metadata(pins, name, offset):
    require(name in ARMS and pins["seed"] in SEEDS and offset in ASSISTED, "Unknown reader")
    return dict(study="REHEARSE", arm=name, pins=pins, offset=offset,
                next_composition=offset, field_batches=min(offset, ASSISTED[0]))


def save(net, opt, device, pins, name, row, directory):
    """Write once, check the serialized state, then publish the complete file locally."""
    begin = clock(device)
    offset = row["offset"]
    path = destination(directory, offset)
    design = metadata(pins, name, offset)
    verify_step(net, opt, START+offset)
    require(row["step"] == START+offset and row["model"] == identity(net), "Changed checkpoint clock")
    # Only the identity is needed for continuation. Keep every score outside the state.
    run = dict(rows=[dict(step=row["step"], model=row["model"])])
    state = snapshot(net, opt, design, run, device)
    with NamedTemporaryFile(dir=directory, prefix=".saving-", delete=False) as stream:
        torch.save(state, stream)
        stream.flush()
        os.fsync(stream.fileno())
        os.fchmod(stream.fileno(), 0o400)
    candidate = Path(stream.name)
    size = candidate.stat().st_size
    require(0 < size < LIMIT, "Unexpected checkpoint size")
    loaded = torch.load(candidate, weights_only=True, map_location="cpu")
    require(full_match(state, loaded), "Changed serialized state")
    del loaded
    seal = file_sha256(candidate)
    # Link only the fully closed, read-only file. Atomic creation refuses a racing destination.
    os.link(candidate, path)
    candidate.unlink()
    fd = os.open(directory, os.O_DIRECTORY | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    require(path.stat().st_nlink == 1 and file_sha256(path) == seal, "Checkpoint changed")
    return dict(offset=offset, model=state["model"], sha256=seal, size=size, seconds=clock(device)-begin)


def load(net, opt, device, pins, name, receipt, stream):
    """Restore with an independent identity and exact model, moment and RNG comparison."""
    offset = receipt["offset"]
    require(0 < receipt["size"] < LIMIT and os.fstat(stream.fileno()).st_size == receipt["size"],
            "Bad file size")
    from hashlib import file_digest
    stream.seek(0)
    require(file_digest(stream, "sha256").hexdigest() == receipt["sha256"], "Bad digest")
    stream.seek(0)
    state = torch.load(stream, map_location="cpu", weights_only=True)
    require(state["design"] == metadata(pins, name, offset) and state["cursor"] == START+offset
            and state["model"] == receipt["model"] and state["run"] == dict(
                rows=[dict(step=START+offset, model=receipt["model"])]), "Wrong continuation")
    gpu = state["gpu"]
    if device == "cpu" and gpu is not None:
        require(gpu.dtype == torch.uint8 and gpu.ndim == 1 and len(gpu) > 0, "Missing GPU RNG")
        state = dict(state, gpu=None)
    restore(net, opt, state, device)
    verify_step(net, opt, START+offset)
    require(full_match(snapshot(net, opt, state["design"], state["run"], device), state),
            "Restore mismatch")
    return gpu
