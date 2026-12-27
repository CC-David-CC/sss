"""Read-only RTX replay for the unreliable worked-example experiment."""

import argparse
import json
import os
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_context_choice import PANELS, PINS
from sss.suites.ascii_school.reader_context_cues import TABLES, bank, design
from sss.suites.ascii_school.reader_context_depth import END
from sss.suites.ascii_school.reader_context_noise import CLEAN, MASS, SCHEMA, panel
from .dnpa_probe import identity
from .reader_context_choice import Read
from .reader_context_depth import write_new
from .reader_substeps import initialized, verify_step
from .structured_horizon import restore
from .structured_smoke import clock


def receipts(root, seed):
    from tools.residual.reader_context_depth_report import validate
    clean_path = root/"choice-rtx-12288"/f"{seed}.json"
    parent_path = root/"depth-rtx-12288"/f"{seed}-grouped-single.json"
    if (not all(p.is_file() and not p.is_symlink() for p in (clean_path, parent_path))
            or file_sha256(clean_path) != CLEAN[seed]):
        raise ValueError("Expected the published control")
    clean = json.loads(clean_path.read_bytes())
    parent = json.loads(parent_path.read_bytes())
    if (validate(parent) != (seed, "grouped-single") or clean["seed"] != seed
            or parent["checkpoint"] != PINS[seed] or clean["checkpoint"] != PINS[seed]
            or clean["parent"] != digest(parent) or clean["model"] != parent["rows"][-1]["model"]):
        raise ValueError("Wrong frozen reader")
    return parent, clean


def measure(net, plans, reference, device):
    reader = Read(net, device)
    results = {p: panel(plans[p], reader, reference[p]) for p in PANELS}
    size = sum(3*len(plans[p]) for p in PANELS)
    if (reader.scored, reader.generated) != (size*7*2*2, size*2):
        raise ValueError("Cached query count drift")
    return dict(panels=results, score_queries=reader.scored, final_queries=reader.generated)


def run(path, seed):
    device = "cuda"
    start = clock(device)
    root = Path(__file__).resolve().parents[1]/"docs/residual/reader-transfer/paired/substeps"
    record, clean = receipts(root, seed)
    plans = bank()
    if (any(len(plan) != TABLES for plan in plans.values())
            or design(seed, "explicit", [], plans)["trials"] != clean["trials"]):
        raise ValueError("Different development questions")
    cfg = record["design"]
    if (not path.is_file() or path.is_symlink() or cfg["hardware"] != torch.cuda.get_device_name(0)
            or cfg["torch"] != str(torch.__version__) or cfg["cuda"] != torch.version.cuda):
        raise ValueError("Wrong runtime or checkpoint file")
    net, opt = initialized(seed, False, device, False)
    saved = restore(path, PINS[seed], net, opt, cfg, False, device)
    verify_step(net, opt, END)
    model = identity(net)
    if saved["rows"] != record["rows"] or model != clean["model"]:
        raise ValueError("Wrong trajectory")
    cpu, gpu = torch.get_rng_state(), torch.cuda.get_rng_state()
    begin = clock(device)
    stats = measure(net, plans, clean["panels"], device)
    elapsed = clock(device)-begin
    verify_step(net, opt, END)
    if (model != identity(net) or file_sha256(path) != PINS[seed]
            or not torch.equal(cpu, torch.get_rng_state()) or not torch.equal(gpu, torch.cuda.get_rng_state())
            or (record, clean) != receipts(root, seed)):
        raise ValueError("Changed model, source or RNG")
    return dict(schema=SCHEMA, seed=seed, checkpoint=PINS[seed], parent=digest(record), model=model,
                clean=CLEAN[seed], trials=clean["trials"], mass=MASS, tables=TABLES, **stats,
                eval_s=elapsed, elapsed_s=clock(device)-start, peak_B=torch.cuda.max_memory_allocated())


def vacant(endpoint, output):
    if endpoint.resolve().parent == output.resolve().parent or not output.parent.is_dir():
        return False
    return not any(p.exists() or p.is_symlink() for p in (output, output.with_suffix(output.suffix+".partial")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("endpoint", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, required=True, choices=tuple(PINS))
    args = parser.parse_args()
    if (not vacant(args.endpoint, args.output) or torch.cuda.device_count() != 1
            or os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8"):
        parser.error("Need one allocated device, deterministic setup and unused output")
    torch.use_deterministic_algorithms(True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.cuda.set_per_process_memory_fraction(.55)
    result = run(args.endpoint, args.seed)
    write_new(args.output, result)
    print(args.seed, result["score_queries"], result["final_queries"], result["elapsed_s"], result["peak_B"])


if __name__ == "__main__":
    main()
