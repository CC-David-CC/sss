"""Continue a sealed staged packet reader with fixed or varying row permutations."""

from functools import partial
import sys

from sss.records import digest
from sss.suites.ascii_school.reader_substeps_longer import lineage, plan
from sss.suites.ascii_school.reader_substeps_row_order import ARMS, ENDS, FORK, STEP
from sss.suites.ascii_school.reader_substeps_row_recovery import BLOCKS, RECOVERY, manifest, require_anchor, window
from .reader_ba_long import require
from .reader_substeps_compare import _run_plan
from .reader_substeps_lag import _cli
from .structured_smoke import clock


def history(seed, arm, end, parent, pin, mini):
    """Only the fork can be shared. Every later block must use its own branch."""
    require(arm in ARMS[1:] and type(end) is int and end in BLOCKS, "Unregistered row branch")
    design = parent["design"]
    previous = None if end == ENDS[0] else manifest(seed, arm, end-STEP)
    require(design.get("presentation") == previous and design["mini"] is mini
            and pin == parent["sha256"], "Changed row-order parent")
    if mini:
        return design["lag_parents"]+[pin]
    if end in RECOVERY.ends:
        require_anchor(seed, arm, end, parent)
    return lineage(seed, end, parent, pin)


def run(folder, seed, end, sink, device, incoming, *, arm, mini=False):
    begin = clock(device)
    parent, pin, _, _ = incoming
    chain = history(seed, arm, end, parent, pin, mini)
    info = manifest(seed, arm, end)
    order = plan(seed, end)
    require(info["batches"] == digest([ids for _, ids in order[-STEP:]])
            and all(order[i] == ("C", window(end).indices(seed, i)) for i in range(end-STEP, end)),
            "Changed original batch or cursor")
    if mini:
        require(device == "cpu", "Expected CPU fixture")
        # Keep the miniature lag prefix. Exercise the first four actual updates
        # of each row-order block, including the matching initial partial pass.
        prefix = order[:2]+order[12288:12290]+order[24576:24576+4*(FORK//STEP-2)]
        order = prefix+[item for pos in range(FORK, end, STEP) for item in order[pos:pos+4]]
    return _run_plan(folder, seed, "packet", "staged", end, sink, device, incoming,
                     mini, True, begin, order, lag_parents=chain, presentation=info)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ARMS[1:]:
        raise SystemExit("First argument must be fixed or varying")
    _cli(BLOCKS, partial(run, arm=sys.argv.pop(1)))
