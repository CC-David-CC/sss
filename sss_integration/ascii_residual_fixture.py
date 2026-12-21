"""Private, deterministic CPU regression study using the SSS selector, host and scorer."""

import argparse
import os
import resource
import shutil
import stat
import subprocess
import tempfile
import time
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import torch

from sss.guard import SkillGuardRunner, SkillTree
from sss.records import canonical, digest, file_sha256
from sss.suites.ascii_school.chat import text
from sss.suites.ascii_school.exercises import question, rand
from sss.suites.ascii_school.residual import (
    ARMS,
    RATE,
    SEEDS,
    VERSION,
    plan,
    validate_plan,
)
from sss.suites.ascii_school.school import CHECKER, School, node, verify

from .ascii_research import score
from .ascii_residual import Feedback, fingerprint
from .ascii_school_cuda import (
    Host,
    Small,
    identity,
    load_checkpoint,
    make_opt,
    save_checkpoint,
)

SHAPE = (1, 32, 64, 1, 1, 2, 1)
HORIZON = 4
BATCH = 8
STEPS = 4
WARM = 24
PARENT_STEP = STEPS * WARM


def immutable_copy(src, dst, expected):
    """Read only an explicitly sealed named parent. Reject races and aliasing."""

    def check():
        sig = src.with_suffix(".sha256")
        if src.name != "parent.pt" or src.resolve() != src.absolute():
            raise ValueError("Require a concrete sealed parent")
        stats = [p.lstat() for p in (src, sig)]
        if any(
            s.st_mode & 0o222 or not stat.S_ISREG(s.st_mode) or s.st_nlink != 1
            for s in stats
        ):
            raise ValueError("Parent must be an independent read-only snapshot")
        if (
            sig.read_text().split() != [expected, src.name]
            or file_sha256(src) != expected
        ):
            raise ValueError("Parent hash mismatch")
        return [
            (s.st_dev, s.st_ino, s.st_size, s.st_ctime_ns, s.st_mtime_ns) for s in stats
        ]

    before = check()
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        copy = Path(tmp) / "parent.pt"
        shutil.copyfile(src, copy)
        if file_sha256(copy) != expected or before != check() or copy.samefile(src):
            raise ValueError("Parent changed while copying")
        with dst.open("xb") as out, copy.open("rb") as inp:
            shutil.copyfileobj(inp, out)
    if file_sha256(dst) != expected:
        raise ValueError("Destination changed")
    with dst.with_suffix(".sha256").open("x") as f:
        f.write(f"{expected}  {dst.name}\n")
    return load_checkpoint(dst)


def panels():
    lessons = {}
    pools = {}
    seen = set()
    cases = {
        k: {}
        for k in ["frozen", "familiar", *[f"fresh{i}" for i in range(HORIZON + 1)]]
    }
    leaves = []
    for skill in ("equal", "count"):
        leaf = node("ascii." + skill, skill)
        leaves.append(leaf)
        pools[skill] = []
        for split, n in [
            ("practice", 64),
            ("frozen", 12),
            ("blind", 1),
            *((f"fresh{i}", 8) for i in range(HORIZON + 1)),
        ]:
            rng = rand(f"residual-fixture/{skill}/{split}")
            for i in range(n):
                row = question(rng, skill, i)
                key = row["id"]
                if key in seen:
                    raise ValueError("Panel overlap")
                seen.add(key)
                if split == "practice":
                    lesson = {"row": row, "skill_id": leaf["id"]}
                    lid = digest(lesson)
                    lessons[lid] = lesson
                    pools[skill].append(lid)
                    leaf["practice_lesson_ids"].append(lid)
                    if i < 8:
                        cases["familiar"][key] = (skill, verify(row))
                else:
                    if split in ("frozen", "blind"):
                        leaf["validation" if split == "frozen" else "blind"].append(
                            {
                                "id": key,
                                "prompt": text(row["items"][0]),
                                "checker": {**CHECKER, "case_id": digest(row)},
                            }
                        )
                    if split != "blind":
                        cases[split][key] = (skill, verify(row))
    tree = SkillTree(
        {
            "schema": 1,
            "model_contract_id": digest([SHAPE, VERSION]),
            "nodes": [node("ascii", "ASCII", None), *leaves],
        }
    )
    selector = SkillGuardRunner(Host.train, tree, None, round_examples=BATCH * STEPS)
    return selector, lessons, pools, cases


def host(seed):
    torch.manual_seed(seed)
    # The existing host's regular constructor allocates CUDA and a private bank.
    h = Host.__new__(Host)
    h.args = SimpleNamespace(budget=256)
    h.net = Small(*SHAPE)
    h.net.training_dtype = torch.float32
    h.peak = 0.004
    h.schedule = lambda step, steps, peak: peak
    h.total_steps = STEPS * (WARM + HORIZON)
    h.opt = make_opt(h.net, h.peak)
    h.last = {"candidate_sha256": identity(h.net)}
    h.step = h.round = 0
    return h


