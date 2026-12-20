"""Verify round-272 dense state and break down its memory in bytes."""

import argparse
import json
from pathlib import Path

import torch
from sss_integration.ascii_q4 import unpack
from sss.suites.ascii_school.interventions import LOW_STATE
from sss_integration.ascii_school_cuda import Small, PROFILES, identity, load_checkpoint


def size(obj):
    if torch.is_tensor(obj):
        return obj.numel() * obj.element_size()
    if isinstance(obj, dict):
        return sum(map(size, obj.values()))
    if isinstance(obj, (list, tuple)):
        return sum(map(size, obj))
    return 0


def inspect(path, mode, trial):
    packet = load_checkpoint(path)
    meta = packet["meta"]
    if meta["round"] != 272 or meta["intervention"]["mode"] != mode:
        raise ValueError("Unexpected checkpoint")
    with torch.device("meta"):
        net = Small(*PROFILES["small"])
    required = {k for k, v in net.named_parameters() if v.ndim >= 2}
    state = dict(packet["weights"])
    q = packet.get("q4", {})
    codes = q.get("codes", {})
    master = q.get("master", {})
    if mode.startswith("q4-"):
        if (
            q.get("mode") != ("q4-direct" if mode in LOW_STATE else mode)
            or set(codes) != required
            or required.intersection(state)
            or set(master) != (required if mode == "q4-master" else set())
        ):
            raise ValueError("Unexpected packed storage")
        for k, value in codes.items():
            if (
                value["data"].dtype != torch.uint8
                or value["scale"].dtype != torch.float32
            ):
                raise ValueError("Invalid packed tensor")
            state[k] = unpack(value)
    elif q:
        raise ValueError("Unexpected Q4 state")
    net.load_state_dict(state, strict=True, assign=True)
    candidate = identity(net)
    if (
        candidate != trial["candidate"]
        or candidate != meta["candidate"]["candidate_sha256"]
    ):
        raise ValueError("Candidate mismatch")
    return dict(
        candidate=candidate,
        checkpoint_bytes=path.stat().st_size,
        weights_and_buffers_bytes=size(packet["weights"]) + size(codes),
        codes_bytes=sum(size(v["data"]) for v in codes.values()),
        scales_bytes=sum(size(v["scale"]) for v in codes.values()),
        master_bytes=size(master),
        optimizer_bytes=size(packet["optimizer"]),
        peak_allocated_bytes=max(row["peak"] for row in trial["rounds"]),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("report", type=Path)
    a = p.parse_args()
    torch.set_num_threads(2)
    doc = json.loads(a.report.read_bytes())
    print(
        json.dumps(
            {
                mode: inspect(
                    a.root / mode / str(doc["seed"]) / "slot0.pt", mode, trial
                )
                for mode, trial in doc["modes"].items()
            }
        )
    )
