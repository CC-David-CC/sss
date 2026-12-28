"""Optional practice-only adapter for paired row presentation experiments."""

from sss.suites.ascii_school.reader_substeps_row_order import INITIAL_WINDOW
from sss.suites.ascii_school.reader_substeps_row_recovery import RECOVERY
from .reader_compose import encode


def batch(seed, arm, cursor, item, device):
    """Use the original encoder so both location targets follow each permutation."""
    task, ids = item
    if task != "C":
        raise ValueError("Expected the registered composition continuation")
    window = INITIAL_WINDOW if cursor < RECOVERY.begin else RECOVERY
    requests = window.present(seed, arm, cursor, ids)
    tensors = encode(requests, "cpu")
    return task, tuple(t.to(device) for t in tensors)
