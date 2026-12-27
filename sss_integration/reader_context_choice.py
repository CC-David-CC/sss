"""Read-only demonstration likelihoods and greedy answers on three isolated readers."""

import argparse
import json
import os
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_context_choice import (
    MODES, PANELS, PINS, SCHEMA, Decision, choose, grade, observations, transition, visible,
)
from sss.suites.ascii_school.reader_context_cues import MASK, bank, design
from sss.suites.ascii_school.reader_context_depth import END
from .dnpa_probe import identity
from .reader_context_depth import write_new
from .reader_substeps import initialized, verify_step
from .structured_horizon import restore
from .structured_smoke import clock


class Read:
    """The model receives independent questions, never the correct target symbol."""

    def __init__(self, net, device):
        self.net = net.eval()
        self.device = device
        self.scored = self.generated = 0

    @torch.inference_mode()
    def score(self, queries, symbols):
        self.scored += len(queries)
        data = torch.tensor(queries, device=self.device)
        logits = []
        for x in data.split(32):
            blank = torch.full_like(x[:, 0], MASK)
            logits.append(self.net(x, None, blank)[-1][0][:, 0])
        logp = torch.cat(logits).log_softmax(-1)
        return logp.gather(1, torch.tensor(symbols, device=self.device)[:, None]).flatten().tolist()

    @torch.inference_mode()
    def emit(self, queries):
        self.generated += len(queries)
        answers = []
        for x in torch.tensor(queries, device=self.device).split(32):
            blank = torch.full_like(x[:, 0], MASK)
            first = self.net(x, None, blank)[-1][0][:, 0].argmax(-1)
            stop = self.net(x, None, first)[-1][0][:, 1].argmax(-1)
            answers.append(torch.stack((first, stop), dim=1))
        return torch.cat(answers).tolist()


def measure(net, plans, device):
    """Charge both candidates on every shown example and both generated tokens."""
    reader = Read(net, device)
    data, hits = {}, {}
    for panel in PANELS:
        cases = plans[panel]
        data[panel], hits[panel] = {}, {}
        base = {}
        for mode in MODES:
            inputs = observations(cases, mode)
            scored, generated = reader.scored, reader.generated
            start = clock(device)
            decisions = choose(inputs, reader.score, reader.emit)
            seconds = clock(device)-start
            if mode in ("0", "7"):
                base[mode] = decisions
            if ((mode == "reverse" and decisions != base["7"]) or
                    (mode == "missing" and decisions != base["0"])):
                raise ValueError("Evidence identity changed")
            row, flags = grade(cases, decisions)
            if mode != "0":
                prev = int(mode)-1 if mode.isdigit() else 7
                row["previous"] = transition(hits[panel][str(prev)], flags)
            if mode not in ("0", "1"):
                row["one"] = transition(hits[panel]["1"], flags)
            row.update(score_queries=reader.scored-scored, final_queries=reader.generated-generated,
                       seconds=seconds)
            data[panel][mode], hits[panel][mode] = row, flags

    # This optional reference knows the correct operation, never the expected symbol.
    # Run last so the search cannot use this information.
    cases = plans["same"]
    known = [(x.query, g.ops[0]) for x, g in zip(observations(cases, "0"),
             (q for case in cases for q in case.goals), strict=True)]
    start = clock(device)
    outputs = reader.emit([visible(x, op) for x, op in known])
    ref_s = clock(device)-start
    given = [Decision(op, 0., tuple(y)) for (_, op), y in zip(known, outputs, strict=True)]
    ref = grade(cases, given)[0]["answer"]
    return dict(panels=data, supplied=ref, supplied_s=ref_s,
                score_queries=reader.scored, final_queries=reader.generated)


def run(seed, path):
    from tools.residual.reader_context_depth_report import validate
    begin = clock("cuda")
    name = f"{seed}-grouped-single.json"
    root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
    record = json.loads((root/"depth-rtx-12288"/name).read_text())
    pin = PINS[seed]
    cfg = record["design"]
    if (not path.is_file() or path.is_symlink() or validate(record) != (seed, "grouped-single")
            or record["checkpoint"] != pin or cfg["hardware"] != torch.cuda.get_device_name(0)
            or cfg["torch"] != str(torch.__version__) or cfg["cuda"] != torch.version.cuda):
        raise ValueError("Wrong device, parent or published receipt")
    net, opt = initialized(seed, False, "cuda", False)
    saved = restore(path, pin, net, opt, cfg, False, "cuda")
    verify_step(net, opt, END)
    model = identity(net)
    if saved["rows"] != record["rows"] or model != record["rows"][-1]["model"]:
        raise ValueError("Wrong archived trajectory")
    cpu, gpu = torch.get_rng_state(), torch.cuda.get_rng_state()
    plans = bank()
    trials = design(seed, "explicit", [], plans)["trials"]
    stats = measure(net, plans, "cuda")
    verify_step(net, opt, END)
    if (model != identity(net) or file_sha256(path) != pin or
            not torch.equal(cpu, torch.get_rng_state()) or not torch.equal(gpu, torch.cuda.get_rng_state())):
        raise ValueError("Changed weights, source or RNG")
    return dict(schema=SCHEMA, seed=seed, checkpoint=pin, model=model, parent=digest(record),
                trials=trials, runtime_s=clock("cuda")-begin, peak_B=torch.cuda.max_memory_allocated(),
                **stats)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("endpoint", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, choices=tuple(PINS), required=True)
    args = parser.parse_args()
    if (torch.cuda.device_count() != 1 or os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8"
            or args.output.exists() or args.endpoint.resolve().parent == args.output.resolve().parent):
        parser.error("Need one allocated device, isolated output and deterministic runtime")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.cuda.set_per_process_memory_fraction(.55)
    record = run(args.seed, args.endpoint)
    write_new(args.output, record)
    print(record["seed"], record["score_queries"], record["final_queries"], record["runtime_s"])


if __name__ == "__main__":
    main()
