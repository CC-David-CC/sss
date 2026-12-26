"""Fork the archived 7310 histories. Change only practice order within tables and/or payloads."""

import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from random import Random

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_teaching import PAYLOAD, VALUES, panels
from tools.residual.audit_structured_delayed import read
from tools.residual.structured_continuation import PRIOR, chain, history, next_steps
from .dnpa_probe import identity
from .structured_calibration import order, practice_fit
from .structured_continuation import measure, restore
from .structured_extension import write_state
from .structured_smoke import SEED, clock, restart, train
from .structured_switch import minibatch
from .structured_teaching import Learner, batch

ARMS = ("replay", "order", "binding", "joint")
POSITION = ("move", "distractors", "stationary", "fixed")


def placement(drawn, support, arm):
    """Change only practice rows. The two sparse arms share a and b."""
    n, width = drawn.shape
    if width != 24 or support.shape != (n,) or arm not in POSITION:
        raise ValueError("Wrong practice placement")
    i = torch.arange(n)
    if arm == "fixed":
        return drawn
    if arm == "stationary":
        result = drawn.clone()
        position = (drawn == support[:, None]).long().argmax(1)
        result[i, position] = drawn[i, support]
        result[i, support] = support
        return result
    other = drawn[drawn != support[:, None]].view(n, width-1)
    a, b = other[:, 0], other[:, 1]
    partner = support if arm == "move" else b
    result = torch.arange(width).repeat(n, 1)
    result[i, a] = partner
    result[i, partner] = a
    return result


def transform(bank, arm, epoch):
    """Use two independent epoch streams in canonical table order before minibatching."""
    tokens, targets, support, _ = bank
    n = len(tokens)
    if (arm not in ARMS+POSITION or not 0 <= epoch < 512 or tokens.shape != (n, 99)
            or tokens.device.type != "cpu"):
        raise ValueError("Invalid practice transform")

    def draw(name, width, enabled):
        which = 0 if arm == "fixed" and name == "order" else epoch
        rng = Random(f"rebinding-1/{name}/{which}")
        ids = range(width)
        drawn = torch.tensor([rng.sample(ids, width) for _ in range(n)])
        return drawn if enabled else torch.arange(width).expand_as(drawn)

    order = draw("order", 24, arm in ("order", "joint")+POSITION)
    if arm in POSITION:
        order = placement(order, support, arm)
    codes = draw("value", VALUES, arm in ("binding", "joint"))
    x, y = tokens.clone(), targets.clone()
    source = tokens[:, 2:-1].view(n, 24, 4)
    rows = x[:, 2:-1].view(n, 24, 4)
    rows.copy_(source.gather(1, order.unsqueeze(-1).expand_as(source)))
    rows[:, :, 3] = PAYLOAD+codes.gather(1, rows[:, :, 3]-PAYLOAD)
    y[:, :1] = PAYLOAD+codes.gather(1, targets[:, :1]-PAYLOAD)
    matches = rows[:, :, :2] == x[:, None, :2]
    hit = matches.all(-1).long()
    index = hit.argmax(-1)
    if not (torch.all(hit.sum(-1) == 1) and torch.equal(
            rows[:, :, 3].gather(1, index[:, None]), y[:, :1])):
        raise ValueError("Inconsistent transformed evidence")
    same = index == support
    answer = y[:, 0] == targets[:, 0]
    counts = dict(rows=int((order == torch.arange(24)).sum()),
                  codes=int((codes == torch.arange(VALUES)).sum()),
                  support=int(same.sum()), answer=int(answer.sum()), both=int((same & answer).sum()))
    if arm in POSITION:
        counts.update({f"placed_{j}": int(v) for j, v in enumerate(index.bincount(minlength=24))})
        # Count another row with the same answer among displaced distractors.
        moved = order != torch.arange(24)
        counts["partner_answer"] = int((moved & (order != support[:, None])
                                        & (rows[:, :, 3] == targets[:, :1])).sum())
    return (x, y, index, matches), counts


ROOT = PRIOR.parent
BASE = 294912
PARENT = "67695eae7b003f215f9671de9dc5402d19e165e838465ba92b2db87d8a47e677"


def same_reading(current, reference):
    for field, value in reference.items():
        if field not in ("train_s", "elapsed", "peak") and current[field] != value:
            raise ValueError(f"Replay diverged in {field}")
    if current["transformed"] != current["fit"]:
        raise ValueError("Different replay fit")


