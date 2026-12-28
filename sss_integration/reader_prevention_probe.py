"""Only aggregate comparisons of repeated hits leave the measurement process."""

import torch

from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.reader_prevention import OFFSETS, history_grid, lag_contrasts
from .reader_substeps_keys import paired


def histories(flags):
    records = []
    for key in history_grid():
        arm, panel, metric = key.values()
        series = torch.stack([flags[arm][k][panel][metric] for k in OFFSETS])
        require(series.dtype == torch.bool and series.shape == (len(OFFSETS), 96), "Wrong history shape")
        bits = 1 << torch.arange(len(OFFSETS))
        codes = (series.long()*bits[:, None]).sum(0)
        records.append(dict(**key, counts=torch.bincount(codes, minlength=1 << len(OFFSETS)).tolist()))
    return records


def lag_pairs(flags):
    result = []
    for pair in lag_contrasts():
        def mask(side):
            return flags[pair[side]][pair[side+"_offset"]][pair["panel"]][pair["metric"]]
        result.append(dict(**pair, **paired(mask("before"), mask("after"))))
    return result


def anchor_interval(before, after):
    return {panel: {name: {mode: {event: paired(before[panel][name][mode][event], hit)
                                  for event, hit in bits.items()}
                           for mode, bits in callers.items()}
                    for name, callers in paths.items()}
            for panel, paths in after.items()}
