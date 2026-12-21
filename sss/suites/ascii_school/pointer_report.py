"""Accept complete paired scratch histories and export aggregate fields only."""

from .residual_report import require, HASH
from .pointer_scoring import signed
from .pointer_steps import BATCH, STEPS, VERSION

ARMS = ("base", "full3", "inner3")
MODES = ("one", "max", "adaptive")
SPLITS = ("fixed", "new")


def take(d, columns):
    return {k: d[k] for k in columns.split()}


def validate_measure(r, mode, t):
    require(
        r["total"] == 216 and r["net_points"] == signed(r["exact"], 216),
        "Score mismatch",
    )
    require(
        len(r["hist"]) == t
        and sum(r["hist"]) == 216
        and r["passes"] == sum(i * n for i, n in enumerate(r["hist"], 1)),
        "Call count",
    )
    out = take(r, "exact net_points total nll passes hist seconds first")
    if mode == "adaptive":
        require(
            sum(r[k] for k in ("early", "late", "on_time", "timeout")) == 216
            and 0 <= r["joint"] <= min(r["on_time"], r["exact"]),
            "Unreconciled exit",
        )
        out.update(take(r, "early late on_time timeout joint"))
    require(
        set(r["by_hop"]) == {"1", "2", "3"}
        and all(s["total"] == 72 for s in r["by_hop"].values()),
        "Unbalanced depths",
    )
    out["by_hop"] = {
        k: take(
            v,
            "exact total passes"
            + (" on_time joint timeout" if mode == "adaptive" else ""),
        )
        for k, v in r["by_hop"].items()
    }
    for k in next(iter(out["by_hop"].values())):
        require(sum(s[k] for s in out["by_hop"].values()) == r[k], "Hop subtotal")
    return out


def collect(reports):
    out = dict(study=VERSION, arms={}, audits=[])
    for report in reports:
        require(
            len(report["runs"]) == 3
            and {r["config"]["arm"] for r in report["runs"]} == set(ARMS),
            "Need all three arms",
        )
        runs = sorted(report["runs"], key=lambda r: ARMS.index(r["config"]["arm"]))
        n = runs[0]["round"]
        prev = out["audits"][-1]["round"] if out["audits"] else 0
        require(
            0 <= prev < n <= 30 and HASH.fullmatch(report["manifest"]),
            "Incompatible snapshot",
        )
        audit = dict(round=n, manifest=report["manifest"], arms={})
        matched = None
        for run in runs:
            c = run["config"]
            arm = c["arm"]
            t = 1 if arm == "base" else 3
            require(
                run["round"] == len(run["history"]) == n
                and c["study"] == VERSION
                and c["T"] == c["K"] == t
                and c["learned"] == (t > 1)
                and c["scope"] == ("inner" if arm == "inner3" else "full"),
                "Different execution",
            )
            fields = take(
                c, "revision seed initial batch steps bank fixed peak device torch"
            )
            require(
                c["batch"] == BATCH
                and c["steps"] == STEPS
                and HASH.fullmatch(run["checkpoint"]),
                "Protocol",
            )
            key = [fields]
            rows = []
            for i, h in enumerate(run["history"], 1):
                tr = h["training"]
                require(
                    h["round"] == i
                    and tr["examples"] == STEPS * BATCH
                    and tr["steps"] == STEPS
                    and tr["labels"] == 2 * STEPS * BATCH,
                    "Budget mismatch",
                )
                require(
                    len(h["school"]["skills"]) == 21
                    and sum(x["total"] for x in h["school"]["skills"].values()) == 675
                    and sum(x["exact"] for x in h["school"]["skills"].values())
                    == h["school"]["exact"],
                    "School coverage",
                )
                key.append(
                    (
                        tr["selection"],
                        h["labels"],
                        h["fresh_digest"],
                        tr["tokens"],
                        h["tokens"],
                    )
                )
                row = take(
                    h,
                    "round tokens train_seconds rss_kib evaluation_peak decode_tps through_evaluation labels fresh_digest",
                )
                row["train"] = take(
                    tr,
                    "seconds nll peak_bytes tokens selection candidate_sha256"
                    + (" progress_nll" if t > 1 else ""),
                )
                old = rows[-1] if rows else None
                require(
                    h["tokens"] == tr["tokens"] + (old["tokens"] if old else 0),
                    "Token count",
                )
                row["school"] = take(h["school"], "nll exact transition skills")
                for split in SPLITS:
                    require(
                        set(h[split]) == set(MODES if t > 1 else ("one",)),
                        "Wrong controls",
                    )
                    row[split] = {}
                    for mode, r in h[split].items():
                        v = validate_measure(r, mode, 1 if mode == "one" else t)
                        if split == "fixed" and i > 1:
                            z = r["vs_prior"]
                            require(
                                z["retained"] + z["lost"] == old[split][mode]["exact"]
                                and z["retained"] + z["gained"] == r["exact"],
                                "Moved items",
                            )
                            v["prior"] = take(z, "retained lost gained")
                        row[split][mode] = v
                rows.append(row)
            if matched is not None:
                require(key == matched, "Different data, parent or setup")
            matched = key
            record = dict(config=dict(fields, scope=c["scope"], T=t, K=t), rows=rows)
            if prev:
                last = out["arms"][arm]
                require(
                    record["config"] == last["config"] and rows[:prev] == last["rows"],
                    "Changed prefix after restart",
                )
            out["arms"][arm] = record
            leaf = dict(checkpoint=run["checkpoint"])
            for split in SPLITS:
                q = run[split]
                v = rows[-1][split]["one" if t == 1 else "adaptive"]
                require(
                    q["exact"] == v["exact"]
                    and q["net_points"] == v["net_points"]
                    and q["tables"] == 36
                    and q["different_target_pairs"] == 324
                    and q["same_target_pairs"] == 216,
                    "Replay mismatch",
                )
                if t > 1:
                    require(
                        q["exact_time"] == v["on_time"]
                        and q["path_and_answer"] <= min(q["path_correct"], v["joint"]),
                        "Path mismatch",
                    )
                leaf[split] = take(
                    q,
                    "constant all_correct none_correct different_target_changed both_correct same_target_changed"
                    + (" constant_depth path_correct path_and_answer" if t > 1 else ""),
                )
            audit["arms"][arm] = leaf
        if any("transfer" in r for r in runs):
            require(all("transfer" in r for r in runs), "Missing extrapolation")
            audit["transfer"] = transfer_table(runs)
        out["audits"].append(audit)
    require(out["audits"], "No committed evidence")
    return out


