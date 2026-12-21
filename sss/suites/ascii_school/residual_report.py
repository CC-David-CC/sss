"""Read immutable fixture commits. Never use scores from an incomplete attempt."""

import json
import math
import re
from statistics import mean

from sss.records import digest, file_sha256

from .residual import ARMS, RATE, SEEDS, VERSION, layout, validate_plan
from .stability import summarize

HORIZON = 4
HASH = re.compile("[a-f0-9]{64}")


def read(p):
    if p.is_symlink():
        raise ValueError("Untrusted artifact link")
    return json.loads(p.read_bytes())


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def checked_panel(panel, n):
    require(
        set(panel) == {"items", "passed", "total", "loss", "exact"},
        "Unexpected split fields",
    )
    require(
        len(panel["items"]) == n == panel["total"]
        and len(set(panel["passed"])) == len(panel["passed"]) == panel["exact"]
        and set(panel["passed"]) <= set(panel["items"]),
        "Invalid item coverage",
    )
    require(
        all(
            HASH.fullmatch(k) and s in ("equal", "count")
            for k, s in panel["items"].items()
        ),
        "Unrecognized fixture item",
    )
    require(math.isfinite(panel["loss"]) and panel["loss"] >= 0, "Invalid loss")


def check_scores(scores):
    require(
        set(scores) == {"fresh", "frozen", "familiar"}, "Unexpected evaluation split"
    )
    for name, n in (("fresh", 16), ("familiar", 16), ("frozen", 24)):
        checked_panel(scores[name], n)
    require(
        len(set().union(*(p["items"] for p in scores.values()))) == 56, "Panel overlap"
    )


def check_config(c):
    require(
        set(c)
        == {
            "arm",
            "bank",
            "batch",
            "code",
            "compute",
            "converted",
            "data",
            "dense",
            "device",
            "horizon",
            "lr",
            "mapping",
            "model",
            "observer",
            "optimizer",
            "parameters",
            "parent",
            "parent_step",
            "residual",
            "rounding_seed",
            "schedule",
            "seed",
            "shape",
            "stage",
            "steps",
            "study",
            "torch",
            "version",
        },
        "Unknown config fields",
    )
    require(
        c["arm"] in ARMS
        and c["residual"] == ARMS[c["arm"]]
        and c["seed"] in SEEDS
        and c["rounding_seed"] == c["seed"] + 100000,
        "Invalid intervention",
    )
    require(
        c["horizon"] == HORIZON
        and c["steps"] == 4
        and c["lr"] == RATE
        and c["batch"] == 8
        and c["parent_step"] == 96,
        "Wrong budget or schedule",
    )
    require(
        c["version"] == VERSION
        and c["shape"] == [1, 32, 64, 1, 1, 2, 1]
        and c["parameters"] == 13408
        and c["observer"] == 1,
        "Incompatible fixture",
    )
    require(
        c["study"] == "residual"
        and c["device"] == "CPU"
        and c["model"] == "Tiny ASCII"
        and c["stage"] == "synthetic continuation"
        and c["data"] == "residual-fixture"
        and c["schedule"] == "quarter"
        and c["optimizer"] == "fused AdamW"
        and c["compute"] == "FP32 train, BF16 score",
        "Incompatible cohort",
    )
    require(
        re.fullmatch("[0-9a-f]{40}", c["code"])
        and all(HASH.fullmatch(c[k]) for k in ("parent", "converted", "bank"))
        and re.fullmatch(r"[0-9A-Za-z.+-]+", c["torch"]),
        "Invalid provenance",
    )
    require(
        c["dense"] == ["layers.0.p.weight", "layers.0.post.weight", "final.weight"]
        and c["mapping"]
        == {
            "embed.weight": [128, 32],
            "layers.0.qkv.weight": [64, 32],
            "layers.0.o.weight": [32, 32],
            "layers.0.up.weight": [128, 32],
            "layers.0.down.weight": [32, 64],
        },
        "Wrong tensor layout",
    )


