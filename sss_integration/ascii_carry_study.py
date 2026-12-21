"""Full dense Q4 feedback pilot. Opt-in adapter to the existing SSS runner."""

import argparse
import hashlib
import os
import resource
import shutil
import tempfile
import time
from pathlib import Path

import torch

from sss.records import canonical, digest, file_sha256
from sss.suites.ascii_school.displacement import PARENTS
from sss.suites.ascii_school.residual import ARMS, RATE, protocol
from sss.suites.ascii_school.residual_report import HASH, read, require

from .ascii_research import familiar_panel, probe, run, score
from .ascii_residual import Feedback, fingerprint
from .ascii_residual_fixture import immutable_copy, storage
from .ascii_school_cuda import identity, load_checkpoint

MANIFESTS = {
    4201: "f48b522b882c015ef1d2bd62448055e3d2eba929e76d4dfe95db71a612a334b1",
    4202: "c89ce9ad258c841762a5469af5abfa6fa5bdc52cc865a32417340c9eb30e7728",
    4203: "b6018dc4a554ba3e032f7416fd795adf6841c93243db2b64075a42f52ad6561d",
}


def read_history(directory, seed):
    """Extract just the baseline, fixed familiar panel and parent evidence."""
    path = directory / "source.sha256"
    require(file_sha256(path) == MANIFESTS[seed], "Unverified archive manifest")
    pins = {
        name: sig
        for sig, name in (line.split() for line in path.read_text().splitlines())
    }

    def verified(name):
        p = directory / name
        row = read(p)
        require(
            file_sha256(p) == pins[name] == digest(row), "Unverified historical receipt"
        )
        return row

    base = verified("baseline.json")
    first = verified("r000001/assessment.json")["selection"]
    require(
        digest(first) == verified("r000001/training.json")["selection"],
        "Familiar panel mismatch",
    )
    return (
        base,
        first,
        verified("r000256/assessment.json"),
        verified("r000256/training.json"),
    )


def check_opt(opt, step):
    (group,) = opt.param_groups
    require(
        group["betas"] == (0.9, 0.95)
        and group["eps"] == 1e-8
        and group["weight_decay"] == 0.1
        and group["fused"] is True
        and not group["amsgrad"]
        and not group["maximize"]
        and group["lr"] == (0.00055 if step == 16384 else RATE),
        "Unexpected AdamW settings",
    )
    for p in group["params"]:
        row = opt.state[p]
        require(
            float(row["step"]) == step
            and all(
                row[k].shape == p.shape
                and row[k].dtype == torch.float32
                and torch.isfinite(row[k]).all()
                for k in ("exp_avg", "exp_avg_sq")
            ),
            "Incomplete inherited AdamW state",
        )


def committed(root, contract):
    """Authenticate the current slot and all its antecedent records."""
    head = read(root / "head.json")
    n = head["round"]
    require(
        type(n) is int and 257 <= n <= 272 and head["slot"] == f"slot{n % 2}",
        "Wrong head",
    )
    path = root / (head["slot"] + ".pt")
    require(not path.is_symlink() and file_sha256(path) == head["sha256"], "Wrong slot")
    state = load_checkpoint(path)
    meta = state["meta"]
    require(
        meta["contract"] == contract
        and digest(meta) == head["digest"]
        and meta["round"] == n
        and meta["step"] == 64 * n
        and set(state) == {"meta", "q4", "optimizer", "weights", "rng", "cuda_rng"}
        and state["q4"]["committed"] == meta["step"],
        "Wrong study state",
    )
    link = file_sha256(root / "conversion.json")
    for i in range(257, n + 1):
        folder = root / f"r{i:06d}"
        link = digest(
            [
                link,
                file_sha256(folder / "training.json"),
                file_sha256(folder / "assessment.json"),
            ]
        )
    require(meta["chain"] == link, "Broken measurement chain")
    return head, state


