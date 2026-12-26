"""Swap one projected prompt read between two requests on a frozen 24-row model."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import torch

from sss.records import file_sha256
from sss.suites.ascii_school.structured_replication import fingerprint
from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT, panels
from .dnpa_probe import identity
from .reader_residual import bootstrap
from .structured_confirmation import verify
from .structured_probe import behavior, controls
from .structured_teaching import Learner, batch

BLOCKS = (2, 4, 6)
EDITS = RELEVANT+NUISANCE
NAMES = ("original", *EDITS)


def replace(output, mode):
    if output.ndim != 3 or output.size(1) not in (99, 100):
        raise ValueError("Wrong record count")
    result = output.clone()
    if mode == "swap":
        if len(output) % 2:
            raise ValueError("Incomplete exchange")
        result[:, 98] = output[:, 98].roll(len(output)//2, 0)
    elif mode == "zero":
        result[:, 98] = 0.
    elif mode != "sham":
        raise ValueError("Unknown intervention")
    return result


def decode(net, tokens, block=None, mode=None):
    if net.training or len(net.layers) != 8 or (block is None) != (mode is None):
        raise ValueError("Expected a frozen eight-block model")
    handle, calls = None, []
    if block is not None:
        if block not in BLOCKS:
            raise ValueError("Wrong block")

        def intervene(module, args, output):
            calls.append(output.size(1))
            return replace(output, mode)

        handle = net.layers[block-1].out.register_forward_hook(intervene)
    try:
        logits = net(tokens)[-1][0][:, 0]
        first = logits.argmax(1)
        stop = net(tokens, first)[-1][0][:, 1].argmax(1)
        if handle is not None and calls != [99, 100]:
            raise ValueError("Patch did not reach both forwards")
        return torch.stack((first, stop), 1), logits
    finally:
        if handle is not None:
            handle.remove()


def hits(output, target):
    return (output == target).all(-1)


def outcome(base, changed, logits, truth):
    # Dimensions are direction, family, generated token.
    if base.shape != changed.shape or changed.shape != truth.shape or truth.shape[0] != 2:
        raise ValueError("Unmatched directions")
    before = hits(base, truth).all(0)
    own = hits(changed, truth)
    target = truth.flip(0)
    donor = hits(changed, target)
    both = donor.all(0)
    labels = target[:, :, :1]
    margins = logits.gather(-1, labels)-logits.scatter(-1, labels, -torch.inf).amax(-1, keepdim=True)
    return dict(base=int(before.sum()), inherit=int(both.sum()), retain=int(own.all(0).sum()),
                inherit_given_correct=int((both & before).sum()),
                retain_given_correct=int((own.all(0) & before).sum()),
                flips=(~hits(changed, base)).sum(1).tolist(), own=own.sum(1).tolist(),
                donor=donor.sum(1).tolist(), margin=margins.double().mean(1).flatten().tolist()), both.int()


@torch.inference_mode()
def evaluate(net, groups, size=8):
    if net.training or size < 2 or size % 2:
        raise ValueError("Invalid reader or batch")
    tokens, truth = {}, {}
    for name in NAMES:
        tokens[name], truth[name], _, _ = batch([g[name] for g in groups], "cpu")
    checks = controls(truth)

    def measure(block=None, mode=None):
        outputs = {}
        for name, x in tokens.items():
            outputs[name] = torch.cat([decode(net, part, block, mode)[0] for part in x.split(size)])
        flags = torch.stack([hits(outputs[k], truth[k]) for k in NAMES]).all(0)
        return outputs, behavior(outputs, truth), flags

    free, scores, correct = measure()
    layers, flags = {}, {}
    for block in BLOCKS:
        sham, same, _ = measure(block, "sham")
        if same != scores or any(not torch.equal(free[k], sham[k]) for k in NAMES):
            raise ValueError("Identity changed generation")
        _, removed, after = measure(block, "zero")
        change = dict(retained=int((correct & after).sum()), gained=int((~correct & after).sum()),
                      lost=int((correct & ~after).sum()))
        edits = {}
        for name in EDITS:
            outputs, logits = [], []
            for x, y in zip(tokens["original"].split(size//2), tokens[name].split(size//2), strict=True):
                pred, raw = decode(net, torch.cat((x, y)), block, "swap")
                outputs.append(torch.stack(pred.chunk(2)))
                logits.append(torch.stack(raw.chunk(2)))
            edits[name], flags[block, name] = outcome(
                torch.stack((free["original"], free[name])), torch.cat(outputs, 1), torch.cat(logits, 1),
                torch.stack((truth["original"], truth[name])))
        layers[str(block)] = dict(identity=same, removed=removed, turnover=change, edits=edits)
    effect = {k: bootstrap((flags[4, k]-flags[2, k]).tolist()) for k in RELEVANT}
    return dict(controls=checks, free=scores, layers=layers, contrast=effect)


def run(root, seed, cell, mode, expected, assessment=evaluate):
    start = perf_counter()
    path = root/"endpoint.pt"
    report = json.loads((root/"run.json").read_bytes())
    if file_sha256(path) != expected:
        raise ValueError("Changed checkpoint")
    state = torch.load(path, weights_only=True, map_location="cpu")
    groups = panels()["validation"]
    panel = fingerprint(groups)
    if seed == 7311:
        if (cell != "packet_on" or report["overhead"][-1]["checkpoint"] != expected
                or json.loads((root/"save-12288.json").read_bytes()) != report["overhead"][-1]):
            raise ValueError("Wrong reference")
        verify(state, report, seed, cell, mode, panel)
    else:
        from tools.residual.reader_credit import cells, check, design, summarize
        if (seed != 7611 or cell not in cells("route") or root.name != cell or mode != "single"
                or report["sha256"] != expected or state["design"] != report["design"]
                or state["run"]["rows"] != report["rows"] or state["cursor"] != 2304):
            raise ValueError("Wrong credit endpoint")
        check(summarize(root.parent, cell), cell, *design())
    net = Learner(cell.startswith("packet")).eval()
    net.load_state_dict(state["net"])
    opt = state["opt"]["state"]
    if (identity(net) != state["model"] or state["model"] != report["rows"][-1]["model"]
            or len(opt) != len(list(net.parameters())) or any(int(s["step"]) != state["cursor"] for s in opt.values())):
        raise ValueError("Changed model or optimizer")
    checked = perf_counter()
    result = assessment(net, groups)
    elapsed = perf_counter()-checked
    if identity(net) != state["model"] or file_sha256(path) != expected:
        raise ValueError("Changed reader")
    return dict(seed=seed, cell=cell, mode=mode, model=state["model"], endpoint=expected, panel=panel,
                device="cpu", torch=str(torch.__version__), batch=8, probe_s=elapsed,
                total_s=perf_counter()-start, **result)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("cell")
    p.add_argument("mode")
    p.add_argument("expected")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = run(a.root, a.seed, a.cell, a.mode, a.expected)
    with a.target.open("x") as f:
        json.dump(result, f, allow_nan=False, separators=(",", ":"))
    print(a.seed, a.cell, a.mode, result["free"]["groups"], result["contrast"], result["total_s"])


if __name__ == "__main__":
    main()
