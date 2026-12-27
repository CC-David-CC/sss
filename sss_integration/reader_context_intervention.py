"""Post-training counterfactuals on fixed, non-blind context probes.

Read one completed trajectory. The model and its restart remain immutable.
"""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path

import torch

from sss.suites.ascii_school.reader_context import problem
from sss.suites.ascii_school.reader_context_depth import END
from sss.suites.ascii_school.structured_teaching import MASK
from .dnpa_probe import identity
from .reader_compose import encode
from .reader_context import packing, predict
from .reader_context_depth import write_new
from .reader_substeps import initialized, verify_step
from .structured_horizon import restore
from .structured_smoke import clock


@contextmanager
def partition(net, mode):
    """Restrict cross-example links at every layer. Leave local causality intact."""
    if net.training or not torch.is_inference_mode_enabled():
        raise ValueError("Evaluation only")
    if mode not in ("open", "isolated", "without_answer", "answer_only"):
        raise ValueError("Unknown attention intervention")
    with packing(net, 2, mode != "isolated"):
        if mode in ("without_answer", "answer_only"):
            mask = net.layers[0].sequence.keywords["mask"].clone()
            # Rows 100: are the later question. Position 99 in the demonstration
            # is the displayed answer. Its hidden vector can encode the whole prompt.
            columns = slice(99, 100) if mode == "without_answer" else slice(0, 99)
            mask[100:, columns] = False
            for layer in net.layers:
                layer.sequence.keywords["mask"] = mask
        yield


@torch.inference_mode()
def pair(net, prompts, shown, mode):
    """Only the demonstration answer is provided, never the scored answer."""
    if prompts.ndim != 2 or prompts.shape != (2*len(shown), 99) or shown.ndim != 1 or not len(shown):
        raise ValueError("Need alternating demonstration and target, one shown answer per pair")
    outputs = []
    with partition(net, mode):
        for start in range(0, len(shown), 16):
            x = prompts[2*start:2*(start+16)]
            prev = torch.full_like(x[:, 0], MASK)
            prev[::2] = shown[start:start+16]
            pred = net(x, None, prev)[-1][0][1::2, 0].argmax(-1)
            prev[1::2] = pred
            stop = net(x, None, prev)[-1][0][1::2, 1].argmax(-1)
            outputs.append(torch.stack((pred, stop), 1))
    return torch.cat(outputs)


def counts(pred, truth, a, b):
    if (pred.shape != truth.shape or pred.shape != (len(a), 2) or a.shape != b.shape
            or (a == b).any() or (a == truth[:, 0]).any() or (b == truth[:, 0]).any()):
        raise ValueError("Need three distinct symbols")
    symbol, stop = (pred == truth).unbind(1)
    return dict(exact=int((symbol & stop).sum()), symbol=int(symbol.sum()), stop=int(stop.sum()),
                first=int((pred[:, 0] == a).sum()), second=int((pred[:, 0] == b).sum()))


def switches(first, second, a, b):
    """Count responses following a specific change in both conditions."""
    before, after = first[:, 0], second[:, 0]
    return dict(changed=int((before != after).sum()),
                follows=int(((before == a) & (after == b)).sum()))


def seven(net, bank, target):
    x, _, y, _, _ = bank
    z = y[:, 0].reshape(-1, 8)
    if not torch.equal(target, y[7::8]) or any(len(set(row)) != 8 for row in z.tolist()):
        raise ValueError("Expected seven distinct examples and a separate target")
    flip = torch.arange(len(x), device=x.device).reshape(-1, 8)
    flip = torch.cat((flip[:, :7].flip(1), flip[:, 7:]), 1).flatten()
    reverse = tuple(None if a is None else a[flip] for a in bank)
    pred, other = [predict(net, v, 8)[0] for v in (bank, reverse)]
    return dict(original=counts(pred, target, z[:, 0], z[:, 6]),
                reversed=counts(other, target, z[:, 6], z[:, 0]),
                tracks_first=switches(pred, other, z[:, 0], z[:, 6]),
                tracks_last=switches(pred, other, z[:, 6], z[:, 0]))


