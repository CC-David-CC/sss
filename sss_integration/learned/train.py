"""Bounded controller intervals. No background work, shared queue, or reader updates."""

import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import time

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.learned.curriculum import MODES, READINGS, SEEDS, block
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import key, put, stable
from ..dnpa_probe import identity
from .controller import SETTINGS, fresh_policy, learn, lesson, optimizer
from .evaluate import evaluate
from .replay import check_grant, source_digest
from .saves import restore, save
from sss.suites.ascii_school.learned.slot_learning import LABEL, identify as slot_identity
from .slot_learning import AttentionCounts, SlotObjective
from .tapes import anchor, expanded, historical

SPLITS = ("practice", "validation", "fresh")


def save_interval(folder, model, opt, record, step, report):
    """A receipt is published last. Preserve all partial attempts without committing any."""
    identity_hash = identity(model)
    stamp = save(folder/"controller.pt", model, opt, record, step, report)
    summary = put(folder/"observations.json", report)
    p, o, result = restore(folder/"controller.pt", stamp, record, step)
    need(result == digest(report) and identity(p) == identity_hash, "Checkpoint self-test failed")
    return dict(model=identity_hash, sha256=stamp, observations=summary, step=step,
                folder=folder.name, cursor=8*step, identity=record)


def reading(root, record, step):
    history = root/digest(record)
    path = history/f"step-{step}.json"
    need(path.is_file() and not path.is_symlink(), "No verified preceding child")
    receipt = json.loads(path.read_bytes())
    folder = history/receipt["folder"]
    need(folder.parent == history and not folder.is_symlink() and folder.name.startswith(f"attempt-{step}-")
         and receipt["identity"] == record and receipt["step"] == step and receipt["cursor"] == 8*step,
         "Mismatched interval")
    observations = json.loads(stable(folder/"observations.json", receipt["observations"]))
    model, opt, stamp = restore(folder/"controller.pt", receipt["sha256"], record, step)
    need(stamp == digest(observations) and identity(model) == receipt["model"], "Changed interval")
    return model, opt, observations, receipt


@contextmanager
def leased(root, record, grant, code, reconcile=None):
    """Re-entry requires a recorded owner handback for the exact interrupted attempt."""
    need(root.stat().st_mode & 0o077 == 0 and not root.is_symlink(), "Private ledger required")
    rid = digest(record)
    check_grant(grant, rid)
    need(code == grant["code"], "Build changed")
    folder = root/rid
    folder.mkdir(exist_ok=True, mode=0o700)
    need(not folder.is_symlink() and folder.is_dir(), "Invalid root")
    with (folder/"lease").open("a") as fd:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        latest = sorted(folder.glob("lease-*.json"))
        if latest:
            tail = json.loads(latest[-1].read_bytes())
            if tail["status"] == "ACTIVE":
                need(reconcile and reconcile == file_sha256(latest[-1]) and
                     grant.get("closed_previous") == reconcile, "Reconcile previous process first")
        event = dict(run_id=rid, record=record, code=code, owner=grant["owner"], pid=os.getpid(),
                     allocation=grant["allocation"], time=time.time())
        put(folder/f"lease-{len(latest):06d}.json", dict(event, status="ACTIVE"))
        yield folder
        put(folder/f"lease-{len(latest)+1:06d}.json", dict(event, status="RELEASED", ended=time.time()))


def identify(seed, arm, parent, order, panels, initial):
    bank = digest({k: (digest(episodes), digest(reader.tokens.tolist()))
                   for k, (episodes, reader) in panels.items()})
    protocol = digest(dict(settings=SETTINGS, policy="gru64-ordered-v1", start=initial, arm=arm,
                           exposure=block("balanced" if arm == "curriculum" else arm), versions="fields-v1",
                           split="practice-for-training-only", torch=str(torch.__version__)))
    return key("E2" if arm == "binary" else "E5" if arm == "curriculum" else "E3",
               protocol, parent, arm, 30451712, seed, order, bank)


def child(model, opt, record, data, panels, step, folder, guard):
    then = time.monotonic()
    previous = READINGS[READINGS.index(step)-1] if step else 0
    arm = record["arm"]
    practice = panels["practice"][1]
    targeting = record.get("experiment") == LABEL
    intervals = []
    for start in range(previous, step, 256):
        guard()
        objective = SlotObjective(start) if targeting else None
        row = learn(model, opt, data, practice, start, start+256, objective=objective)
        if targeting:
            objective.finish(row)
        intervals.append(row)
    need(sum(row["requests"] for row in intervals) == 8*(step-previous), "Training exposure drift")
    model.eval()
    final = identity(model)
    reports, selectors = {}, {}
    for name in SPLITS:
        cases, reader = panels[name]
        guard()
        observer = AttentionCounts() if targeting else None
        reports[name] = evaluate(model, reader, cases, "balanced" if arm == "curriculum" else arm, check=guard,
                                 observer=observer)
        if targeting:
            selectors[name] = observer.summary()
    need(identity(model) == final, "Evaluation modified controller")
    report = dict(arm=arm, step=step, model=final, panels=reports, intervals=intervals,
                  controller_parameters=sum(p.numel() for p in model.parameters()),
                  elapsed_s=time.monotonic()-then)
    if targeting:
        report["attention"] = selectors
    need(report["controller_parameters"] == 24648, "Controller size mismatch")
    guard()
    return save_interval(folder, model, opt, record, step, report)


