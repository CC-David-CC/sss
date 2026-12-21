"""Opt-in, independent scratch study on an already allocated device."""

import argparse
import os
import shutil
import time
from functools import partial
from pathlib import Path

import torch
from sss.records import digest

from .ascii_recurrent import repeated
from .ascii_research import run


def verify_rate(spec, rate):
    if rate is None:
        if "peak_lr" in spec:
            raise ValueError("Explicit peak needs an explicit start rate")
    elif rate not in (0.00055, 0.0001375) or spec.get("peak_lr") != rate:
        raise ValueError("Unmatched depth rate")


def bind_depth(host, args, contract):
    treatment = args.depth_screen
    rate = getattr(args, "start_rate", None)
    verify_rate(treatment, rate)
    if (
        args.profile != "small"
        or not args.balanced
        or not args.screen
        or any(
            getattr(args, k, None)
            for k in (
                "start_q4",
                "update_study",
                "table_practice",
                "dense_shape",
            )
        )
    ):
        raise ValueError("Isolated dense depth screens only")
    t, k = treatment["forward"], treatment["backward"]
    if type(t) is not int or type(k) is not int or not 1 <= k <= t <= 128:
        raise ValueError("Illegal loop count")
    net = host.net
    if len(net.layers) != 8 or sum(p.numel() for p in net.parameters()) != 30482944:
        raise ValueError("Wrong physical shape")
    net.training_dtype = net.eval_dtype = torch.float32
    scope = treatment.get("scope", "full")
    if scope not in ("full", "inner"):
        raise ValueError("Invalid repeated block selection")
    net.forward = partial(repeated, net, loops=t, backward=k, scope=scope)
    return digest(
        [contract, "depth-screen-fp32-v1", treatment, host.spec, str(torch.__version__)]
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("run", type=Path)
    p.add_argument("--seed", required=True, type=int)
    p.add_argument("--start-rate", type=float, choices=(0.00055, 0.0001375))
    p.add_argument("--until", required=True, type=int)
    p.add_argument("--forward", required=True, type=int)
    p.add_argument("--backward", required=True, type=int)
    p.add_argument("--scope", choices=("full", "inner"), default="full")
    p.add_argument("--reserved-until", type=int, required=True)
    p.set_defaults(
        profile="small",
        batch=32,
        budget=2048,
        rounds=32,
        examples=2048,
        balanced=True,
        screen=True,
    )
    args = p.parse_args()
    if not 1 <= args.until <= 32 or not 1 <= args.backward <= args.forward <= 128:
        p.error("Invalid observation window or depth")
    if args.run.resolve().is_relative_to(args.bank.resolve()):
        p.error("Keep outputs out of the bank")
    if not os.environ.get("CUDA_VISIBLE_DEVICES") or torch.cuda.device_count() != 1:
        p.error("Allocate one visible GPU per process")
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(2)
    torch.cuda.set_per_process_memory_fraction(0.70)

    def check():
        if (
            time.time() + 180 >= args.reserved_until
            or shutil.disk_usage(args.run.parent).free < 24 * 2**30
        ):
            raise RuntimeError(
                "Lease or disk reserve reached. Keep last committed round."
            )
        mem = Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]
        if int(mem) < 12 * 1024**2:
            raise RuntimeError("Memory reserve reached")

        if args.start_rate is not None:
            if (
                int(mem) < 20 * 1024**2
                or shutil.disk_usage(args.run.parent).free < 80 * 2**30
            ):
                raise RuntimeError("Workstation reserve reached")
            free, _ = torch.cuda.mem_get_info()
            if free + torch.cuda.memory_reserved() < 6 * 2**30:
                raise RuntimeError("GPU capacity changed")
            for resource in ("io", "memory"):
                avg10 = float(
                    Path("/proc/pressure/" + resource)
                    .read_text()
                    .split()[1]
                    .split("=")[1]
                )
                if avg10 > 8:
                    raise RuntimeError("Workstation under pressure")

    args.check_capacity = check
    args.depth_screen = {
        "forward": args.forward,
        "backward": args.backward,
        "physical": 8,
        "precision": "fp32",
        "input": "add at every pass",
        "device": torch.cuda.get_device_name(0),
    }
    # Preserve legacy full-stack contract digests and checkpoint compatibility.
    if args.scope == "inner":
        args.depth_screen.update(scope="inner", input="add block 2 output at every pass")
    if args.start_rate is not None:
        args.depth_screen["peak_lr"] = args.start_rate
    check()
    run(args)


if __name__ == "__main__":
    main()
