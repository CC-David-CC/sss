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


def replay_inputs(group, chosen):
    """Retain each question, substituting only the possible completion suffix."""
    replay = []
    for (data, mask), k in zip(group, chosen, strict=True):
        if k == -1:
            replay.append((data, mask))
            continue
        target, m = group[k]
        start = mask.index(1)
        if m != mask or not all(mask[start:]) or not 0 <= k < 6:
            raise ValueError("Unaligned row target")
        replay.append((data[:start] + target[start:], mask))
    return replay


@torch.no_grad()
def copies(net, group, chosen, first_logits, exact):
    """With distinct initials only one row could match a greedy continuation."""
    x, y = materialize(replay_inputs(group, chosen), "cpu")
    out = repeated(net, x, 1, 1)
    if not torch.isfinite(out).all():
        raise ValueError("Invalid alternative prediction")
    j = group[0][1].index(1) - 1
    torch.testing.assert_close(first_logits, out[:, j], atol=1e-4, rtol=1e-4)
    if not torch.equal(first_logits.argmax(1), out[:, j].argmax(1)):
        raise ValueError("Answer substitution altered the initial")
    full = ((out.argmax(-1) == y) | (y == -100)).all(1).tolist()
    result = [k if ok else -1 for k, ok in zip(chosen, full, strict=True)]
    if [k == i for i, k in enumerate(result)] != exact.tolist():
        raise ValueError("Wrong-row score disagrees with the original check")
    return result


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
        chosen = responses(p.argmax(1).tolist(), truth.tolist(), offset)
        matched = copies(net, group, chosen, out[:, j], exact)
        records.append(
            dict(
                index=index,
                width=width,
                offset=offset,
                panel=panel,
                chosen=chosen,
                copied=matched,
                **counts,
            )
        )
    return records


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--seed", type=int, required=True, choices=PARENTS)
    p.add_argument("--query-position", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    args.output.mkdir(mode=0o700, exist_ok=False)
    if args.query_position:
        from .ascii_query_position import measure_position
    for n, pins in (
        ((512, LATE),) if args.query_position else ((512, LATE), (256, PARENTS))
    ):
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
        rows = measure_position(net) if args.query_position else measure(net)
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
