"""Localize the benefit of a second read with matched half-depth and conflict controls."""

import argparse
import json
from pathlib import Path
from random import Random
from time import monotonic

import torch
from torch.nn import functional as F

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_mixed import audit, groups
from sss.suites.ascii_school.reader_ports import alphabet
from .dnpa_probe import identity
from .reader_readback import bins, compare, decisions
from .reader_transfer import VARIANTS, WIDTH, decode, score
from .structured_teaching import Learner, batch

MODES = dict(free=(None, None), hard=("hard", "hard"), soft=("soft", "soft"),
             reverse=("reverse", "reverse"), first=("first", "first"),
             oracle=("oracle", "oracle"), wrong=("wrong", "wrong"),
             early=("hard", None), late=(None, "hard"),
             early_wrong=("reverse", None), late_wrong=(None, "reverse"),
             native_first=("hard", "reverse"), native_last=("reverse", "hard"))
PAIRS = (("early", "late"), ("free", "hard"), ("hard", "early"), ("hard", "late"),
         ("early_wrong", "early"), ("late_wrong", "late"), ("early", "native_first"),
         ("late", "native_last"), ("hard", "native_first"), ("hard", "native_last"),
         ("native_first", "native_last"))


def generate(net, tokens, options, pattern):
    if net.training or len(net.layers) != 8 or len(pattern) != 2:
        raise ValueError("Need eight frozen blocks and two halves")
    if pattern[0] == pattern[1]:
        return decode(net, tokens, None if pattern[0] is None else options[pattern[0]])

    def replace(patch):
        def inject(module, args):
            x, n, packet, old = args
            if old is not None or module.training:
                raise ValueError("Unexpected intervention")
            return x, n, packet, patch
        return inject

    handles = []
    try:
        for i, layer in enumerate(net.layers):
            name = pattern[i//4]
            if name is not None:
                handles.append(layer.register_forward_pre_hook(replace(options[name])))
        return decode(net, tokens)
    finally:
        for h in handles:
            h.remove()


def interval(values):
    if len(values) != 12 or any(type(x) != int or abs(x) > 16 for x in values):
        raise ValueError("Wrong pair blocks")
    rng = Random(7511)
    totals = sorted(sum(rng.choices(values, k=12)) for _ in range(2000))
    return dict(pairs=values, delta=sum(values), low=totals[49], high=totals[1949])


@torch.inference_mode()
def evaluate(net, seed, prior):
    data = groups(seed)
    checks = audit(data, seed)
    examples = [g[k] for g in data for k in VARIANTS]
    panel = digest([e.tokens() for e in examples])
    if prior["panel"] != panel or prior["controls"] != checks:
        raise ValueError("Different mixed panel")
    tokens, y, support, _ = batch(examples, "cpu")
    base = torch.isin(y[::WIDTH, 0], torch.tensor(alphabet(seed)[:12]))
    results = {name: [] for name in MODES}
    times = dict.fromkeys(MODES, 0.)
    choose = 0.
    for x, target in zip(tokens.split(64), support.split(64), strict=True):
        start = monotonic()
        _, helper, route, _ = net(x)[-1]
        options = decisions(route, helper[:, :, 2])
        choose += monotonic()-start
        oracle = F.one_hot(target, 2).float()
        options.update(oracle=oracle, wrong=1-oracle)
        for name, pattern in MODES.items():
            start = monotonic()
            results[name].append(generate(net, x, options, pattern))
            times[name] += monotonic()-start
    gold = y.view(-1, WIDTH, 2)
    scores, flags = {}, {}
    for name, pieces in results.items():
        output = torch.cat(pieces).view_as(gold)
        row, flags[name] = score(gold, output)
        if name in ("free", "hard", "soft", "reverse", "first", "oracle", "wrong"):
            original = prior["free"] if name == "free" else prior["reads"][name]["score"]
            if row != original:
                raise ValueError(f"Replay mismatch at {name}")
        hit = (output[:, 0] == gold[:, 0]).all(1)
        scores[name] = dict(score=row, base=int(hit[base].sum()), extra=int(hit[~base].sum()), seconds=times[name])
    effects = {}
    for a, b in PAIRS:
        effects[f"{b}_minus_{a}"] = dict(compare(flags[a], flags[b]), **interval(bins(data, flags[a], flags[b])))
    return dict(panel=panel, controls=checks, scores=scores, effects=effects, choose_s=choose)


def run(folder, reference, checksum):
    start = monotonic()
    if file_sha256(reference) != checksum:
        raise ValueError("Wrong mixed result")
    old = json.loads(reference.read_bytes())
    path = folder/"endpoint.pt"
    if file_sha256(path) != old["endpoint"]:
        raise ValueError("Wrong endpoint")
    state = torch.load(path, weights_only=True, map_location="cpu")
    pin = {k: old[k] for k in ("seed", "cell", "curriculum", "model", "endpoint", "device", "torch", "batch")}
    if (pin["device"] != "cpu" or pin["batch"] != 64 or pin["torch"] != str(torch.__version__)
            or state["cursor"] != 2304 or state["model"] != pin["model"]
            or any(state["design"][k] != pin[k] for k in ("seed", "cell", "curriculum"))):
        raise ValueError("Wrong frozen design")
    net = Learner(pin["cell"].startswith("packet")).requires_grad_(False).eval()
    net.load_state_dict(state["net"])
    if identity(net) != pin["model"]:
        raise ValueError("Wrong frozen state")
    del state
    ready = monotonic()
    outcome = evaluate(net, pin["seed"], old["scores"])
    if identity(net) != pin["model"] or file_sha256(path) != pin["endpoint"]:
        raise ValueError("Reader changed")
    return dict(pin, result=outcome, source=checksum, setup_s=ready-start, total_s=monotonic()-start)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("reference", type=Path)
    p.add_argument("checksum")
    p.add_argument("target", type=Path)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    result = run(a.folder, a.reference, a.checksum)
    with a.target.open("x") as f:
        print(json.dumps(result, allow_nan=False, separators=(",", ":")), file=f)
    print(file_sha256(a.target), result["total_s"], flush=True)
    print({k: z["score"]["strict"] for k, z in result["result"]["scores"].items()}, flush=True)


if __name__ == "__main__":
    main()
