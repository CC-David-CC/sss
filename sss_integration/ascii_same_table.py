"""Paired development-bank replay on sealed copies, without a tool executor."""

import argparse
import itertools
import json
import tempfile
import time
from pathlib import Path

import torch
from sss.records import digest
from sss.suites.ascii_school.retrieval import key_swaps

from .ascii_recurrent import budget, new_model, repeated
from .ascii_residual_fixture import immutable_copy
from .ascii_school_cuda import identity, materialize

PINS = {
    "4201-32": "99824cecce4e94181de6f5544e8880c5c09866fb7a8e1da09bc11cfd02570f23",
    "4202-32": "ab05b073434190eab02a47f0802ae7d23977b312283e9fabc1abff0500b45568",
    "4201-128": "e9c762c4dbb70e8ad1a70d3b99c1650e097a68e675d5d1d120774ba375f6b238",
    "4202-128": "53eddb7c5af88657a63f1a54d5be251e25bd5e826f233adc01ffa5bd1921469a",
    "4203-128": "9d56ce86c89fbd54c92cca126a6eece426e2f9a15f7f00a2be3e8dabab470bd6",
}


def oracle(group):
    """Re-read keys and values independently from the generated ASCII table."""
    queries = []
    tables = set()
    initials = set()
    for data, mask in group:
        offset = mask.index(1)
        body = data[:offset].split(b"Read the value next to ")[-1]
        query, lines = body.split(b". Give it exactly.\n")
        table = lines[:-2]
        pairs = dict(x.split(b"=", 1) for x in table.splitlines())
        if (
            len(pairs) != 6
            or query not in pairs
            or pairs[query] != data[offset:-1]
            or len(pairs[query]) != 6
        ):
            raise ValueError("Invalid table or expected value")
        queries.append(query)
        tables.add(table)
        initials.add(data[offset])
    if (
        len(queries) != 6
        or len(set(queries)) != 6
        or len(tables) != 1
        or len(initials) != 6
    ):
        raise ValueError(
            "Need all six distinct keys and initial characters from one table"
        )
    return digest([q.hex() for q in queries] + [tables.pop().hex()])


def metrics(probabilities, truth, exact):
    if (
        probabilities.shape != (6, 128)
        or truth.shape != (6,)
        or len(set(truth.tolist())) != 6
        or exact.shape != (6,)
    ):
        raise ValueError("Expected six distinct supervised rows")
    if (
        not torch.isfinite(probabilities).all()
        or (probabilities < 0).any()
        or not torch.allclose(
            probabilities.sum(1), torch.ones(6, dtype=probabilities.dtype)
        )
    ):
        raise ValueError("Invalid probabilities")
    selected = probabilities[:, truth]
    n = len(truth)
    pred = probabilities.argmax(1)
    if (exact & (pred != truth)).any():
        raise ValueError("Inconsistent exact answer")
    diagonal = selected.diagonal().mean()
    shifted = diagonal - (selected.sum() - selected.trace()) / (n * (n - 1))
    return {
        "distinct": len(set(pred.tolist())),
        "first": int((pred == truth).sum()),
        "exact": int(exact.sum()),
        "changed": sum(
            int(a != b) for a, b in itertools.combinations(pred.tolist(), 2)
        ),
        "correct_p": float(diagonal),
        "shift": float(shifted),
    }


@torch.no_grad()
def screen(net, count=48):
    rows = []
    table = []
    for (index, tool, position), pair in key_swaps(count):
        table.append(pair)
        if position != 5:
            continue
        key = oracle(table)
        x, y = materialize(table, "cpu")
        z = repeated(net, x, 1, 1)
        if not torch.isfinite(z).all():
            raise ValueError("Invalid model output")
        exact = ((z.argmax(-1) == y) | (y == -100)).all(1)
        i = torch.arange(6)
        j = torch.tensor([mask.index(1) - 1 for _, mask in table])
        truth = y[i, j]
        # No supervised suffix is present when computing the first-token check.
        if len(set(j.tolist())) != 1:
            raise ValueError("Unexpected query length")
        prefix = repeated(net, x[:, : int(j[0]) + 1], 1, 1)[:, -1]
        torch.testing.assert_close(prefix, z[i, j], rtol=1e-4, atol=1e-4)
        if not torch.equal(prefix.argmax(1), z[i, j].argmax(1)):
            raise ValueError("First prediction depends on suffix")
        rows.append(
            dict(
                index=index,
                tool=tool,
                table=key,
                **metrics(prefix.double().softmax(-1), truth, exact),
            )
        )
        table = []
    if len(rows) != 2 * count or any(
        a["table"] != b["table"] for a, b in zip(rows[::2], rows[1::2], strict=True)
    ):
        raise ValueError("Inconsistent schema variants")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    args.output.mkdir(mode=0o700, exist_ok=False)
    for name, expected in PINS.items():
        budget()
        start = time.monotonic()
        seed, n = map(int, name.split("-"))
        net = new_model(seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        with tempfile.TemporaryDirectory() as tmp:
            packet = immutable_copy(
                args.root / name / "parent.pt", Path(tmp) / "copy.pt", expected
            )
            meta = packet["meta"]
            net.load_state_dict(packet["weights"])
            del packet
        candidate = identity(net)
        if (
            meta["round"] != n
            or meta["step"] != 64 * n
            or candidate != meta["candidate"]["candidate_sha256"]
        ):
            raise ValueError("Wrong candidate")
        observations = screen(net)
        if identity(net) != candidate:
            raise ValueError("Unexpected mutation")
        result = {
            "seed": seed,
            "round": n,
            "checkpoint": expected,
            "candidate": candidate,
            "rows": observations,
            "seconds": time.monotonic() - start,
        }
        out = args.output / (name + ".json")
        tmp = out.with_suffix(".partial")
        with tmp.open("x") as f:
            f.write(json.dumps(result, allow_nan=False) + "\n")
        tmp.rename(out)
        print(name, digest(result), result["seconds"], flush=True)

    from sss.suites.ascii_school.lookup_replay import aggregate

    result = aggregate(args.output, PINS)
    with (args.output / "aggregate.json").open("x") as f:
        f.write(json.dumps(result, allow_nan=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