def bootstrap(seed, arm, panels, root, entry):
    data, order = lesson(seed, arm)
    if arm == "curriculum":
        balanced, *_ = bootstrap(seed, "balanced", panels, root, entry)
        model, _, _, source = reading(root, balanced, READINGS[-1])
        opt = optimizer(model)
        token = source["sha256"]
        torch.manual_seed(SETTINGS["seed_offset"]+seed)
    else:
        model, opt = fresh_policy(seed)
        token = entry["checkpoint"]
    model.eval()
    record = identify(seed, arm, token, order, panels, identity(model))
    return record, data, model, opt


def run_one(model, opt, root, record, data, panels, grant, code, step, reconcile=None):
    rid = digest(record)
    def guard():
        check_grant(grant, rid)
    with leased(root, record, grant, code, reconcile) as folder:
        if (folder/f"step-{step}.json").exists():
            _, _, _, receipt = reading(root, record, step)
            print("verified completed", rid, step, receipt["sha256"])
            return receipt
        if step:
            previous = READINGS[READINGS.index(step)-1]
            model, opt, _, prior = reading(root, record, previous)
            parent = dict(step=previous, sha256=prior["sha256"])
        else:
            parent = dict(step=0, sha256=record["parent"])
        attempt = folder/f"attempt-{step}-{time.time_ns()}"
        attempt.mkdir(mode=0o700)
        mark = dict(run_id=rid, owner=grant["owner"], code=code, identity=record, allocation=grant["allocation"],
                    prior=parent, requested_step=step)
        put(attempt/"started.json", dict(mark, status="RUNNING", next="Verify child", time=time.time()))
        try:
            receipt = child(model, opt, record, data, panels, step, attempt, guard)
            guard()
            receipt.update(mark, status="COMPLETE", time=time.time(),
                           next="Check final comparison" if step == READINGS[-1] else "Verify next interval")
            put(folder/f"step-{step}.json", receipt)
            print("verified", rid, step, receipt["sha256"], receipt["model"], flush=True)
        except BaseException as exc:
            put(attempt/"interrupted.json", dict(mark, status="INTERRUPTED", failure=type(exc).__name__,
                                                next="Reconcile and load only preceding verified save"))
            raise
    return receipt


def load_data(home, seed, arm, expanded_path=None):
    parent = anchor(home, seed)
    if arm == "binary":
        datasets = {split: historical(parent, split) for split in SPLITS}
    else:
        need(expanded_path is not None, "Need verified four-operation calls")
        ref = json.loads((expanded_path/"complete.json").read_bytes())
        need(ref["status"] == "COMPLETE" and ref["identity"]["experiment"] == "E3-census"
             and ref["identity"]["parent"] == parent["entry"]["checkpoint"]
             and ref["run_id"] == digest(ref["identity"]), "Wrong four-operation receipt")
        payload = json.loads(stable(expanded_path/"private.json", ref["summary"]["sha256"]))
        need(payload["controls"]["passed"] and payload["controls"]["reader"] == parent["entry"]["model"],
             "Unverified supplied cross-table control")
        datasets = {split: expanded(parent, payload["panels"][split], split) for split in SPLITS}
    return parent, datasets


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("arm", choices=MODES)
    p.add_argument("anchors", type=Path)
    p.add_argument("root", type=Path)
    p.add_argument("--expanded", type=Path)
    p.add_argument("--inspect", action="store_true")
    p.add_argument("--slot-loss", action="store_true", help="Paired E2 binary position-supervision arm")
    p.add_argument("--grant", type=Path)
    p.add_argument("--through", type=int, choices=READINGS)
    p.add_argument("--closed-previous")
    a = p.parse_args()
    need(os.environ.get("CUDA_VISIBLE_DEVICES") == "", "Controller uses CPU only")
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    parent, datasets = load_data(a.anchors, a.seed, a.arm, a.expanded)
    record, data, model, opt = bootstrap(a.seed, a.arm, datasets, a.root, parent["entry"])
    if a.slot_loss:
        record = slot_identity(record)
    code = source_digest()
    print("identity", digest(record), code, json.dumps(record), flush=True)
    if a.inspect:
        return
    need(a.through is not None and a.grant is not None, "Need an assigned horizon and grant")
    g = json.loads(a.grant.read_bytes())
    need(g["through"] == a.through, "Horizon exceeds allocation")
    for step in READINGS:
        if step > a.through:
            break
        run_one(model, opt, a.root, record, data, datasets, g, code, step, a.closed_previous)


if __name__ == "__main__":
    main()
