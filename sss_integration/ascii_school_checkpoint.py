"""Offline integrity check for a trusted sharded ASCII School checkpoint, without CUDA."""

import argparse
import json
import re
from pathlib import Path

import torch

from sss.records import canonical, file_sha256
from sss_integration.ascii_school_cuda import PROFILES, Model, identity


def inspect(manifest, scratch=None, moments=None, *, resume=False, net0=None):
    manifest = Path(manifest)
    meta = json.loads(manifest.read_bytes())
    profile = meta["spec"]["profile"]
    if profile == "small" or tuple(meta["spec"]["shape"]) != PROFILES[profile]:
        raise ValueError("Expected a sharded MoE candidate")
    if not re.fullmatch("round[0-9]{2,}", manifest.stem):
        raise ValueError("Use the original round manifest filename")
    if set(meta["files"]) != {"adam", "net0", "net1"}:
        raise ValueError("Incomplete shard list")

    def load(key, folder):
        path = Path(folder or manifest.parent) / (manifest.stem + "-" + key + ".pt")
        if file_sha256(path) != meta["files"][key]:
            raise ValueError("Incorrect checksum for " + key)
        packet = torch.load(path, map_location="cpu", weights_only=True, mmap=True)
        if any(
            canonical(packet[k]) != canonical(meta[k])
            for k in ("spec", "tree_id", "candidate_sha256", "step")
        ):
            raise ValueError("Mismatched candidate metadata for " + key)
        if resume and (
            "research" not in meta
            or canonical(packet.get("research")) != canonical(meta["research"])
        ):
            raise ValueError("Research state mismatch")
        return packet

    tensors = load("net0", net0)["weights"]
    rest = load("net1", scratch)["weights"]
    if set(tensors) & set(rest):
        raise ValueError("Duplicate tensor")
    tensors.update(rest)
    with torch.device("meta"):
        net = Model(*PROFILES[profile])
    net.load_state_dict(tensors, strict=True, assign=True)
    fingerprint = identity(net)
    if fingerprint != meta["candidate_sha256"]:
        raise ValueError("Network identity mismatch")
    opt = load("adam", moments)["optimizer"]
    state = opt["state"]
    groups = opt["param_groups"]
    if (
        len(groups) != 1
        or len(state) != len(groups[0]["params"])
        or set(state) != set(groups[0]["params"])
    ):
        raise ValueError("Optimizer coverage mismatch")
    count = 0
    for key, param in zip(groups[0]["params"], net.parameters(), strict=True):
        row = state[key]
        if (
            row["step"].item() != meta["step"]
            or not row["exp_avg"].shape == row["exp_avg_sq"].shape == param.shape
        ):
            raise ValueError("Incomplete optimizer state")
        count += param.numel()
    if resume:
        research = meta["research"]
        if (
            research["step"] != meta["step"]
            or research["round"] != int(manifest.stem[5:])
            or research["candidate"]["candidate_sha256"] != fingerprint
        ):
            raise ValueError("Bad continuation metadata")
        return dict(meta=research, weights=tensors, optimizer=opt)
    return dict(
        parameters=count,
        optimizer_entries=len(state),
        step=meta["step"],
        candidate_sha256=fingerprint,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--scratch", type=Path, help="Location of net1 if separate")
    parser.add_argument(
        "--moments", type=Path, help="Location of optimizer state if separate"
    )
    args = parser.parse_args()
    print(json.dumps(inspect(args.manifest, args.scratch, args.moments), indent=2))


if __name__ == "__main__":
    main()
