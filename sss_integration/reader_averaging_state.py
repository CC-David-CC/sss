"""Exact packet-parent forks and restart checks for synchronized replicas."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_averaging_study import (
    METHODS, PARENTS, PARENT_STEP, learning_rate,
)
from sss.suites.ascii_school.reader_substeps import batches
from .dnpa_probe import identity
from .dnpa_regularization import full_match
from .reader_averaging import backward, commit, replicas
from .reader_ba_long import require, restore
from .reader_compose import take
from .reader_substeps import PIN, verify_step
from .structured_horizon import file_sha256, snapshot, store


def optimizer_digest(opt):
    h = sha256()
    data = opt.state_dict()
    h.update(digest(data["param_groups"]).encode())
    for i, state in sorted(data["state"].items()):
        for name, tensor in sorted(state.items()):
            h.update(f"{i}/{name}/{tensor.dtype}/{tuple(tensor.shape)}".encode())
            h.update(tensor.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def rng_digest(device):
    h = sha256(torch.get_rng_state().numpy().tobytes())
    if device == "cuda":
        h.update(torch.cuda.get_rng_state().numpy().tobytes())
    return h.hexdigest()


def read_parent(path, seed):
    """This is a pinned fork onto a different stack, never a legacy resume."""
    pin, model, size = PARENTS[seed]
    require(not path.is_symlink() and path.is_file() and path.stat().st_size == size
            and file_sha256(path) == pin, "Wrong parent bytes")
    data = torch.load(path, map_location="cpu", weights_only=True)
    cfg = data["design"]
    require(file_sha256(path) == pin and data["cursor"] == PARENT_STEP
            and data["run"]["design"] == cfg and data["model"] == model
            and data["run"]["rows"][-1]["model"] == model
            and [row["step"] for row in data["run"]["rows"]] == cfg["steps"]
            and cfg["steps"] == [15360, 18432, 21504, PARENT_STEP] and cfg["start"] == 12288
            and cfg["seed"] == seed and cfg["arch"] == "packet" and cfg["panels"] == PIN
            and cfg["schedule"] == "staged" and cfg["mini"] is False
            and cfg["device"] == "cuda" and cfg["torch"] == "2.14.0+cu132"
            and cfg["parameters"] == 30451712 and cfg["recompute"] == [1, 2, 3, 5]
            and cfg["order"] == digest(batches(seed, "staged", PARENT_STEP)), "Wrong parent design")
    return data


def synced(nets, opts, step, device):
    model = identity(nets[0])
    require(all(identity(n) == model for n in nets[1:]) and
            all(p.grad is None for n in nets for p in n.parameters()), "Replicas have diverged")
    moments = []
    for net, opt in zip(nets[:len(opts)], opts, strict=True):
        verify_step(net, opt, step)
        states = opt.state_dict()["state"]
        for item in states.values():
            require(set(item) == {"step", "exp_avg", "exp_avg_sq"}, "Changed AdamW state")
            moments.extend(item[k].data_ptr() for k in ("exp_avg", "exp_avg_sq"))
    require(len(set(moments)) == len(moments), "Aliased optimizer moments")
    return dict(model=model, histories=[optimizer_digest(o) for o in opts],
                rng=rng_digest(device))


def begin(parent, seed, rule, device, mini=False):
    nets, opts = replicas(seed, rule, device, mini)
    restore(nets[0], opts[0], parent, device)
    for n in nets[1:]:
        n.load_state_dict(parent["net"])
    for opt in opts[1:]:
        opt.load_state_dict(deepcopy(parent["opt"]))
        require(full_match(opt.state_dict(), parent["opt"]), "Lost inherited moments")
    pins = synced(nets, opts, parent["cursor"], device)
    require(len(set(pins["histories"])) == 1, "Unequal inheritance")
    return nets, opts, pins


def advance(nets, opts, rule, banks, ids, index):
    lr = learning_rate(index)
    for opt in opts:
        opt.param_groups[0]["lr"] = lr
    stats = torch.stack([backward(n, take(bank, ids)) for n, bank in zip(nets, banks, strict=True)])
    commit(nets, opts, rule)
    return stats


def capture(nets, opts, report, device):
    cfg = report["design"]
    cursor = report["rows"][-1]["step"]
    seen = synced(nets, opts, cursor, device)
    require(seen == report["rows"][-1]["pins"], "Uncommitted state")
    data = snapshot(nets[0], opts[0], cfg, report, device)
    data["other"] = [o.state_dict() for o in opts[1:]]
    return data


def resume(path, pin, cfg, device):
    require(path.is_file() and not path.is_symlink() and file_sha256(path) == pin,
            "Wrong restart digest")
    data = torch.load(path, map_location="cpu", weights_only=True)
    report, method = data["run"], cfg["method"]
    cursor = data["cursor"]
    require(file_sha256(path) == pin and data["design"] == cfg == report["design"]
            and cursor == report["rows"][-1]["step"] and method in METHODS
            and len(data["other"]) == (2 if method == "mean_delta" else 0), "Wrong restart frame")
    nets, opts = replicas(cfg["seed"], method, device, cfg["mini"])
    index = cursor-cfg["start"]-1
    require(index >= 0, "Use the parent for initial conditions")
    # AdamW checks every setting, including the rate of the most recent step.
    for opt in opts:
        opt.param_groups[0]["lr"] = learning_rate(index)
    restore(nets[0], opts[0], data, device)
    for n in nets[1:]:
        n.load_state_dict(data["net"])
    for opt, state in zip(opts[1:], data["other"], strict=True):
        require(state["param_groups"] == opt.state_dict()["param_groups"], "Changed replica settings")
        opt.load_state_dict(deepcopy(state))
        require(full_match(state, opt.state_dict()), "Lost private moments")
    value = synced(nets, opts, cursor, device)
    require(value == report["rows"][-1]["pins"], "Wrong replica or RNG identity")
    return nets, opts, report


def first_agreement(parent, cfg, banks, first, device):
    """A numerical check with identical training views, outside measured learning."""
    reference = None
    largest = 0.
    for method in METHODS:
        nets, opts, _ = begin(parent, cfg["seed"], method, device, cfg["mini"])
        advance(nets, opts, method, [banks[0]]*3, first, 0)
        stats = synced(nets, opts, parent["cursor"]+1, device)
        require(len(set(stats["histories"])) == 1, "Identical replicas drifted")
        if reference is None:
            reference = {k: v.detach().cpu().clone() for k, v in nets[0].state_dict().items()}
        else:
            for k, v in nets[0].state_dict().items():
                diff = float((v.cpu()-reference[k]).abs().max())
                require(diff <= 2.e-7, "Different updates on identical views")
                largest = max(largest, diff)
        del nets, opts
    return largest


def split_test(folder, parent, cfg, banks, stream, device):
    """Seal after one real correction. Compare the next step and every private moment."""
    from tempfile import TemporaryDirectory
    rule = cfg["method"]
    with TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)/"step1.pt"
        nets, opts, _ = begin(parent, cfg["seed"], rule, device, cfg["mini"])
        advance(nets, opts, rule, banks, stream[0], 0)
        pins = synced(nets, opts, parent["cursor"]+1, device)
        result = dict(design=cfg, rows=[dict(step=parent["cursor"]+1, pins=pins)])
        pin = store(path, capture(nets, opts, result, device))
        a = advance(nets, opts, rule, banks, stream[1], 1)
        expected = synced(nets, opts, parent["cursor"]+2, device)
        del nets, opts
        nets, opts, _ = resume(path, pin, cfg, device)
        b = advance(nets, opts, rule, banks, stream[1], 1)
        require(expected == synced(nets, opts, parent["cursor"]+2, device)
                and torch.equal(a, b), "Split restart diverged")
    return expected