def train(h, cursor, bank, path):
    selector, lessons, pools, _ = bank
    selector.assert_frozen()
    ids = selector._select(pools, sorted(pools), cursor, [])
    examples = [School.example(lessons[k], k) for k in ids]
    request = {"lesson_ids": ids, "batch_size": BATCH, "steps": STEPS}
    h.train(request, examples, path, h.last, None)
    return digest([[e["lesson_id"], e["mask"].hex()] for e in examples])


def evaluate(h, bank, i):
    panels = bank[3]
    out = {}
    for split, name in (
        ("frozen", "frozen"),
        ("familiar", "familiar"),
        ("fresh", f"fresh{i}"),
    ):
        rows = panels[name]
        passed, loss = score(h.net, [(k, v[1]) for k, v in rows.items()], 256)
        if split == "frozen":
            bank[0].tree.assess(
                [{"id": k, "passed": k in passed} for k in rows], "validation"
            )
        out[split] = {
            "passed": passed,
            "items": {k: v[0] for k, v in rows.items()},
            "loss": loss,
            "exact": len(passed),
            "total": len(rows),
        }
    return out


def prepare(seed, bank, root):
    root.mkdir(mode=0o700)
    h = host(seed)
    cursor = Counter()
    for i in range(WARM):
        train(h, cursor, bank, root / f"warm-{i}")
    packet = {
        "weights": h.net.state_dict(),
        "optimizer": h.opt.state_dict(),
        "seed": seed,
        "step": h.step,
        "cursor": dict(cursor),
        "candidate": identity(h.net),
        "rng": torch.get_rng_state(),
    }
    save_checkpoint(root, "parent", packet, 0)
    for suffix in ("pt", "sha256"):
        (root / f"parent.{suffix}").chmod(0o400)
    return file_sha256(root / "parent.pt")


def size(obj):
    if torch.is_tensor(obj):
        return obj.nbytes
    if isinstance(obj, dict):
        return sum(map(size, obj.values()))
    if isinstance(obj, (tuple, list)):
        return sum(map(size, obj))
    return 0


def storage(h):
    q = h.q4
    return {
        "weight_codes": sum(x["data"].nbytes for x in q.codes.values()),
        "weight_scales": sum(x["scale"].nbytes for x in q.codes.values()),
        "carry_codes": sum(
            x["data"].nbytes for parts in (q.carry or {}).values() for x in parts
        ),
        "carry_scales": sum(
            size(x.get("scale")) for parts in (q.carry or {}).values() for x in parts
        ),
        "dense_and_buffer": size(
            {k: v for k, v in h.net.state_dict().items() if k not in q.params}
        ),
        "moments": sum(
            size(st["exp_avg"]) + size(st["exp_avg_sq"]) for st in h.opt.state.values()
        ),
        "optimizer_counters": sum(size(st["step"]) for st in h.opt.state.values()),
        "decoded_matrices": sum(p.nbytes for p in q.params.values()),
        "fp32_gradient_capacity": sum(p.nbytes for p in h.net.parameters()),
        "sampled_matrix_staging_bound": max(p.nbytes for p in q.params.values())
        if q.interval and q.carry
        else 0,
        "activation_peak": None,
        "gpu_peak": None,
        "energy": None,
    }


def restore(h, packet, config, i):
    if (
        packet["config"] != digest(config)
        or packet["step"] != PARENT_STEP + i * STEPS
        or packet["round"] != i
    ):
        raise ValueError("Resume identity mismatch")
    q = h.q4
    missing = h.net.load_state_dict(packet["weights"], strict=False)
    if set(missing.missing_keys) != set(q.params) or missing.unexpected_keys:
        raise ValueError("Invalid dense exclusions")
    q.restore(packet["q4"], step=packet["step"])
    h.opt.load_state_dict(packet["optimizer"])
    if identity(h.net) != packet["candidate"] or any(
        int(s["step"]) != packet["step"] for s in h.opt.state.values()
    ):
        raise ValueError("Wrong optimizer or model")
    torch.set_rng_state(packet["rng"])
    h.last = {"candidate_sha256": identity(h.net)}
    h.step = packet["step"]
    h.round = WARM + i
    h.peak = RATE
    return Counter(packet["cursor"])


