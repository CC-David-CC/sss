"""Post-hoc linear decoding with practice labels only. Never changes generation."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from random import Random
from time import perf_counter

import torch
from torch.nn import functional as F

from sss.suites.ascii_school.reader_address import SEEDS, tables as replication
from sss.suites.ascii_school.reader_compose import tables as screen
from sss.suites.ascii_school.structured_teaching import PAYLOAD
from tools.residual.reader_address import check as check_address
from tools.residual.reader_credit import check, practice_design
from tools.residual.reader_compose import reduce
from .dnpa_probe import identity
from .reader_compose_eval import prepare, score
from .structured_teaching import Learner

NAMES = ("block2", "block4", "block6", "block8", "read4")
LABELS = ("practice", "shift", "shuffle")


def fit(x, y):
    if x.ndim != 2 or y.ndim != 2 or len(x) != len(y):
        raise ValueError("Unpaired practice data")
    x, y = x.double(), y.double()
    mx, my = x.mean(0), y.mean(0)
    centered = x-mx
    gram = centered.T @ centered
    ridge = max(1e-8, .001*float(gram.diagonal().mean()))
    rank = int(torch.linalg.matrix_rank(gram, hermitian=True))
    gram.diagonal().add_(ridge)
    weights = torch.linalg.solve(gram, centered.T @ (y-my))
    return dict(rank=rank, ridge=ridge), weights, my-mx @ weights


def predict(model, x):
    _, w, b = model
    return x.double() @ w+b


def interval(left, right):
    if left.shape != right.shape or left.shape != (1152,):
        raise ValueError("Wrong validation block")
    d = (left.int()-right.int()).reshape(48, 24).sum(1).tolist()
    rng = Random(7620)
    samples = sorted(sum(rng.choices(d, k=48)) for _ in range(2000))
    return dict(delta=sum(d), low=samples[49], high=samples[1949])


def symbols(train, val, practice, truth, idx, names):
    pred = val.argmax(-1)
    hit = pred == truth
    flags = hit[idx].all(1)
    edits = {k: dict(both=int((hit[idx[:, 0]] & hit[idx[:, j]]).sum()),
                     flips=int((pred[idx[:, 0]] != pred[idx[:, j]]).sum()))
             for j, k in enumerate(names) if j}
    gold = truth[:, None]
    margin = val.gather(1, gold)-val.scatter(1, gold, -torch.inf).amax(1, keepdim=True)
    return dict(practice=int((train.argmax(-1) == practice).sum()), strict=int(flags.sum()),
                exact=int(hit[idx[:, 0]].sum()), distinct=int(pred[idx].unique().numel()),
                margin=float(margin[idx[:, 0]].double().mean()), edits=edits), flags


def features(net, inputs, size):
    states = {k: [] for k in NAMES}
    logits = {k: [] for k in NAMES[:-1]}
    output = []

    def capture(module, args, result):
        states["read4"].append(result[:, 98].clone())

    for part in inputs.split(size):
        hook = net.layers[3].out.register_forward_hook(capture)
        try:
            stages = net(part)
        finally:
            hook.remove()
        for k, (scores, _, _, hidden) in zip(logits, stages, strict=True):
            states[k].append(net.norm(hidden[:, 98]))
            logits[k].append(scores[:, 0].clone())
        symbol = stages[-1][0][:, 0].argmax(-1)
        stop = net(part, symbol)[-1][0][:, 1].argmax(-1)
        output.append(torch.stack((symbol, stop), 1))
    return ({k: torch.cat(v) for k, v in states.items()},
            {k: torch.cat(v) for k, v in logits.items()}, torch.cat(output))


@torch.inference_mode()
def evaluate(net, data, size=16):
    if net.training:
        raise ValueError("Reader must be frozen")
    prepared = prepare(data, True)
    pbank, psets, *_ = prepared["practice"]
    vbank, vsets, *_ = prepared["validation"]
    train_ids = psets["familiar"][1][:, 0]
    names, idx = vsets["familiar"]
    px, vx = pbank[0][train_ids], vbank[0]
    py, vy = pbank[2][train_ids, 0], vbank[2][:, 0]
    if len(py) != 1536 or len(idx) != 1152:
        raise ValueError("Incorrect split")
    p, dp, pfree = features(net, px, size)
    v, dv, vfree = features(net, vx, size)
    free = score(vbank[2][idx], vfree[idx], names)[0]
    free["practice"] = int((pfree == pbank[2][train_ids]).all(1).sum())
    models, flags = {}, {}
    for key in dp:
        models[key], flags[key] = symbols(dp[key], dv[key], py, vy, idx, names)
    y = py-PAYLOAD
    variants = (y, y.roll(1), y[Random(7620).sample(range(len(y)), len(y))])
    labels = torch.cat([F.one_hot(t, 12) for t in variants], 1)
    for bank, x, gold in ((p, px, y), (v, vx, vy-PAYLOAD)):
        bank["solver"] = F.one_hot(gold, 12).float()
        bank["constant"] = torch.ones(len(x), 1)
        bank["query"] = torch.cat((F.one_hot(x[:, 0], 12), F.one_hot(x[:, 1]-12, 2)), 1).float()
    results = {}
    for k in p:
        fitted = fit(p[k], labels)
        train = predict(fitted, p[k]).chunk(3, 1)
        valid = predict(fitted, v[k]).chunk(3, 1)
        scores, success = {}, {}
        for name, a, b in zip(LABELS, train, valid, strict=True):
            scores[name], success[name] = symbols(a, b, y, vy-PAYLOAD, idx, names)
        compare = {name: interval(success["practice"], success[name]) for name in LABELS[1:]}
        if k in flags:
            compare["decoder"] = interval(success["practice"], flags[k])
        results[k] = dict(**fitted[0], scores=scores, compare=compare)
    return dict(free=free, tied=models, probes=results,
                agreements={k: int((y == t).sum()) for k, t in zip(LABELS, variants, strict=True)})


def run(root, seed, cell, expected, source):
    start = perf_counter()
    allowed = {"packet_route", "sequence_route", "packet_baseline", "sequence_baseline"}
    if seed in SEEDS:
        data = replication()
        allowed.update(("sequence_payload", "sequence_payload_shift"))
    elif seed == 7611:
        data = screen()
    else:
        raise ValueError("Wrong experiment")
    if cell not in allowed or root.name != cell:
        raise ValueError("Wrong reader")
    report = reduce(root.parent, cell)
    from tools.residual.reader_credit import retained
    masks = [json.loads((root/f"step-{i}.json").read_bytes())["scores"]["validation"]["cells"]
             ["familiar"]["groups"] for i in (1728, 2304)]
    report["retention"] = retained(*masks)
    design = practice_design(data, seed)
    if seed == 7611:
        check(report, cell, *design)
    else:
        check_address(report, seed, cell, design)
    buf = source.read(400000001)
    source.close()  # Release a FIFO reader before the CPU probe starts.
    if sha256(buf).hexdigest() != expected or report["sha256"] != expected:
        raise ValueError("Checkpoint mismatch")
    state = torch.load(BytesIO(buf), map_location="cpu", weights_only=True)
    net = Learner(cell.startswith("packet")).eval()
    net.load_state_dict(state["net"])
    opt = state["opt"]["state"]
    if (state["design"] != report["design"] or state["cursor"] != 2304
            or state["model"] != identity(net) or state["model"] != report["rows"][-1]["model"]
            or len(opt) != len(list(net.parameters())) or any(int(v["step"]) != 2304 for v in opt.values())):
        raise ValueError("Wrong state")
    begin = perf_counter()
    result = evaluate(net, data)
    if state["model"] != identity(net) or sha256(buf).hexdigest() != expected:
        raise ValueError("Changed model")
    reference = report["rows"][-1]["scores"]["validation"]["cells"]["familiar"]["stages"][-1]
    comparison = {k: result["free"][k] == reference[k] for k in ("exact", "stop", "strict", "common")}
    comparison["edits"] = all(result["free"]["edits"][k][v] == ref[v]
                              for k, ref in reference["edits"].items() for v in ("both", "flips"))
    return dict(seed=seed, cell=cell, checkpoint=expected, model=state["model"], tables=report["design"]["tables"],
                cpu_match=comparison, device="cpu", batch=16, torch=str(torch.__version__),
                probe_s=perf_counter()-begin, total_s=perf_counter()-start, **result)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("seed", type=int)
    p.add_argument("cell")
    p.add_argument("expected")
    p.add_argument("target", type=Path)
    p.add_argument("--source", type=Path)
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    with (a.source or a.root/"endpoint.pt").open("rb") as f:
        result = run(a.root, a.seed, a.cell, a.expected, f)
    with a.target.open("x") as f:
        json.dump(result, f, allow_nan=False, separators=(",", ":"))
    print(a.seed, a.cell, result["cpu_match"], result["free"]["strict"],
          [v["scores"]["practice"]["strict"] for v in result["probes"].values()], result["total_s"])


if __name__ == "__main__":
    main()
