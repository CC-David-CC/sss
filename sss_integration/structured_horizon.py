"""Fixed long validation trajectories with digest-pinned restarts and same-start forks."""

import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.structured_replication import SEEDS, fingerprint, views
from sss.suites.ascii_school.structured_schedule import BLOCK, BLOCKS, STEPS, WIDTH, indices
from sss.suites.ascii_school.structured_teaching import STOP, panels
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .structured_calibration import practice_fit
from .structured_locator import diagnostic
from .structured_probe import observe
from .structured_smoke import CELLS, clock, restart, train
from .structured_teaching import Learner, batch

PRACTICE = "6ef2c455201889f6df60d616f7674b8461b8f2a16242cf3e839b362bf25010e6"
FORKS = ("main", "answer_keep", "teach_reset", "answer_reset")


def batches(data, order, copy, device):
    # Compact device-resident training arrays, without prebuilding one Python object per step.
    rows = torch.frombuffer(data, dtype=torch.uint8).reshape(-1, WIDTH)
    rows = rows.index_select(0, torch.tensor(order)).long().to(device)
    x, y = rows[:, :-1], rows[:, -1]
    facts = x[:, 2:-1].reshape(len(x), 24, 4)
    matches = facts[:, :, :2] == x[:, None, :2]
    selected = matches.all(-1)
    support = selected.long().argmax(-1)
    chosen = facts[torch.arange(len(x), device=device), support]
    if not (selected.sum(-1) == 1).all() or not torch.equal(chosen[:, -1], y):
        raise ValueError("Wrong evidence in practice")
    if copy:
        x = torch.cat((x[:, :2], chosen, x[:, -1:]), 1)
        matches = torch.ones_like(matches[:, :1])
        support = torch.zeros_like(support)
    target = torch.stack((y, torch.full_like(y, STOP)), -1)
    return list(zip(*(t.split(8) for t in (x, target, support, matches)), strict=True))


def snapshot(model, opt, design, run, device):
    return dict(design=design, cursor=run["rows"][-1]["step"], model=identity(model),
                net=model.state_dict(), opt=opt.state_dict(), run=run, cpu=torch.get_rng_state(),
                gpu=torch.cuda.get_rng_state() if device == "cuda" else None)


def store(path, state, mutable=False):
    if path.exists() and not mutable:
        raise FileExistsError(path)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        torch.save(state, temp)
        temp.flush()
        os.fsync(temp.fileno())
    candidate = Path(temp.name)
    loaded = torch.load(candidate, weights_only=True, map_location="cpu")
    if not full_match(state, loaded):
        raise ValueError("Checkpoint readback failed")
    seal = file_sha256(candidate)
    candidate.replace(path)
    print("saved", state["cursor"], path.name, seal, flush=True)
    return seal


def restore(path, expected, model, opt, design, fork, device):
    if file_sha256(path) != expected:
        raise ValueError("Wrong checkpoint digest")
    old = torch.load(path, weights_only=True, map_location="cpu")
    source = dict(design, fork="main") if fork else design
    if old["design"] != source or old["run"]["design"] != source:
        raise ValueError("Changed design")
    cursor = old["cursor"]
    prior = old["run"]
    if (cursor != prior["rows"][-1]["step"] or fork and (cursor != 768 or design["fork"] == "main"
            or not design["cell"].endswith("_on"))):
        raise ValueError("Invalid fork or cursor")
    model.load_state_dict(old["net"])
    if old["model"] != identity(model) or old["model"] != prior["rows"][-1]["model"]:
        raise ValueError("Wrong parent identity")
    if not old["opt"]["state"]:
        raise ValueError("Missing optimizer")
    if not (fork and design["fork"].endswith("_reset")):
        opt.load_state_dict(old["opt"])
        if not full_match(opt.state_dict(), old["opt"]):
            raise ValueError("Optimizer drift")
    elif opt.state:
        raise ValueError("Expected fresh optimizer")
    torch.set_rng_state(old["cpu"])
    if device == "cuda":
        torch.cuda.set_rng_state(old["gpu"])
    if fork:
        prior.update(design=design, parent=expected, parent_model=old["model"])
    return prior


def measure(net, steps, val, step, device, locate, intervene):
    net.eval()
    now = identity(net)
    row = observe(net, val, device)
    row.update(step=step, model=now, first=practice_fit(net, steps[:6]),
               recent=practice_fit(net, steps[max(0, step-6):step]) if step else None)
    if locate:
        data = {k: batch([g[k] for g in val], device) for k in val[0]}
        row["locator"] = diagnostic(net, data, row, intervene)
    if identity(net) != now:
        raise ValueError("Probe changed weights")
    return row