def save_round(folder, h, cursor, config, i, assessment, previous):
    q = h.q4
    state = {
        "step": h.step,
        "round": i,
        "config": digest(config),
        "cursor": dict(cursor),
        "rng": torch.get_rng_state(),
        "candidate": identity(h.net),
        "optimizer": h.opt.state_dict(),
        "q4": q.save(),
        "weights": {k: v for k, v in h.net.state_dict().items() if k not in q.params},
    }
    save_checkpoint(folder, "state", state, 0)
    path = folder / "state.pt"
    assessment["checkpoint_bytes"] = path.stat().st_size
    assessment["checkpoint"] = file_sha256(path)
    assessment["state"] = fingerprint(state)
    assessment["observer_s"] = q.observer_seconds
    assessment["rss_peak_bytes"] = (
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    )
    assessment["previous"] = previous
    assessment["trace"] = q.events
    assessment["wall_s"] = time.perf_counter() - assessment.pop("start")
    (folder / "assessment.json").write_bytes(canonical(assessment))
    commit = {
        k: file_sha256(folder / k)
        for k in ("assessment.json", "training.json", "state.pt", "state.sha256")
    }
    (folder / "commit.json").write_bytes(canonical(commit))
    q.events = []
    q.observer_seconds = 0
    return digest(commit)


def run_arm(
    parent, root, bank, seed, arm, parent_sha, source_sha, *, observe=1, restart=True
):
    root.mkdir(mode=0o700)
    m = immutable_copy(parent, root / "parent.pt", parent_sha)
    h = host(seed)
    h.net.load_state_dict(m["weights"])
    h.opt.load_state_dict(m["optimizer"])
    if (
        m["seed"] != seed
        or m["step"] != PARENT_STEP
        or identity(h.net) != m["candidate"]
    ):
        raise ValueError("Wrong seed or parent")
    torch.set_rng_state(m["rng"])
    cursor = Counter(m["cursor"])
    h.step = m["step"]
    h.round = WARM
    h.peak = RATE
    parent_eval = evaluate(h, bank, 0)
    h.q4 = Feedback(h.net, seed + 100000, arm, step=h.step, observe=observe)
    h.q4.convert()
    h.last = {"candidate_sha256": identity(h.net)}
    after = evaluate(h, bank, 0)
    config = {
        "version": VERSION,
        "arm": arm,
        "residual": ARMS[arm],
        "study": "residual",
        "stage": "synthetic continuation",
        "device": "CPU",
        "shape": list(SHAPE),
        "model": "Tiny ASCII",
        "seed": seed,
        "rounding_seed": seed + 100000,
        "data": "residual-fixture",
        "schedule": "quarter",
        "lr": RATE,
        "steps": STEPS,
        "batch": BATCH,
        "horizon": HORIZON,
        "parent": parent_sha,
        "converted": identity(h.net),
        "observer": observe,
        "parent_step": PARENT_STEP,
        "parameters": sum(p.numel() for p in h.net.parameters()),
        "dense": h.q4.dense,
        "mapping": h.q4.shape,
        "code": source_sha,
        "optimizer": "fused AdamW",
        "compute": "FP32 train, BF16 score",
        "torch": str(torch.__version__),
        "bank": bank[0].policy_id,
    }
    start = {
        "config": config,
        "id": digest(config),
        "original": parent_eval,
        "conversion": after,
    }
    (root / "run.json").write_bytes(canonical(start))
    previous = digest(start)
    del m
    for i in range(1, HORIZON + 1):
        start_time = time.perf_counter()
        folder = root / f"r{i:06d}"
        pending = root / f".attempt-{i}"
        masks = train(h, cursor, bank, pending)
        panels = evaluate(h, bank, i)
        record = {
            "id": digest(config),
            "round": i,
            "step": h.step,
            "start": start_time,
            "coverage": masks,
            "scores": panels,
            "storage": storage(h),
        }
        previous = save_round(pending, h, cursor, config, i, record, previous)
        pending.rename(folder)
        if restart and i == 1:
            h = host(seed)
            h.q4 = Feedback(
                h.net, seed + 100000, arm, step=PARENT_STEP, observe=observe
            )
            cursor = restore(h, load_checkpoint(folder / "state.pt"), config, i)
    (root / "complete.tmp").write_bytes(
        canonical({"id": digest(config), "head": previous, "round": HORIZON})
    )
    (root / "complete.tmp").replace(root / "complete.json")
    return record


def main():
    p = argparse.ArgumentParser(
        description="CPU fixtures only. Always create a fresh output directory."
    )
    p.add_argument("output", type=Path)
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args()
    root = args.output.resolve()
    if root.is_relative_to(Path(__file__).resolve().parents[1]):
        p.error("Use a separate output root")
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    os.umask(0o077)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    campaign = plan()
    validate_plan(campaign)
    (root / "pending.json").write_bytes(canonical(campaign))
    bank = panels()
    for seed in SEEDS[:1] if args.smoke else SEEDS:
        parent = root / f"parent-{seed}"
        parent_hash = prepare(seed, bank, parent)
        for arm in ["D", "F"] if args.smoke else ARMS:
            result = run_arm(
                parent / "parent.pt",
                root / f"{seed}-{arm}",
                bank,
                seed,
                arm,
                parent_hash,
                sha,
            )
            print(
                seed,
                arm,
                result["scores"]["frozen"]["exact"],
                result["scores"]["fresh"]["exact"],
                flush=True,
            )


if __name__ == "__main__":
    main()
