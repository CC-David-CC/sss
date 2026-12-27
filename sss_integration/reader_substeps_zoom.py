"""Retrospective timing of native packet composition in one historical interval.

Run on a dedicated process. Observe the existing trainer and discard its new
checkpoint. A partial run, a restart mismatch or a changed reading is unusable.
"""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from unittest.mock import patch

import torch
from torch.nn.functional import cross_entropy

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_substeps_persistence import AT_73728
from sss.suites.ascii_school.structured_teaching import STOP
from . import reader_substeps_compare as trainer
from .reader_ba_long import require
from .reader_substeps_keys import generate
from .reader_substeps_order import require_rng, rng_pins
from .structured_smoke import clock


START, END, STRIDE = 61440, 73728, 384
# SHA256 of the concatenated ASCII hex digests in run.json, step file order.
# These are the unreduced historical manifests and their original reading files.
INPUTS = {
    7612: (365806803,
           "89b7cfec19264369046fee0b72ea69be1ebbef853fe8d58b4870f2b87fb9dc9e",
           "75614213afaf0070667208390bd20917f77b3729cff0e8eeb6b0a2572575415c"),
    7613: (365806931,
           "15e6a709f0a3301616173eb32bb3574cb2b9300742ec39f5f39c26f54d480c37",
           "8877562f79a215295a35d482f4d7573d74d36b87a5488d2cc7cdbee9b927b12a"),
    7614: (365806803,
           "fc133852cf76dbc50fe45f075b33b58f4e984f9106f820ea0ae54f7985c6072b",
           "77704105e11fe8b7c47b347735424290c35ced6ef4bc1f91cd74c73de4d146ef"),
}


def manifest(root, end):
    names = ["run.json"] + [f"step-{t}.json.gz" for t in range(end-9216, end+1, 3072)]
    paths = [root/name for name in names]
    require(not root.is_symlink() and all(p.is_file() and not p.is_symlink() for p in paths),
            "Missing original readings")
    return sha256("".join(map(file_sha256, paths)).encode()).hexdigest()


def historical(seed, previous, original):
    size, left, right = INPUTS[seed]
    require((manifest(previous, START), manifest(original, END)) == (left, right),
            "Different historical data")
    a, b = map(trainer.read_report, (previous, original))
    require(a["design"]["seed"] == b["design"]["seed"] == seed
            and b["design"]["parent"] == a["sha256"] and b["sha256"] == AT_73728[seed]
            and a["rows"][-1]["step"] == b["design"]["start"] == START
            and b["design"]["steps"] == list(range(START+3072, END+1, 3072))
            and (manifest(previous, START), manifest(original, END)) == (left, right),
            "Different trajectory")
    return a, b, size


def match_row(row, expected):
    for name in ("step", "model", "scores", "interval"):
        require(row[name] == expected[name], f"Original {name} mismatch at {expected['step']}")


def outcome(flags, before):
    """Track turnover between the same requests. Export only aggregate counts."""
    value = dict(now=int(flags.sum()))
    if before is not None:
        require(flags.shape == before.shape, "Different groups")
        value.update(kept=int((flags & before).sum()), gained=int((flags & ~before).sum()),
                     lost=int((~flags & before).sum()))
    return value


def score(panel, predictions, previous, anchor):
    """Compute free answers, stability across edits, and row use on each program."""
    (_, _, y, loc, _), strata, _, controls, nt = panel
    answers, logits, rows = predictions
    require(len(y) == nt*96 and torch.isfinite(logits).all() and answers.shape == y.shape
            and rows.shape == loc.shape, "Wrong census")
    hits = (answers == y).all(1)
    shifted = (answers.roll(96, 0) == y).all(1)
    result, masks = {}, {}
    for name, (names, indices) in strata.items():
        raw = indices[:, 0]
        require(len(names) == 6 and len(raw) == nt*(36 if name == "familiar" else 12)
                and (controls["solver"][indices] == y[indices]).all()
                and not (controls["constant"][indices] == y[indices]).all(-1).all(-1).any(),
                "Bad edit controls")
        exact, strict = hits[raw], hits[indices].all(1)
        first, second = (rows[raw] == loc[raw]).unbind(1)
        linked = first & second
        current = dict(exact=exact, strict=strict, linked=linked)
        prior = previous.get(name, {})
        changes = {k: outcome(v, prior.get(k)) for k, v in current.items()}
        row = dict(n=len(raw), symbol=int((answers[raw, 0] == y[raw, 0]).sum()),
                   stop=int((answers[raw, 1] == STOP).sum()),
                   loss=float(cross_entropy(logits[raw], y[raw, 0])), first=int(first.sum()),
                   second=int(second.sum()), linked_exact=int((linked & exact).sum()),
                   shifted_strict=int(shifted[indices].all(1).sum()), **changes)
        if prior:
            size = len(raw)//nt
            wins = (exact.int()-prior["exact"].int()).reshape(nt, size).sum(1)
            row.update(tables_up=int((wins > 0).sum()), tables_down=int((wins < 0).sum()))
        if anchor is not None:
            ref = anchor["cells"][name]
            final, trace = ref["stages"][-1], ref["dependency"]["native"]
            require(strict.int().tolist() == ref["groups"] and int(exact.sum()) == final["exact"]
                    and row["stop"] == final["stop"] and row["loss"] == final["loss"]
                    and len(raw)-row["first"] == trace["first_miss"]["n"]
                    and trace["both"] == dict(n=int(linked.sum()), exact=row["linked_exact"])
                    and row["shifted_strict"] == ref["controls"]["shifted"]["strict"],
                    "Endpoint scores changed")
        result[name], masks[name] = row, current
    return result, masks


