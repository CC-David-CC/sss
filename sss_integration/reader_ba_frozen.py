"""Evaluate one verified 30M archive stream. No optimizer, checkpoint output or practice."""

import argparse
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from time import perf_counter

import torch

from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_ba_long import ARMS, BLOCKS, REFERENCE
from tools.residual.reader_ba_diagnostic import ADDRESS, address_controls, audit_address, original
from tools.residual.reader_ba_long import audit_block, load
from tools.residual.reader_compose import turnover
from tools.residual.reader_credit import retained as one_retained
from tools.residual.reader_ordered import audit, controls_pass, retained
from .dnpa_probe import identity
from .reader_ba_bridge import codes, contrast, panel, read, require
from .reader_compose import Composer
from .reader_compose_eval import evaluate, prepare, score


SINGLE = tuple(f"{a}_{s}" for a in ("packet", "sequence") for s in ("route", "route_shift"))


def reference(seed, cell, blocks):
    if cell in SINGLE:
        require(not blocks, "Unexpected single-operation continuation")
        runs = original(["address1.jsonl", *(f"rotation{i}.jsonl" for i in range(2, 11))], ADDRESS)
        audit_address(runs, 10)
        control = address_controls
    else:
        require(cell in ARMS and len(blocks) in (0, 1, 4), "Unregistered checkpoint")
        runs = original(["BA2.jsonl", *(f"BA-rotation{i}.jsonl" for i in (4, 6, 8))], REFERENCE)
        audit(runs, "BA", 8)
        for start, path in zip(BLOCKS, blocks):
            new = load(path)
            require(len(new) == 24, "Incomplete cohort")
            audit_block(runs, new, start)
            runs = new
        control = controls_pass
    run, = [r for r in runs if (r["design"]["seed"], r["design"]["cell"]) == (seed, cell)]
    require(control(run), "Failed software controls")
    return run


def check_private(raw, public):
    """Bind private successes and every turnover to the audited public trajectory."""
    reduced = deepcopy(raw)
    previous = {}
    for row in reduced["rows"]:
        for split, block in row["scores"].items():
            for name, item in block["cells"].items():
                flags = item.pop("groups")
                final = item["stages"][-1]
                require(len(flags) == final["common"]["families"] and sum(flags) == final["strict"]
                        and all(type(x) is int and x in (0, 1) for x in flags), "Invalid membership")
                if (split, name) in previous:
                    item["change"] = turnover(previous[split, name], flags)
                previous[split, name] = flags
    single = public["design"]["cell"] in SINGLE
    group = "familiar" if single else "omitted"
    masks = [r["scores"]["validation"]["cells"][group]["groups"] for r in raw["rows"][-2:]]
    reduced["retention"] = (one_retained if single else retained)(*masks)
    require(reduced == {k: v for k, v in public.items() if k not in ("sha256", "save_s", "elapsed")},
            "Archive readings differ")


def restore(stream, size, public, *, miniature=False):
    """Verify bytes before deserialization. Never construct or step an optimizer."""
    cfg = public["design"]
    last = public["rows"][-1]
    require(0 < size <= 400000000 and (miniature or size > 365000000), "Invalid size")
    payload = stream.read(size+1)
    require(len(payload) == size and sha256(payload).hexdigest() == public["sha256"], "Archive mismatch")
    state = torch.load(BytesIO(payload), map_location="cpu", weights_only=True)
    require(state["cursor"] == last["step"] and state["design"] == cfg and state["model"] == last["model"],
            "Different endpoint")
    check_private(state["run"], public)
    net = Composer(cfg["cell"].startswith("packet"), *((32, 64, 4, 8) if miniature else ()))
    net.load_state_dict(state["net"], strict=True)
    net.eval().requires_grad_(False)
    require(identity(net) == last["model"] and sum(p.numel() for p in net.parameters()) == cfg["parameters"]
            and (miniature or cfg["parameters"] == 30451712)
            and all(p.dtype == torch.float32 and torch.isfinite(p).all() for p in net.parameters()),
            "Wrong frozen model")
    return net, state["run"]["rows"][-1]["scores"]


