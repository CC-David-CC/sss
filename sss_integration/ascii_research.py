"""Research only. Continuations here can never authorize promotion."""

import argparse
import json
import math
import shutil
import time
from collections import Counter
from pathlib import Path

import torch
import torch.nn.functional as F

from sss.records import canonical, digest
from sss.suites.ascii_school import interventions as study
from sss.suites.ascii_school.school import stream, verify
from sss_integration.ascii_school_cuda import (
    DENSE_SHAPES,
    PROFILES,
    Host,
    batches,
    identity,
    load_checkpoint,
    materialize,
    save_checkpoint,
)


def probe(host, index, excluded):
    key = digest([host.school.manifest, index, "fresh-v1"])
    counts = Counter()
    for split, row in stream(key, (32, 8, 8)):
        if split != "practice":
            break
        skill = row["skill"]
        if row["id"] in excluded or counts[skill] >= 8:
            continue
        counts[skill] += 1
        yield row["id"], verify(row), skill
    if sum(counts.values()) != 168:
        raise ValueError("Incomplete probe")


@torch.no_grad()
def score(net, pairs, budget):
    device = next(net.parameters()).device.type
    net.eval()
    passed = []
    loss = 0
    labels = 0
    for b in batches(pairs, budget):
        x, y = materialize([v for _, v in b], device)
        with torch.autocast(device, dtype=torch.bfloat16, enabled=getattr(net, "eval_dtype", None) != torch.float32):
            a = net(x)
            loss += float(
                F.cross_entropy(a.flatten(0, 1), y.flatten(), reduction="sum")
            )
        labels += int((y != -100).sum())
        exact = ((a.argmax(-1) == y) | (y == -100)).all(1).tolist()
        passed.extend(k for (k, _), ok in zip(b, exact) if ok)
    if not math.isfinite(loss):
        raise ValueError("Nonfinite validation")
    return sorted(passed), loss / labels


@torch.no_grad()
def decode(net):
    # Single-stream greedy decode, fixed prefix, recomputing full context.
    with torch.autocast("cuda", dtype=torch.bfloat16, enabled=getattr(net, "eval_dtype", None) != torch.float32):
        x = torch.tensor(
            [[1, 4, *b"Copy this line exactly.\nHello\n", 2, 5]], device="cuda"
        )
        for i in range(34):
            if i == 2:
                torch.cuda.synchronize()
                start = time.monotonic()
            x = torch.cat((x, net(x)[:, -1].argmax(-1, keepdim=True)), 1)
        torch.cuda.synchronize()
        return 32 / (time.monotonic() - start)


def familiar_panel(first, lessons, width=8):
    """A fixed sample of examples actually consumed in the initial round."""
    by_skill = {}
    for lesson_key in first:
        lesson = lessons[lesson_key]
        if digest(lesson) != lesson_key:
            raise ValueError("Practice row changed")
        by_skill.setdefault(lesson["skill_id"], []).append(lesson_key)
    if (
        len(set(first)) != len(first)
        or len(by_skill) != 21
        or min(map(len, by_skill.values())) < width
    ):
        raise ValueError("Incomplete first round")
    return [
        (identity, verify(lessons[identity]["row"]))
        for skill in sorted(by_skill)
        for identity in sorted(by_skill[skill])[:width]
    ]