@torch.inference_mode()
def predict(net, bank, device):
    """Identical ordering and batch size to the native scorer. No targets enter generate."""
    x, op = bank[:2]
    chunks = []
    for i in range(0, len(x), 32):
        free, logits, first, second = generate(net, x[i:i+32].to(device), op[i:i+32].to(device), None)
        rows = torch.stack((first.argmax(-1), second.argmax(-1)), 1)
        chunks.append((free.cpu(), logits.cpu(), rows.cpu()))
    return tuple(torch.cat(values) for values in zip(*chunks, strict=True))


def split_orders(panel, predictions, masks, previous):
    """Count success on each original program and on the edits preserving both operations."""
    (x, op, y, loc, _), strata, _, _, nt = panel
    answers, _, rows = predictions
    correct = (answers == y).all(1)
    counts, state = {}, {}
    for family, (names, indices) in strata.items():
        require(names == ("original", "key", "first", "order", "alternative", "second"),
                "Different edit order")
        raw = indices[:, 0]
        require(torch.equal(correct[raw], masks[family]["exact"])
                and torch.equal(correct[indices].all(1), masks[family]["strict"]),
                "Different response order")
        # Split by encoded operations, independent of answer, location and model internals.
        for code, a, b in (("AA", 12, 12), ("AB", 12, 13), ("BB", 13, 13), ("BA", 13, 12)):
            at = (x[raw, 1] == a) & (op[raw] == b)
            if (family == "omitted") != (code == "BA"):
                require(not at.any(), "Wrong instruction family")
                continue
            selected = indices[at]
            base = selected[:, 0]
            trio = selected[:, [0, 1, 3]]
            require(len(base) == nt*12 and (x[trio, 1] == a).all() and (op[trio] == b).all()
                    and torch.equal(x[base, 0], torch.arange(12).repeat(nt))
                    and torch.equal(x[trio[:, 1], 0], (x[base, 0] + 1) % 12)
                    and torch.equal(x[trio[:, 2], 0], x[base, 0])
                    and torch.equal(y[base], y[trio[:, 2]]), "Unmatched instruction views")
            first, second = (rows[base] == loc[base]).unbind(1)
            hit = correct[base]
            flags = dict(exact=hit, same=correct[trio].all(1), strict=correct[selected].all(1),
                         linked=first & second, joint=first & second & hit)
            prior = previous.get(code, {})
            counts[code] = dict(first=int(first.sum()), second=int(second.sum()),
                                **{k: outcome(v, prior.get(k)) for k, v in flags.items()})
            state[code] = flags
    require(set(state) == {"AA", "AB", "BB", "BA"}, "Missing instruction")
    return counts, state


