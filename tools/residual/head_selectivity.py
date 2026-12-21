"""Post-screen check. Compare each requested row with the other five in a sealed panel."""

import argparse
import json
import os
import time
from functools import partial
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.attention import ARMS, HORIZON, annotations, depth, probes
from sss.suites.ascii_school.displacement import LATE
from sss.suites.ascii_school.head_report import REFERENCE
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_head_screen import committed
from sss_integration.ascii_heads import aligned, observe
from sss_integration.ascii_recurrent import new_model, repeated
from sss_integration.ascii_same_table import oracle
from sss_integration.ascii_school_cuda import identity, materialize


def relative(prob):
    """[table, query, head, source row]. Each of six queries wants a different row."""
    require(
        prob.ndim == 4
        and prob.shape[1:] == (6, 8, 6)
        and torch.isfinite(prob).all()
        and (prob >= 0).all()
        and (prob.sum(-1) > 0).all(),
        "Invalid row masses",
    )
    p = prob.transpose(1, 2)
    correct = p.diagonal(dim1=-2, dim2=-1)
    overall = p.sum(-1)
    require((overall <= 1.00001).all(), "Overlapping targets")
    # Fractional credit for exact ties avoids a first-row bias.
    highest = p == p.amax(-1, keepdim=True)
    top = highest.diagonal(dim1=-2, dim2=-1) / highest.sum(-1)
    return {
        "correct": correct,
        "all": overall,
        "advantage": correct - (overall - correct) / 5,
        "share": correct / overall,
        "top": top,
    }


def all_rows(prob, pairs):
    b, h, _ = prob.shape
    require(b == len(pairs) and b % 6 == 0 and h == 8, "Incomplete lookup panel")
    labels = torch.tensor(
        [annotations(pair)[1] for pair in pairs], device=prob.device
    ).reshape(-1, 6, 3)
    ids = labels[:, None, None].expand(-1, 6, 8, -1, -1).reshape(b, 8, 18)
    selected = prob.double().gather(-1, ids).reshape(-1, 6, 8, 6, 3)
    return {
        "key": relative(selected[:, :, :, :, :2].sum(-1)),
        "value": relative(selected[:, :, :, :, 2]),
    }


@torch.no_grad()
def replay(net, groups, expected, n):
    samples = [[] for _ in range(n)]
    for offset in range(0, 48, 4):
        pairs = [p for g in groups[offset : offset + 4] for p in g]
        x, y = materialize(pairs, "cuda")
        with observe(net) as taps:
            logits = net(x)
            exact = ((logits.argmax(-1) == y) | (y == -100)).all(1).view(-1, 6).sum(1)
            require(
                len(taps) == n
                and exact.tolist()
                == [row["exact"] for row in expected["tables"][offset : offset + 4]],
                "Predictions changed",
            )
            for i, qkv in enumerate(taps):
                logp, _ = aligned(net, qkv, pairs)
                samples[i].append(all_rows(logp.exp(), pairs))
    result = []
    for i, chunks in enumerate(samples):
        row = {}
        for kind in ("key", "value"):
            metrics = {}
            for metric in chunks[0][kind]:
                v = torch.cat([part[kind][metric] for part in chunks])
                metrics[metric] = v.double().mean((0, 2)).tolist()
            torch.testing.assert_close(
                torch.tensor(metrics["correct"]),
                torch.tensor(expected["passes"][kind + "_mass"][i]),
                rtol=1e-5,
                atol=1e-7,
            )
            row[kind] = metrics
        result.append(row)
    return result


ROW_REFERENCE = "e3512c7970bb6d014c6f2bd359158d5f8675218f"
ROW_STUDY = "ACJKL"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--reserved-until", type=int, required=True)
    p.add_argument("--row-study", action="store_true")
    a = p.parse_args()
    require(
        not a.output.exists()
        and os.environ.get("CUDA_VISIBLE_DEVICES")
        and torch.cuda.device_count() == 1,
        "Independent GPU and output required",
    )
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(0.45)
    torch.set_float32_matmul_precision("highest")
    groups = probes()
    panel = digest([oracle(g) for g in groups])
    out = []
    for seed in LATE:
        net = new_model(seed).cuda().eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        for arm in ROW_STUDY if a.row_study else ARMS:
            require(
                time.time() + 30 < a.reserved_until
                and torch.cuda.mem_get_info()[0] + torch.cuda.memory_reserved()
                >= 6 * 2**30,
                "Lease or device pressure",
            )
            for resource in ("memory", "io"):
                require(
                    float(
                        Path("/proc/pressure", resource)
                        .read_text()
                        .split()[1]
                        .split("=")[1]
                    )
                    < 8,
                    "Host pressure",
                )
            d = a.root / f"{seed}-{arm}"
            config = read(d / "config.json")
            require(
                config["revision"] == (ROW_REFERENCE if a.row_study else REFERENCE)
                and config["arm"] == arm
                and config["seed"] == seed
                and config["panel"] == panel
                and config["parent"] == LATE[seed],
                "Wrong design",
            )
            packet, hist = committed(d, config)
            require(len(hist) == HORIZON + 1, "Partial")
            net.load_state_dict(packet["weights"])
            del packet
            n = depth(arm)
            net.forward = partial(repeated, net, loops=n, backward=n)
            candidate = identity(net)
            require(
                hist[-1]["training"]["candidate_sha256"] == candidate,
                "Unexpected candidate",
            )
            observed = replay(net, groups, hist[-1]["lookup"], n)
            out.append(
                {"arm": arm, "seed": seed, "candidate": candidate, "passes": observed}
            )
            print(seed, arm, "replayed", flush=True)
    with a.output.open("x") as f:
        json.dump(out, f, allow_nan=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
