"""Frozen answer-prompt exchanges at paired block boundaries, on validation only."""

import argparse
import json
from pathlib import Path
from random import Random
from time import perf_counter

import torch
from torch.nn import functional as F

from sss.records import file_sha256
from sss.suites.ascii_school.structured_replication import fingerprint
from sss.suites.ascii_school.structured_teaching import NUISANCE, RELEVANT, panels
from .dnpa_probe import identity
from .structured_confirmation import verify
from .structured_probe import behavior
from .structured_teaching import Learner, batch

CUTS = (2, 4, 6, 8)


def exchange(left, right):
    if left.shape != right.shape or left.ndim != 3 or left.size(1) != 99:
        raise ValueError("Wrong state pair")
    return (torch.cat((left[:, :-1], right[:, -1:]), 1),
            torch.cat((right[:, :-1], left[:, -1:]), 1))


def finish(net, state, cut):
    if net.training or cut not in CUTS or len(net.layers) != CUTS[-1]:
        raise ValueError("Expected frozen eight-block reader")
    for layer in net.layers[cut:]:
        state, _ = layer(state, 24, net.packet, None)
    return F.linear(net.norm(state[:, -1:]), net.token.weight)[:, 0]


def replay(logits, expected):
    if (not torch.equal(logits.argmax(-1), expected.argmax(-1))
            or not torch.allclose(logits, expected, atol=1e-4, rtol=1e-5)):
        raise ValueError("State recomputation changed output")


def bootstrap(diff):
    rng = Random(7611)
    n = len(diff)
    draws = sorted(sum(rng.choices(diff, k=n)) for _ in range(2000))
    return dict(delta=sum(diff), low=draws[49], high=draws[1949])


def summarize(left, right, a, b, x, y):
    source, donor = left.argmax(1), right.argmax(1)
    first, second = a.argmax(1), b.argmax(1)
    ok = (source == x) & (donor == y)
    inherit = (first == y) & (second == x)
    retain = (first == x) & (second == y)

    def direction(pred, base, scores, original, edited):
        correct = scores.gather(1, edited[:, None])
        rival = scores.scatter(1, edited[:, None], -torch.inf).amax(1, keepdim=True)
        own = scores.gather(1, original[:, None])
        return dict(original=int((pred == original).sum()), donor=int((pred == edited).sum()),
                    flips=int((pred != base).sum()), distinct=len(pred.unique()),
                    donor_margin=float((correct-rival).mean()), donor_minus_original=float((correct-own).mean()))

    return dict(base=int(ok.sum()), inherit=int(inherit.sum()), retain=int(retain.sum()),
                inherit_given_correct=int((ok & inherit).sum()), retain_given_correct=int((ok & retain).sum()),
                forward=direction(first, source, a, x, y), reverse=direction(second, donor, b, y, x)), inherit.int()


@torch.inference_mode()
def diagnostic(net, groups, size=8):
    if net.training or len(net.layers) != 8:
        raise ValueError("Invalid reader")
    truth, outputs, states, logits = {}, {}, {}, {}
    for name in ("original", *RELEVANT, *NUISANCE):
        tokens, truth[name], _, _ = batch([g[name] for g in groups], "cpu")
        saved, scores, decoded = [], [], []
        for part in tokens.split(size):
            stages = net(part)
            result = stages[-1][0][:, 0]
            first = result.argmax(-1)
            stop = net(part, first)[-1][0][:, 1].argmax(-1)
            decoded.append(torch.stack((first, stop), 1))
            scores.append(result)
            saved.append([stage[3] for stage in stages])
        states[name] = [torch.cat(s) for s in zip(*saved, strict=True)]
        logits[name] = torch.cat(scores)
        outputs[name] = torch.cat(decoded)
    native = behavior(outputs, truth)
    result = {}
    for i, cut in enumerate(CUTS):
        for name, cached in states.items():
            # Replaying either intact state also checks complete substitution.
            replay(torch.cat([finish(net, v, cut) for v in cached[i].split(size)]), logits[name])
        for name in (*RELEVANT, *NUISANCE):
            x, y = exchange(states["original"][i], states[name][i])
            a, b = (torch.cat([finish(net, t, cut) for t in u.split(size)]) for u in (x, y))
            left, right = logits["original"], logits[name]
            if cut == 8:
                replay(a, right)
                replay(b, left)
            row, mask = summarize(left, right, a, b, truth["original"][:, 0], truth[name][:, 0])
            result.setdefault(name, []).append((row, mask))
    edits = {}
    for name, rows in result.items():
        change = bootstrap((rows[2][1]-rows[0][1]).tolist())
        edits[name] = dict(cuts=[dict(block=cut, **pair[0]) for cut, pair in zip(CUTS, rows, strict=True)],
                           change=change)
    threshold = next((cut for i, cut in enumerate(CUTS[:-1]) if all(
        10*min(d["cuts"][i]["base"], d["cuts"][i]["inherit"]) >= 9*len(groups)
        for d in edits.values())), None)
    return dict(behavior=native, edits=edits, first_eligible=threshold)


def compare(current, original):
    return {k: current[k]-original[k] for k in ("exact", "groups", "stop", "unique")}


def run(root, seed, cell, mode, expected):
    start = perf_counter()
    path = root/"endpoint.pt"
    report = json.loads((root/"run.json").read_bytes())
    pin = json.loads((root/"save-12288.json").read_bytes())
    if pin != report["overhead"][-1] or pin["checkpoint"] != expected or file_sha256(path) != expected:
        raise ValueError("Different checkpoint")
    state = torch.load(path, weights_only=True, map_location="cpu")
    groups = panels()["validation"]
    verify(state, report, seed, cell, mode, fingerprint(groups))
    net = Learner(cell.startswith("packet"))
    net.load_state_dict(state["net"])
    net.eval()
    if identity(net) != state["model"] or len(state["opt"]["state"]) != len(list(net.parameters())):
        raise ValueError("Unmatched reader")
    checked = perf_counter()
    result = diagnostic(net, groups)
    elapsed = perf_counter()-checked
    if identity(net) != state["model"] or file_sha256(path) != expected:
        raise ValueError("Model changed")
    return dict(seed=seed, cell=cell, mode=mode, model=state["model"], endpoint=expected,
                panel=state["design"]["validation"], device="cpu", torch=str(torch.__version__), batch=8,
                probe_s=elapsed, total_s=perf_counter()-start,
                cpu_minus_gpu=compare(result["behavior"], report["rows"][-1]["stages"][-1]), **result)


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
    print(a.seed, a.cell, a.mode, result["cpu_minus_gpu"], result["first_eligible"], result["total_s"])
    for name, item in result["edits"].items():
        print(name, [(r["base"], r["inherit"], r["retain"]) for r in item["cuts"]], item["change"])


if __name__ == "__main__":
    main()
