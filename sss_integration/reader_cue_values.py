"""Frozen probes of the answer-prompt read in block four. No parameter updates."""

import argparse
import json
import os
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_context_depth import END
from sss.suites.ascii_school.reader_cue_values import (
    FIELDS, MODES, SCHEMA, enrolled, fingerprints, questions, require,
)
from sss.suites.ascii_school.structured_teaching import MASK, STOP
from .dnpa_probe import identity
from .reader_address import fields
from .reader_compose import encode
from .reader_context_depth import write_new
from .reader_substeps import initialized, verify_step
from .structured_horizon import restore
from .structured_smoke import clock


def selection(x):
    """Find both rows by their headers alone. Never rank by an answer or score."""
    banks = x[:, 2:98].reshape(len(x), 24, 4)
    key, op = (banks[:, :, :2] == x[:, None, :2]).unbind(-1)
    chosen, opposite = key & op, key & ~op
    require((chosen.sum(-1) == 1).all() and (opposite.sum(-1) == 1).all(), "Ambiguous input")
    return chosen.long().argmax(-1), opposite.long().argmax(-1)


def redirect(projection, heads, original, locations, mode):
    """Return a new prompt read. All other positions enter the output map unchanged."""
    require(mode in MODES[1:], "Unknown intervention")
    b, t, width = projection.shape
    require(t == 100 and width % (3*heads) == 0 and original.shape == (b, t, width//3),
            "Unexpected projection")
    qrow, other = locations
    d = width//(3*heads)
    v = projection.view(b, t, 3, heads, d)[:, :, 2]
    values = v[:, 2:98].reshape(b, 24, 4, heads, d)
    attn = fields(projection, heads)
    idx = torch.arange(b, device=projection.device)
    weights = attn.permute(0, 2, 3, 1)[idx, qrow]
    if mode == "sham":
        return original.clone(), weights.mean(-1), attn
    target = mode.removeprefix("weighted_")
    chosen = other if target == "other" else qrow
    replacement = values[idx, chosen, 1 if target == "relation" else 3]
    if mode.startswith("weighted_"):
        # Move just the original query's true-row mass on each head. Leave mass
        # on all other keys, the request and the prompt intact.
        used = (weights[..., None]*values[idx, qrow]).sum(1)
        new = weights.sum(1)[..., None]*replacement
        replacement = original[:, 98].reshape(b, heads, d) + (new-used)
    out = original.clone()
    out[:, 98] = replacement.flatten(1)
    return out, weights.mean(-1), attn


def forward(net, x, previous, mode, locations):
    """Capture the layer's real QKV and replace only the input to its output map."""
    require(not net.training and not net.packet and not torch.is_grad_enabled(), "Evaluation only")
    if mode == "native":
        result = net(x, None, previous)
        return result[-1][0], result[1][2], None
    cache = {}
    layer = net.layers[3]

    def capture(module, args, output):
        require(not cache, "Multiple projections")
        cache["projection"] = output

    def change(module, args):
        new, mass, attn = redirect(cache.pop("projection"), layer.heads, args[0], locations, mode)
        cache.update(mass=mass, route=attn.sum(-1).mean(1))
        return (new,)

    h = layer.qkv.register_forward_hook(capture)
    try:
        g = layer.out.register_forward_pre_hook(change)
        try:
            result = net(x, None, previous)
        finally:
            g.remove()
    finally:
        h.remove()
    route = result[1][2]
    require(torch.allclose(cache["route"], route, rtol=1e-5, atol=1e-7), "Native route changed")
    return result[-1][0], route, cache["mass"]


def decode(net, x, mode, locations):
    """Generate token one and use that emitted token when predicting stop."""
    mask = torch.full_like(x[:, 0], MASK)
    first, route, mass = forward(net, x, mask, mode, locations)
    symbol = first[:, 0].argmax(-1)
    second, _, _ = forward(net, x, symbol, mode, locations)
    return first[:, 0], second[:, 1], route, mass


def batch(net, items, modes, device):
    x, op, y, loc, _ = encode(items, device)
    require(op is None and modes[:2] == ("native", "sham"), "Expected native and sham controls")
    locations = selection(x)
    correct, opposite = locations
    ix = torch.arange(len(x), device=device)
    foil = x[ix, 5+4*opposite]
    goal = y[:, 0]
    require(torch.equal(correct, loc[:, 0]) and (goal != foil).all()
            and torch.equal(x[ix, 5+4*correct], goal), "Wrong control target")
    scores = {}
    for mode in modes:
        result = decode(net, x, mode, locations)
        logits, stops, route, mass = result
        require(torch.isfinite(logits).all() and torch.isfinite(stops).all()
                and torch.isfinite(route).all(), "Non-finite forward")
        if mode == "native":
            native = result
            top = route.argmax(-1)
        else:
            require(torch.equal(native[2], route), "Intervention moved the source route")
        if mode == "sham":
            require(all(torch.equal(a, b) for a, b in zip(result[:3], native[:3], strict=True)),
                    "Sham changed a prediction")
            require(torch.allclose(mass.sum(-1), route[ix, correct], atol=1e-6), "Bad mass split")
            fields_read = mass
            continue
        symbol, stopped = logits.argmax(-1), stops.argmax(-1) == STOP
        best_other = logits.clone()
        best_other[ix, goal] = -torch.inf
        scores[mode] = {
            "symbol": symbol, "hit": symbol == goal, "stop": stopped, "exact": (symbol == goal) & stopped,
            "foil": (symbol == foil) & stopped, "margin": logits[ix, goal]-best_other.max(-1).values,
            "versus_other": logits[ix, goal]-logits[ix, foil],
            "truth_mass": logits.softmax(-1)[ix, goal],
        }
    return scores, {"right": top == correct, "mass": fields_read,
                    "tie": (route == route.max(-1, keepdim=True).values).sum(-1) > 1}


def concatenate(rows):
    return {k: torch.cat([r[k].cpu() for r in rows]) for k in rows[0]}


def summarize(row, native, mask):
    def total(key):
        return int(row[key][mask].sum())

    def average(key):
        return float(row[key][mask].double().mean()) if mask.any() else None

    exact, base = row["exact"][mask], native["exact"][mask]
    return {
        "n": len(exact), "exact": total("exact"), "symbol": total("hit"), "stop": total("stop"),
        "foil": total("foil"), "distinct": len(row["symbol"][mask].unique()),
        "gained": int((exact & ~base).sum()), "lost": int((base & ~exact).sum()),
        "changed": int(((row["symbol"] != native["symbol"]) & mask).sum()),
        "margin": average("margin"), "versus_other": average("versus_other"),
        "truth_mass": average("truth_mass"),
    }


def compare(a, b):
    """Count individual and table-level changes on the same items."""
    x, y = a["exact"], b["exact"]
    delta = (y.long()-x.long()).reshape(-1, 24).sum(-1)
    return {"both": int((x & y).sum()), "left_only": int((x & ~y).sum()),
            "right_only": int((y & ~x).sum()), "changed": int((a["symbol"] != b["symbol"]).sum()),
            "table_win": int((delta > 0).sum()), "table_tie": int((delta == 0).sum()),
            "table_loss": int((delta < 0).sum())}


@torch.inference_mode()
def measure(net, groups, device):
    net.eval()
    reports, cache = {}, {}
    for view, items in groups.items():
        require(len(items) % 24 == 0 and items, "Incomplete tables")
        modes = enrolled(view)
        pieces = [batch(net, items[i:i+32], modes, device) for i in range(0, len(items), 32)]
        cases = {k: concatenate([s[k] for s, _ in pieces]) for k in pieces[0][0]}
        route = concatenate([r for _, r in pieces])
        cache[view] = cases
        if view == "original":
            first_right = route["right"]
        masks = {"all": torch.ones_like(first_right), "right": first_right, "miss": ~first_right}
        results = {mode: {k: summarize(s, cases["native"], keep) for k, keep in masks.items()}
                   for mode, s in cases.items()}
        attention = {key: dict(zip(FIELDS, route["mass"][keep].double().mean(0).tolist(), strict=True))
                     if keep.any() else None for key, keep in masks.items()}
        tests = {mode: compare(cases["native"], case) for mode, case in cases.items() if mode != "native"}
        for prefix in ("", "weighted_"):
            if prefix+"payload" in cases:
                for ctrl in ("other", "relation"):
                    tests[prefix+ctrl+"_to_payload"] = compare(cases[prefix+ctrl], cases[prefix+"payload"])
        reports[view] = {"n": len(items), "right": int(route["right"].sum()),
                         "ties": int(route["tie"].sum()), "sham_equal": len(items),
                         "attention": attention, "scores": results, "paired": tests}
    contrast = {view: {mode: compare(cache["original"][mode], row) for mode, row in cases.items()}
                for view, cases in cache.items() if view != "original"}
    return dict(views=reports, edits=contrast)


def check_baseline(result, fresh):
    row = result["views"]["original"]
    initial = row["scores"]["native"]
    require(row["right"] == fresh["row"] and row["ties"] == fresh["top_ties"]
            and initial["right"]["exact"] == fresh["row_and_exact"], "Different native location")
    require(all(initial["all"][k] == fresh[k] for k in ("exact", "symbol", "stop", "distinct")),
            "Native decode drift")
    require(abs(sum(row["attention"]["all"].values())-fresh["row_mass"]) < 2e-6
            and abs(initial["all"]["truth_mass"]-fresh["truth_mass"]) < 2e-6, "Native mass drift")


def validate_parent(record, seed, cell):
    """Verify the published trajectory and check its checkpoint against the plan."""
    from tools.residual.reader_context_cues import check_run
    from tools.residual.reader_context_depth_report import validate
    from sss.suites.ascii_school.reader_cue_values import pins
    enrolled_pins = pins()
    require((seed, cell) in enrolled_pins, "Unknown condition")
    pin = enrolled_pins[seed, cell]
    require(record["checkpoint"] == pin, "Unexpected checkpoint")
    review = validate if cell == "grouped-single" else check_run
    require(review(record) == (seed, cell), "Mismatched receipt")
    return pin


def run(seed, cell, endpoint, receipt):
    """Open exactly one completed checkpoint. Do not save weights or item flags."""
    device = "cuda"
    start = clock(device)
    for source in endpoint, receipt:
        require(source.is_file() and not source.is_symlink(), "Expected a regular file")
    digest_before = file_sha256(receipt)
    record = json.loads(receipt.read_bytes())
    pin = validate_parent(record, seed, cell)
    cfg = record["design"]
    require(cfg["hardware"] == torch.cuda.get_device_name(0) and cfg["cuda"] == torch.version.cuda
            and cfg["torch"] == str(torch.__version__), "Use the original runtime")
    groups = questions()
    panel = fingerprints(groups)
    require(panel["original"] == cfg["census"], "Different fresh panel")
    net, opt = initialized(seed, False, device, False)
    saved = restore(endpoint, pin, net, opt, cfg, False, device)
    verify_step(net, opt, END)
    model = identity(net)
    require(record["rows"] == saved["rows"] and model == record["rows"][-1]["model"],
            "Wrong final model or history")
    cpu, gpu = torch.get_rng_state(), torch.cuda.get_rng_state()
    begin = clock(device)
    result = measure(net, groups, device)
    elapsed = clock(device)-begin
    check_baseline(result, record["rows"][-1]["fresh"])
    verify_step(net, opt, END)
    require(model == identity(net) and file_sha256(endpoint) == pin and file_sha256(receipt) == digest_before
            and torch.equal(cpu, torch.get_rng_state()) and torch.equal(gpu, torch.cuda.get_rng_state()),
            "Changed weights, random state or source")
    return dict(schema=SCHEMA, seed=seed, cell=cell, checkpoint=pin, model=model, parent=digest(record),
                inputs=panel, eval_s=elapsed, elapsed_s=clock(device)-start,
                peak_B=torch.cuda.max_memory_allocated(), **result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("endpoint", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, required=True, choices=(7612, 7613, 7614))
    parser.add_argument("--cell", required=True, choices=("grouped-single", "local-explicit", "local-latent"))
    args = parser.parse_args()
    if (torch.cuda.device_count() != 1 or os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8"
            or args.output.exists() or args.output.is_symlink()
            or args.output.resolve().parent in (args.endpoint.resolve().parent, args.receipt.resolve().parent)):
        parser.error("Need one allocated device, isolated output and deterministic runtime")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.cuda.set_per_process_memory_fraction(.55)
    result = run(args.seed, args.cell, args.endpoint, args.receipt)
    write_new(args.output, result)
    print(args.seed, args.cell, result["elapsed_s"], result["peak_B"])


if __name__ == "__main__":
    main()
