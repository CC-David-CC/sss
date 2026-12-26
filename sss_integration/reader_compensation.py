"""Replay the locked adaptation, then cross two prompt reads without updating weights."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
from time import perf_counter

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_compensation import HISTORIES, WIRINGS, panel
from sss.suites.ascii_school.reader_recovery import READERS, fresh
from tools.residual.reader_exchange import ROOT
from .reader_exchange import batch, fingerprint, identity, run
from .reader_recovery import PANEL, PRACTICE, prepare, probe, wiring
from .structured_delayed import optimizer
from .structured_smoke import restart, train

NEW = "26e0e7f055bea0d77aad59b53534a8036667efa91a8d2282bd98ee050be7c778"


def replay(reader, bank, history, ref):
    if history not in HISTORIES or history != ref["arm"] or identity(reader) != ref["model"]:
        raise ValueError("Mismatched recovery source")
    torch.manual_seed(7661)
    net = deepcopy(reader)
    net.taught = False
    opt = optimizer(net)
    with wiring(net, history):
        proof = restart(net, opt, bank[:2], "cpu")
        if proof != ref["split"] or identity(net) != ref["model"] or opt.state:
            raise ValueError("Wrong adaptation restart")
        cursor = 0
        for row in ref["rows"]:
            for i in range(cursor, row["step"]):
                train(net, opt, bank[i])
            opt.zero_grad(set_to_none=True)
            cursor = row["step"]
            if identity(net) != row["model"] or any(int(v["step"]) != cursor for v in opt.state.values()):
                raise ValueError("Adaptation replay diverged")
    if cursor != len(bank):
        raise ValueError("Incomplete practice")
    return net.eval()


def crossed(net, bank, original, new, history, ref):
    pin = identity(net)
    if pin != ref["rows"][-1]["model"] or pin != ref["restored"]["model"]:
        raise ValueError("Wrong endpoint")
    results = {}
    for name in WIRINGS:
        with wiring(net, name):
            row = probe(net, bank, {"recovery": original, "new": new})
        if row["model"] != pin or identity(net) != pin:
            raise ValueError("Changed fixed model")
        for active, expected in (("sham", ref["restored"]), (history, ref["rows"][-1])):
            if name == active:
                old = {k: v for k, v in row["panels"]["recovery"].items() if k != "private"}
                if old != expected["panels"]["fresh"] or row["fit"] != expected["fit"]:
                    raise ValueError("Changed prior behavior")
        results[name] = row
        print(history, name, row["fit"], [v["score"]["groups"] for v in row["panels"].values()],
              round(row["seconds"], 3), flush=True)
    return results


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("reader", choices=READERS)
    p.add_argument("history", choices=HISTORIES)
    p.add_argument("receipt")
    a = p.parse_args()
    torch.use_deterministic_algorithms(True)
    source = ROOT/f"recover-{a.reader}.json"
    if file_sha256(source) != a.receipt:
        raise ValueError("Wrong recovery record")
    ref, = [r for r in json.loads(source.read_bytes())["runs"] if r["arm"] == a.history]
    if (ref["reader"] != a.reader or ref["practice"] != PRACTICE or ref["fresh"] != PANEL
            or [r["step"] for r in ref["rows"]] != [0, 24, 96] or ref["torch"] != str(torch.__version__)):
        raise ValueError("Wrong history")

    def trial(reader, _):
        start = perf_counter()
        practice, original = fresh()
        new = panel()
        if (digest([x.tokens() for x in practice]) != PRACTICE or fingerprint(original) != PANEL
                or fingerprint(new) != NEW):
            raise ValueError("Changed tables")
        bank = [batch(practice[i:i+8], "cpu") for i in range(0, 768, 8)]
        old_data, new_data = prepare(original), prepare(new)
        ready = perf_counter()
        net = replay(reader, bank, a.history, ref)
        trained = perf_counter()
        print(a.reader, a.history, identity(net), round(trained-start, 3), flush=True)
        results = crossed(net, bank, old_data, new_data, a.history, ref)
        return dict(reader=a.reader, history=a.history, source=a.receipt, new=NEW,
                    prepare_s=ready-start, replay_s=trained-ready, results=results)

    result = run(a.root, ref["seed"], ref["cell"], ref["mode"], ref["endpoint"], trial)
    payload = json.dumps(result, allow_nan=False, separators=(",", ":"))
    if len(payload)+1 > 4_000_000 or result["total_s"] > 2700:
        raise ValueError("Over budget")
    with a.target.open("x") as f:
        print(payload, file=f)
    print(a.reader, a.history, result["total_s"], flush=True)


if __name__ == "__main__":
    main()
