"""Practice replay, same-state update contrasts and separate held-out evaluation."""

from copy import deepcopy
import json

import torch

from .dnpa_context import clock
from .dnpa_drift import stats
from .dnpa_probe import agreement, development, identity, independent
from .dnpa_reader_train import STEPS, contract, main, snapshot
from .dnpa_readers import ARMS, Experiment, consume, semantic
from .dnpa_regularization import full_match, minibatch, read, write
from .dnpa_route_probe import evaluate
from .dnpa_student import batch
from .dnpa_train import schedule, score


@torch.no_grad()
def rank(model, device):
    nodes = torch.arange(256, device=device)
    coded = model.produce(torch.stack((nodes, nodes * 0, nodes), -1)[None])[0]
    energy = torch.linalg.svdvals((coded - coded.mean(0)).double()).square()
    freq = energy / energy.sum().clamp_min(1e-30)
    return float((-(freq * freq.clamp_min(1e-30).log()).sum()).exp()) if energy.sum() else 0.


def pending(run, data):
    net = run.net
    f, s, p, y = (data[k] for k in ("facts", "start", "paths", "answer"))
    packet = net.produce(f).detach()
    predictions, references, uses, targets = [], [], [], []
    for first, last in ((0, 1), (1, 0)):
        ready, _, path = consume(net, packet, f, s, p[:, first], y[:, first])
        with torch.no_grad():
            logits, edge, whole = run.head(net, packet, f, s, p[:, last], path, last,
                                          run.arm in ("shuffled", "native_shuffled"))
            use = logits.softmax(-1)
        if run.arm in ("native", "native_shuffled", "uniform"):
            if run.arm == "uniform":
                use = torch.full_like(use, 1 / use.size(1))
            signal = semantic(packet, run.anchor.produce(f), use)
        elif run.arm in ("edge", "shuffled", "edge24"):
            signal = edge
        elif run.arm == "whole":
            signal = whole
        else:
            signal = torch.zeros_like(ready)
        late, _, route = consume(net, packet, f, s, p[:, last], y[:, last])
        _, weights = net.route(f, s, p, "ste")
        joint = independent(net, packet, weights, y)
        torch.testing.assert_close((ready + late) / 2, joint, atol=1e-5, rtol=1e-4)
        idx = (p[:, last] >= 0).sum(-1) - 1
        targets.append(route[torch.arange(len(idx), device=idx.device), idx].argmax(1))
        uses.append(use.argmax(1))
        predictions.append(signal)
        references.append(late)
    result = agreement(torch.cat(predictions), torch.cat(references))
    if run.arm in ("native", "native_shuffled", "edge", "shuffled", "edge24"):
        result["terminal_use"] = int((torch.cat(uses) == torch.cat(targets)).sum())
    return result


def params(run):
    return torch.cat([x.detach().flatten() for x in run.up])


def branch(run, data, evaluation):
    """At one version branch AdamW three ways on practice only."""
    before = params(run)
    controls = {}
    for arm in ("ready", "exact"):
        other = deepcopy(run)
        other.arm = arm
        other.update(data)
        controls[arm] = other
    event = run.update(data)
    late = 1 - event["version"] % 2
    subset = {k: v[:, late:late+1] if k in ("paths", "answer", "truth") else v
              for k, v in data.items()}
    results = {}
    for arm, x in [*controls.items(), ("actual", run)]:
        results[arm] = dict(practice_pending=score(x.net, subset, "ste")[0]["nll"],
                            heldout=score(x.net, evaluation, "ste")[0]["nll"])
    for a, x in controls.items():
        results[a]["update"] = stats(params(run) - before, params(x) - before)
    return event, results


def replay(args, seed, anchor, inputs, ids, tables):
    data, edits = batch(tables, args.device), development(tables, args.device)
    order = schedule(seed, 1536, 192)
    indices = torch.tensor(order, device=args.device)
    for arm in args.arms or ARMS:
        path = args.root / f"{seed}-{arm}"
        curve = json.loads((path / "curve.json").read_text())
        log = json.loads((path / "events.json").read_text())
        spec = contract(seed, arm, ids, order, args.device)
        run = Experiment(seed, arm, anchor, args.device)
        if (spec != curve["spec"] or log["execution"] != run.name or log["packets"] != order
                or len(log["events"]) != STEPS[-1]):
            raise ValueError("Execution mismatch")
        observations = []
        for step, row in zip(STEPS, curve["rows"], strict=True):
            counter = None
            while run.step < step:
                receipt = log["events"][run.step]
                x = minibatch(inputs[0], indices[run.step])
                if run.step == step - 1:
                    event, counter = branch(run, x, data)
                else:
                    event = run.update(x)
                if any(receipt[k] != event[k] for k in ("version", "ready", "pending", "early", "rows")):
                    raise ValueError("Feedback trace mismatch")
            if (row["step"] != step or identity(run.net) != row["student"]
                    or identity(run.head) != row["predictor"]
                    or score(run.net, inputs[1], "ste")[0] != row["validation"]):
                raise ValueError("Replayed state mismatch")
            start = clock(run.device)
            result = evaluate(run.net, (data, edits), run.device)
            result.update(step=step, rank=rank(run.net, run.device),
                          pending=pending(run, data), branch=counter)
            result["probe_s"] = clock(run.device) - start
            observations.append(result)
        if not full_match(snapshot(run, spec), read(path / "end.pt", curve["checksum"])):
            raise ValueError("Replay endpoint mismatch")
        write(path / "replay.json", dict(training=curve, observations=observations))
        print(run.name, [h["all_correct"] for h in observations], flush=True)


if __name__ == "__main__":
    main(replay)
