"""Offline free decoding only. No interventions, training, saved responses or blind data."""

import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

import torch

from sss.records import digest
from sss.suites.ascii_school.reader_address import SEEDS, tables
from sss.suites.ascii_school.reader_ba_long import ARMS
from sss.suites.ascii_school.structured_teaching import MASK, STOP
from tools.residual.reader_ba_symbols import endpoint, limits, snapshot
from .dnpa_probe import identity
from .reader_ba_bridge import read, require
from .reader_ba_frozen import restore
from .reader_compose_eval import dependency, infer, ordering, prepare, score, stages

VIEWS = ("original", "key", "first", "order", "alternative", "second")
RELEVANT = ("key", "first", "second")


def breakdown(y, output, names):
    """Compare tokens themselves, including two distinct incorrect second tokens."""
    require(names == VIEWS and y.shape == output.shape == (len(y), 6, 2) and len(y) > 0
            and y.dtype == output.dtype == torch.long and (y[:, :, 1] == STOP).all(),
            "Invalid two-token panel")
    symbols, stops = (output == y).unbind(-1)
    both = symbols & stops
    views, edits = {}, {}
    for i, name in enumerate(names):
        a, b = symbols[:, i], stops[:, i]
        views[name] = dict(n=len(y), symbol=int(a.sum()), stop=int(b.sum()), both=int((a & b).sum()),
                           symbol_only=int((a & ~b).sum()), stop_only=int((~a & b).sum()),
                           neither=int((~a & ~b).sum()))
        if i == 0:
            continue
        require(((y[:, 0, 0] != y[:, i, 0]) == (name in RELEVANT)).all(), "Wrong oracle contrast")
        x, z = (output[:, 0] != output[:, i]).unbind(-1)
        valid = stops[:, 0] & b
        edits[name] = dict(n=len(y), symbol_flips=int(x.sum()), second_flips=int(z.sum()),
                           response_flips=int((x | z).sum()), changed_both=int((x & z).sum()),
                           changed_symbol_only=int((x & ~z).sum()), changed_second_only=int((~x & z).sum()),
                           unchanged=int((~x & ~z).sum()), both_stops=int(valid.sum()),
                           flips_both_stops=int((valid & x).sum()), both_symbols=int((symbols[:, 0] & a).sum()),
                           both_exact=int((both[:, 0] & both[:, i]).sum()))
    return dict(views=views, edits=edits, strict=int(both.all(1).sum()))


def reconcile(report, stage, bounds):
    original = report["views"]["original"]
    require(original["both"] == stage["exact"] and original["stop"] == stage["stop"]
            and report["strict"] == stage["strict"] and original["stop_only"] == bounds["stop_only"]
            and bounds["symbol_min"] <= original["symbol"] <= bounds["symbol_max"], "Hit mismatch")
    for name, pair in report["edits"].items():
        require(pair["response_flips"] == stage["edits"][name]["flips"]
                and pair["both_exact"] == stage["edits"][name]["both"], "Edit mismatch")
        for key in ("both_stops", "flips_both_stops", "symbol_flips"):
            value = bounds[name+"_"+key]
            require(value == "unknown" or value == pair[key], "Aggregate bound mismatch")


@torch.inference_mode()
def panel(net, prepared, expected):
    """Rebuild the original scores and the new counts from the same free calls."""
    start = perf_counter()
    require(not net.training and not any(p.requires_grad for p in net.parameters()), "Unfrozen reader")
    initial = identity(net)
    device = next(net.parameters()).device
    cpu = torch.get_rng_state()
    gpu = torch.cuda.get_rng_state(device) if device.type == "cuda" else None
    (x, op, y, loc, _), strata, forward, controls, n = prepared
    result = read(net, x, op)
    generated = result["outputs"][:, -1]
    blind = infer(net, torch.full_like(x[:1], MASK, device=device),
                  torch.full_like(op[:1], MASK, device=device))["outputs"][0, -1].cpu()
    probes = dict(controls, blind=blind.expand_as(generated), shifted=generated.roll(len(y)//n, 0))
    native = dict(calls=len(y), cells={}, order=ordering(y[forward], generated[forward]))
    for group, (names, idx) in strata.items():
        rows, flags = stages(result, y, loc, names, idx, False)
        scores = {k: score(y[idx], p[idx], names)[0] for k, p in probes.items()}
        native["cells"][group] = dict(stages=rows, controls=scores, groups=flags,
                                      dependency=dependency(result, y, loc, idx[:, 0]))
    require(native == expected, "Native replay mismatch")
    require(identity(net) == initial and torch.equal(cpu, torch.get_rng_state())
            and (gpu is None or torch.equal(gpu, torch.cuda.get_rng_state(device))), "Frozen state changed")
    cells = {}
    calls = {str(2*j+2): result["outputs"][:, j] for j in range(4)}
    for group, (names, idx) in strata.items():
        cells[group] = {}
        for k, output in {**calls, **probes}.items():
            parts = [native["cells"][g] for g in ("familiar", "omitted")]
            reference = [p["stages"][int(k)//2-1] if k in calls else p["controls"][k] for p in parts]
            metrics = breakdown(y[idx], output[idx], names)
            reconcile(metrics, reference[int(group == "omitted")], limits(*reference, group))
            cells[group][k] = metrics
    return dict(model=initial, cells=cells, seconds=perf_counter()-start)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("cell", choices=ARMS)
    parser.add_argument("step", type=int, choices=(12288, 24576))
    parser.add_argument("sha256")
    parser.add_argument("size", type=int)
    parser.add_argument("model")
    a = parser.parse_args()
    start = perf_counter()
    require(not a.output.exists(), "Output exists")
    public = endpoint(snapshot(), a.seed, a.cell, a.step)
    cfg = public["design"]
    require(a.sha256 == public["sha256"] and a.model == public["rows"][-1]["model"], "Wrong receipt")
    require(cfg["torch"] == str(torch.__version__) and cfg["device"] == "cuda"
            and torch.cuda.device_count() == 1 and torch.cuda.get_device_name().split()[-1] == "P4",
            "Need the original runtime and one P4")
    data = tables()
    require(cfg["tables"] == digest(data) and set(data) == {"practice", "validation"}, "Changed panels")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.65)
    torch.cuda.reset_peak_memory_stats()
    with torch.random.fork_rng(devices=[0]):
        net, expected = restore(sys.stdin.buffer, a.size, public)
        net.to("cuda")
        prepared = prepare(data, False)
        setup = perf_counter()-start
        results = {s: panel(net, p, expected[s]) for s, p in prepared.items()}
        require(all(v["model"] == a.model for v in results.values()), "Model changed")
    elapsed = perf_counter()-start
    require(elapsed <= 3600, "Exceeded assessment window")
    report = dict(seed=a.seed, cell=a.cell, step=a.step, sha256=a.sha256, model=a.model, size=a.size,
                  tables=cfg["tables"], order=cfg["order"], torch=str(torch.__version__),
                  device=torch.cuda.get_device_name(), batch=32, precision="FP32", setup_s=setup,
                  elapsed=elapsed, peak=torch.cuda.max_memory_allocated(), results=results)
    encoded = json.dumps(report, allow_nan=False, separators=(",", ":"))
    with a.output.open("x") as stream:
        print(encoded, file=stream)


if __name__ == "__main__":
    main()
