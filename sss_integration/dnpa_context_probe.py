"""Independent fixed-route replay. Never update on evaluation rows."""

import argparse
import json
from pathlib import Path

import torch

from sss.records import digest
from sss.suites.ascii_school.dnpa_generalization import independent_panels, panel_ids
from .dnpa_context import Context, clock
from .dnpa_probe import (agreement, controls, credit_probe, development, identity,
                         independent, intervene, passes)
from .dnpa_regularization import (ARMS, CHECKS, SEEDS, read, validate_calibration, write)
from .dnpa_student import Student, batch
from .dnpa_train import schedule, score


def contextual_credit(model, heads, data, extra):
    reference = credit_probe(model, heads, data, "fixed", extra)
    with torch.no_grad():
        packet = model.produce(data["facts"])
        weights = torch.cat([model.route(x["facts"], x["start"], x["paths"], "fixed")[1]
                             for x in (data, extra)], 1)
        starts = torch.cat([data["start"][:, None].expand(-1, 2), extra["start"][:, None]], 1)
        paths = torch.cat([data["paths"], extra["paths"]], 1)
        answers = torch.cat([data["answer"], extra["answer"]], 1)
        _, predictions, shifted = heads.predict(packet, weights, starts, paths)
    for n, name in enumerate(("single", "shared", "triple"), 1):
        target = independent(model, packet, weights[:, :n], answers[:, :n])
        for key, values in (("context", predictions), ("shifted_context", shifted)):
            reference[name][key] = agreement(values[:, :n].mean(1), target)
    delta = independent(model, packet, weights[:, :1], answers[:, :1])
    delta -= independent(model, packet, weights[:, 1:2], answers[:, 1:2])
    reference["context_difference"] = agreement(predictions[:, 0] - predictions[:, 1], delta)
    return reference


@torch.no_grad()
def geometry(model, heads, pairs):
    """Effective rank over distinct values and changes in first-query read state."""
    groups, _ = pairs
    device = groups["original"]["facts"].device
    nodes = torch.arange(256, device=device)
    inputs = torch.stack((nodes, nodes * 0, nodes), -1)[None]
    coded = model.produce(inputs)[0]
    centered = coded - coded.mean(0)
    singular = torch.linalg.svdvals(centered.double())
    energy = singular.square()
    weights = energy / energy.sum().clamp_min(1e-30)
    rank = (-(weights * weights.clamp_min(1e-30).log()).sum()).exp() if energy.sum() > 0 else 0.
    readouts = {}
    for key, x in groups.items():
        packet = model.produce(x["facts"])
        _, w = model.route(x["facts"], x["start"], x["paths"], "fixed")
        signal = heads.contextual(packet, w, x["start"][:, None], x["paths"])
        if key == "original":
            baseline = signal
        else:
            readouts[key] = float((signal - baseline).norm(dim=-1).mean())
    return dict(rank=float(rank), rms=float(centered.square().mean().sqrt()), signal_changes=readouts)


def replay(root, spec, curve, validation, data, pairs, device):
    model = Student().to(device).eval()
    heads = Context().to(device).eval()
    checks = []
    if [m["step"] for m in curve] != list(CHECKS):
        raise ValueError("Missing checkpoint")
    for receipt in curve:
        start = clock(device)
        step = receipt["step"]
        state = read(root / f"step-{step}.pt", receipt["sha256"])
        if state["contract"] != spec or state["cursor"] != step:
            raise ValueError("Snapshot contract mismatch")
        model.load_state_dict(state["model"])
        heads.load_state_dict(state["heads"])
        if (identity(model) != receipt["student"] or identity(heads) != receipt["predictor"]
                or int(heads.count) != step * 32 * 2 * 24):
            raise ValueError("Snapshot identity mismatch")
        check, _ = score(model, validation, "fixed")
        if check != receipt["validation"]:
            raise ValueError("Validation replay mismatch")
        row, hits = score(model, data, "fixed")
        edits, families = intervene(model, "fixed", *pairs)
        row.update(edits=edits, controls=controls(model, data, "fixed"),
                   passes=passes(model, data, "fixed"), geometry=geometry(model, heads, pairs),
                   step=step, all_correct=int(families.sum()),
                   answers_mask=hits.flatten().int().tolist(), groups_mask=families.int().tolist())
        if step:
            row["credit"] = contextual_credit(model, heads, data, pairs[0]["key"])
        if any(p.grad is not None for net in (model, heads) for p in net.parameters()):
            raise ValueError("A replay must not accumulate parameter gradients")
        row["probe_s"] = clock(device) - start
        checks.append(row)
    return checks


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--seed", type=int, choices=SEEDS, required=True)
    p.add_argument("--arms", nargs="+", choices=ARMS)
    args = p.parse_args()
    torch.use_deterministic_algorithms(True)
    if args.device == "cuda":
        torch.cuda.set_per_process_memory_fraction(.025)
    groups = independent_panels()
    ids = panel_ids(groups)
    selected = validate_calibration(args.root, ids)
    validation = batch(groups["validation"], args.device)
    data = batch(groups["heldout"], args.device)
    pairs = development(groups["heldout"], args.device)
    initial = None
    for name in ARMS:
        root = args.root / f"{args.seed}-{name}"
        records = json.loads((root / "curve.json").read_text())
        spec = records["spec"]
        if (spec["panels"] != ids or spec["arm"] != name or spec["seed"] != args.seed
                or spec["steps"] != CHECKS[-1] or spec["device"] != args.device
                or spec["order"] != digest(schedule(args.seed, len(groups["practice"]), CHECKS[-1]))
                or spec["dropout"] != (selected["rate"] if name == "dropout" else 0.)
                or spec["torch"] != str(torch.__version__)):
            raise ValueError("Unmatched training specification")
        first = records["rows"][0]
        start_ids = (first["student"], first["predictor"])
        if initial is not None and start_ids != initial:
            raise ValueError("Unmatched initialization")
        initial = start_ids
    # Warm kernels and probe paths on validation only. No state is trained.
    warm = Student().to(args.device).eval()
    heads = Context().to(args.device).eval()
    heads.count.fill_(1)
    dev = development(groups["validation"], args.device)
    score(warm, validation, "fixed")
    intervene(warm, "fixed", *dev)
    controls(warm, validation, "fixed")
    passes(warm, validation, "fixed")
    geometry(warm, heads, dev)
    contextual_credit(warm, heads, validation, dev[0]["key"])
    for name in args.arms or ARMS:
        root = args.root / f"{args.seed}-{name}"
        records = json.loads((root / "curve.json").read_text())
        rows = replay(root, records["spec"], records["rows"], validation, data, pairs, args.device)
        write(root / "replay.json", dict(training=records, heldout=rows))
        print(args.seed, name, [(m["correct"], m["all_correct"]) for m in rows], flush=True)


if __name__ == "__main__":
    main()
