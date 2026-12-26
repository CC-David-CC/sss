"""Audit aggregate conditional memory comparisons and print data collection scenarios."""

import argparse
import json
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parents[2] / "docs/residual/engram-reuse"
ARMS = ("BF16", "IQ4_NL", "wrong_BF16", "wrong_IQ4_NL", "state")
SIZES = (30, 120, 480, 960, 3000, 30000)  # millions of table coefficients
BYTES_PER_TOKEN = (2227753162 + 141294602) / ((1101285094 + 104266114) // 2)


def budget(million, ratio, byte_rate=BYTES_PER_TOKEN, epochs=1):
    """Decimal GB of weights and projected source text. Ratio counts exposures."""
    if not all(math.isfinite(x) and x > 0 for x in (million, ratio, byte_rate, epochs)):
        raise ValueError("Inputs must be finite and positive")
    count = million * 1_000_000
    return dict(
        bf16_gb=count * 2 / 1e9,
        iq4_nl_gb=count * 18 / 32 / 1e9,
        training_tokens=count * ratio,
        source_gb=count * ratio * byte_rate / epochs / 1e9,
    )


def check(ok, message):
    if not ok:
        raise ValueError(message)


def validate(d):
    check(set(d) == {"packet", "sequence", "wide-packet", "wide-sequence"}, "Missing pair")
    for name, run in d.items():
        wide = name.startswith("wide-")
        base = d[name.removeprefix("wide-")]["native"]
        for k in ("all", "story", "dialogue"):
            check(base[k] == run["native"][k], "Changed evaluation baseline")
        check(
            run["oracle_step"][0] < base["all"][0] and run["oracle_step"][1] > base["all"][1],
            "Positive diagnostic failed",
        )
        check(set(run["arms"]) == set(ARMS), "Missing control")
        for arm in ARMS:
            curve = run["arms"][arm]
            check([r["epoch"] for r in curve] == ([1, 2, 4] if wide else [1, 4, 12]), "Schedule")
            for r in curve:
                check(r["epoch"] * (72 if wide else 24) == r["updates"], "Wrong budget")
                check(math.isfinite(r["practice"]) and r["practice"] >= 0, "Practice loss")
                h = r["held"]
                check(
                    len(r["seeds"]) == 3 and abs(mean(r["seeds"]) - h["all"][0]) < 1e-6,
                    "Adapter repeats",
                )
                for k, (loss, hits, total) in h.items():
                    check(
                        math.isfinite(loss)
                        and loss >= 0
                        and 0 <= hits <= total
                        and total == run["native"][k][2] * 3,
                        "Invalid subset",
                    )
                check(
                    h["all"][2] == 4608 and h["story"][2] == h["dialogue"][2] == 2304,
                    "Evaluation size",
                )
                for a, b in (("story", "dialogue"), ("seen3", "new3")):
                    check(h[a][1] + h[b][1] == h["all"][1], "Hit reconciliation")
                    check(h[a][2] + h[b][2] == h["all"][2], "Position reconciliation")
                    loss = sum(h[k][0] * h[k][2] for k in (a, b)) / h["all"][2]
                    check(abs(loss - h["all"][0]) < 1e-6, "Loss reconciliation")
                if arm in ARMS[:2]:
                    check(
                        set(r["swap"]) == {"wrong_" + arm, ARMS[1 - ARMS.index(arm)]},
                        "Missing intervention",
                    )
        values = {k: v[-1]["held"]["all"][0] for k, v in run["arms"].items()}
        values["none"] = base["all"][0]
        check(len(run["boot"]) == 6 and "IQ4_NL - BF16" in run["boot"], "Missing paired interval")
        for contrast, (delta, low, high) in run["boot"].items():
            a, b = contrast.split(" - ")
            check(
                abs(values[a] - values[b] - delta) < 1e-6
                and math.isfinite(low)
                and math.isfinite(high)
                and low <= high,
                "Paired difference",
            )
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=HERE / "scores.json")
    parser.add_argument("--bytes-per-token", type=float, default=BYTES_PER_TOKEN)
    parser.add_argument("--ratio", type=float, default=10)
    parser.add_argument("--epochs", type=float, default=1)
    args = parser.parse_args()
    report = validate(json.loads(args.results.read_text()))
    print("Mean held-out loss in nats at 288 updates")
    print("Model | unchanged | " + " | ".join(ARMS))
    for k, row in report.items():
        score = [row["native"]["all"][0]] + [row["arms"][a][-1]["held"]["all"][0] for a in ARMS]
        print(k, *(f"{x:.5f}" for x in score))
    print("Assumed collection and storage budgets, no quality threshold implied")
    for m in SIZES:
        print(f"{m}M", budget(m, args.ratio, args.bytes_per_token, args.epochs))


if __name__ == "__main__":
    main()