@torch.inference_mode()
def direct(net, single, double, expected):
    """Call a frozen one-operation reader directly with the correct and wrong intermediate."""
    start = perf_counter()
    initial = identity(net)
    device = next(net.parameters()).device
    require(not net.training, "Training mode")
    require(evaluate(net, {"panel": single}, device)["panel"] == expected, "One-step replay mismatch")
    (prompts, _, labels, _, _), _, _, _, count = single
    (x, op, y, _, _), strata, _, _, n = double
    require(n == count and len(x) == 2*len(prompts), "Unmatched tables")
    baseline = read(net, prompts, None)["outputs"]
    elapsed = dict(replay=perf_counter()-start)
    lookup = {tuple(p): i for i, p in enumerate(prompts.tolist())}
    require(len(lookup) == len(prompts), "Repeated one-step prompt")
    # Neither trace predictions nor row labels supply the oracle key.
    keys = codes(x, op)
    calls, targets = {}, {}
    for name in ("correct", "wrong"):
        tokens = x.clone()
        tokens[:, 0], tokens[:, 1] = keys[name], op
        ids = torch.tensor([lookup[tuple(p)] for p in tokens.tolist()])
        require((torch.bincount(ids, minlength=len(prompts)) == 2).all(), "Changed one-step coverage")
        start = perf_counter()
        out = read(net, tokens, None)["outputs"]
        elapsed[name] = perf_counter()-start
        require(torch.equal(out, baseline[ids]), "Rebatching altered free outputs")
        calls[name] = dict(outputs=out)
        targets[name] = labels[ids]
    require(identity(net) == initial and torch.equal(y, targets["correct"])
            and (y[:, 0] != targets["wrong"][:, 0]).all(), "Wrong direct control")
    cells = {}
    for group, (names, idx) in strata.items():
        results = {name: score(y[idx], call["outputs"][idx, -1], names)[0] for name, call in calls.items()}
        original = idx[:, 0]
        follows = (calls["wrong"]["outputs"][original, -1] == targets["wrong"][original]).all(1)
        results["wrong_oracle"] = int(follows.sum())
        results["wrong_to_correct"] = contrast(calls["wrong"], calls["correct"], y, idx, names)
        results["passes_counts"] = (10*results["correct"]["exact"] >= 9*len(idx)
                                    and 20*results["wrong"]["exact"] <= len(idx))
        cells[group] = results
    return dict(model=initial, n=n, cells=cells, seconds=elapsed)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("cell", choices=(*ARMS, *SINGLE))
    parser.add_argument("step", type=int, choices=(2304, 12288, 49152))
    parser.add_argument("digest")
    parser.add_argument("size", type=int)
    parser.add_argument("--blocks", nargs="+", type=Path, default=[])
    args = parser.parse_args()
    start = perf_counter()
    require(not args.output.exists(), "Refusing to replace an earlier execution")
    public = reference(args.seed, args.cell, args.blocks)
    require(args.digest == public["sha256"] and args.step == public["rows"][-1]["step"], "Wrong receipt")
    require(public["design"]["torch"] == str(torch.__version__) and torch.cuda.device_count() == 1,
            "Need the original runtime and one isolated device")
    torch.use_deterministic_algorithms(True)
    torch.cuda.reset_peak_memory_stats()
    net, expected = restore(sys.stdin.buffer, args.size, public)
    net.to("cuda")
    data = tables()
    double = prepare(data, False)
    single = prepare(data, True) if args.cell in SINGLE else None
    setup = perf_counter()-start
    result = {}
    for split, prepared in double.items():
        if single is None:
            result[split] = panel(net, prepared, expected[split], validation=split == "validation")
        else:
            result[split] = direct(net, single[split], prepared, expected[split])
        require(result[split]["model"] == public["rows"][-1]["model"], "Model changed")
    seconds = perf_counter()-start
    require(seconds <= 3600, "Exceeded assessment window")
    report = dict(seed=args.seed, cell=args.cell, step=args.step, sha256=args.digest, size=args.size,
                  torch=str(torch.__version__), device=torch.cuda.get_device_name(), batch=32, precision="FP32",
                  setup_s=setup, elapsed=seconds, peak=torch.cuda.max_memory_allocated(), results=result)
    encoded = json.dumps(report, allow_nan=False, separators=(",", ":"))
    with args.output.open("x") as stream:
        print(encoded, file=stream)


if __name__ == "__main__":
    main()
