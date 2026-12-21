"""Balanced single-edit diagnostic. Only prompt prefixes enter greedy decoding."""

import csv
import gzip
import json
import sys
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.exercises import SYMBOLS, one, rand, word
from sss.suites.ascii_school.residual_report import read, require
from sss.suites.ascii_school.school import verify
from tools.residual.stage_pairs import SEEDS


def panel(excluded):
    seen = set(excluded)
    rng = rand("equality-quartet-v1")
    for length in (3, 7, 11):
        for pos in (0, length // 2, length - 1):
            for index in range(16):
                a = word(rng, length, SYMBOLS)
                b = a[:pos] + rng.choice(SYMBOLS.replace(a[pos], "")) + a[pos + 1 :]
                group = []
                for x, y in ((a, a), (a, b), (b, a), (b, b)):
                    row = one(
                        "equal",
                        f"Are these lines the same? Say yes or no.\n{x}\n{y}",
                        "yes" if x == y else "no",
                    )
                    require(row["id"] not in seen, "Prompt collision")
                    seen.add(row["id"])
                    group.append(row)
                yield length, pos, index, group


def classify(pred):
    require(
        len(pred) == 4 and set(pred) <= {"yes", "no", "other"}, "Invalid predictions"
    )
    a, b, c, d = pred
    return {
        "equal": int(a == "yes") + int(d == "yes"),
        "unequal": int(b == "no") + int(c == "no"),
        "yes": pred.count("yes"),
        "no": pred.count("no"),
        "other": pred.count("other"),
        "constant": int(len(set(pred)) == 1 and a != "other"),
        "perfect": int(list(pred) == ["yes", "no", "no", "yes"]),
        "correct_pairs": int(a == "yes" and b == "no") + int(d == "yes" and c == "no"),
        "reversed_pairs": int(a == "no" and b == "yes") + int(d == "no" and c == "yes"),
    }


def decode(net, rows):
    import torch

    from sss.suites.ascii_school.chat import spans

    prompts = []
    targets = {}
    for r in rows:
        ids, mask = verify(r)
        ((start, target),) = spans(ids, mask)
        prompts.append(list(ids[:start]))
        label = r["items"][-1]["content"][0]["text"]
        require(
            list(target) == targets.setdefault(label, list(target)),
            "Changed answer encoding",
        )
    require(
        set(targets) == {"yes", "no"} and targets["yes"][0] != targets["no"][0],
        "Unexpected encoding",
    )
    x = torch.tensor(prompts, dtype=torch.long)
    prefix = x.shape[1]
    with torch.no_grad():
        for _ in range(max(map(len, targets.values()))):
            z = net(x)[:, -1]
            require(torch.isfinite(z).all(), "Nonfinite logits")
            x = torch.cat((x, z.argmax(-1, keepdim=True)), dim=1)
    return [
        next((label for label, t in targets.items() if output[: len(t)] == t), "other")
        for output in x[:, prefix:].tolist()
    ]


def batched(net, groups, size, decoder=decode):
    require(type(size) is int and size in (1, 2, 4, 8, 16), "Invalid batch size")
    for start in range(0, len(groups), size):
        batch = groups[start : start + size]
        require(
            len({g[0] for g in batch}) == 1 and all(len(g[3]) == 4 for g in batch),
            "Unaligned batch",
        )
        result = decoder(net, [row for g in batch for row in g[3]])
        require(len(result) == 4 * len(batch), "Missing predictions")
        for i, (length, pos, index, _) in enumerate(batch):
            yield length, pos, index, result[4 * i : 4 * i + 4]


def run(bank, archive, end, batch=1):
    import torch

    from tools.residual.needle_move import identity, load_checkpoint, new_model

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    path = bank / "manifest.json"
    require(
        file_sha256(path)
        == "11640f0e2a20f4aaa7096d9aae7b1df73db49c4d618fab740121fcf23cadcef7",
        "Wrong bank",
    )
    excluded = set()
    for split in ("practice", "validation"):
        p = bank / f"{split}.jsonl.gz"
        require(file_sha256(p) == read(path)["sha256"][split], "Wrong split")
        with gzip.open(p) as f:
            excluded.update(r["id"] for r in map(json.loads, f))
    groups = list(panel(excluded))
    pins = read(Path(f"docs/residual/dense{end}/sources.json"))
    require([p["seed"] for p in pins] == list(SEEDS), "Missing seed")
    for pin in pins:
        seed = pin["seed"]
        path = archive / f"dense-{seed}-{end}-v1" / "slot0.pt"
        require(file_sha256(path) == pin["checkpoint"], "Wrong checkpoint")
        net = new_model(seed).eval().requires_grad_(False)
        net.eval_dtype = torch.float32
        net.load_state_dict(load_checkpoint(path)["weights"])
        require(identity(net) == pin["candidate"], "Wrong weights")
        for length, pos, index, predictions in batched(net, groups, batch):
            yield dict(
                seed=seed,
                end=end,
                length=length,
                offset=pos,
                index=index,
                **classify(predictions),
            )


if __name__ == "__main__":
    bank, archive, end, *options = sys.argv[1:]
    require(len(options) <= 1, "Unexpected arguments")
    results = list(
        run(Path(bank), Path(archive), int(end), int(options[0]) if options else 1)
    )
    writer = csv.DictWriter(
        sys.stdout, fieldnames=list(results[0]), lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(results)
