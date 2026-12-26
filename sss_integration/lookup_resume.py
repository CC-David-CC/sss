"""Audit a planned lookup continuation at a committed checkpoint boundary.

This checks receipts and checkpoint identity. It does not rerun inference,
establish elapsed cost, qualify a candidate, or archive the checkpoint.
"""

import json
import math
import re
import stat
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.plateau import read_run
from sss.suites.ascii_school.residual_report import require
from tools.residual.history_view import verify_view
from .ascii_recurrent import new_model
from .ascii_school_cuda import identity, load_checkpoint
from .lookup_contract import read as read_contract
from .lookup_fork import child_meta, parameters, parent_packet
from .lookup_panels import verify_contract


def check_records(rows, parent_end, schedule, mode, panels, meta):
    """Check committed selections, panel IDs, budgets and saved cursor state."""
    require(mode in ("control", "treatment") and rows and type(parent_end) is int and parent_end > 0,
            "Invalid continuation")
    end = meta["round"]
    require(type(end) is int and parent_end <= end <= parent_end + len(schedule) and len(rows) == end,
            "Unexpected committed round")
    require([r["round"] for r in schedule] == list(range(parent_end + 1, parent_end + len(schedule) + 1)),
            "Wrong plan window")
    for n in range(parent_end + 1, end + 1):
        row, previous, expected = rows[n - 1], rows[n - 2], schedule[n - parent_end - 1]
        require(row["selection"] == digest(expected[mode]), "Selection differs from plan")
        panel = panels["fresh"][n]
        require(row["fresh_panel"] == digest(sorted(identity for identity, _, _ in panel)),
                "Fresh panel differs from plan")
        require(row["tokens"] > previous["tokens"] and row["seconds"] > previous["seconds"]
                and all(math.isfinite(row[k]) and row[k] >= 0
                        for k in ("seconds", "train_loss", "validation_loss", "fresh_loss")),
                "Invalid recorded budget or loss")
    if end > parent_end:
        require(meta["cursors"] == schedule[end - parent_end - 1]["cursors_after"],
                "Saved cursor differs from plan")


def protected_at(root, end):
    """Reconstruct the existing frozen protection policy without changing it."""
    base = json.loads((root / "baseline.json").read_bytes())
    protected = set(base["passed"])
    for n in range(1, end + 1):
        data = json.loads((root / f"r{n:06d}/assessment.json").read_bytes())
        hits = set(data["passed"])
        if not protected - hits:
            protected.update(hits)
    return protected


def verify_resume(source, branch, receipt_path, receipt_pin, fork_pin, seed, mode, revision,
                  guard, source_lessons, plans, panels, sources):
    source, branch = Path(source), Path(branch)
    receipt = read_contract(receipt_path, receipt_pin)
    entry, parent_end = parameters(receipt, seed, mode, revision)
    verify_contract(guard, source_lessons, plans, panels, receipt, revision, sources)
    plan = plans[seed - 4201]
    require(plan["parent"] == entry["candidate"] and plan["identity"] == entry["plan"]
            and guard.policy_id == entry["policy"], "Wrong seed plan or policy")
    verify_view(source, branch, entry["manifest"], parent_end)
    parent = parent_packet(source, entry, parent_end)
    initial = parent["meta"]
    expected = child_meta(initial, seed, mode, entry, receipt_pin, revision, parent_end)
    fork_path = branch / "fork.json"
    st = fork_path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and not st.st_mode & 0o222
            and file_sha256(fork_path) == fork_pin, "Invalid fork receipt")
    fork = json.loads(fork_path.read_bytes())
    require(isinstance(fork.get("checkpoint"), str) and re.fullmatch(r"[0-9a-f]{64}", fork["checkpoint"])
            and fork == {"seed": seed, "mode": mode, "parent": entry["candidate"],
                     "parent_checkpoint": entry["checkpoint"], "checkpoint": fork["checkpoint"],
                     "contract": expected["contract"], "plan": entry["plan"], "receipt": receipt_pin},
            "Fork receipt differs")
    for name in ("head.json",):
        st = (branch / name).lstat()
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "Invalid head")
    head = json.loads((branch / "head.json").read_bytes())
    require(set(head) == {"slot", "digest"} and head["slot"] in ("slot0", "slot1"), "Invalid head")
    checkpoint = branch / (head["slot"] + ".pt")
    sidecar = checkpoint.with_suffix(".sha256")
    for path in (checkpoint, sidecar):
        st = path.lstat()
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "Invalid checkpoint file")
    require(not checkpoint.samefile(source / "slot0.pt"), "Checkpoint aliases parent")
    packet = load_checkpoint(checkpoint)
    require(set(packet) == {"meta", "weights", "optimizer"}, "Unexpected checkpoint state")
    meta = packet["meta"]
    end = meta["round"]
    require(head == {"slot": f"slot{end % 2}", "digest": digest(meta)}
            and meta["step"] == end * 64 and meta["contract"] == expected["contract"]
            and meta["intervention"] == expected["intervention"]
            and meta["initial"] == initial["initial"], "Invalid checkpoint boundary")
    for path in branch.glob("r??????"):
        require(path.name[1:].isdigit() and int(path.name[1:]) <= end, "Uncommitted round requires inspection")
    original, rows = read_run(branch, end)
    require(original == initial["initial"], "Changed initialization")
    check_records(rows, parent_end, plan["schedule"], mode, panels, meta)
    if end == parent_end:
        require(meta["cursors"] == initial["cursors"], "Changed parent cursors")
    assessment = json.loads((branch / f"r{end:06d}/assessment.json").read_bytes())
    require(meta["passed"] == assessment["passed"]
            and all(meta[k] == assessment["row"][k] for k in ("round", "tokens", "seconds"))
            and meta["protected"] == sorted(protected_at(branch, end)), "Assessment state mismatch")
    torch.set_num_threads(1)
    net = new_model(seed)
    net.load_state_dict(packet["weights"], strict=True)
    candidate = identity(net)
    require(candidate == meta["candidate"]["candidate_sha256"] == rows[-1]["candidate"], "Wrong candidate")
    states = packet["optimizer"]["state"]
    require(len(states) == len(list(net.parameters()))
            and all(float(s["step"]) == end * 64 for s in states.values()), "Wrong optimizer state")
    require(meta["tokens"] >= initial["tokens"] and meta["seconds"] >= initial["seconds"],
            "Parent budget regressed")
    require(file_sha256(fork_path) == fork_pin, "Fork receipt changed")
    return {"seed": seed, "mode": mode, "end": end, "candidate": candidate,
            "checkpoint": file_sha256(checkpoint), "cumulative_tokens": meta["tokens"],
            "continuation_tokens": meta["tokens"] - initial["tokens"],
            "cumulative_training_seconds": meta["seconds"],
            "continuation_training_seconds": meta["seconds"] - initial["seconds"],
            "plan": entry["plan"], "receipt": receipt_pin}
