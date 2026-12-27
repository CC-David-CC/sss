"""Frozen compact commands after controlled changes in phrasing."""

import argparse
import json
import os
import re
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.episodic_memory.field_wording import (
    ANCHORS, FORMS, INPUTS, MODE, PANELS, VALUE_INPUTS, VERBS, VERSION, bank, check, inspect, value_bank,
)
from sss.suites.episodic_memory.lexicon import IDS
from sss.suites.episodic_memory.second_call import prefixes
from .dnpa_probe import identity
from .episodic_memory import setup, sync
from .episodic_probe import fingerprint
from .field_continue import check_optimizer
from .field_probe import flattened, grouped, interact
from .reader_context_depth import write_new
from .second_call_probe import decode
from .structured_horizon import restore


def decisions(samples):
    """The supplied result never includes a second command or final answer."""
    lines = []
    for group in samples:
        for i in (0, 2):
            traces = [t for _, t in group[i:i+2]]
            x, y = [prefixes(t, MODE)[1] for t in traces]
            diff = [j for j, (a, b) in enumerate(zip(x[0], y[0], strict=True)) if a != b]
            check(len(diff) == 1, "Not one changed word")
            j, = diff
            check((x[0][j], y[0][j]) == (IDS["text"], IDS["actor"]), "Wrong field position")
            neutral = ((*x[0][:j], IDS["<hidden>"], *x[0][j+1:]), x[1])
            for t in traces:
                first, given = prefixes(t, MODE)
                masked = prefixes(t, MODE, True)[1]
                lines.append((t, dict(first=first, given=given, hidden_id=masked, hidden_field=neutral)))
    return lines


def isolated(net, samples, device):
    """Score prefixes and full commands independently. Do not execute these probes."""
    cases = decisions(samples)
    # Preserve the original second-call batch order. Do not mix first decisions into
    # that batch, even when both queues have the same number of distinct prefixes.
    outputs = {}
    for names in (("given", "hidden_id", "hidden_field"), ("first",)):
        keys = tuple(dict.fromkeys(q[k] for _, q in cases for k in names))
        part = decode(net, keys, device)
        check(part.keys() == set(keys) and outputs.keys().isdisjoint(part), "Bad decision queue")
        outputs.update(part)
    scores = {}
    for name in cases[0][1]:
        records = [inspect(t, 0 if name == "first" else 1, outputs[q[name]]) for t, q in cases]
        scores[name] = {k: grouped([r[k] for r in records]) for k in records[0]}
    for condition, field in (("hidden_id", "identifier"), ("hidden_field", "field_token")):
        check(scores[condition][field]["strict"] == 0, "Distinguished identical inputs")
    return scores


def sessions(net, samples, device):
    results = interact(net, flattened(samples), MODE, device)
    metrics = ("first", "calls", "correct", "exact")
    bits = {k: tuple(bool(r[k]) for r in results) for k in metrics}
    groups = {k: grouped(col) for k, col in bits.items()}
    # Match the registered free-session format, including zeroes.
    groups["counts"] = {k: sum(r[k] for r in results) for k in results[0]}
    groups["counts"]["n"] = len(results)
    return groups, bits


def transitions(left, right):
    """Retain pairing at the strict four-request history level."""
    def each(bits):
        return [all(bits[i:i+4]) for i in range(0, len(bits), 4)]

    def pair(x, y):
        check(len(x) == len(y) and len(x) > 0 and len(x) % 4 == 0, "Incomplete history")
        values = list(zip(each(x), each(y), strict=True))
        return dict(both=sum(a and b for a, b in values), lost=sum(a and not b for a, b in values),
                    gained=sum(b and not a for a, b in values), neither=sum(not a and not b for a, b in values))

    check(set(left) == set(right), "Different scores")
    return {name: pair(left[name], right[name]) for name in left}


def comparisons():
    for verb in VERBS:
        for form in FORMS[1:]:
            yield f"{verb}_standard", f"{verb}_{form}"
    for form in FORMS:
        for verb in VERBS[1:]:
            yield f"read_{form}", f"{verb}_{form}"
    yield "read_standard", "schema"


def checked(panel, scores, previous):
    key = ANCHORS[panel]
    check(scores["free"] == (previous["free"] if key == "fresh" else previous["extra"][key]),
          "Original free-session counters changed")
    if key == "fresh":
        for cond, data in previous["second"].items():
            new = scores["isolated"][cond]
            for old, name in (("id", "identifier"), ("field", "parsed_field"), ("call", "call")):
                check(data[old] == new[name], "Different supplied-result reading")


