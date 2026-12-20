"""Recompute each dense checkpoint, requiring the original weight and score receipts."""

import argparse
import json
import tempfile
from pathlib import Path
import torch
from sss.records import digest, canonical
from sss_integration.ascii_round_quant import GGML, fixtures, evaluate
from sss_integration.ascii_school_cuda import Host, load_checkpoint, identity
from sss.suites.ascii_school.school import School


def run(args):
    args.batch = 32
    args.rounds = 32
    args.profile = "small"
    args.screen = False
    args.budget = args.examples = 2048
    h = Host(args)
    pairs, skills = fixtures(args.bank)
    codec = GGML(args.library)
    factor = 1 if args.mode == "constant" else 0.25
    h.schedule = lambda step, steps, peak: peak * factor * min(1, step / 64)
    if args.parent:
        packet = load_checkpoint(args.parent)
        meta = packet["meta"]
        h.net.load_state_dict(packet["weights"])
        h.opt.load_state_dict(packet["optimizer"])
        h.round, h.step, h.last = meta["round"], meta["step"], meta["candidate"]
        if (
            identity(h.net) != h.last["candidate_sha256"]
            or meta["initial"] != h.initial
        ):
            raise ValueError("Different starting point")
    if args.mode == "quarter" and h.round != 256:
        raise ValueError("Quarter rate begins after 256")
    args.out.mkdir(parents=True, exist_ok=True, mode=0o700)
    import copy

    probe = copy.deepcopy(h.net)
    while h.round < args.end:
        prefix = f"r{h.round + 1:06d}"
        folder = args.source / prefix
        receipt = json.loads((folder / "training.json").read_bytes())
        assessment = json.loads((folder / "assessment.json").read_bytes())
        ids = assessment["selection"]
        if digest(ids) != receipt["selection"]:
            raise ValueError("Selection changed")
        with tempfile.TemporaryDirectory() as tmp:
            cand = h.train(
                dict(lesson_ids=ids, batch_size=32, steps=64),
                [School.example(h.school.lessons[k], k) for k in ids],
                Path(tmp) / "trial",
                h.last,
                None,
            )
        if cand["candidate_sha256"] != receipt["candidate_sha256"]:
            raise ValueError("Divergent replay " + prefix)
        state = {k: v.cpu() for k, v in h.net.state_dict().items()}
        results = evaluate(
            probe, state, set(assessment["passed"]), pairs, skills, codec
        )
        row = dict(
            candidate=cand["candidate_sha256"],
            ggml=codec.sha,
            seed=args.seed,
            round=h.round,
            schedule=args.mode,
            scores=results,
        )
        tmp = args.out / (prefix + ".pending")
        tmp.write_bytes(canonical(row))
        tmp.replace(args.out / (prefix + ".json"))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("bank", "library", "source", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--end", type=int, required=True)
    p.add_argument("--parent", type=Path)
    p.add_argument("--mode", choices=("constant", "quarter"), default="constant")
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(2)
    torch.cuda.set_per_process_memory_fraction(0.08)
    run(p.parse_args())