def inputs_signature(examples):
    h = hashlib.sha256()
    for i, e in enumerate(examples):
        h.update(canonical([i // 32, e["lesson_id"]]))
        for name in ("tokens", "targets", "mask"):
            b = bytes(e[name])
            h.update(len(b).to_bytes(4, "big"))
            h.update(b)
    return h.hexdigest()


def check_capacity(args):
    require(time.time() + 180 < args.reserved_until, "End of independent allocation")
    require(shutil.disk_usage(args.run.parent).free >= 50 * 2**30, "Storage reserve")
    mem = Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]
    require(int(mem) >= 20 * 1024**2, "RAM reserve")
    free, _ = torch.cuda.mem_get_info()
    require(free + torch.cuda.memory_reserved() >= 6 * 2**30, "GPU reserve")
    for kind in ("io", "memory"):
        psi = Path("/proc/pressure", kind).read_text().split()[1].split("=")[1]
        require(float(psi) < 8, "Shared resource pressure")


class CarryStudy:
    def __init__(self, args):
        self.args = args
        self.root = args.run

    def bind(self, h, policy):
        a = self.args
        require(
            h.args is a
            and a.update_study == "q4-direct"
            and not a.balanced
            and (a.batch, a.examples, a.rounds, a.budget) == (32, 2048, 32, 2048)
            and sum(p.numel() for p in h.net.parameters()) == 30482944,
            "Expected a 30.48M direct Q4 continuation",
        )
        self.h = h
        self.feedback = Feedback(h.net, a.seed, a.arm, step=16384, observe=64)
        self.config = {
            "protocol": protocol(),
            "arm": a.arm,
            "seed": a.seed,
            "parent": PARENTS[a.seed],
            "history": MANIFESTS[a.seed],
            "policy": policy,
            "bank": digest(h.school.manifest),
            "pilot": "separate-backend-smoke-v1",
            "runtime_initial": h.initial,
            "revision": a.revision,
            "torch": str(torch.__version__),
            "device": torch.cuda.get_device_name(0),
            "precision": "BF16 autocast, FP32 parameters and moments",
        }
        self.contract = digest(self.config)
        return self.contract

    def load(self):
        a = self.args
        base, self.first, parent, receipt = read_history(a.history, a.seed)
        self.first_hash = digest(self.first)
        if (self.root / "head.json").exists():
            require(
                read(self.root / "config.json") == self.config,
                "Wrong run configuration",
            )
            head, state = committed(self.root, self.contract)
            require(
                state["meta"]["round"] <= a.until,
                "Cannot move observation boundary backwards",
            )
            torch.set_rng_state(state["rng"])
            torch.cuda.set_rng_state(state["cuda_rng"])
            return head, state
        require(not any(self.root.iterdir()), "Need an empty pilot destination")
        with tempfile.TemporaryDirectory() as tmp:
            state = immutable_copy(a.parent, Path(tmp) / "copy.pt", PARENTS[a.seed])
        meta = state["meta"]
        inherited = digest(
            [
                self.config["policy"],
                "research-only-v1",
                meta["initial"],
                "constant-warm64",
            ]
        )
        require(
            meta["contract"] == base["contract"] == inherited
            and meta["initial"] == base["initial"]
            and meta["round"] == 256
            and meta["step"] == 16384
            and meta["passed"] == parent["passed"]
            and meta["tokens"] == parent["row"]["tokens"]
            and meta["candidate"]["candidate_sha256"] == receipt["candidate_sha256"]
            and set(state) == {"meta", "weights", "optimizer"},
            "Unmatched parent",
        )
        meta["contract"] = self.contract
        (self.root / "config.json").write_bytes(canonical(self.config))
        return {"digest": digest(meta)}, state

    def baseline(self, meta, replay, validation, lessons, excluded):
        h = self.h
        check_opt(h.opt, h.step)
        if h.round > 256:
            require(replay[0] == meta["passed"], "Resumed answers changed")
            return
        fresh = [(i, v) for i, v, _ in probe(h, 257, excluded)]
        familiar = familiar_panel(self.first, lessons)

        def scores(v):
            return {
                name: {"passed": hits, "loss": loss}
                for name, (hits, loss) in (
                    ("frozen", v),
                    ("familiar", score(h.net, familiar, 2048)),
                    ("fresh", score(h.net, fresh, 2048)),
                )
            }

        m = {
            "config": self.contract,
            "original": meta["passed"],
            "parent": identity(h.net),
            "before": scores(replay),
            "original_initial": meta["initial"],
            "optimizer": fingerprint(h.opt.state_dict()),
            "replay_equal": (replay[0] == meta["passed"]),
            "familiar": digest(self.first),
            "fresh": digest(sorted(i for i, _ in fresh)),
        }
        self.feedback.convert()
        m.update(
            converted=identity(h.net),
            after=scores(score(h.net, validation, 2048)),
            storage=storage(h),
            rounding=fingerprint(self.feedback.gen.get_state()),
        )
        require(
            m["optimizer"] == fingerprint(h.opt.state_dict()),
            "Conversion altered moments",
        )
        meta["chain"] = digest(m)
        (self.root / "conversion.json").write_bytes(canonical(m))
        print(
            "CONVERSION",
            m["replay_equal"],
            len(replay[0]),
            len(m["after"]["frozen"]["passed"]),
            flush=True,
        )

    def start(self):
        check_capacity(self.args)
        self.start_time = time.monotonic()
        self.start_event = torch.cuda.Event(enable_timing=True)
        self.start_event.record()
        self.feedback.events.clear()
        self.feedback.observer_seconds = 0.0

    def observe(self, examples):
        require(len(examples) == 2048, "Wrong number of lessons")
        self.signature = inputs_signature(examples)

    def record(self, details, meta, path, receipt):
        h = self.h
        q = self.feedback
        check_opt(h.opt, h.step)
        require(
            h.step == 64 * h.round == q.step_index
            and receipt["steps"] == 64
            and {v["layer"] for v in q.events} == set(q.params)
            and len(q.events) == len(q.params)
            and all(v["step"] == h.step - 63 for v in q.events),
            "Missing optimizer sample",
        )
        end = torch.cuda.Event(enable_timing=True)
        end.record()
        end.synchronize()
        details["feedback"] = {
            "config": self.contract,
            "inputs": self.signature,
            "rate": RATE,
            "stages": storage(h),
            "events": q.events,
            "device_interval_seconds": self.start_event.elapsed_time(end) / 1000,
            "observer_cpu_dispatch_seconds": q.observer_seconds,
            "rounding": fingerprint(q.gen.get_state()),
            "peak_reserved": torch.cuda.max_memory_reserved(),
        }
        meta["chain"] = digest(
            [meta["chain"], file_sha256(path / "training.json"), digest(details)]
        )

    def seal(self, packet):
        packet.update(rng=torch.get_rng_state(), cuda_rng=torch.cuda.get_rng_state())

    def receipt(self, slot, meta):
        path = self.root / (slot + ".pt")
        sig = file_sha256(path)
        require(
            path.with_suffix(".sha256").read_text().split() == [sig, path.name],
            "Unverified write",
        )
        return {
            "round": meta["round"],
            "sha256": sig,
            "bytes": path.stat().st_size,
            "host_high_water": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            * 1024,
            "inclusive_seconds": time.monotonic() - self.start_time,
        }


def main():
    p = argparse.ArgumentParser()
    for key in ("bank", "parent", "history", "run"):
        p.add_argument(key, type=Path)
    p.add_argument("--arm", required=True, choices=ARMS)
    p.add_argument("--seed", required=True, type=int, choices=PARENTS)
    p.add_argument("--until", required=True, type=int, choices=(257, 258))
    p.add_argument("--reserved-until", required=True, type=int)
    p.add_argument("--revision", required=True)
    p.set_defaults(
        profile="small",
        examples=2048,
        batch=32,
        budget=2048,
        rounds=32,
        balanced=False,
        screen=False,
        update_study="q4-direct",
    )
    args = p.parse_args()
    require(
        HASH.fullmatch(args.revision.ljust(64, "0")) and len(args.revision) == 40,
        "Expected git revision",
    )
    require(
        not any(
            args.run.resolve().is_relative_to(x.resolve())
            for x in (args.bank, args.history, args.parent.parent)
        ),
        "Keep outputs isolated",
    )
    require(
        os.environ.get("CUDA_VISIBLE_DEVICES")
        and torch.cuda.device_count() == 1
        and torch.cuda.is_bf16_supported(),
        "Allocate one BF16-capable GPU",
    )
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(2)
    torch.cuda.set_per_process_memory_fraction(0.65)
    args.carry = CarryStudy(args)
    check_capacity(args)
    run(args)


if __name__ == "__main__":
    main()
