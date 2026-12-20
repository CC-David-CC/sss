"""Measure weight-code changes. Uses symmetric groups of 32, not a deployment codec."""

from collections import Counter
import json
from pathlib import Path
import argparse
import tempfile
import torch
from sss.records import digest
from sss.suites.ascii_school.school import School
from sss_integration.ascii_school_cuda import Host, load_checkpoint, identity


def codes(x, bits, scale=None):
    bound = (1 << (bits - 1)) - 1
    x = x.view(-1, 32)
    if scale is None:
        scale = x.abs().amax(dim=1, keepdim=True).clamp_min(1e-20) / bound
    return (x / scale).round().clamp(-bound, bound), scale


@torch.no_grad()
def compare(a, b):
    totals = Counter()
    for k, x in a.items():
        if x.ndim < 2:
            continue
        y = b[k].detach().cpu()
        if x.dtype != torch.float32 or y.dtype != torch.float32 or x.shape != y.shape:
            raise ValueError("Expected matching FP32 matrices")
        totals["weights"] += x.numel()
        totals["fp32"] += int((x != y).sum())
        totals["bf16"] += int((x.bfloat16() != y.bfloat16()).sum())
        for bits in (4, 8):
            q, s = codes(x, bits)
            r, t = codes(y, bits)
            totals[f"q{bits}_recalibrated"] += int((q != r).sum())
            totals[f"q{bits}_fixed"] += int((q != codes(y, bits, s)[0]).sum())
            totals[f"q{bits}_scale_changed"] += int((s != t).sum())
    return dict(totals)


def run(args):
    original = load_checkpoint(args.parent)
    args.profile = "small"
    args.budget = args.examples = 2048
    args.batch = args.rounds = 32
    args.screen = False
    h = Host(args)
    if original["meta"]["initial"] != h.initial or original["meta"]["round"] != 256:
        raise ValueError("Wrong parent")
    results = {}
    for mode, factor in (("constant", 1), ("quarter", 0.25)):
        root = args.root / mode / str(args.seed)
        receipt = json.loads((root / "r000257/training.json").read_bytes())
        ids = json.loads((root / "r000257/assessment.json").read_bytes())["selection"]
        if digest(ids) != receipt["selection"]:
            raise ValueError("Lesson order mismatch")
        h.net.load_state_dict(original["weights"])
        h.opt.load_state_dict(original["optimizer"])
        h.round = 256
        h.step = original["meta"]["step"]
        h.last = original["meta"]["candidate"]
        if identity(h.net) != h.last["candidate_sha256"]:
            raise ValueError("Wrong parent weights")
        h.schedule = lambda step, steps, peak: peak * factor
        first = []

        def capture(opt, inputs, kwargs):
            if not first:
                first.append(compare(original["weights"], h.net.state_dict()))

        hook = h.opt.register_step_post_hook(capture)
        with tempfile.TemporaryDirectory() as tmp:
            candidate = h.train(
                dict(lesson_ids=ids, batch_size=32, steps=64),
                [School.example(h.school.lessons[k], k) for k in ids],
                Path(tmp) / "trial",
                h.last,
                None,
            )
        hook.remove()
        if candidate["candidate_sha256"] != receipt["candidate_sha256"]:
            raise ValueError("Replay mismatch")
        final = load_checkpoint(root / "slot0.pt")
        if (
            final["meta"]["round"] != 272
            or final["meta"]["intervention"]["parent"]
            != original["meta"]["candidate"]["candidate_sha256"]
        ):
            raise ValueError("Wrong endpoint")
        results[mode] = {
            "1": first[0],
            "64": compare(original["weights"], h.net.state_dict()),
            "1024": compare(original["weights"], final["weights"]),
        }
    args.output.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("bank", "parent", "root", "output"):
        p.add_argument(name, type=Path)
    p.add_argument("--seed", type=int, required=True)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(2)
    torch.cuda.set_per_process_memory_fraction(0.1)
    run(p.parse_args())
