"""Score exact retrieval and first-token confusion without any tool dispatch."""

import argparse
from pathlib import Path
from collections import Counter, defaultdict
import json
import torch
from sss.suites.ascii_school.retrieval import panel, key_swaps
from sss.suites.ascii_school.chat import CALL
from sss_integration.ascii_school_cuda import (
    batches,
    identity,
    load_checkpoint,
    make_net,
    materialize,
)


@torch.no_grad()
def measure(net):
    rows = list(panel())
    totals = defaultdict(Counter)
    net.eval()
    for batch in batches([(i, row[1]) for i, row in enumerate(rows)], 2048):
        x, y = materialize([v for i, v in batch], "cuda")
        with torch.autocast("cuda", dtype=torch.bfloat16):
            guess = net(x).argmax(-1).cpu().tolist()
        for (i, (data, mask)), out in zip(batch, guess, strict=True):
            group, _, others = rows[i]
            target = data[mask.index(1) :]
            response = out[mask.index(1) - 1 : len(data) - 1]
            c = totals[group]
            c.update(
                total=1,
                first=int(response[0] == target[0]),
                wrong_row=int(response[0] in others),
                call=int(response[0] == CALL),
                value=int(response[:-1] == list(target[:-1])),
                exact=int(response == list(target)),
            )
    return [
        dict(rows=k[0], width=k[1], tool=k[2], position=k[3], **v)
        for k, v in sorted(totals.items())
    ]


@torch.no_grad()
def swaps(net):
    groups = defaultdict(dict)
    net.eval()
    for batch in batches(list(key_swaps()), 2048):
        x, y = materialize([v for i, v in batch], "cuda")
        with torch.autocast("cuda", dtype=torch.bfloat16):
            guess = net(x).argmax(-1).cpu().tolist()
        for ((index, tool, pos), (data, mask)), out in zip(batch, guess, strict=True):
            j = mask.index(1)
            groups[index, tool][pos] = (out[j - 1], data[j])
    results = {False: Counter(), True: Counter()}
    for (_, tool), group in groups.items():
        if len(group) != 6:
            raise ValueError("Incomplete swaps")
        hits = sum(x == y for x, y in group.values())
        n = len(set(x for x, y in group.values()))
        results[tool].update(
            tables=1, constant=int(n == 1), first=hits, all_six=int(hits == 6)
        )
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("checkpoints", nargs="+", type=Path)
    args = p.parse_args()
    torch.cuda.set_per_process_memory_fraction(0.08)
    torch.use_deterministic_algorithms(True)
    net = make_net("small")
    for path in args.checkpoints:
        state = load_checkpoint(path)
        net.load_state_dict(state["weights"])
        sha = identity(net)
        if state["meta"]["candidate"]["candidate_sha256"] != sha:
            raise ValueError("Mismatched weights")
        print(
            json.dumps(
                dict(
                    candidate=sha,
                    round=state["meta"]["round"],
                    scores=measure(net),
                    swaps=swaps(net),
                )
            ),
            flush=True,
        )
