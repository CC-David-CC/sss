"""Matched CPU timings on synthetic tokens. No accuracy inference."""

import json
import time
from statistics import median

import torch

from sss_integration.ascii_packed import Binary, PackedSums
from sss_integration.ascii_recurrent import new_model
from sss_integration.ascii_resident_binary import ResidentBinary


def setup(cls):
    net = new_model(4201)
    codec = cls(net, 4201)
    codec.encode()
    codec.expand()
    opt = torch.optim.AdamW(
        net.parameters(), lr=0.00055, betas=(0.9, 0.95), weight_decay=0.1
    )
    sums = PackedSums(opt, 4, fresh=True)
    return net, codec, sums


def step(model, x):
    net, codec, sums = model
    start = time.perf_counter()
    logits = net(x[:, :-1])
    loss = torch.nn.functional.cross_entropy(logits.flatten(0, 1), x[:, 1:].flatten())
    forward = time.perf_counter()
    loss.backward()
    backward = time.perf_counter()
    sums.step()
    update = time.perf_counter()
    codec.encode()
    codec.expand()
    finish = time.perf_counter()
    return logits.detach(), [
        forward - start,
        backward - forward,
        update - backward,
        finish - update,
        finish - start,
    ]


def run():
    torch.set_num_threads(1)
    models = [setup(c) for c in (Binary, ResidentBinary)]
    timings = [[], []]
    for i in range(7):
        x = torch.randint(32, 127, (2, 65))
        logits = []
        for j in [0, 1] if i % 2 == 0 else [1, 0]:
            value, t = step(models[j], x)
            logits.append(value)
            if i:
                timings[j].append(t)
        if not torch.equal(*logits):
            raise ValueError("Logit drift")
        for a, b in zip(*(m[0].parameters() for m in models), strict=True):
            if not torch.equal(a, b):
                raise ValueError("Parameter drift")
        for a, b in zip(*(m[2].opt.state.values() for m in models), strict=True):
            if any(not torch.equal(a[k], b[k]) for k in a):
                raise ValueError("Moment drift")
    left, right = [m[1].save()["codes"] for m in models]
    if any(
        not torch.equal(left[k][field], right[k][field])
        for k in left
        for field in ("scale", "data")
    ):
        raise ValueError("Checkpoint drift")
    print(
        json.dumps(
            {
                "torch": torch.__version__,
                "columns": [
                    "forward",
                    "backward_with_sums",
                    "optimizer",
                    "projection",
                    "total",
                ],
                "seconds": timings,
                "median_seconds": [
                    [median(c) for c in zip(*rows, strict=True)] for rows in timings
                ],
            }
        )
    )


if __name__ == "__main__":
    run()