def run(args):
    root = args.run
    root.mkdir(mode=0o700, exist_ok=True, parents=True)
    h = Host(args)
    h.schedule = lambda step, steps, peak: peak * min(1.0, step / 64)
    guard = h.school.guard(h.train, None, round_examples=args.examples, max_rounds=32)
    lessons, pools = guard._materialize(dict(lesson_ids=[]))
    excluded = {v["row"]["id"] for v in lessons.values()} | set(h.school.tree.cases)
    validation = list(h.school.cases("validation"))
    contract = digest(
        [guard.policy_id, "research-only-v1", h.initial, "constant-warm64"]
    )
    depth = getattr(args, "depth_screen", None)
    if depth is not None:
        from .ascii_depth_screen import bind_depth

        contract = bind_depth(h, args, contract)
    if args.balanced:
        contract = digest([contract, "uniform-skill-v1"])
    mode = getattr(args, "table_practice", None)
    update = getattr(args, "update_study", None)
    start_q4 = getattr(args, "start_q4", None)
    initial_rate = getattr(args, "start_rate", None)
    if initial_rate is not None:
        if (
            initial_rate not in study.START_RATES
            or mode
            or update
            or not args.balanced
            or args.profile != "small"
        ):
            raise ValueError("Start rates require separate balanced dense runs")
        contract = digest([contract, "rate-from-start-v1", initial_rate])
    if getattr(args, "dense_shape", None):
        if args.profile != "small" or mode or update or not args.balanced:
            raise ValueError("Separate balanced runs required")
        contract = digest([contract, "dense-size-v1", args.dense_shape])
    if start_q4:
        if not args.balanced or mode or update or args.profile != "small":
            raise ValueError("Fresh Q4 requires independent balanced dense practice")
        contract = digest([contract, "from-start-v1", start_q4])
    precision = start_q4 or update
    if update:
        if args.balanced or mode or args.profile != "small":
            raise ValueError("Update studies require the original dense parent")
        contract = study.contract(contract, update)
        h.schedule = lambda step, steps, peak: peak * study.multiplier(update, step)
        if update in study.ALL_BATCHES:
            h.grouping = lambda count, size: study.paired_groups(count, size, update)
        if update in study.ARITHMETIC:
            torch.set_float32_matmul_precision("highest")
            h.net.training_dtype = (
                torch.float16 if update == "fp16-fp32" else torch.float32
            )
            if update == "fp32-fp64":
                from sss_integration.ascii_low_state import WideSums

                h.wide_sums = WideSums(h.net)
        if update == "batch64":
            args.batch = 64
    if mode in study.NEEDLE:
        from sss.suites.ascii_school.needle_practice import variants

        if (
            args.balanced or args.profile != "small"
            or depth is not None or getattr(args, "carry", None) is not None
        ):
            raise ValueError("Expected adaptive dense parent")
        mapping, replacements, added = variants(lessons, set(h.school.tree.cases), mode)
        excluded.update(added)
        contract = study.contract(contract, mode)
    elif mode:
        if not args.balanced or args.profile != "small":
            raise ValueError("Only balanced dense continuations supported")
        contract = study.contract(contract, mode)
    carry = getattr(args, "carry", None)
    if carry is not None:
        contract = carry.bind(h, guard.policy_id)
    pointer = root / "head.json"
    previous = getattr(args, "resume_shards", None)
    if previous is not None and (args.profile == "small" or not pointer.is_file()):
        raise ValueError("Explicit shard locations require a committed MoE run")
    if (mode or update) and not pointer.exists() and carry is None:
        raise ValueError("Prepare a separate research fork first")
    if carry is not None:
        h.q4 = carry.feedback
    elif precision in study.HIGH_BIT:
        from sss_integration.ascii_packed import HighBit

        h.q4 = HighBit(h.net, args.seed, study.HIGH_BIT[precision])
    elif precision in study.THREE_BIT:
        from sss_integration.ascii_packed import ThreeBit

        h.q4 = ThreeBit(h.net, args.seed)
    elif precision in study.TERNARY:
        from sss_integration.ascii_packed import Ternary

        h.q4 = Ternary(h.net, args.seed)
    elif precision in study.BINARY:
        from sss_integration.ascii_packed import Binary

        h.q4 = Binary(h.net, args.seed)
    elif precision in study.Q4_MODES:
        from sss_integration.ascii_q4 import Q4

        h.q4 = Q4(
            h.net, "q4-direct" if precision in study.LOW_STATE else precision, args.seed
        )

    def bind_state(fresh):
        if carry is not None and hasattr(carry, "bind_sums"):
            h.low_state = carry.bind_sums(h.opt, fresh=fresh)
        elif precision in study.PACKED_SUMS:
            from sss_integration.ascii_packed import PackedSums

            h.low_state = PackedSums(h.opt, study.PACKED_SUMS[precision], fresh=fresh)
        elif precision in study.LOW_STATE:
            from sss_integration.ascii_low_state import LowState

            h.low_state = LowState(h.opt, *study.LOW_STATE[precision], fresh=fresh)
            if precision in ("q4-recompute", "q4-stream"):
                from sss_integration.ascii_stream import Blocks

                h.blocks = Blocks(h.net, h.q4, h.low_state, precision == "q4-stream")

    if pointer.exists() or carry is not None:
        if carry is not None:
            head, state = carry.load()
        else:
            head = json.loads(pointer.read_bytes())
            slot = head["slot"]
        if carry is None and args.profile == "small":
            state = load_checkpoint(root / (slot + ".pt"))
        elif carry is None:
            from sss_integration.ascii_school_checkpoint import inspect

            manifest = root / (slot + ".json")
            if digest(json.loads(manifest.read_bytes())) != head["manifest"]:
                raise ValueError("Checkpoint manifest mismatch")
            net0, net1, adam = previous or (root, args.scratch, args.moments)
            state = inspect(manifest, net1, adam, resume=True, net0=net0)
        meta = state["meta"]
        if digest(meta) != head["digest"] or meta["contract"] != contract:
            raise ValueError("Wrong continuation")
        if start_q4 and "q4" not in state:
            raise ValueError("Missing packed state")
        if "q4" in state:
            missing = h.net.load_state_dict(state["weights"], strict=False)
            if set(missing.missing_keys) != set(h.q4.params) or missing.unexpected_keys:
                raise ValueError("Invalid Q4 state")
            if carry is None:
                h.q4.restore(state["q4"])
            else:
                h.q4.restore(state["q4"], step=meta["step"])
        else:
            h.net.load_state_dict(state["weights"])
        h.opt.load_state_dict(state["optimizer"])
        bind_state(False)
        if update == "no-decay":
            h.opt.param_groups[0]["weight_decay"] = 0.0
        h.step, h.round = meta["step"], meta["round"]
        h.last = meta["candidate"]
        if identity(h.net) != h.last["candidate_sha256"]:
            raise ValueError("Weight mismatch")
        del state
        replay = score(h.net, validation, args.budget)
        if carry is not None:
            carry.baseline(meta, replay, validation, lessons, excluded)
        elif replay[0] != meta["passed"]:
            raise ValueError("Validation changed")
        if carry is None and update in study.Q4_MODES and h.round == 256:
            h.q4.encode(initial=True)
            h.q4.expand()
    else:
        if start_q4:
            if any(root.iterdir()):
                raise ValueError("Expected an unused directory")
            bind_state(True)
            h.q4.encode(initial=True)
            h.q4.expand()
        passed, nll = score(h.net, validation, args.budget)
        meta = dict(
            contract=contract,
            round=0,
            step=0,
            passed=passed,
            protected=passed,
            cursors={},
            tokens=0,
            seconds=0.0,
            initial_loss=nll,
            initial=h.initial,
            best=-1,
        )
        if depth is not None:
            meta["depth_screen"] = depth
        if initial_rate is not None:
            meta["start_rate"] = initial_rate
        if start_q4:
            meta["from_start"] = dict(mode=start_q4, packed_initial=identity(h.net))
        (root / "baseline.json").write_bytes(canonical(meta))
    cursors = Counter(meta["cursors"])

    def assess(hits):
        return h.school.tree.assess(
            [dict(id=k, passed=k in hits) for k, _ in validation],
            "validation",
            meta["protected"],
        )

    familiar = None
    if carry is not None:
        familiar = familiar_panel(carry.first, lessons)
    elif h.round:
        first = json.loads((root / "r000001/assessment.json").read_bytes())["selection"]
        receipt = json.loads((root / "r000001/training.json").read_bytes())
        if digest(first) != receipt["selection"]:
            raise ValueError("First selection changed")
        familiar = familiar_panel(first, lessons)
    last = assess(set(meta["passed"]))
    while h.round < args.until:
        if carry is not None:
            carry.start()
        if depth is not None:
            args.check_capacity()
        if shutil.disk_usage(root).free < 10 * 2**30:
            raise RuntimeError("Disk reserve")
        torch.cuda.reset_peak_memory_stats()
        focus = sorted(set(last["weak_skills"]) | set(last["regressed_skills"]))
        # Uniform control retains exactly the same pool order before the first
        # qualifying skill, then isolates the effect of adaptive replay.
        ids = guard._select(
            pools, sorted(pools) if args.balanced or update or mode in study.NEEDLE else focus, cursors, []
        )
        pool = lessons
        if mode in study.NEEDLE:
            from collections import ChainMap

            ids = [mapping.get(k, k) for k in ids]
            pool = ChainMap(replacements, lessons)
        elif mode:
            from collections import ChainMap
            from sss.suites.ascii_school.table_practice import replace_tables

            ids, extra = replace_tables(ids, lessons, excluded, h.round + 1, mode)
            pool = ChainMap(extra, lessons)
        path = root / f"r{h.round + 1:06d}"
        if path.exists():
            path.rename(root / (path.name + ".partial-" + str(time.time_ns())))
        examples = [guard.make_example(pool[k], k) for k in ids]
        if carry is not None:
            carry.observe(examples)
        candidate = h.train(
            dict(
                lesson_ids=ids,
                batch_size=args.batch,
                steps=math.ceil(len(ids) / args.batch),
            ),
            examples,
            path,
            h.last,
            None,
        )
        receipt = json.loads((path / "training.json").read_bytes())
        training_peak = torch.cuda.max_memory_allocated()
        torch.cuda.reset_peak_memory_stats()
        hits, nll = score(h.net, validation, args.budget)
        last = assess(set(hits))
        fresh = list(probe(h, h.round, excluded))
        new, fresh_loss = score(h.net, [(k, v) for k, v, _ in fresh], args.budget)
        if familiar is None:
            familiar = familiar_panel(ids, lessons)
        familiar_hits, familiar_loss = score(h.net, familiar, args.budget)
        old = set(meta["passed"])
        protected = set(meta["protected"])
        if not last["regressed_ids"]:
            protected.update(hits)
        meta.update(
            round=h.round,
            step=h.step,
            candidate=candidate,
            passed=hits,
            protected=sorted(protected),
            cursors=dict(cursors),
            tokens=meta["tokens"] + receipt["tokens"],
            seconds=meta["seconds"] + receipt["seconds"],
        )
        row = dict(
            round=h.round,
            exact=len(hits),
            retained=len(old.intersection(hits)),
            lost=len(old - set(hits)),
            gained=len(set(hits) - old),
            fresh=len(new),
            fresh_loss=fresh_loss,
            familiar=len(familiar_hits),
            familiar_loss=familiar_loss,
            validation_loss=nll,
            train_loss=receipt["nll"],
            tokens=meta["tokens"],
            seconds=meta["seconds"],
            training_tps=receipt["tokens"] / receipt["seconds"],
            decode_tps=decode(h.net),
            training_peak=training_peak,
            evaluation_peak=torch.cuda.max_memory_allocated(),
            peak=max(training_peak, torch.cuda.max_memory_allocated()),
            protected_lost=len(last["regressed_ids"]),
            qualified=False,
        )
        details = dict(
            row=row,
            passed=hits,
            scores=last["scores"],
            familiar={
                k: [lessons[k]["skill_id"], k in familiar_hits] for k, _ in familiar
            },
            fresh={k: [s, k in new] for k, _, s in fresh},
            selection=ids,
        )
        if carry is not None:
            carry.record(details, meta, path, receipt)
        (path / "assessment.json").write_bytes(canonical(details))
        best = len(hits) > meta["best"]
        if best:
            meta["best"] = len(hits)
        if args.profile != "small":
            print("METRIC", json.dumps(row), flush=True)
            if h.round == args.until:
                h.checkpoint(research=meta)
                slot = f"round{h.round:02d}"
                manifest = json.loads((root / (slot + ".json")).read_bytes())
                tmp = root / "next.json"
                tmp.write_bytes(
                    canonical(
                        dict(slot=slot, digest=digest(meta), manifest=digest(manifest))
                    )
                )
                tmp.replace(pointer)
            continue
        slot = "slot" + str(h.round % 2)
        packet = dict(
            meta=meta, weights=h.net.state_dict(), optimizer=h.opt.state_dict()
        )
        if precision in study.Q4_MODES:
            packet["q4"] = h.q4.save()
            packet["weights"] = {
                k: v for k, v in packet["weights"].items() if k not in h.q4.params
            }
        if carry is not None:
            carry.seal(packet)
        save_checkpoint(root, slot, packet, 10 * 2**30)
        if best and not (mode or precision or depth):
            save_checkpoint(root, "best", packet, 10 * 2**30)
        tmp = root / "next.json"
        head = dict(slot=slot, digest=digest(meta))
        if carry is not None:
            head.update(carry.receipt(slot, meta))
        tmp.write_bytes(canonical(head))
        tmp.replace(pointer)
        print("METRIC", json.dumps(row), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("run", type=Path)
    p.add_argument("--seed", required=True, type=int)
    p.add_argument("--until", required=True, type=int, help="Observation boundary only")
    p.set_defaults(
        profile="small", examples=2048, batch=32, budget=2048, rounds=32, screen=False
    )
    torch.use_deterministic_algorithms(True)

    torch.set_num_threads(2)
    p.add_argument(
        "--balanced", action="store_true", help="Uniform skill allocation control"
    )
    p.add_argument("--start-rate", type=float, choices=study.START_RATES)
    p.add_argument("--dense-shape", choices=sorted(DENSE_SHAPES))
    p.add_argument("--profile", choices=sorted(PROFILES), default="small")
    p.add_argument("--table-practice", choices=study.TABLES)
    p.add_argument(
        "--start-q4",
        "--start-packed",
        choices=(
            "q4-direct",
            "q4-master",
            "q4-stream",
            *study.TERNARY,
            *study.THREE_BIT,
            *study.HIGH_BIT,
            "q4-sum8",
            "q1-sum4",
            "q1-bf16",
            "q4-sum4",
            "q4-both",
        ),
    )
    p.add_argument("--update-study", choices=study.UPDATES)
    p.add_argument("--scratch", type=Path)
    p.add_argument("--moments", type=Path)
    p.add_argument(
        "--resume-shards",
        type=Path,
        nargs=3,
        metavar=("NET0", "NET1", "ADAM"),
        help="Read previous MoE shards from these directories. Saves use the normal output directories.",
    )
    args = p.parse_args()
    if args.profile != "small":
        if not args.scratch or not args.moments:
            p.error("Separate scratch and optimizer directories required")
        args.budget = 1024
    torch.cuda.set_per_process_memory_fraction(
        0.12 if args.profile == "small" else 0.92
    )
    run(args)
