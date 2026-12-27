"""Extended same-table and interleaved exposures for the context experiment."""

from .reader_address import SEEDS
from .reader_compose import training
from .reader_context import grouped, problem
from .reader_substeps import READINGS, batches, panels

END = 12288
STEPS = tuple(s for s in READINGS if s <= END)
CELLS = ("grouped-single", "grouped-open2", "grouped-open4", "grouped-open8",
         "mixed-single", "mixed-open8")
PREFIX_STEPS = (1152, 2304, 4608, 9216, END)
SAVES = (288, 576, 1152, 2304, 4608, 6144, 9216, END)


def schedule(seed, cell):
    if seed not in SEEDS or cell not in CELLS:
        raise ValueError("Invalid seed or study arm")
    if cell.startswith("grouped-"):
        return grouped(seed, END)
    draws = batches(seed, "staged", END)
    if any(skill != "V" for skill, _ in draws):
        raise ValueError("Expected only single-read practice")
    return [list(batch) for _, batch in draws]


def intermediate(probes):
    """Every intermediate depth reuses exactly the same seven-demo sequence."""
    out = {}
    for n in (2, 4, 5, 6):
        for kind in ("related", "unrelated"):
            rows = probes[kind+"7"]
            if rows[7::8] != probes["none"]:
                raise ValueError("Unpaired targets")
            out[f"{kind}{n}"] = [r for i in range(0, len(rows), 8)
                                for r in (*rows[i:i+n], rows[i+7])]
    return out


def inputs():
    practice, probes, pins = problem()
    # Every original fresh query enters only the unassisted evaluation.
    # Prefix demonstrations are scored only against the fixed screen subset.
    census = training({"practice": panels()["fresh"]}, True)
    if len(census) != 1152 or not set(probes["none"]) <= set(census):
        raise ValueError("Changed fresh census")
    return practice, census, probes, pins
