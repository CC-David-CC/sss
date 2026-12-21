"""Audit matched prompt-layout continuations before aggregate export."""

import csv
import sys
from pathlib import Path

import torch

from sss.suites.ascii_school.attention import RATE
from sss.suites.ascii_school.call_practice import POLICIES, mix

from .head_receipt import LATE, corpus, require, verify_run


def summarize(bank, root, extra=None, revision=None, noun=False):
    plans, groups, key, frozen, panels = bank
    for seed in LATE:
        reference = None
        arms = "VW" if noun else ("XYZ" if extra is None else "YV")
        control = (
            "c5754a777ce716645dbd98692303d5a5f88f7b3d"
            if noun
            else "80ba84116cdc72a1784b2f01a068749052d85fec"
        )
        for arm in arms:
            require(arm in POLICIES, "Invalid arm")
            planned = mix(plans, arm, seed, set(frozen).union(*panels))
            cfg, hist, pin = verify_run(
                extra if arm == arms[-1] and extra is not None else root,
                seed,
                arm,
                (planned, groups, key, frozen, panels),
            )
            require(
                cfg["revision"]
                == (revision if arm == arms[-1] and extra is not None else control)
                and cfg["parent"] == LATE[seed]
                and cfg["seed"] == seed
                and cfg["arm"] == arm
                and cfg["rate"] == RATE
                and cfg["depth"] == 1
                and cfg["weight"] == 0
                and len(hist) == 3,
                "Wrong treatment",
            )
            matched = (
                hist[0]["passed"],
                hist[0]["call_choice"],
                [(r["training"]["labels"], r["training"]["tokens"]) for r in hist[1:]],
            )
            if reference is None:
                reference = matched
            require(reference == matched, "Different baseline or budget")
            for i, r in enumerate(hist):
                t = r.get("training", {})
                c = r["call_choice"]
                yield {
                    "seed": seed,
                    "arm": arm,
                    "updates": i * 24,
                    "matched": c["box_both"] + c["boxes_both"],
                    "singular_pairs": c["box_both"],
                    "plural_pairs": c["boxes_both"],
                    "singular_extra": c["box_not"]["call"],
                    "plural_extra": c["boxes_not"]["call"],
                    "singular_continue": c["box_and"]["call"],
                    "plural_continue": c["boxes_and"]["call"],
                    "original": c["original"]["call"],
                    "short": c["plural"]["call"],
                    "padded": c["blank_suffix"]["call"],
                    "exact": r["exact"],
                    "fresh": r["fresh"],
                    "pair": r["skills"]["tool_pair"]["exact"],
                    "single": r["skills"]["tool_box"]["exact"],
                    "parent_lost": len(set(hist[0]["passed"]) - set(r["passed"])),
                    "train_seconds": t.get("seconds"),
                    "tokens": t.get("tokens"),
                    "validation_nll": r["validation_nll"],
                    "training_nll": t.get("nll"),
                    "peak": r.get("peak"),
                    "decode_tps": r["decode_tps"],
                    "final_checkpoint": pin,
                }


if __name__ == "__main__":
    torch.set_num_threads(1)
    use_noun = sys.argv[-1] == "--noun"
    if use_noun:
        sys.argv.pop()
        require(len(sys.argv) == 5, "Need two roots")
    require(len(sys.argv) in (3, 5), "Expected BANK ROOT [EXTRA REVISION]")
    extra = (Path(sys.argv[3]), sys.argv[4]) if len(sys.argv) == 5 else ()
    rows = list(
        summarize(corpus(Path(sys.argv[1])), Path(sys.argv[2]), *extra, noun=use_noun)
    )
    require(len(rows) == (18 if extra else 27), "Missing comparison")
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