def transfer_table(runs):
    from .pointer_transfer import challenge
    from sss.records import digest

    table = []
    for depth in (4, 5):
        pin = digest([uid for uid, _, _ in challenge(depth)])
        for run in runs:
            arm = run["config"]["arm"]
            data = run["transfer"][str(depth)]
            require(data["panel"] == pin, "Different extrapolation panel")
            for limit in (1,) if arm == "base" else (3, 5):
                result = data[str(limit)]
                by_hop = result["by_hop"]
                require(
                    result["total"] == 432 and len(by_hop) == depth,
                    "Incomplete transfer",
                )
                for k in range(1, depth + 1):
                    row = by_hop[str(k)]
                    require(
                        row["total"] == 72 * (1 + (k <= 6 - depth))
                        and 0 <= row["exact"] <= row["total"],
                        "Wrong depth counts",
                    )
                    if arm != "base":
                        require(
                            0
                            <= row["path_and_answer"]
                            <= row["joint"]
                            <= min(row["exact"], row["on_time"])
                            and row["on_time"] + row["timeout"] <= row["total"],
                            "Transfer stop",
                        )
                        require(
                            limit > 3
                            or (
                                not row["continued_beyond_three"]
                                and (k <= 3 or not row["on_time"])
                            ),
                            "Exceeded budget",
                        )
                    table.append(
                        dict(
                            arm=arm,
                            limit=limit,
                            layout=depth,
                            hops=k,
                            panel=pin,
                            **take(
                                row,
                                "total exact"
                                + (
                                    " on_time joint continued_beyond_three path_correct path_and_answer timeout"
                                    if arm != "base"
                                    else ""
                                ),
                            ),
                        )
                    )
                for key in by_hop["1"]:
                    require(
                        result[key] == sum(m[key] for m in by_hop.values()),
                        "Transfer subtotal",
                    )
    return table
