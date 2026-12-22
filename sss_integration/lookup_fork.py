"""Create an independently checkpointed research fork of a sealed dense parent.

This prepares a fork only. It does not train, evaluate, grant a GPU lease or
establish that a study contract was generated from a complete fresh-panel audit.
"""

import copy
import json
import os
import shutil
import stat
from pathlib import Path

import torch

from sss.records import canonical, digest, file_sha256
from sss.suites.ascii_school.plateau import read_run
from sss.suites.ascii_school.residual_report import require
from tools.residual.dense_history import verify_packet
from tools.residual.history_view import create_view, validate_parent, verify_view
from .ascii_school_cuda import load_checkpoint, save_checkpoint
from .lookup_contract import read as read_contract

DISK_FLOOR = 55_000_000_000


def same_tree(left, right):
    """Compare every optimizer and model value, without trusting serialization."""
    if isinstance(left, torch.Tensor) or isinstance(right, torch.Tensor):
        return (isinstance(left, torch.Tensor) and isinstance(right, torch.Tensor)
                and left.dtype == right.dtype and left.shape == right.shape
                and torch.equal(left, right))
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(same_tree(left[k], right[k]) for k in left)
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(same_tree(a, b) for a, b in zip(left, right))
    return left == right


def parameters(receipt, seed, mode, revision):
    require(seed in (4201, 4202, 4203) and mode in ("control", "treatment"), "Wrong fork")
    require(receipt["source_revision"] == revision, "Wrong source revision")
    (parent,) = [p for p in receipt["parents"] if p["seed"] == seed]
    return parent, receipt["parent_end"]


def child_meta(parent, seed, mode, entry, receipt_pin, revision, end):
    meta = copy.deepcopy(parent)
    meta["contract"] = digest([
        parent["contract"], "lookup-distractors-v1", seed, mode, entry["plan"], receipt_pin,
    ])
    meta["intervention"] = {
        "kind": "lookup-distractors-v1", "seed": seed, "mode": mode,
        "after": end, "parent": entry["candidate"], "plan": entry["plan"],
        "receipt": receipt_pin, "revision": revision,
    }
    return meta


def parent_packet(source, entry, end):
    initial, rows = read_run(source, end)
    require(rows and rows[-1]["candidate"] == entry["candidate"], "Wrong parent history")
    result = verify_packet(source, initial, rows[-1], end)
    require(result == {"checkpoint": entry["checkpoint"], "candidate": entry["candidate"]},
            "Wrong parent checkpoint")
    packet = load_checkpoint(source / "slot0.pt")
    meta = packet["meta"]
    assessment = json.loads((source / f"r{end:06d}/assessment.json").read_bytes())
    require(meta["passed"] == assessment["passed"]
            and all(meta[k] == assessment["row"][k] for k in ("round", "tokens", "seconds")),
            "Parent assessment mismatch")
    return packet


def verify_fork(source, dest, contract_path, contract_pin, seed, mode, revision, *, require_receipt=True):
    source, dest = Path(source), Path(dest)
    receipt = read_contract(contract_path, contract_pin)
    entry, end = parameters(receipt, seed, mode, revision)
    verify_view(source, dest, entry["manifest"], end)
    parent = parent_packet(source, entry, end)
    path = dest / "slot0.pt"
    require(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1
            and not path.samefile(source / "slot0.pt"), "Checkpoint aliases parent")
    for name in ("slot0.sha256", "head.json"):
        st = (dest / name).lstat()
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "Fork pointer is not independent")
    child = load_checkpoint(path)
    expected = child_meta(parent["meta"], seed, mode, entry, contract_pin, revision, end)
    head = json.loads((dest / "head.json").read_bytes())
    require(head == {"slot": "slot0", "digest": digest(expected)}
            and child["meta"] == expected, "Fork metadata mismatch")
    require(set(parent) == set(child) == {"meta", "weights", "optimizer"}
            and same_tree(parent["weights"], child["weights"])
            and same_tree(parent["optimizer"], child["optimizer"]), "Fork state mismatch")
    require(file_sha256(source / "slot0.pt") == entry["checkpoint"], "Parent changed")
    result = {"seed": seed, "mode": mode, "parent": entry["candidate"],
              "parent_checkpoint": entry["checkpoint"], "checkpoint": file_sha256(path),
              "contract": expected["contract"], "plan": entry["plan"], "receipt": contract_pin}
    fork_receipt = dest / "fork.json"
    require(not require_receipt or os.path.lexists(fork_receipt), "Missing fork receipt")
    if os.path.lexists(fork_receipt):
        st = fork_receipt.lstat()
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and not st.st_mode & 0o222
                and fork_receipt.read_bytes() == canonical(result), "Fork receipt mismatch")
    return result


def create_fork(source, dest, contract_path, contract_pin, seed, mode, revision):
    source, dest = Path(source), Path(dest)
    receipt = read_contract(contract_path, contract_pin)
    entry, end = parameters(receipt, seed, mode, revision)
    validate_parent(source, entry["manifest"], end)
    packet = parent_packet(source, entry, end)
    reserve = DISK_FLOOR + 2 * (source / "slot0.pt").stat().st_size + 1_000_000_000
    require(shutil.disk_usage(dest.parent).free > reserve, "Insufficient checkpoint reserve")
    create_view(source, dest, entry["manifest"], end)
    child = {**packet, "meta": child_meta(packet["meta"], seed, mode, entry, contract_pin, revision, end)}
    save_checkpoint(dest, "slot0", child, reserve)
    with (dest / "head.json").open("xb") as f:
        f.write(canonical({"slot": "slot0", "digest": digest(child["meta"])}))
        f.flush()
        os.fsync(f.fileno())
    result = verify_fork(source, dest, contract_path, contract_pin, seed, mode, revision, require_receipt=False)
    with (dest / "fork.json").open("xb") as f:
        f.write(canonical(result))
        f.flush()
        os.fsync(f.fileno())
    (dest / "fork.json").chmod(0o400)
    require((dest / "fork.json").read_bytes() == canonical(result), "Fork receipt write failed")
    return result