@torch.inference_mode()
def contrast(net, probes, device):
    net.eval()
    base = encode(probes["none"], device)
    solo = predict(net, base, 1)[0]
    truth = base[2]
    out = dict(n=len(solo), alone=int((solo == truth).all(1).sum()))
    for name in ("related", "unrelated"):
        rows = probes[name+"7"]
        if (rows[7::8] != probes["none"] or rows[::8] != probes[name+"1"][::2]
                or rows[7::8] != probes[name+"1"][1::2]):
            raise ValueError("Inconsistent paired prompts")
        bank = encode(rows, device)
        if not torch.equal(bank[0][::8, 1:], bank[0][1::8, 1:]):
            raise ValueError("Only the demonstration key may differ")
        x, y = bank[0], bank[2]
        a, b = y[::8, 0], y[1::8, 0]
        qa, qb = [torch.stack((z, base[0]), 1).flatten(0, 1) for z in (x[::8], x[1::8])]
        tests = dict(aa=pair(net, qa, a, "open"), ab=pair(net, qa, b, "open"),
                     ba=pair(net, qb, a, "open"), bb=pair(net, qb, b, "open"),
                     isolated=pair(net, qa, a, "isolated"),
                     without_answer=pair(net, qa, a, "without_answer"),
                     answer_only=pair(net, qa, a, "answer_only"))
        normal = predict(net, encode(probes[name+"1"], device), 2)[0]
        if not torch.equal(tests["aa"], normal):
            raise ValueError("Visible pair does not reproduce ordinary prediction")
        effects = {}
        for label, before, after in (("shown_a", "aa", "ab"), ("shown_b", "ba", "bb"),
                                     ("key_a", "aa", "ba"), ("key_b", "ab", "bb"),
                                     ("valid", "aa", "bb")):
            effects[label] = switches(tests[before], tests[after], a, b)
        out[name] = dict(pairs={k: counts(v, truth, a, b) for k, v in tests.items()},
                         changes=effects, isolated_flips=int((solo != tests["isolated"]).any(1).sum()),
                         seven=seven(net, bank, truth))
    return out


def verify_original(out, last):
    if out["n"] != 96 or out["alone"] != last["probes"]["none"]["exact"]:
        raise ValueError("Standalone score changed")
    for name in ("related", "unrelated"):
        cases = out[name]
        for suffix, results in (("1", cases["pairs"]["aa"]), ("7", cases["seven"]["original"])):
            if any(results[k] != last["probes"][name+suffix][k] for k in ("exact", "symbol", "stop")):
                raise ValueError("Visible prefix result changed")


def run(root, pin):
    from tools.residual.reader_context_depth_report import validate
    start = clock("cuda")
    run = json.loads((root/"run.json").read_text())
    seed, arm = validate(run)
    design = run["design"]
    seal = json.loads((root/f"seal-{END}.json").read_text())
    last = run["rows"][-1]
    if (pin != run["checkpoint"] or seal != dict(step=END, sha256=pin, model=last["model"])
            or design["hardware"] != torch.cuda.get_device_name(0)
            or design["torch"] != str(torch.__version__) or design["cuda"] != torch.version.cuda):
        raise ValueError("Changed runtime or missing endpoint receipt")
    _, probes, pins = problem()
    if pins != design["inputs"]:
        raise ValueError("Different development items")
    net, opt = initialized(seed, False, "cuda", False)
    old = restore(root/"restart.pt", pin, net, opt, design, False, "cuda")
    verify_step(net, opt, END)
    if old["rows"] != run["rows"]:
        raise ValueError("Endpoint differs from the archived measurements")
    data = contrast(net, probes, "cuda")
    verify_original(data, last)
    if identity(net) != last["model"]:
        raise ValueError("Weights changed")
    return dict(schema="sss.reader-context-intervention.v1", checkpoint=pin, model=last["model"],
                seed=seed, cell=arm, results=data, runtime_s=clock("cuda")-start,
                peak_allocated_B=torch.cuda.max_memory_allocated(),
                peak_reserved_B=torch.cuda.max_memory_reserved())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("endpoint", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--sha256", required=True)
    a = p.parse_args()
    if (torch.cuda.device_count() != 1 or os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8"
            or a.output.exists() or a.endpoint.resolve() in a.output.resolve().parents):
        p.error("Need one allocated GPU and new output outside the restart directory")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.cuda.set_per_process_memory_fraction(.55)
    result = run(a.endpoint, a.sha256)
    write_new(a.output, result)
    print(result["cell"], result["seed"], result["results"]["alone"], result["runtime_s"])


if __name__ == "__main__":
    main()