def validate_trace(trace, c, i):
    expected = {
        (k, c["parent_step"] + (i - 1) * 4 + j)
        for k in c["mapping"]
        for j in range(1, 5)
    }
    for t in trace:
        k = t["layer"]
        pair = k, t["step"]
        require(pair in expected and not t["skipped"], "Unexpected or duplicate update")
        expected.remove(pair)
        n = math.prod(c["mapping"][k])
        require(
            n == t["weights"]
            and 0 <= t["unchanged"] <= n
            and 0 <= t["changed_codes"] <= n
            and 0 <= t["changed_scales"] <= n // 32,
            "Invalid update coverage",
        )
        g = t["group"]
        keys = [
            "w",
            "d",
            "previous",
            "target",
            "next",
            "move",
            "carry",
            "lost",
            "roundoff",
        ]
        require(
            set(g) == set(keys + ["scale_before", "scale_after"])
            and all(len(g[key]) == 32 for key in keys),
            "Incomplete group",
        )
        for w, d, old, target, new, move, carry, lost, rnd in zip(
            *(g[key] for key in keys), strict=True
        ):
            require(
                abs(new + carry - (w + d + old - lost + rnd)) < 1e-11
                and abs(new - w - move) < 1e-11
                and abs(rnd) < 1e-6
                and abs(target - (w + d + old)) < 1e-6,
                "Correction conservation failed",
            )
    require(not expected, "Missing update")


def inspect(path):
    start = read(path / "run.json")
    c = start["config"]
    check_config(c)
    rid = digest(c)
    require(start["id"] == rid, "Configuration digest mismatch")
    require(file_sha256(path / "parent.pt") == c["parent"], "Wrong parent")
    check_scores(start["original"])
    check_scores(start["conversion"])
    fixed = start["conversion"]
    for k in fixed:
        require(
            fixed[k]["items"] == start["original"][k]["items"],
            "Conversion panel changed",
        )
    before = set(fixed["frozen"]["passed"])
    history = []
    seen = set().union(*(v["items"] for v in fixed.values()))
    records = []
    previous = digest(start)
    matching = []
    complete = (path / "complete.json").is_file()
    for i in range(1, HORIZON + 1):
        d = path / f"r{i:06d}"
        if not (d / "commit.json").is_file() and not complete:
            break
        require(not d.is_symlink(), "Untrusted round link")
        seal = read(d / "commit.json")
        require(
            set(seal)
            == {"state.pt", "state.sha256", "assessment.json", "training.json"}
            and all(
                not (d / k).is_symlink() and file_sha256(d / k) == v
                for k, v in seal.items()
            ),
            "Damaged round artifact",
        )
        a = read(d / "assessment.json")
        b = read(d / "training.json")
        require(
            read(d / "commit.json") == seal
            and a["checkpoint"] == seal["state.pt"]
            and (d / "state.sha256").read_text().split()
            == [a["checkpoint"], "state.pt"]
            and (d / "state.pt").stat().st_size == a["checkpoint_bytes"],
            "Changed checkpoint",
        )
        require(
            a["id"] == rid
            and a["previous"] == previous
            and a["step"] == 96 + 4 * i
            and a["round"] == i
            and b["steps"] == 4
            and b["examples"] == 32,
            "Wrong run or step boundary",
        )
        require(
            all(
                HASH.fullmatch(x)
                for x in [
                    a["coverage"],
                    a["state"],
                    b["selection"],
                    b["candidate_sha256"],
                ]
            ),
            "Bad receipt",
        )
        previous = digest(seal)
        scores = a["scores"]
        check_scores(scores)
        for k in ("frozen", "familiar"):
            require(scores[k]["items"] == fixed[k]["items"], "Repeated panel changed")
        require(
            not seen.intersection(scores["fresh"]["items"]), "Fresh questions reused"
        )
        seen.update(scores["fresh"]["items"])
        validate_trace(a["trace"], c, i)
        memory = a["storage"]
        alloc = layout(c["arm"], 13312)
        require(
            memory["carry_codes"] == alloc["payload"]
            and memory["carry_scales"] == alloc["scales"]
            and memory["weight_codes"] == 6656
            and memory["weight_scales"] == 1664,
            "Storage mismatch",
        )
        now = set(scores["frozen"]["passed"])
        history.append(now)
        matched = {
            "panels": {k: digest(v["items"]) for k, v in scores.items()},
            "mask_order": a["coverage"],
            "selection": b["selection"],
            "tokens": b["tokens"],
            "labels": b["labels"],
        }
        matching.append(matched)

        def total(name, trace=a["trace"]):
            return sum(t[name] for t in trace)

        def norm(name, trace=a["trace"]):
            return math.sqrt(sum(t[name] ** 2 for t in trace))

        rec = {
            "round": i,
            "step": a["step"],
            "frozen": len(now),
            "lost": len(before - now),
            "gained": len(now - before),
            "retained": len(now & before),
            "always": len(set.intersection(*history)),
            "fresh": scores["fresh"]["exact"],
            "familiar": scores["familiar"]["exact"],
            "fresh_total": 16,
            "frozen_total": 24,
            "familiar_total": 16,
            "training_loss": b["nll"],
            "validation_loss": scores["frozen"]["loss"],
            "carry_norm": norm("carry"),
            "lost_norm": norm("lost"),
            "update_norm": norm("update"),
            "move_norm": norm("movement"),
            "changed_codes": total("changed_codes"),
            "unchanged": total("unchanged"),
            "changed_scales": total("changed_scales"),
            "observer_s": a["observer_s"],
            "training_s": b["seconds"],
            "wall_s": a["wall_s"],
            "training_tps": b["tokens"] / b["seconds"],
            "rss_peak_bytes": a["rss_peak_bytes"],
            "checkpoint_bytes": a["checkpoint_bytes"],
            "checkpoint": a["checkpoint"],
            "receipt": previous,
            "state": a["state"],
            "candidate": b["candidate_sha256"],
            **matched,
            "transition": {
                k: sorted(v)
                for k, v in [
                    ("lost", before - now),
                    ("gained", now - before),
                    ("retained", now & before),
                ]
            },
            "storage": memory,
            "trace": a["trace"],
            "scores": scores,
        }
        records.append(rec)
        before = now
    if complete:
        require(
            read(path / "complete.json")
            == {"id": rid, "head": previous, "round": HORIZON},
            "Final seal mismatch",
        )
    ref = {k: v for k, v in c.items() if k not in ("arm", "residual")}
    return {
        "id": rid,
        "config": c,
        "status": "complete" if complete else "partial",
        "original": start["original"],
        "conversion": fixed,
        "match": digest([ref, start["original"], fixed, matching]),
        "rounds": records,
        "stability": summarize(
            set(fixed["frozen"]["items"]), [set(fixed["frozen"]["passed"])], history
        )
        if history
        else None,
    }


