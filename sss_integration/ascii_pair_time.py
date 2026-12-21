"""Paired full-update timing only. No saved candidate or promotion path."""

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

import torch
from sss_integration.ascii_school_cuda import Host


def run(args):
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(2)
    a, b = Host(args), Host(args)
    if a.initial != b.initial:
        raise ValueError("Model initialization mismatch")
    a.net.training_dtype = torch.bfloat16
    b.net.training_dtype = torch.float16
    for host in (a, b):
        host.schedule = lambda step, steps, peak: peak * min(1.0, step / 64)
    guard = a.school.guard(a.train, None, round_examples=args.examples, max_rounds=32)
    lessons, pools = guard._materialize(dict(lesson_ids=[]))
    cursor = Counter()
    results = []
    for block in range(3):
        ids = guard._select(pools, sorted(pools), cursor, [])
        for start in range(0, len(ids), 256):
            group = ids[start : start + 256]
            examples = [guard.make_example(lessons[k], k) for k in group]
            request = dict(lesson_ids=group, batch_size=args.batch, steps=8)
            n = block * 8 + start // 256
            order = [("bf16", a), ("fp16", b)]
            if (n % 4 in (1, 2)) ^ (args.seed % 2 == 0):
                order.reverse()
            pair = dict(block=n, first=order[0][0])
            for name, h in order:
                with TemporaryDirectory() as directory:
                    path = Path(directory) / "slice"
                    torch.cuda.synchronize()
                    h.train(request, examples, path, h.last, None)
                    r = json.loads((path / "training.json").read_bytes())
                key = (r["tokens"], r["labels"], r["selection"])
                if pair.setdefault("matched", key) != key:
                    raise ValueError("Different timing inputs")
                pair[name] = r["seconds"]
            pair["tokens"] = pair.pop("matched")[0]
            results.append(pair)
    timed = results[4:]
    return dict(
        seed=args.seed,
        warmup=4,
        pairs=results,
        median_ratio=median(r["bf16"] / r["fp16"] for r in timed),
        tps={
            name: sum(r["tokens"] for r in timed) / sum(r[name] for r in timed)
            for name in ("bf16", "fp16")
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--seed", type=int, required=True)
    p.set_defaults(
        profile="small", examples=2048, batch=32, budget=2048, rounds=32, screen=False
    )
    args = p.parse_args()
    with args.output.open("x") as f:
        json.dump(run(args), f, indent=2)
