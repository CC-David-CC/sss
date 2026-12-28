"""Continue one registered staged reader beyond the original lag study."""

from sss.suites.ascii_school.reader_substeps_longer import BLOCKS, lineage, plan
from .reader_substeps_lag import _cli, _execute


def run(folder, seed, end, sink, device, incoming, *, mini=False):
    return _execute(folder, seed, end, sink, device, incoming, mini, plan, lineage)


if __name__ == "__main__":
    _cli(BLOCKS, run)
