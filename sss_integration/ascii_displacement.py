"""Post-training CPU measurements on a strictly pinned development panel."""

import argparse
import tempfile
import time
from pathlib import Path

import torch

from sss.records import canonical, digest
from sss.suites.ascii_school.displacement import LATE, PARENTS, responses, tables
from sss.suites.ascii_school.lookup_replay import verify_measurement

from .ascii_recurrent import budget, new_model, repeated
from .ascii_residual_fixture import immutable_copy
from .ascii_same_table import metrics, oracle
from .ascii_school_cuda import identity, materialize


@torch.no_grad()
def measure(net, count=48):
    records = []
    for index, width, offset, group in tables(count):
        if index % 8 == 0 and width == 6 and offset == 0:
            budget()
        panel = oracle(group, width, offset)
        x, y = materialize(group, "cpu")
        out = repeated(net, x, 1, 1)
        if not torch.isfinite(out).all():
            raise ValueError("Nonfinite logits")
        j = group[0][1].index(1) - 1
        if index % 8 == 0:
            causal = repeated(net, x[:, : j + 1], 1, 1)[:, -1]
            torch.testing.assert_close(causal, out[:, j], rtol=1e-4, atol=1e-4)
            if not torch.equal(causal.argmax(1), out[:, j].argmax(1)):
                raise ValueError("Unstable prefix")
        exact = ((out.argmax(-1) == y) | (y == -100)).all(1)
        truth = y[:, j]
        p = out[:, j].double().softmax(-1)
        counts = metrics(p, truth, exact)
        verify_measurement(counts)
        records.append(
            dict(
                index=index,
                width=width,
                offset=offset,
                panel=panel,
                chosen=responses(p.argmax(1).tolist(), truth.tolist(), offset),
                **counts,
            )
        )
    return records


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--seed", type=int, required=True, choices=PARENTS)
    args = p.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    args.output.mkdir(mode=0o700, exist_ok=False)
    for n, pins in ((512, LATE), (256, PARENTS)):
        budget()
        start = time.monotonic()
        name = f"{args.seed}-{n}"
        net = new_model(args.seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        with tempfile.TemporaryDirectory() as tmp:
            state = immutable_copy(
                args.root / name / "parent.pt", Path(tmp) / "copy.pt", pins[args.seed]
            )
            meta = state["meta"]
            net.load_state_dict(state["weights"])
            del state
        candidate = identity(net)
        if (
            meta["round"] != n
            or meta["step"] != 64 * n
            or candidate != meta["candidate"]["candidate_sha256"]
        ):
            raise ValueError("Wrong model at observation boundary")
        rows = measure(net)
        if identity(net) != candidate:
            raise ValueError("Model changed")
        result = {
            "seed": args.seed,
            "round": n,
            "checkpoint": pins[args.seed],
            "candidate": candidate,
            "rows": rows,
            "seconds": time.monotonic() - start,
        }
        path = args.output / (name + ".partial")
        with path.open("xb") as f:
            f.write(canonical(result))
        path.rename(path.with_suffix(".json"))
        print(name, digest(result), result["seconds"], flush=True)


if __name__ == "__main__":
    main()