def run(root, packed, cell, mode, seed, device, fork="main", parent=None, resume=None,
        *, mini=False, until=None):
    start = clock(device)
    copy = cell.endswith("_copy")
    if ((copy and mode != "repeat") or (fork != "main" and not cell.endswith("_on"))
            or bool(parent) and bool(resume) or (fork != "main" and not (parent or resume))):
        raise ValueError("Invalid training request")
    if file_sha256(packed) != PRACTICE and not mini:
        raise ValueError("Unpinned practice")
    if not resume:
        root.mkdir()
    else:
        latest = root / "restart.pt"
        if not latest.exists():
            latest = root / "parent.pt"
        if not latest.is_file() or Path(resume[0]).resolve() != latest.resolve():
            raise ValueError("Resume only from this run's latest verified checkpoint")
    if (root / "run.json").exists() or (root / "endpoint.pt").exists():
        raise FileExistsError(root)
    ids = indices(seed, mode == "new", 1 if copy or mini else BLOCKS)
    checkpoints = (0, 1, 3, 5) if mini else (0, 32, 96) if copy else STEPS
    if until is not None and until not in checkpoints[1:]:
        raise ValueError("Unknown boundary")
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    torch.manual_seed(seed)
    net = Learner(cell.startswith("packet"), *((32, 64, 4, 4) if mini else ())).to(device)
    net.taught = cell.endswith("_on")
    opt = torch.optim.AdamW(net.parameters(), lr=.0003, betas=(.9, .95), weight_decay=.01, foreach=False)
    steps = batches(bytearray(packed.read_bytes()), ids, copy, device)
    val = views(panels()["validation"])[1 if copy else 24]
    if mini:
        val = val[:8]
    design = dict(seed=seed, cell=cell, mode=mode, fork=fork, practice=file_sha256(packed),
                  order=digest(ids), validation=fingerprint(val), initial=identity(net),
                  parameters=sum(p.numel() for p in net.parameters()), torch=str(torch.__version__), device=device)
    if resume or parent:
        path, expected = resume or parent
        result = restore(Path(path), expected, net, opt, design, bool(parent), device)
        cursor = result["rows"][-1]["step"]
        if [r["step"] for r in result["rows"]] != [s for s in checkpoints if s <= cursor]:
            raise ValueError("Changed trajectory")
        if resume:
            # The saved state precedes its own readback. Recover that timing separately.
            receipt = root / f"save-{cursor}.json"
            if receipt.is_file():
                event = json.loads(receipt.read_bytes())
                if event["step"] != cursor or event["checkpoint"] != expected:
                    raise ValueError("Wrong save receipt")
            else:
                event = dict(step=cursor, checkpoint=expected, save_s=None)
            result["overhead"].append(event)
    else:
        proof = restart(net, opt, steps, device)
        if opt.state or identity(net) != design["initial"]:
            raise ValueError("Changed initial model")
        cursor = 0
        result = dict(design=design, restart=proof, rows=[], overhead=[])
    result["overhead"].append(dict(start=cursor, setup_s=clock(device)-start))
    net.taught = net.taught and not fork.startswith("answer")
    for step in checkpoints[len(result["rows"]):]:
        before = clock(device)
        events = [train(net, opt, steps[j]) for j in range(cursor, step)]
        train_s = clock(device)-before
        opt.zero_grad(set_to_none=True)
        probe = clock(device)
        row = measure(net, steps, val, step, device, not copy, step >= 768 or mini)
        row.update(train_s=train_s, probe_s=clock(device)-probe,
                   practice=torch.stack(events).mean(0).tolist() if events else None,
                   peak=torch.cuda.max_memory_allocated() if device == "cuda" else None)
        result["rows"].append(row)
        print(seed, cell, mode, fork, step, "validation", sum(row["correct"]), sum(row["groups"]),
              round(train_s, 3), flush=True)
        cursor = step
        if step and not copy and (step >= 768 or mini or until == step):
            then = clock(device)
            pin = step == 768 and cell.endswith("_on")
            name = "parent.pt" if pin else "restart.pt"
            seal = store(root / name, snapshot(net, opt, design, result, device), not pin)
            event = dict(step=step, save_s=clock(device)-then, checkpoint=seal)
            with (root / f"save-{step}.json").open("x") as f:
                json.dump(event, f, allow_nan=False)
            result["overhead"].append(event)
        if until == step and step != checkpoints[-1]:
            return result
    with (root / "run.json").open("x") as f:
        json.dump(result, f, separators=(",", ":"), allow_nan=False)
        f.write("\n")
    if not copy:
        (root / "restart.pt").rename(root / "endpoint.pt")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("packed", type=Path)
    p.add_argument("--cell", required=True, choices=CELLS)
    p.add_argument("--seed", type=int, required=True, choices=SEEDS)
    p.add_argument("--mode", choices=("repeat", "new"), required=True)
    p.add_argument("--device", choices=("cuda", "cpu"), required=True)
    p.add_argument("--fork", choices=FORKS, default="main")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--parent", nargs=2, metavar=("PATH", "SHA256"))
    group.add_argument("--resume", nargs=2, metavar=("PATH", "SHA256"))
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        if torch.cuda.device_count() != 1:
            raise ValueError("Need one isolated device")
        torch.cuda.set_per_process_memory_fraction(.65)
    run(**vars(args))


if __name__ == "__main__":
    main()
