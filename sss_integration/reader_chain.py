"""Run fixed 24-record readers on every one-hop input needed by the external controller."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_chain import assess, calls
from sss.suites.ascii_school.structured_replication import fingerprint
from sss.suites.ascii_school.structured_teaching import PAYLOAD, STOP, VALUES, panels
from .dnpa_probe import identity
from .structured_confirmation import verify
from .structured_teaching import Learner, batch


@torch.inference_mode()
def read(net, items, size=16):
    if net.training:
        raise ValueError("Evaluation only")
    free, helper, native = {}, {}, {}
    history = []
    invalid = missing = 0
    records = list(items.items())
    for pos in range(0, len(records), size):
        keys, inputs = zip(*records[pos:pos+size], strict=True)
        tokens, truth, support, _ = batch(inputs, next(net.parameters()).device)
        stages = net(tokens)
        symbol = stages[-1][0][:, 0].argmax(-1)
        stops = net(tokens, symbol)[-1][0][:, 1].argmax(-1)
        invalid += int(((symbol < PAYLOAD) | (symbol >= PAYLOAD+VALUES)).sum())
        missing += int((stops != STOP).sum())
        values = tokens[:, 5:98:4]-PAYLOAD
        for j, (logits, trace, attention, _) in enumerate(stages):
            scores = logits[:, 0]
            top = attention.argmax(-1)
            selected = trace[:, :, 2].argmax(-1)
            visible = scores.gather(1, truth[:, :1])
            other = scores.scatter(1, truth[:, :1], -torch.inf).amax(1, keepdim=True)
            if len(history) <= j:
                history.append(dict(symbol=0, helper=0, native=0, margin=0.))
            h = history[j]
            h["symbol"] += int((scores.argmax(-1) == truth[:, 0]).sum())
            h["helper"] += int((selected == support).sum())
            h["native"] += int((top == support).sum())
            h["margin"] += float((visible-other).double().sum())/len(records)
        for i, k in enumerate(keys):
            s = int(symbol[i])-PAYLOAD
            free[k] = s if 0 <= s < VALUES and int(stops[i]) == STOP else None
            helper[k] = int(values[i, selected[i]])
            native[k] = int(values[i, top[i]])
    return free, helper, native, dict(invalid=invalid, missing_stop=missing, calls=len(records),
                                     malformed=sum(v is None for v in free.values()), stages=history)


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
    items = calls(groups)
    net = Learner(cell.startswith("packet"))
    net.load_state_dict(state["net"])
    net.eval()
    if identity(net) != state["model"] or len(state["opt"]["state"]) != len(list(net.parameters())):
        raise ValueError("Invalid frozen reader")
    begin = perf_counter()
    free, helper, native, one = read(net, items)
    elapsed = perf_counter()-begin
    rows = assess(items, free, helper, native)
    if identity(net) != state["model"] or file_sha256(path) != expected:
        raise ValueError("Changed frozen reader")
    return dict(seed=seed, cell=cell, mode=mode, model=state["model"], endpoint=expected,
                panel=digest([v.tokens() for v in items.values()]), validation=state["design"]["validation"],
                one=one, rows=rows, device="cpu", torch=str(torch.__version__), batch=16,
                read_s=elapsed, total_s=perf_counter()-start)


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
    print(a.seed, a.cell, a.mode, result["one"], round(result["total_s"], 2))
    for r in result["rows"]:
        print(r["depth"], r["free"]["strict"], r["strict_path"], r["order"],
              {k: v["strict"] for k, v in r["controls"].items()})


if __name__ == "__main__":
    main()
