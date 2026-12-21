"""Matched one-digit query changes and independent value swaps on the same table."""

import json
import sys
from collections import Counter
from itertools import groupby
from pathlib import Path

import torch

from .needle_move import (
    file_sha256,
    identity,
    load_checkpoint,
    materialize,
    memory,
    new_model,
    one,
    require,
    text,
    verify,
)


def tables():
    rows = (r for r in memory(512, 32, "needle-query-v1") if r["position"] == "early")
    for _, pair in groupby(rows, key=lambda r: r["pair"]):
        a, b = pair
        cases = []
        for row in (a, b):
            prompt, answer = map(text, row["items"])
            body, question = prompt.rsplit("\n", 1)
            key = question.split()[1][:-1]
            lines = body.split("\n")[1:-1]
            require(any(line == key + "=" + answer for line in lines), "Wrong target")
            (near,) = [
                line
                for line in lines
                if sum(x != y for x, y in zip(key, line[:9], strict=True)) == 1
            ]
            other, value = near.split("=", 1)
            if answer[0] == value[0]:
                break
            changed = body + "\n" + question.replace(key, other)
            cases.extend([verify(row), verify(one("needle", changed, value))])
        if len(cases) != 4:
            continue
        answers = [ids[mask.index(1) : -1] for ids, mask in cases]
        require(
            answers[0] == answers[3]
            and answers[1] == answers[2]
            and answers[0][0] != answers[1][0],
            "Invalid swap",
        )
        yield cases


@torch.no_grad()
def measure(net):
    c = Counter()
    for batch in tables():
        x, y = materialize(batch, "cpu")
        j = batch[0][1].index(1) - 1
        logits = net(x)
        require(torch.isfinite(logits).all(), "Invalid scores")
        if not c["tables"]:
            torch.testing.assert_close(
                logits[:, j], net(x[:, : j + 1])[:, -1], atol=1e-4, rtol=1e-4
            )
        pred = logits.argmax(-1)
        first = pred[:, j]
        hit = first == y[:, j]
        prefix = ((pred == y) | (y == -100)).int().cumprod(1)
        c["tables"] += 1
        c["first"] += int(hit.sum())
        c["distractor"] += int((first == y[[1, 0, 3, 2], j]).sum())
        for n in [2, 4, 8, 16]:
            c[f"prefix{n}"] += int(prefix[:, j + n - 1].sum())
        c["exact"] += int(prefix[:, -1].sum())
        for label, pairs in [("query", [(0, 1), (2, 3)]), ("swap", [(0, 2), (1, 3)])]:
            for u, v in pairs:
                c[label + "_changed"] += int(first[u] != first[v])
                c[label + "_correct"] += int(hit[u] and hit[v])
    return dict(c)


if __name__ == "__main__":
    torch.set_num_threads(1)
    root = Path(sys.argv[1])
    end = int(sys.argv[2])
    for row in json.loads(Path(f"docs/residual/dense{end}/sources.json").read_bytes()):
        p = root / f"dense-{row['seed']}-{end}-v1" / "slot0.pt"
        require(file_sha256(p) == row["checkpoint"], "Wrong checkpoint")
        net = new_model(0)
        net.load_state_dict(load_checkpoint(p)["weights"])
        net.eval()
        require(identity(net) == row["candidate"], "Identity mismatch")
        print(json.dumps(dict(end=end, seed=row["seed"], **measure(net))), flush=True)
