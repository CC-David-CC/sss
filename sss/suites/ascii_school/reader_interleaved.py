"""Continue the six interleaved histories without restarting any task's draw stream."""

from random import Random

from .reader_substeps import SEEDS, SIZES, batches

BLOCK = 12288
ENDS = (61440, 73728)
PARENTS = {
    (7612, "packet"): "f32b321df448e37ee3af3fddfd9157ae25e4fdab20b93ff3f1bd95f644f66687",
    (7612, "sequence"): "7b2f48ae95e4f2d2bc15c69997be40cf5a22aba97c71a3be2f928f809505c84b",
    (7613, "packet"): "288a3761bf063b6dd18c630771717d0548ac974cbd1c6cab66cb5decbaa5bc80",
    (7613, "sequence"): "faa9fbeb8aa26e539e97a28c3267dec62ca11281c13bcfd7cd29286b752bd409",
    (7614, "packet"): "076e58d8096853243bf7fb957751814ac9302da4725033cd6b194e21dfa61f5b",
    (7614, "sequence"): "f300ac61303a0d456c3c7cd788ee38d26981b41efbd24b7c9ffe2c1e7ded06f1",
}


def schedule():
    first = [(s, arch) for arch in ("packet", "sequence") for s in SEEDS]
    return tuple((end, *key) for end, jobs in zip(ENDS, (first, reversed(first)), strict=True)
                 for key in jobs)


def plan(seed, end):
    """Use three independent shuffles as before, retaining every partially used epoch."""
    if seed not in SEEDS or end not in ENDS:
        raise ValueError("Unregistered continuation")
    streams = {name: Random(seed) for name in SIZES}
    draws = {name: iter(()) for name in SIZES}
    result = []
    for task in "VFCC"*(end//4):
        ids = next(draws[task], None)
        if ids is None:
            order = streams[task].sample(range(SIZES[task]), SIZES[task])
            draws[task] = iter(zip(*[iter(order)]*8, strict=True))
            ids = next(draws[task])
        result.append((task, ids))
    if result[:49152] != batches(seed, "interleaved", 49152):
        raise ValueError("Different original practice stream")
    return result


def anchored(seed, arch, end, pin, parent):
    if end not in ENDS or (seed, arch) not in PARENTS:
        return False
    cfg = parent["design"]
    return (parent["sha256"] == pin and parent["rows"][-1]["step"] == end-BLOCK
            and (cfg["seed"], cfg["arch"], cfg["schedule"], cfg["start"], cfg["mini"])
            == (seed, arch, "interleaved", end-2*BLOCK, False)
            and not any(k in cfg for k in ("lag_parents", "presentation"))
            and (pin if end == ENDS[0] else cfg["parent"]) == PARENTS[seed, arch])
