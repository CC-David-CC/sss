"""Verify private attention runs independently before exporting safe aggregates."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.attention import ARMS, HORIZON, STEPS
from sss.suites.ascii_school.displacement import LATE
from sss.suites.ascii_school.head_report import analyze
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_head_screen import committed, corpus
from sss_integration.ascii_recurrent import new_model
from sss_integration.ascii_school_cuda import identity, load_checkpoint


def verify_run(root, seed, arm, bank):
    planned, _, key, frozen, panels = bank
    d = root / f"{seed}-{arm}"
    config = read(d / "config.json")
    head = read(d / "head.json")
    require(
        head["iteration"] == HORIZON
        and config["panel"] == key
        and config["lessons"]
        == [
            digest([[e["lesson_id"], e["mask"].hex()] for e in examples])
            for examples in planned
        ],
        "Different source data or horizon",
    )
    packet, hist = committed(d, config)
    net = new_model(seed)
    for i, r in enumerate(hist):
        require(
            r["fresh_digest"] == digest(list(panels[i]))
            and set(r["passed"]) <= set(frozen)
            and set(r["fresh_ids"]) <= set(panels[i]),
            "Unrecognized item identities",
        )
        for skill, s in r["skills"].items():
            expected = {k for k in r["passed"] if frozen[k][0] == skill}
            previous = {
                k for k in hist[max(0, i - 1)]["passed"] if frozen[k][0] == skill
            }
            require(
                [s[k] for k in ("exact", "retained", "lost", "gained", "fresh")]
                == [
                    len(expected),
                    len(expected & previous),
                    len(previous - expected),
                    len(expected - previous),
                    sum(panels[i][k][0] == skill for k in r["fresh_ids"]),
                ],
                "Transition mismatch",
            )
        if not i:
            continue
        path = d / f"trial-{i}"
        receipt = read(path / "training.json")
        require(
            all(r["training"][k] == v for k, v in receipt.items())
            and receipt["selection"]
            == digest([e["lesson_id"] for e in planned[i - 1]]),
            "Training receipt mismatch",
        )
        state = packet if i == HORIZON else load_checkpoint(path / "state.pt")
        m = state["meta"]
        require(
            m["history"] == digest(hist[: i + 1])
            and m["step"] == 32768 + i * STEPS
            and m["round"] == 512 + i
            and m["contract"] == digest(config),
            "Broken history",
        )
        net.load_state_dict(state["weights"])
        require(
            identity(net)
            == receipt["candidate_sha256"]
            == m["candidate"]["candidate_sha256"],
            "Wrong candidate",
        )
        opt = state["optimizer"]
        ids = opt["param_groups"][0]["params"]
        require(
            len(ids) == len(list(net.parameters()))
            and all(float(opt["state"][k]["step"]) == m["step"] for k in ids),
            "Incomplete AdamW",
        )
        if arm == "E":
            require(
                "assignment" in state
                and len(opt["param_groups"]) == 2
                and int(opt["state"][opt["param_groups"][1]["params"][0]]["step"])
                == i * STEPS,
                "Missing assignment state",
            )
            torch.testing.assert_close(
                state["assignment"].softmax(0), torch.tensor(r["assignment"])
            )
        else:
            require("assignment" not in state, "Unexpected assignment")
    for r in hist:
        r["retained_other"] = sum(
            frozen[k][0] != "lookup" for k in set(r["passed"]) & set(hist[0]["passed"])
        )
    require(read(d / "head.json") == head, "Changed during verification")
    return config, hist, head["sha256"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("root", type=Path)
    p.add_argument("report", type=Path)
    args = p.parse_args()
    torch.set_num_threads(1)
    bank = corpus(args.bank)
    rows = {}
    for seed in LATE:
        for arm in ARMS:
            rows[seed, arm] = verify_run(args.root, seed, arm, bank)
            print(seed, arm, rows[seed, arm][-1][:12], flush=True)
    report = analyze(rows)
    with args.report.open("x") as f:
        json.dump(report, f, allow_nan=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