def contrasts(runs):
    pairs = []
    for (seed, arm), run in sorted(runs.items()):
        control = runs.get((seed, "D"))
        reason = ""
        if run["status"] != "complete":
            reason = "Await final commit"
        elif not control or control["status"] != "complete":
            reason = "Missing same-seed direct control"
        elif run["match"] != control["match"]:
            reason = "Parent, conversion, budget, environment or panel mismatch"
        row = {
            "arm": arm,
            "seed": seed,
            "eligible": not reason,
            "reason": reason,
            "id": run["id"],
        }
        if not reason:
            x, y = run["rounds"], control["rounds"]
            row.update(
                fresh_delta_pp=100
                * mean(
                    (a["fresh"] - b["fresh"]) / a["fresh_total"]
                    for a, b in zip(x, y, strict=True)
                ),
                frozen_delta=x[-1]["frozen"] - y[-1]["frozen"],
                always_delta=x[-1]["always"] - y[-1]["always"],
                control=control["id"],
            )
        pairs.append(row)
    return pairs


def collect(root):
    manifest = read(root / "pending.json")
    plan_id = validate_plan(manifest)
    runs = {}
    errors = []
    conflicts = set()
    for path in sorted(root.iterdir()):
        if not path.is_dir() or not (path / "run.json").is_file():
            continue
        try:
            require(not path.is_symlink(), "Untrusted link")
            row = inspect(path)
            key = row["config"]["seed"], row["config"]["arm"]
            if key in conflicts:
                continue
            if key in runs and digest(row) != digest(runs[key]):
                conflicts.add(key)
                del runs[key]
                raise ValueError("Conflicting duplicate attempt")
            runs[key] = row
        except (
            ValueError,
            TypeError,
            OSError,
            KeyError,
            IndexError,
            ArithmeticError,
            AttributeError,
        ) as e:
            errors.append(
                {
                    "attempt": digest(path.name)[:12],
                    "reason": str(e)
                    if type(e) == ValueError
                    and re.fullmatch(r"[A-Za-z ]{1,60}", str(e))
                    else "Corrupt or missing artifact",
                }
            )
    result = {
        "version": VERSION,
        "manifest": manifest,
        "plan_id": plan_id,
        "runs": list(runs.values()),
        "pairs": contrasts(runs),
        "excluded": errors,
    }
    return {"snapshot": digest(result), **result}
