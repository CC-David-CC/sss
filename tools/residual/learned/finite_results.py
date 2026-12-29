"""Reconcile the exhaustive selector readout with the two registered endpoints."""

import argparse
import json
import math
from pathlib import Path

from sss.suites.ascii_school.learned.diagnose import need
from .key_results import ARMS, ENDS, LAYOUTS, SEEDS, TITLE, count, keys, seconds, tag, validate


def check(data, counts):
    validate(counts)
    keys(data, ("protocol", "size", "practice", "models"))
    need(data["protocol"] == "sss.finite-key.v1" and data["size"] == 22176
         and data["practice"] == 768, "Wrong selector language")
    keys(data["models"], counts)
    for name, row in data["models"].items():
        keys(row, map(str, ENDS))
        for step, panel in row.items():
            keys(panel, ("model", "classes", "correct"))
            saved = counts[name]["points"][step]
            need(panel["model"] == saved["model"], "Checkpoint mismatch")
            scores = panel["correct"]
            keys(scores, ("real", "practice", "other", "denied", "shifted"))
            for k in scores:
                count(scores[k], {"practice": 768, "other": 21408}.get(k, 22176))
            need(scores["denied"] == 11088 and scores["real"] == scores["practice"] + scores["other"],
                 "Coverage mismatch")
            # Every distinct practice input appeared under each of the two initial instructions.
            need(2*scores["practice"] == saved["panels"]["practice"]["answers"],
                 "Different practice inputs")
            need(len(panel["classes"]) == 4, "Missing display condition")
            for i, cls in enumerate(panel["classes"]):
                keys(cls, ("correct", "gap_range", "min_abs_gap", "min_true_gap"))
                count(cls["correct"], 5544)
                seconds(cls["gap_range"])
                seconds(cls["min_abs_gap"])
                m = cls["min_true_gap"]
                need(type(m) in (int, float) and math.isfinite(m), "Bad signed margin")
                perfect = m > 0 or (m == 0 and i in (0, 3))
                need(perfect == (cls["correct"] == 5544) and cls["min_abs_gap"] <= abs(m),
                     "Margin and prediction disagree")
            need(sum(c["correct"] for c in panel["classes"]) == scores["real"], "Class mismatch")
    return data


def render(data, counts):
    models = check(data, counts)["models"]
    lines = [
        "# Did the selector learn the entire finite rule?", "",
        "[Study](README.md) · [All counts](finite.json) · [Eight-view scores](DETAIL.md)", "",
        "After training froze, every selector received all 924 possible sets of six first-row IDs, "
        "both assignments of C and D, and all twelve keys. This covers all 22,176 distinct legal "
        "selector inputs. No table contents or first instruction enter this audit. The same "
        "practice input arises once under A and once under B, so 1,536 practice presentations "
        "cover 768 distinct inputs. The remaining 21,408 include other development probes.", "",
        "In exact arithmetic, the aligned encoder reduces the twelve input triples to just two "
        "possible multisets. One key is marked. The marked key belongs to one row, five other "
        "keys belong to that row and six belong to the other. Attaching the two possible "
        "operation orders leaves four cases. Sharing the encoder and summing over IDs imposes "
        "this symmetry. It still has to learn the mapping from the four cases to the two actions.", "",
        "A mixed class has at least one right and one wrong choice among the 5,544 inputs "
        "with the same matching row and operation order. A constant wrong choice also has "
        "no mixing, so read this count alongside the errors. Gap range is the largest within-class "
        "spread in the D logit minus the C logit. The per-class minima of the absolute gap "
        "are in the JSON. The worst margin is the smallest correct logit minus the other logit "
        "over all 22,176 inputs. An exact tie goes to C. Floating-point summation can change "
        "the last few digits.", "",
        "Hiding the key gives 11,088 correct decisions for every deterministic selector. "
        "A perfect rule applied to a cyclically shifted key gets 10,080 right. Of the eleven "
        "other keys, five are on the original side. These are decision counts, separate from "
        "any 30M reader results.",
    ]
    for n in ENDS:
        lines += ["", f"## At {n:,} updates", "",
                  "| Seed | Layout | Help | Practice errors / 768 | Other errors / 21,408 |"
                  " All errors / 22,176 | Shifted correct | Mixed classes / 4 | Max gap range | Worst margin |",
                  "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for s in SEEDS:
            for m in LAYOUTS:
                for a in ARMS:
                    row = models[tag(s, m, a)][str(n)]
                    score = row["correct"]
                    ns = (768-score["practice"], 21408-score["other"], 22176-score["real"],
                          score["shifted"], sum(0 < c["correct"] < 5544 for c in row["classes"]))
                    margin = min(c["min_true_gap"] for c in row["classes"])
                    spread = max(c["gap_range"] for c in row["classes"])
                    lines.append(f"| {s} | {TITLE[m]} | {TITLE[a]} | "
                                 + " | ".join(f"{v:,}" for v in ns) + f" | {spread:.4g} | {margin:.4g} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("finite", type=Path)
    parser.add_argument("counts", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    doc = render(json.loads(args.finite.read_bytes()), json.loads(args.counts.read_bytes()))
    with args.out.open("x", encoding="utf8", newline="") as f:
        f.write(doc)


if __name__ == "__main__":
    main()
