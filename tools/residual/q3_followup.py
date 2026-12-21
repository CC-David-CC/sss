"""Separate matched Q3 screen on sealed round-272 Q2 parents."""

import argparse
import os
import shutil
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.precision_path import (
    SEEDS,
    chain,
    check_head,
    validate_meta,
)
from sss.suites.ascii_school.residual_report import read, require
from sss_integration.ascii_precision_path import (
    PIN,
    REPO,
    PrecisionPath,
    RecordingCodec,
    atomic,
    check_capacity,
    load_checkpoint,
    run,
)
from sss_integration.ascii_q3_carry import CarryThree

from .path_receipt import snapshot


def verified(root, seed):
    ref = read(REPO / f"docs/residual/transfer-272/stage-{seed}-ladder-272.json")
    config = ref["config"]
    require(snapshot(root) == ref["archive"], "Wrong Q2 archive")
    head = check_head(root, config)
    require(
        head["round"] == 272 and head["sha256"] == ref["checkpoint"],
        "Wrong Q2 checkpoint",
    )
    state = load_checkpoint(root / (head["slot"] + ".pt"))
    validate_meta(root, head, state["meta"], config)
    require(state["q4"]["rule"] == "nearest-refit", "Expected refitted Q2")
    return ref, state


def fork(root, source, ref, state, config):
    require(not any(root.iterdir()), "Require fresh destination")
    require(
        not root.resolve().is_relative_to(source.resolve()), "Separate output required"
    )
    shutil.copyfile(source / "baseline.json", root / "baseline.json")
    for i in range(257, 273):
        folder = f"r{i:06d}"
        (root / folder).mkdir()
        for name in ("training.json", "assessment.json"):
            shutil.copyfile(source / folder / name, root / folder / name)
    meta = state["meta"]
    require(
        chain(root, digest(ref["config"]), 272) == meta["chain"]
        and snapshot(source) == ref["archive"],
        "Changing parent",
    )
    atomic(root / "config.json", config)
    meta["contract"] = digest(config)
    meta["chain"] = chain(root, meta["contract"], 272)
    return {"digest": digest(meta)}, state


class Recording(RecordingCodec):
    def build(self, width):
        if width == 3 and self.owner.args.feedback == "fp32":
            return CarryThree(self.owner.h.net, self.owner.args.seed)
        return super().build(width)

    def restore(self, state, *, step):
        super().restore(state, step=step)
        if step > 272 * 64:
            if self.owner.args.feedback == "fp32":
                require(self.current.updates == step - 272 * 64, "Skipped correction")
            else:
                require(
                    "carry_v1" not in state and "carry_steps" not in state,
                    "Unexpected correction",
                )


class Followup(PrecisionPath):
    def bind(self, h, policy):
        super().bind(h, policy)
        a = self.args
        self.ref, self.initial = verified(a.source, a.seed)
        require(
            all(
                self.config[k] == v
                for k, v in self.ref["config"].items()
                if k != "implementation"
            ),
            "Changed continuation",
        )
        self.config.update(
            version="q3-feedback-v1",
            feedback=a.feedback,
            ancestor=self.ref["checkpoint"],
            runner=file_sha256(Path(__file__)),
            diagnostic="round 274",
            outcome="mean fresh over rounds 273-288",
        )
        self.contract = digest(self.config)
        self.feedback = Recording(self)
        return self.contract

    def load(self):
        if (self.root / "head.json").exists():
            del self.initial
            head, state = super().load()
            require(272 < head["round"] <= 288, "Not a Q3 checkpoint")
            return head, state
        self.first = read(self.args.parent / "r000001/assessment.json")["selection"]
        require(
            digest(self.first)
            == read(self.args.parent / "r000001/training.json")["selection"],
            "Panel changed",
        )
        head, state = fork(
            self.root, self.args.source, self.ref, self.initial, self.config
        )
        del self.initial
        torch.set_rng_state(state["rng"])
        torch.cuda.set_rng_state(state["cuda_rng"])
        return head, state

    def seal(self, packet):
        super().seal(packet)
        if self.args.feedback == "fp32":
            require(
                packet["q4"]["carry_steps"] == self.h.step - 272 * 64,
                "Correction count mismatch",
            )


def main():
    p = argparse.ArgumentParser()
    for key in ("bank", "archives", "run"):
        p.add_argument(key, type=Path)
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    p.add_argument("--feedback", choices=["off", "fp32"], required=True)
    p.add_argument("--until", type=int, choices=(273, 274, 288), required=True)
    p.add_argument("--reserved-until", type=int, required=True)
    p.set_defaults(
        profile="small",
        examples=2048,
        batch=32,
        budget=2048,
        rounds=32,
        screen=False,
        balanced=True,
        start_q4="q1-sum4",
        arm="ladder",
        transfer=True,
        rate="quarter",
        sums="Q4",
        q2_rule="nearest-refit",
    )
    a = p.parse_args()
    a.parent = a.archives / f"q1-sum4-{a.seed}-256-v1"
    a.source = a.archives / "transfer-v2-272" / f"{a.seed}-ladder-quarter-q4"
    require(
        a.run.parent.is_dir()
        and not a.run.is_symlink()
        and not any(
            a.run.resolve().is_relative_to(d.resolve()) for d in (a.bank, a.archives)
        )
        and file_sha256(a.bank / "manifest.json") == PIN
        and os.getenv("CUBLAS_WORKSPACE_CONFIG") == ":4096:8"
        and torch.cuda.device_count() == 1
        and torch.cuda.is_bf16_supported(),
        "Invalid inputs",
    )
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(0.65)
    check_capacity(a)
    a.carry = Followup(a)
    run(a)


if __name__ == "__main__":
    main()
