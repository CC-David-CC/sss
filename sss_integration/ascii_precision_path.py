"""Optional SSS precision schedule. Reuses the dense research loop and packed AdamW path."""

import argparse
import os
import time
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.precision_path import (
    END,
    LENGTH,
    PATHS,
    RATE,
    SEEDS,
    START,
    bits,
    chain,
    changes,
    check_head,
    plan,
    validate_meta,
)
from sss.suites.ascii_school.residual_report import read, require

from .ascii_carry_study import CarryStudy, check_capacity
from .ascii_head_screen import PIN, atomic
from .ascii_low_state import LowState
from .ascii_packed import Binary, PackedSums, Ternary, ThreeBit
from .ascii_q4 import Q4
from .ascii_research import probe, run, score
from .ascii_school_cuda import identity, load_checkpoint
from .ascii_ternary_screen import RULES, Screen

REPO = Path(__file__).resolve().parents[1]


def root_proof(parent, seed):
    """Reconcile all parent files against the published receipt before reading weights."""
    proof = read(REPO / f"docs/residual/long-inputs/q1-sum4-{seed}-256.json")["proof"]
    names = ["baseline.json", "head.json", "slot0.pt", "slot0.sha256"]
    names.extend(
        f"r{i:06d}/{k}.json"
        for i in range(1, START + 1)
        for k in ("training", "assessment")
    )
    fingerprints = {}
    for name in names:
        p = parent / name
        st = p.lstat()
        require(
            p.resolve() == p.absolute()
            and p.is_file()
            and st.st_nlink == 1
            and not st.st_mode & 0o222,
            "Unsealed parent",
        )
        fingerprints[name] = file_sha256(p)
    require(
        digest(fingerprints) == proof["records"]
        and fingerprints["slot0.pt"] == proof["checkpoint"],
        "Source changed",
    )
    return proof


def create(net, seed, width):
    if width == 4:
        return Q4(net, "q4-direct", seed)
    return {1: Binary, 2: Ternary, 3: ThreeBit}[width](net, seed)


RATES = {"full": 0.00055, "quarter": RATE, "sixteenth": 0.00055 / 16}
SUMS = ("Q4", "Q8", "BF16", "FP32")


def transfer_plan(a):
    """Store phase, rate and sum precision independently. Never infer a rate from bits."""
    require(a.rate in RATES and a.sums in SUMS, "Invalid rate or sum precision")
    require(
        a.q2_rule is None or (a.q2_rule in RULES and 2 in PATHS[a.arm]),
        "Unused Q2 treatment",
    )
    base = plan(a.seed, a.arm)
    if a.transfer:
        base.update(
            version="q1-transfer-v2",
            q2_rule=a.q2_rule,
            rate=RATES[a.rate],
            sums=a.sums,
            diagnostic="paired fresh whole answers at round 258",
        )
    else:
        require(
            a.rate == "quarter" and a.sums == "Q4", "Choose a separate transfer study"
        )
        if a.q2_rule:
            require(a.arm == "ladder" and a.until <= 258, "Q2 screen only")
            base.update(
                version="q2-screen-v1",
                q2_rule=a.q2_rule,
                outcome="paired fresh whole answers at round 258",
            )
    return base


def check_state(h, rate):
    (group,) = h.opt.param_groups
    require(
        group["lr"] == (0.00055 if h.round == START else rate)
        and group["betas"] == (0.9, 0.95)
        and group["weight_decay"] == 0.1
        and group["eps"] == 1e-8
        and group["fused"]
        and not group["amsgrad"]
        and not group["maximize"]
        and not h.low_state.acc
        and len(group["params"]) == len(h.opt.state) == len(list(h.net.parameters())),
        "Invalid AdamW state",
    )
    for p in group["params"]:
        state = h.opt.state[p]
        require(
            p.grad is None
            and state["step"].item() == h.step
            and all(
                state[k].shape == p.shape
                and state[k].dtype == torch.bfloat16
                and torch.isfinite(state[k]).all().item()
                for k in ("exp_avg", "exp_avg_sq")
            ),
            "Uncommitted update",
        )


def totals(old, new):
    """Count movement in decoded weight units for a common tensor mapping."""
    require(old.params.keys() == new.params.keys(), "Weight mapping changed")
    target = next(iter(new.params.values())).device
    counts = torch.zeros(6, dtype=torch.int64, device=target)
    from .ascii_packed import expand_binary, expand_ternary, expand_three_bit
    from .ascii_q4 import unpack

    decode = {
        "q1-direct": expand_binary,
        "q2-direct": expand_ternary,
        "q3-direct": expand_three_bit,
        "q4-direct": unpack,
    }
    for k in new.params:
        prev = old.codes[k]
        nxt = new.codes[k]
        a = decode[old.mode](prev)
        b = decode[new.mode](nxt)
        require(
            a.shape == b.shape and prev["scale"].shape == nxt["scale"].shape,
            "Group shape changed",
        )
        was, now = a == 0, b == 0
        counts += torch.stack(
            (
                (a != b).sum(),
                now.sum(),
                (now & ~was).sum(),
                (was & ~now).sum(),
                (prev["scale"] != nxt["scale"]).sum(),
                ((a * b) < 0).sum(),
            )
        )
    return dict(
        zip(
            ("changed", "zero", "to_zero", "from_zero", "scale_changes", "sign_flips"),
            counts.tolist(),
            strict=True,
        )
    )


