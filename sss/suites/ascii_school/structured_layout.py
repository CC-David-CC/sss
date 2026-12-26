"""Practice layout and supervision schedule for the structured 30M comparison."""

SEEDS = (7683, 7684, 7685)
STEPS = (0, 96, 384, 768, 1536, 3072, 6144, 9216, 12288)
ARCH = ("packet", "sequence")
COPY = tuple(a+"_copy" for a in ARCH)
CELLS = tuple(f"{a}_{mode}" for a in ARCH for mode in ("on_fixed", "on_order", "off_order", "off_fixed"))


def schedule():
    controls = [(seed, cell) for seed in SEEDS for cell in COPY]
    return controls + [(seed, CELLS[(i+3*j) % len(CELLS)]) for i in range(len(CELLS))
                       for j, seed in enumerate(SEEDS)]