@torch.inference_mode()
def measure(net, panels, device, *, previous=None):
    check(tuple(panels) == PANELS, "Incorrect prompt roster")
    revised = value_bank(panels)
    revised_id = fingerprint({name: flattened(samples) for name, samples in revised.items()})
    check(len(panels["read_standard"]) != 32 or revised_id == VALUE_INPUTS, "Changed value census")
    out, bits, changes = {}, {}, {}
    for name, samples in panels.items():
        readings, bits[name] = sessions(net, samples, device)
        updated, changes[name] = sessions(net, revised[name], device)
        check(bits[name]["first"] == changes[name]["first"], "Different first decision")
        out[name] = dict(free=readings, changed=updated, isolated=isolated(net, samples, device),
                         across_values=transitions(bits[name], changes[name]))
        if previous is not None and name in ANCHORS:
            checked(name, out[name], previous)
    if previous is not None:
        control = tuple(a[:2]+b[:2] for a, b in zip(panels["read_standard"], revised["read_standard"], strict=True))
        check(sessions(net, control, device)[0] == previous["extra"]["changed"], "Changed value replay")
    pairs = {a+"__"+b: transitions(bits[a], bits[b]) for a, b in comparisons()}
    all_eight = {name: {k: tuple(x and y for x, y in zip(col, changes[name][k], strict=True))
                        for k, col in values.items()} for name, values in bits.items()}
    joint = {a+"__"+b: transitions(all_eight[a], all_eight[b]) for a, b in comparisons()}
    return dict(results=out, comparisons=pairs, both_values=joint, value_inputs=revised_id)


def validate(record, expected, reader, arm, mini=False):
    from tools.residual.field_report import ORDER, checked as enrolled
    check((reader, arm) in ORDER and re.fullmatch("[0-9a-f]{64}", expected)
          and record["checkpoint"] == expected, "Unverified endpoint")
    d = record["design"]
    check(d["arch"] == reader and d["arm"] == arm and d["mode"] == MODE and
          d["seed"] == 7701 and d["mini"] is mini and d["torch"] == str(torch.__version__),
          "Changed reader or runtime")
    if mini:
        check(d["device"] == "cpu" and d["base"] == 2 and
              [r["step"] for r in record["rows"]] == [0, 8, 16], "Wrong tiny control")
    else:
        enrolled(record, reader, arm)
        check(record["rows"][-1]["step"] == 12288 and d["base"] == 125000, "Not final")
    return d


def frozen(source, reader, arm, expected, receipt, *, mini=False):
    """Open an existing end state under its own design. Never load data for training."""
    device = "cpu" if mini else "cuda"
    path, report = source / "endpoint.pt", source / "run.json"
    check(all(p.is_file() and not p.is_symlink() for p in (report, path)) and
          not source.is_symlink(), "Expected sealed files")
    check(file_sha256(report) == receipt, "Incorrect receipt")
    record = json.loads(report.read_bytes())
    design = validate(record, expected, reader, arm, mini)
    if not mini:
        check(torch.cuda.device_count() == 1 and torch.cuda.is_bf16_supported()
              and os.environ.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8", "One deterministic BF16 device")
        torch.cuda.set_per_process_memory_fraction(.1)
    torch.use_deterministic_algorithms(True)
    start = sync(device)
    panels = bank(n=1 if mini else 32)
    identity_inputs = fingerprint({name: flattened(samples) for name, samples in panels.items()})
    check(mini or identity_inputs == INPUTS, "Wrong diagnostic questions")
    net, opt = setup(reader, 7701, device, mini)
    saved = restore(path, expected, net, opt, design, False, device)
    expected_history = {k: v for k, v in record.items() if k not in ("checkpoint", "elapsed", "peak")}
    public = {k: v for k, v in saved.items() if k != "private"}
    check(json.loads(json.dumps(public, allow_nan=False)) == expected_history, "Changed history")
    model = identity(net)
    last = record["rows"][-1]
    check(model == last["model"], "Changed weights")
    at = design["base"] + last["step"]
    check_optimizer(opt, at)
    net.eval()
    cpu = torch.get_rng_state()
    gpu = None if mini else torch.cuda.get_rng_state()
    tick = sync(device)
    readings = measure(net, panels, device, previous=last["scores"])
    elapsed = sync(device)-tick
    check_optimizer(opt, at)
    check(identity(net) == model and file_sha256(path) == expected and file_sha256(report) == receipt
          and torch.equal(cpu, torch.get_rng_state()) and (mini or torch.equal(gpu, torch.cuda.get_rng_state())),
          "Changed model, source or random state")
    return dict(version=VERSION, arch=reader, arm=arm, mini=mini, checkpoint=expected,
                receipt=receipt, parent=digest(record), model=model, step=at, inputs=identity_inputs,
                eval_s=elapsed, elapsed_s=sync(device)-start,
                peak=0 if mini else torch.cuda.max_memory_allocated(), **readings)


def vacant(source, dest):
    """Keep partial and completed results outside the training record."""
    partial = dest.with_suffix(dest.suffix+".partial")
    return (dest.parent.is_dir() and not dest.resolve().is_relative_to(source.resolve())
            and all(not p.is_symlink() and not p.exists() for p in (dest, partial)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--reader", required=True, choices=("packet", "sequence"))
    p.add_argument("--arm", required=True, choices=("together", "apart", "ordinary"))
    p.add_argument("--expected-checkpoint", required=True)
    p.add_argument("--expected-receipt", required=True)
    args = p.parse_args()
    dest = args.output
    if not vacant(args.source, dest):
        p.error("Use an unused path outside the source directory")
    result = frozen(args.source, args.reader, args.arm, args.expected_checkpoint, args.expected_receipt)
    write_new(dest, result)
    print(args.reader, args.arm, result["step"], result["eval_s"], file_sha256(dest))


if __name__ == "__main__":
    main()
