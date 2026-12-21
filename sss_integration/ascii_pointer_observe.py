"""Private evaluation records for sealed pointer checkpoints. No optimizer or training."""

import argparse
import os
from pathlib import Path
import time

import torch

from sss.records import digest
from sss.suites.ascii_school.pointer_steps import BATCH, encoded, walk
from sss.suites.ascii_school.residual_report import require
from .ascii_head_screen import atomic
from .ascii_pointer_audit import open_snapshot, trace, verify
from .ascii_pointer_steps import forward
from .ascii_pointer_train import gate
from .ascii_school_cuda import materialize

SCHEMA = "pointer-observations-v1"


@torch.no_grad()
def measure(net, batch, scope, depth, adaptive):
    """Condition the delimiter on the model's output. Score the full target separately."""
    device = next(net.parameters()).device
    x, y = materialize([pair for _, pair, _ in batch], device.type)
    q = batch[0][1][1].index(1) - 1
    require(
        not net.training
        and all(
            pair[1].index(1) == q + 1 and sum(pair[1]) == 2 for _, pair, _ in batch
        ),
        "Misaligned cases",
    )

    def predict(inputs):
        if not adaptive:
            return forward(net, inputs, scope, depth, q), [""] * len(batch)
        taps = []
        out, used, forced = forward(net, inputs, scope, depth, q, "adaptive", taps=taps)
        path = trace(taps, len(batch))
        require(
            [len(p) for p in path] == used.tolist()
            and [p[-1].isupper() for p in path] == forced.tolist(),
            "Unreconciled stop",
        )
        return out, path

    inputs = x.clone()
    inputs[:, q + 1 :] = 0
    out, paths = predict(inputs)
    token = out[:, q].argmax(-1)
    inputs[:, q + 1] = token
    generated, again = predict(inputs)
    teacher, control = predict(x)
    require(
        paths == again == control
        and torch.equal(out[:, q], generated[:, q])
        and torch.equal(out[:, q], teacher[:, q]),
        "Future token changed prediction or halt",
    )
    teacher_logprobs = teacher[:, q : q + 2].double().log_softmax(-1)
    logp = teacher_logprobs.gather(-1, y[:, q : q + 2, None]).squeeze(-1)
    require(
        torch.isfinite(teacher_logprobs).all().item()
        and torch.isfinite(generated[:, q + 1]).all().item(),
        "Nonfinite scores",
    )
    return [
        dict(output=[letter, end], logp=lp, top=top, path=path)
        for letter, end, lp, top, path in zip(
            token.tolist(),
            generated[:, q + 1].argmax(-1).tolist(),
            logp.tolist(),
            teacher_logprobs[:, 0].amax(-1).exp().tolist(),
            paths,
            strict=True,
        )
    ]


def collect(net, cases, scope, t):
    require(t in (1, 3), "Unrecognized training depth")
    records = []
    for i in range(0, len(cases), BATCH):
        batch = cases[i : i + BATCH]
        predictions = {
            str(j): measure(net, batch, scope, j, False)
            for j in range(1, 6 if t > 1 else 2)
        }
        if t > 1:
            predictions["adaptive"] = measure(net, batch, scope, t, True)
        for j, (uid, (tokens, mask), hops) in enumerate(batch):
            q = mask.index(1) - 1
            table = tokens[9:15].decode()
            key = chr(tokens[q - 2])
            oracle = walk(table, key)
            expected = list(tokens[q + 1 : q + 3])
            require(
                len(oracle) == hops and ord(oracle[-1]) == expected[0],
                "Source target mismatch",
            )
            records.append(
                dict(
                    uid=uid,
                    table=table,
                    key=key,
                    oracle=oracle,
                    expected=expected,
                    observations={k: p[j] for k, p in predictions.items()},
                )
            )
    return records


def reconcile(rows, history):
    for mode, ref in history.items():
        k = {"one": "1", "max": "3", "adaptive": "adaptive"}[mode]
        hits = sorted(
            r["uid"] for r in rows if r["observations"][k]["output"] == r["expected"]
        )
        require(
            hits == ref["passed"] and len(hits) == ref["exact"],
            "Historical answers differ",
        )
        if mode == "adaptive":
            paths = [r["observations"][k]["path"] for r in rows]
            require(
                sum(p[-1].isupper() for p in paths) == ref["timeout"]
                and sum(len(p) for p in paths) == ref["passes"],
                "Historical stops differ",
            )


def observe(a, folder, hashes):
    net, c, hist, h = open_snapshot(a, folder, hashes)
    n = h["round"]
    out = dict(
        config=c,
        round=n,
        checkpoint=h["sha"],
        candidate=hist[-1]["training"]["candidate_sha256"],
    )
    for split, index in (("fixed", 0), ("new", n - 1)):
        gate(a)
        cases = encoded(split, index)
        require(
            digest([k for k, _, _ in cases])
            == (c["fixed"] if split == "fixed" else hist[-1]["fresh_digest"]),
            "Panel changed",
        )
        rows = collect(net, cases, c["scope"], c["T"])
        reconcile(rows, hist[-1][split])
        out[split] = rows
    print(c["seed"], c["arm"], n, "reconciled", flush=True)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("pin")
    p.add_argument("output", type=Path)
    p.add_argument("--reserved-until", type=int, required=True)
    a = p.parse_args()
    os.umask(0o077)
    a.out = a.output.parent
    require(
        not a.output.exists() and not a.output.is_symlink(),
        "New private destination required",
    )
    torch.cuda.set_per_process_memory_fraction(0.55)
    torch.use_deterministic_algorithms(True)
    gate(a)
    start = time.monotonic()
    hashes = verify(a.root, a.pin)
    runs = [observe(a, d, hashes) for d in sorted(a.root.iterdir()) if d.is_dir()]
    require(
        len(runs) == 3 and hashes == verify(a.root, a.pin),
        "Incomplete or changing archive",
    )
    atomic(a.output, dict(schema=SCHEMA, manifest=a.pin, runs=runs))
    a.output.chmod(0o400)
    print(
        "seconds",
        round(time.monotonic() - start, 3),
        "peak_bytes",
        torch.cuda.max_memory_allocated(),
        flush=True,
    )


if __name__ == "__main__":
    main()
