"""Replay fixed scratch checkpoints, exporting only grouped outcomes."""

import argparse
from pathlib import Path
import stat
import torch
from sss.records import digest, file_sha256
from sss.suites.ascii_school.residual_report import read, require, HASH
from sss.suites.ascii_school.pointer_steps import (
    STEPS,
    BATCH,
    STATES,
    VERSION,
    encoded,
    walk,
)
from sss.suites.ascii_school.pointer_scoring import signed, audit
from sss.suites.ascii_school.pointer_transfer import challenge, compare
from .ascii_pointer_steps import forward
from .ascii_pointer_train import ARMS, gate
from .ascii_head_screen import atomic
from .ascii_school_cuda import materialize, identity, load_checkpoint
from .ascii_recurrent import new_model


def sealed(path, pin):
    require(
        path.absolute() == path.resolve()
        and stat.S_ISREG(path.stat().st_mode)
        and not path.stat().st_mode & 0o222
        and path.stat().st_nlink == 1,
        "Need sealed files",
    )
    require(HASH.fullmatch(pin) and file_sha256(path) == pin, "Archive changed")


def verify(root, pin):
    manifest = root / "manifest.sha256"
    sealed(manifest, pin)
    hashes = {}
    for line in manifest.read_text().splitlines():
        sha, name = line.split("  ")
        require(
            name not in hashes
            and not Path(name).is_absolute()
            and ".." not in Path(name).parts,
            "Invalid archive entry",
        )
        sealed(root / name, sha)
        hashes[name] = sha
    require(
        set(hashes)
        == {
            str(p.relative_to(root))
            for p in root.rglob("*")
            if p.is_file() and p != manifest
        },
        "Incomplete archive",
    )
    return hashes


def summary(rec):
    def summarize(r):
        return dict(
            {k: v for k, v in r.items() if k != "passed"},
            net_points=signed(r["exact"], r["total"]),
        )

    return dict(
        round=rec["round"],
        tokens=rec["tokens"],
        train_seconds=rec["train_seconds"],
        training=rec["training"],
        rss_kib=rec["rss_kib"],
        evaluation_peak=rec["evaluation_peak"],
        decode_tps=rec["decode_tps"],
        through_evaluation=rec["through_evaluation"],
        labels=rec["labels"],
        fresh_digest=rec["fresh_digest"],
        school={k: v for k, v in rec["school"].items() if k != "passed"},
        **{s: {k: summarize(v) for k, v in rec[s].items()} for s in ("fixed", "new")},
    )


def trace(taps, n):
    paths = [""] * n
    active = list(range(n))
    for tap in taps:
        for j, v in zip(active, tap.argmax(-1).tolist(), strict=True):
            paths[j] += STATES[v]
        active = [j for j in active if not paths[j][-1].islower()]
    return paths


@torch.no_grad()
def observations(net, scope, t, learned, cases):
    rows = []
    for i in range(0, len(cases), BATCH):
        group = cases[i : i + BATCH]
        x, y = materialize([pair for _, pair, _ in group], "cuda")
        q = group[0][1][1].index(1) - 1
        if learned:
            taps = []
            logits, used, forced = forward(net, x, scope, t, q, "adaptive", taps=taps)
            paths = trace(taps, len(group))
            require(
                [len(p) for p in paths] == used.tolist()
                and [p[-1].isupper() for p in paths] == forced.tolist(),
                "Halt replay",
            )
        else:
            logits = forward(net, x, scope, t, q)
            paths = [""] * len(group)
        chosen = logits.argmax(-1)
        items = zip(
            group,
            paths,
            ((chosen == y) | (y == -100)).all(1).tolist(),
            chosen[:, q].tolist(),
            strict=True,
        )
        for (uid, (tokens, _), hops), path, ok, first in items:
            table = tokens[9:15].decode("ascii")
            key = chr(tokens[q - 2])
            oracle = walk(table, key)
            require(
                len(oracle) == hops and ord(oracle[-1]) == tokens[q + 1],
                "Source oracle",
            )
            rows.append(
                dict(
                    uid=uid,
                    table=table,
                    key=key,
                    oracle=oracle,
                    path=path,
                    passes=len(path),
                    initial=first,
                    target=ord(oracle[-1]),
                    exact=ok,
                )
            )
    return rows


def examine(net, scope, t, learned, cases, record):
    rows = observations(net, scope, t, learned, cases)
    require(
        sorted(r["uid"] for r in rows if r["exact"]) == record["passed"],
        "Replay disagrees with exact IDs",
    )
    result = audit(rows, learned)
    if learned:
        require(result["exact_time"] == record["on_time"], "Halt mismatch")
    return result


def open_snapshot(a, root, hashes):
    gate(a)
    h = read(root / "head.json")
    config = read(root / "config.json")
    arm = config["arm"]
    scope, t, learned = ARMS[arm]
    n = h["round"]
    require(
        config["study"] == VERSION
        and (scope, t, learned) == (config["scope"], config["T"], config["learned"])
        and type(n) is int
        and 1 <= n <= 30,
        "Configuration mismatch",
    )
    f = root / f"slot{n % 2}.pt"
    require(hashes[str(f.relative_to(root.parent))] == h["sha"], "Wrong slot")
    state = load_checkpoint(f)
    hist = [read(root / f"trial-{i}/evaluation.json") for i in range(1, n + 1)]
    require(
        state["meta"]
        == dict(config=config, round=n, step=n * STEPS, history=digest(hist))
        and h["meta"] == digest(state["meta"]),
        "History changed",
    )
    net = new_model(config["seed"])
    net.load_state_dict(state["net"])
    require(
        identity(net) == hist[-1]["training"]["candidate_sha256"], "Weight mismatch"
    )
    net.cuda().eval()
    return net, config, hist, h


def replay(a, root, hashes):
    net, config, hist, h = open_snapshot(a, root, hashes)
    arm = config["arm"]
    scope, t, learned = ARMS[arm]
    n = h["round"]
    mode = "adaptive" if learned else "max" if t > 1 else "one"
    out = dict(
        config=config, round=n, checkpoint=h["sha"], history=[summary(r) for r in hist]
    )
    for s, index in [("fixed", 0), ("new", n - 1)]:
        cases = encoded(s, index)
        require(
            digest([k for k, _, _ in cases])
            == (config["fixed"] if s == "fixed" else hist[-1]["fresh_digest"]),
            "Panel mismatch",
        )
        out[s] = examine(net, scope, t, learned, cases, hist[-1][s][mode])
    if a.transfer:
        out["transfer"] = {}
        for length in (4, 5):
            cases = challenge(length)
            leaf = {"panel": digest([uid for uid, _, _ in cases])}
            for budget in (3, 5) if learned else (1,):
                leaf[str(budget)] = compare(
                    observations(net, scope, budget, learned, cases), learned
                )
            out["transfer"][str(length)] = leaf
    print(arm, n, out["new"], flush=True)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("pin")
    p.add_argument("output", type=Path)
    p.add_argument("--reserved-until", type=int, required=True)
    p.add_argument("--transfer", action="store_true")
    a = p.parse_args()
    require(not a.output.exists(), "New destination required")
    a.out = a.output.parent
    torch.cuda.set_per_process_memory_fraction(0.55)
    torch.use_deterministic_algorithms(True)
    gate(a)
    hashes = verify(a.root, a.pin)
    runs = [replay(a, r, hashes) for r in sorted(a.root.iterdir()) if r.is_dir()]
    require(runs and hashes == verify(a.root, a.pin), "Changing source")
    atomic(a.output, dict(manifest=a.pin, runs=runs))


if __name__ == "__main__":
    main()