def prepare(branch, earlier, baseline, pin, source, device):
    paths = [ROOT/f"pair{step}.json" for step in range(147456, BASE+1, 49152)]
    prior_pair, parent = chain(paths)
    path = ROOT/"pair344064.json"
    if parent != PARENT or file_sha256(path) != pin:
        raise ValueError("Wrong reference pair")
    following, _ = chain([*paths, path])
    prior, = [r for r in prior_pair if r["branch"] == branch]
    replay, = [r for r in following if r["branch"] == branch]
    old = history(earlier, prior)
    history(baseline, replay)
    _, reference = read(baseline)
    head = {k: v for k, v in prior.items() if k not in ("rows", "milestones", "receipt")}
    receipt = prior["receipt"]
    payload = source.read(receipt["size"]+1)
    if (str(torch.__version__) != head["torch"] or receipt["cursor"] != BASE
            or len(payload) != receipt["size"] or sha256(payload).hexdigest() != receipt["sha256"]):
        raise ValueError("Bad archived state or environment")
    state = torch.load(BytesIO(payload), weights_only=True, map_location="cpu")
    del payload
    ids = order(SEED, False, next_steps(BASE)[-1]//96)
    groups = panels()
    val = groups["validation"]
    entries = [g["original"] for g in groups["practice"]]
    origin, = [r for r in json.loads(PRIOR.read_bytes())["runs"] if r["branch"] == branch]
    if (digest(ids[:BASE*8]) != head["order"] or digest(ids) != replay["order"]
            or state["model"] != old["model"] or len(entries) != 768
            or digest([asdict(entries[i]) for i in ids[:6144]]) != origin["practice"]
            or digest([{k: asdict(v) for k, v in g.items()} for g in val]) != origin["validation"]):
        raise ValueError("Changed practice, order, model or validation")
    net = Learner(True).to(device)
    opt = restore(net, state, head, BASE, device)
    return net, opt, ids, val, batch(entries, "cpu"), old, reference, receipt


def epoch_batches(bank, ids, offset, arm, device):
    epoch, remainder = divmod(offset-BASE, 96)
    if remainder:
        raise ValueError("Expected epoch boundary")
    changed, counts = transform(bank, arm, epoch)
    ready = tuple(x.to(device) for x in changed)
    return [minibatch(ready, ids, j) for j in range(offset, offset+96)], counts


def run(args, source, dest, out):
    device = "cuda"
    start = clock(device)
    net, opt, ids, val, bank, old, reference, receipt = prepare(
        args.branch, args.history, args.baseline, args.pin, source, device)
    steps = next_steps(BASE)
    canonical = tuple(x.to(device) for x in bank)
    fixed = [minibatch(canonical, ids, i) for i in range(96)]
    del canonical
    restored = clock(device)
    if any(old[k] != v for k, v in measure(net, val, fixed, device).items()):
        raise ValueError("Endpoint replay mismatch")
    checked = clock(device)
    split = restart(net, opt, epoch_batches(bank, ids, BASE, args.arm, device)[0][:2], device)
    if identity(net) != old["model"] or (split["split"], split["step"]) != (1, 2):
        raise ValueError("Bad split")
    ready = clock(device)
    info = dict(branch=args.branch, intervention=args.arm, parent=PARENT, reference=args.pin,
                model=old["model"], checkpoint=receipt["sha256"], seed=SEED, order=digest(ids),
                schedule=list(steps), torch=str(torch.__version__), split=split,
                restore_s=restored-start, check_s=checked-restored, split_s=ready-checked,
                train_tokens=(steps[-1]-BASE)*800)
    print(json.dumps(info), file=out, flush=True)
    cursor, trained, prep = BASE, 0., 0.
    for step, expected in zip(steps, reference, strict=True):
        hits, events = Counter(), []
        for offset in range(cursor, step, 96):
            before = clock(device)
            block, counts = epoch_batches(bank, ids, offset, args.arm, device)
            hits.update(counts)
            begin = clock(device)
            prep += begin-before
            events.extend(train(net, opt, b) for b in block)
            trained += clock(device)-begin
        row = measure(net, val, fixed, device)
        fit = sum(practice_fit(net, block))
        del block
        row.update(step=step, train_s=trained, prep_s=prep, transformed=fit, unchanged=dict(hits),
                   practice=torch.stack(events).mean(0).tolist(), peak=torch.cuda.max_memory_allocated(),
                   elapsed=clock(device)-start)
        print(json.dumps(row, allow_nan=False, separators=(",", ":")), file=out, flush=True)
        if args.arm == "replay":
            same_reading(row, expected)
        print(args.branch, args.arm, step, "fit", row["fit"], fit, "original", sum(row["correct"]),
              "strict", sum(row["groups"]), "elapsed", round(row["elapsed"], 2), flush=True)
        cursor = step
    return write_state(net, opt, cursor, info, device, dest)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("branch", choices=("continue", "full_ft"))
    p.add_argument("arm", choices=ARMS+POSITION)
    p.add_argument("pin")
    p.add_argument("history", type=Path)
    p.add_argument("baseline", type=Path)
    p.add_argument("--source-fd", type=int, required=True)
    p.add_argument("--checkpoint-fd", type=int, required=True)
    a = p.parse_args()
    if torch.cuda.device_count() != 1:
        raise ValueError("Expected one GPU")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.035)
    torch.cuda.reset_peak_memory_stats()
    with a.out.open("x") as out, open(a.source_fd, "rb") as src, open(a.checkpoint_fd, "wb") as dest:
        receipt = run(a, src, dest, out)
    with a.out.with_suffix(".receipt.json").open("x") as f:
        print(json.dumps(receipt, allow_nan=False), file=f)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