class Observer:
    """Installed only during one synchronous replay in a dedicated process."""

    def __init__(self, parent, target, device, stride):
        boundary = parent["rows"][-1]
        self.cursor = self.start = boundary["step"]
        self.end = target["rows"][-1]["step"]
        self.stride, self.device = stride, device
        self.reference = {r["step"]: r for r in target["rows"]}
        self.anchors = {self.start: boundary, self.end: target["rows"][-1]}
        self.banks = None
        self.orders, self.order_state = None, {}
        self.metrics, self.curve, self.pending, self.checked = {}, [], [], []
        self.advance = trainer.advance
        self.prepare = trainer.prepare_tests
        self.write = trainer.write_row

    def prepare_tests(self, tables):
        require(self.banks is None, "Repeated setup")
        tests = self.prepare(tables)
        self.banks = {s: tests[1][s] for s in ("practice", "fresh")}
        return tests

    def measure(self, net, opt):
        mark = clock(self.device)
        step = self.cursor
        trainer.verify_step(net, opt, step)
        before = rng_pins(self.device)
        model = trainer.identity(net)
        anchor = self.anchors.get(step)
        if anchor:
            require(model == anchor["model"], "Wrong boundary model")
        row = dict(step=step, model=model)
        if step != self.start:
            require(len(self.pending) == self.stride, "Missed training interval")
            # Same CE over the two teacher-forced output positions as in reader_ordered.
            row["train_answer"] = float(torch.stack(self.pending).mean(0)[0])
            self.pending.clear()
        reading = dict(step=step)
        modes = [(m, m.training) for m in net.modules()]
        try:
            net.eval()
            for name, panel in self.banks.items():
                expected = anchor["scores"][name]["native"] if anchor else None
                output = predict(net, panel[0], self.device)
                row[name], self.metrics[name] = score(panel, output, self.metrics.get(name, {}), expected)
                if self.orders is not None:
                    reading[name], self.order_state[name] = split_orders(
                        panel, output, self.metrics[name], self.order_state.get(name, {}))
        finally:
            for module, mode in modes:
                module.training = mode
        require_rng(self.device, before)
        require(trainer.identity(net) == model, "Observation changed parameters")
        trainer.verify_step(net, opt, step)
        row["observation_s"] = clock(self.device)-mark
        self.curve.append(row)
        if self.orders is not None:
            self.orders.append(reading)

    def update(self, net, opt, item, **options):
        # The original restart proof explicitly chooses its recomputation mode.
        # It is discarded before the two-frame parent restore completes.
        if options:
            require(set(options) == {"recompute"} and not self.curve, "Unexpected split call")
            return self.advance(net, opt, item, **options)
        if not self.curve:
            self.measure(net, opt)
        require(item[0] == "C" and self.cursor < self.end, "Unexpected training update")
        result = self.advance(net, opt, item)
        self.pending.append(result)
        self.cursor += 1
        if (self.cursor-self.start) % self.stride == 0:
            self.measure(net, opt)
        return result

    def check_row(self, folder, row):
        step = row["step"]
        require(step == self.cursor == self.curve[-1]["step"]
                and self.curve[-1]["model"] == row["model"], "Skipped or mistimed observation")
        match_row(row, self.reference[step])
        self.checked.append(step)
        self.write(folder, row)


def replay(folder, parent, target, size, source, sink, *, mini=False, orders=None):
    """Return the aggregate only after full equality, excluding costs and output file digest."""
    seed = parent["design"]["seed"]
    device, stride = ("cpu", 1) if mini else ("cuda", STRIDE)
    require(seed in INPUTS and target["design"]["seed"] == seed
            and target["design"]["parent"] == parent["sha256"]
            and parent["design"]["mini"] is mini and target["design"]["mini"] is mini,
            "Wrong parent")
    observer = Observer(parent, target, device, stride)
    require(orders is None or type(orders) is list and not orders, "Expected empty output")
    observer.orders = orders
    incoming = parent, parent["sha256"], size, source
    mark = clock(device)
    # Keep the historical module unmodified, including its split proof and standard readings.
    with (patch.object(trainer, "prepare_tests", observer.prepare_tests),
          patch.object(trainer, "advance", observer.update),
          patch.object(trainer, "write_row", observer.check_row)):
        saved = trainer.run(folder, seed, "packet", "staged", END, sink, device,
                            incoming=incoming, mini=mini, extension=True)
    require(saved["design"] == target["design"] and observer.checked == target["design"]["steps"]
            and [r["step"] for r in observer.curve] == list(range(observer.start, observer.end+1, stride))
            and not observer.pending, "Incomplete or changed replay")
    require(len(saved["rows"]) == len(target["rows"]), "Missing original reading")
    for actual, expected in zip(saved["rows"], target["rows"], strict=True):
        match_row(actual, expected)
    return dict(schema=1, seed=seed, mini=mini, stride=stride, parent=parent["sha256"],
                original=target["sha256"], checked=observer.checked, replay_s=clock(device)-mark,
                peak_B=saved["peak"], readings=observer.curve)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("seed", type=int, choices=sorted(INPUTS))
    p.add_argument("previous", type=Path)
    p.add_argument("original", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--source-fd", type=int, required=True)
    p.add_argument("--orders", action="store_true", help="Also count fixed-instruction edits")
    args = p.parse_args()
    require(args.source_fd >= 3 and torch.cuda.device_count() == 1, "Need one stream and GPU")
    previous, original, size = historical(args.seed, args.previous, args.original)
    require(previous["design"]["torch"] == str(torch.__version__), "Different runtime")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.0081)
    args.output.mkdir(mode=0o700)
    orders = [] if args.orders else None
    with os.fdopen(args.source_fd, "rb") as source, open(os.devnull, "wb") as sink:
        report = replay(args.output/"private", previous, original, size, source, sink, orders=orders)
    historical(args.seed, args.previous, args.original)
    with (args.output/"aggregate.json").open("x") as f:
        json.dump(report, f, sort_keys=True, allow_nan=False, separators=(",", ":"))
    require(json.loads((args.output/"aggregate.json").read_bytes()) == report, "Output changed")
    if orders is not None:
        extra = dict(schema=1, seed=args.seed, timing=digest(report), orders=orders)
        with (args.output/"orders.json").open("x") as f:
            json.dump(extra, f, sort_keys=True, allow_nan=False, separators=(",", ":"))
        require(json.loads((args.output/"orders.json").read_bytes()) == extra, "Order output changed")
    print("verified timing", args.seed, report["checked"], digest(report), flush=True)


if __name__ == "__main__":
    main()