class RecordingCodec:
    """Observe the first committed update of a stage without changing the optimizer."""

    def __init__(self, owner):
        self.owner = owner
        self.current = create(owner.h.net, owner.args.seed, 1)
        self.params = self.current.params
        self.sample = False

    @property
    def mode(self):
        return self.current.mode

    def expand(self):
        self.current.expand()

    def save(self):
        return self.current.save()

    def build(self, width):
        args = self.owner.args
        rule = getattr(args, "q2_rule", None)
        if width == 2 and rule:
            return Screen(self.owner.h.net, args.seed, rule)
        return create(self.owner.h.net, args.seed, width)

    def restore(self, state, *, step):
        require(step % 64 == 0, "Incomplete round")
        width = bits(self.owner.args.arm, step // 64)
        self.current = self.build(width)
        self.current.restore(state)
        self.params = self.current.params

    def switch(self, width):
        old = self.current
        if self.mode != f"q{width}-direct":
            new = self.build(width)
            new.gen.set_state(old.gen.get_state())
            new.encode(initial=True)
            new.expand()
            self.current = new
            self.params = new.params
        return totals(old, self.current)

    def encode(self):
        if self.sample:
            old = create(self.owner.h.net, self.owner.args.seed, int(self.mode[1]))
            old.codes = dict(self.current.codes)
        self.current.encode()
        if self.sample:
            self.sample = False
            t = time.monotonic()
            self.expand()
            self.owner.first_update(totals(old, self.current))
            self.owner.trace["step_observation_seconds"] = time.monotonic() - t


class PrecisionPath(CarryStudy):
    """Reuse SSS input signatures, RNG serialization and checkpoint receipts."""

    def bind_sums(self, opt, *, fresh):
        require(not fresh, "Expected inherited AdamW state")
        storage = self.config["sums"]
        require(storage in SUMS, "Unknown gradient storage")
        if storage in ("Q4", "Q8"):
            return PackedSums(opt, int(storage[1]))
        return LowState(opt, storage == "BF16", True)

    def bind(self, h, policy):
        a = self.args
        require(
            a.balanced
            and a.start_q4 == "q1-sum4"
            and a.profile == "small"
            and (a.batch, a.examples, a.budget, a.rounds) == (32, 2048, 2048, 32)
            and sum(p.numel() for p in h.net.parameters()) == 30482944,
            "Unexpected host",
        )
        self.h = h
        self.proof = root_proof(a.parent, a.seed)
        treatment = transfer_plan(a)
        self.rate = treatment["rate"]
        h.schedule = lambda step, steps, peak: self.rate
        self.config = {
            **treatment,
            "parent": self.proof["checkpoint"],
            "source": self.proof["records"],
            "policy": policy,
            "bank": PIN,
            "torch": str(torch.__version__),
            "device": torch.cuda.get_device_name(0),
            "implementation": digest(
                {
                    str(p.relative_to(REPO)): file_sha256(p)
                    for sub in ("sss", "sss_integration")
                    for p in sorted((REPO / sub).rglob("*.py"))
                }
            ),
        }
        self.contract = digest(self.config)
        self.feedback = RecordingCodec(self)
        return self.contract

    def load(self):
        a = self.args
        self.first = read(a.parent / "r000001/assessment.json")["selection"]
        require(
            digest(self.first) == read(a.parent / "r000001/training.json")["selection"],
            "Bad familiar panel",
        )
        if (self.root / "head.json").exists():
            head = check_head(self.root, self.config)
            state = load_checkpoint(self.root / (head["slot"] + ".pt"))
            validate_meta(self.root, head, state["meta"], self.config)
            require(
                head["round"] <= a.until
                and set(state)
                == {"rng", "cuda_rng", "meta", "weights", "q4", "optimizer"},
                "Bad restart",
            )
            torch.set_rng_state(state["rng"])
            torch.cuda.set_rng_state(state["cuda_rng"])
            return head, state
        require(not any(self.root.iterdir()), "Start a fresh output directory")
        head = read(a.parent / "head.json")
        state = load_checkpoint(a.parent / "slot0.pt")
        meta = state["meta"]
        require(
            head == {"slot": "slot0", "digest": digest(meta)}
            and meta["round"] == START
            and meta["step"] == 64 * START
            and meta["contract"] == self.proof["contract"]
            and meta["candidate"]["candidate_sha256"] == self.proof["endpoint"]
            and meta["from_start"]["mode"] == "q1-sum4",
            "Wrong Q1 parent",
        )
        meta.update(contract=self.contract, bits=1)
        atomic(self.root / "config.json", self.config)
        return {"digest": digest(meta)}, state

    def baseline(self, meta, replay, validation, lessons, excluded):
        self.validation, self.excluded = validation, excluded
        h = self.h
        check_state(h, self.rate)
        if h.round == START:
            # Keep the original evaluator's hit IDs separate from the new GPU replay.
            record = {
                "config": self.contract,
                "original": meta["passed"],
                "replayed": replay[0],
                "delta": changes(meta["passed"], replay[0]),
                "loss": replay[1],
                "candidate": identity(h.net),
            }
            atomic(self.root / "baseline.json", record)
            meta["chain"] = chain(self.root, self.contract, START)
            meta["passed"] = replay[0]
        else:
            require(replay[0] == meta["passed"], "Restart predictions changed")

    def assess(self):
        h = self.h
        net = h.net
        was = net.training
        try:
            passed, loss = score(net, self.validation, self.args.budget)
            fresh, nll = score(net, self.panel, self.args.budget)
            return {
                "passed": passed,
                "validation_loss": loss,
                "fresh": fresh,
                "fresh_loss": nll,
                "candidate": identity(net),
            }
        finally:
            net.train(was)

    def start(self):
        h = self.h
        check_capacity(self.args)
        self.start_time = time.monotonic()
        self.trace = {}
        self.number = h.round + 1
        self.width = bits(self.args.arm, self.number)
        if h.round % LENGTH == 0:
            self.panel = [(k, v) for k, v, _ in probe(h, self.number, self.excluded)]
            before = self.assess()
            movement = self.feedback.switch(self.width)
            after = self.assess()
            if self.width == 2 and h.round == START:
                require(
                    movement["changed"] == 0 and before == after,
                    "Q1 to Q2 must be exact",
                )
            self.trace = {
                "before": before,
                "converted": after,
                "movement": movement,
                "panel": digest(sorted(k for k, _ in self.panel)),
            }
            self.feedback.sample = True
        require(self.feedback.mode == f"q{self.width}-direct", "Wrong stage")
        self.previous = create(h.net, self.args.seed, self.width)
        self.previous.codes = dict(self.feedback.current.codes)

    def first_update(self, movement):
        require(
            self.h.step == 64 * (self.number - 1) and not self.h.low_state.acc,
            "Unexpected first step",
        )
        self.trace.update(first=self.assess(), first_movement=movement)

    def record(self, details, meta, path, receipt):
        h = self.h
        check_state(h, self.rate)
        require(
            h.round == self.number
            and h.step == 64 * h.round
            and not self.feedback.sample
            and receipt["steps"] == 64
            and receipt["examples"] == 2048
            and receipt["selection"] == digest(details["selection"]),
            "Bad round",
        )
        if self.trace:
            require(
                "first" in self.trace
                and self.trace["panel"] == digest(sorted(details["fresh"])),
                "Panel changed",
            )
        details["path"] = {
            "contract": self.contract,
            "bits": self.width,
            "inputs": self.signature,
            "boundary": self.trace,
            "movement": totals(self.previous, self.feedback.current),
            "code_bytes": sum(
                x["data"].nbytes for x in self.feedback.current.codes.values()
            ),
            "scale_bytes": sum(
                x["scale"].nbytes for x in self.feedback.current.codes.values()
            ),
            "peak_reserved": torch.cuda.max_memory_reserved(),
        }
        meta.update(
            bits=self.width,
            chain=digest(
                [meta["chain"], file_sha256(path / "training.json"), digest(details)]
            ),
        )

    def receipt(self, slot, meta):
        return {**super().receipt(slot, meta), "bits": self.width}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("bank", "parent", "run"):
        p.add_argument(name, type=Path)
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    p.add_argument("--arm", choices=PATHS, required=True)
    p.add_argument("--q2-rule", choices=RULES)
    p.add_argument("--transfer", action="store_true")
    p.add_argument("--sums", choices=SUMS, default="Q4")
    p.add_argument("--rate", choices=RATES, default="quarter")
    p.add_argument("--until", type=int, required=True)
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
    )
    a = p.parse_args()
    transfer_plan(a)
    require(
        a.run.parent.is_dir()
        and not a.run.is_symlink()
        and all(
            not a.run.resolve().is_relative_to(d.resolve()) for d in (a.bank, a.parent)
        )
        and START < a.until <= END
        and file_sha256(a.bank / "manifest.json") == PIN
        and os.environ.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8"
        and torch.cuda.device_count() == 1
        and torch.cuda.is_bf16_supported(),
        "Wrong inputs or device",
    )
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(0.65)
    check_capacity(a)
    # The optional study interface in ascii_research is shared with the carry study.
    a.carry = PrecisionPath(a)
    run(a)


if __name__ == "__main__":
    main()
