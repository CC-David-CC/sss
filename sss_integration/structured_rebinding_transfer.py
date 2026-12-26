"""Frozen content and repeated operation tests on the 7310 practice interventions."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import torch

from sss.records import digest, file_sha256
from sss.suites.ascii_school.reader_chain import assess, calls
from sss.suites.ascii_school.structured_rebinding_transfer import transfer
from sss.suites.ascii_school.structured_replication import fingerprint
from tools.residual.structured_rebinding import ARMS, BRANCHES, END, audit, parents
from .dnpa_probe import identity
from .reader_chain import read
from .structured_delayed import readout
from .structured_probe import observe
from .structured_smoke import clock
from .structured_teaching import Learner

PANEL = "5297f7842d396c23c6673fa6c370a525bf5c0c25f8a031a54ef98785d3512315"


def restore(net, payload, run):
    receipt = run["receipt"]
    if (receipt["cursor"] != END or receipt["size"] != len(payload)
            or receipt["sha256"] != sha256(payload).hexdigest()):
        raise ValueError("Unsealed weights")
    state = torch.load(BytesIO(payload), weights_only=True, map_location="cpu")
    design = {k: v for k, v in run.items() if k not in ("rows", "milestones", "receipt")}
    taught = run["branch"] == "continue"
    steps = END if taught else END-768
    counters = state["opt"]["state"]
    if (state["design"] != design or state["cursor"] != END or state["next_example"] != END*8
            or state["taught"] != taught or state["model"] != receipt["model"]
            or state["model"] != run["rows"][-1]["model"] or len(counters) != len(list(net.parameters()))
            or any(int(d["step"]) != steps for d in counters.values())):
        raise ValueError("Different intervention endpoint")
    net.load_state_dict(state["net"])
    net.taught = taught
    net.eval()
    if identity(net) != receipt["model"]:
        raise ValueError("Incorrect model identity")


def frozen(net, items, device):
    start = clock(device)
    free, helper, native, one = read(net, items, size=8)
    boundary = clock(device)
    results = assess(items, free, helper, native)
    return dict(one=one, rows=results, read_s=boundary-start, compose_s=clock(device)-boundary,
                calls=digest([x.tokens() for x in items.values()]))


def evaluate(net, groups, device):
    if net.training or len(groups) != 96 or fingerprint(groups) != PANEL:
        raise ValueError("Frozen reader and designated panel required")
    pin = identity(net)
    start = clock(device)
    single = observe(net, groups, device)
    trace, complete = readout(net, groups, device)
    single.update(trace=trace, trace_groups=complete)
    single_s = clock(device)-start
    blocks = [frozen(net, calls(part), device) for part in (groups[:48], groups[48:])]
    if (net.training or identity(net) != pin or any(p.grad is not None for p in net.parameters())):
        raise ValueError("Changed reader")
    return dict(model=pin, single=single, single_s=single_s, blocks=blocks, panel=PANEL)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("aggregate", type=Path)
    p.add_argument("expected")
    p.add_argument("branch", choices=BRANCHES)
    p.add_argument("arm", choices=ARMS)
    p.add_argument("out", type=Path)
    p.add_argument("--source-fd", type=int, required=True)
    a = p.parse_args()
    if torch.cuda.device_count() != 1 or a.out.exists() or file_sha256(a.aggregate) != a.expected:
        raise ValueError("Wrong device, output or report")
    torch.use_deterministic_algorithms(True)
    torch.cuda.set_per_process_memory_fraction(.035)
    torch.cuda.reset_peak_memory_stats()
    start = clock("cuda")
    data = json.loads(a.aggregate.read_bytes())
    if len(data["runs"]) != 8:
        raise ValueError("Incomplete comparison")
    run = audit(data, parents())[a.branch][a.arm]
    if run["torch"] != str(torch.__version__):
        raise ValueError("Changed runtime")
    net = Learner(True)
    with open(a.source_fd, "rb") as source:
        restore(net, source.read(run["receipt"]["size"]+1), run)
    net.to("cuda")
    loaded = clock("cuda")
    groups = transfer()
    prepared = clock("cuda")
    record = evaluate(net, groups, "cuda")
    record.update(branch=a.branch, intervention=a.arm, parent=a.expected, endpoint=run["receipt"]["sha256"],
                  torch=str(torch.__version__), batch=8, device="cuda", load_s=loaded-start,
                  prep_s=prepared-loaded, elapsed=clock("cuda")-start, peak=torch.cuda.max_memory_allocated())
    text = json.dumps(record, allow_nan=False, separators=(",", ":"))
    if record["elapsed"] > 900 or len(text)+1 > 5_000_000:
        raise ValueError("Over budget")
    with a.out.open("x") as f:
        print(text, file=f)
    print(record["model"], record["single"]["stages"][-1]["groups"], record["elapsed"])


if __name__ == "__main__":
    main()
