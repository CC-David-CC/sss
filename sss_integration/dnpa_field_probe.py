"""Reconstruct practice exactly, then score original and reversed demand separately."""

import json
import torch

from .dnpa_context import clock
from .dnpa_field_train import address, main, trajectory
from .dnpa_probe import logp
from .dnpa_regularization import full_match, read, write


@torch.no_grad()
def evaluate(run, panel):
    net = run.net
    start = clock(run.device)
    bank = {}
    for k, d in panel.items():
        values, _ = address(net, d)
        code = run.model(values).sum(2)
        output = net.greedy(code)
        target = d["answer"]
        confidence = logp(net, code, output).exp()
        truth = logp(net, code, target)
        hits = (output == target).all(-1)
        bank[k] = (code, output, target, hits, confidence, truth)
    n = len(panel["original"]["start"])
    i = torch.arange(n, device=run.device)
    low = (i // 6) % 4 == 3
    demands = dict(ready=i*0, original=1+low.long(), reversed=2-low.long())
    margins = {}
    for name in ("key", "relation", "needed"):
        base, alt = bank["original"], bank[name]
        margins[name] = (base[5] - logp(net, base[0], alt[2]), logp(net, alt[0], base[2]) - alt[5])
    results = {}
    for demand, req in demands.items():
        base, predicted, _, hits, confidence, ll = [x[i, req] for x in bank["original"]]
        all_correct = hits.clone()
        edits = {}
        for name, item in bank.items():
            if name == "original":
                continue
            state, generated, _, ok, _, _ = [x[i, req] for x in item]
            all_correct &= ok
            pair = dict(correct=int(ok.sum()), both=int((hits & ok).sum()),
                        flips=int((generated != predicted).any(-1).sum()),
                        distance=float((state - base).norm(dim=-1).mean()))
            if name in margins:
                a, b = (x[i, req] for x in margins[name])
                pair.update(before=float(a.mean()), after=float(b.mean()), directional=int(((a > 0) & (b < 0)).sum()))
            edits[name] = pair
        results[demand] = dict(correct=int(hits.sum()), groups=int(all_correct.sum()),
                               brier=float(((confidence - hits.float()) ** 2).mean()),
                               confidence=float(confidence.mean()), nll=float(-ll.mean()/5), edits=edits,
                               hit_mask=hits.int().tolist(), group_mask=all_correct.int().tolist())
    results["probe_s"] = clock(run.device) - start
    return results


def probe(path, spec, run, order, inputs, panel):
    curve = json.loads((path / "curve.json").read_text())
    history = json.loads((path / "history.json").read_text())
    if spec != curve["spec"] or len(history) != 48:
        raise ValueError("Wrong practice history")
    observations = []
    for (row, events), saved in zip(trajectory(run, order, *inputs), curve["rows"], strict=True):
        if any(saved[k] != value for k, value in row.items()):
            raise ValueError("Unmatched checkpoint")
        for e in events:
            original = history[e["version"]]
            if any(e[k] != original[k] for k in ("version", "chosen", "rows", "nll", "ready_nll", "after", "gains")):
                raise ValueError("Unmatched credit or gain")
        observations.append(dict(step=row["step"], **evaluate(run, panel)))
    if not full_match(run.snapshot(spec), read(path / "end.pt", curve["checksum"])):
        raise ValueError("Unmatched optimizer, RNG or model")
    write(path / "replay.json", dict(training=curve, observations=observations))
    print(path.name, [r["reversed"]["groups"] for r in observations], flush=True)


if __name__ == "__main__":
    main(probe)
