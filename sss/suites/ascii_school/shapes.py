"""Fixed-budget dense interventions. Layer order is input to output."""

OFFSETS = {
    "flat": (0,) * 8,
    "widening": (-7, -5, -3, -1, 1, 3, 5, 7),
    "narrowing": (7, 5, 3, 1, -1, -3, -5, -7),
    "wave": (-4, 4, -4, 4, -4, 4, -4, 4),
    "middle-wide": (-6, -2, 2, 6, 6, 2, -2, -6),
    "middle-thin": (6, 2, -2, -6, -6, -2, 2, 6),
    "stepped": (-4, -4, -4, -4, 4, 4, 4, 4),
}

SHAPES = {
    name: (8, 512, tuple(2048 + 128 * v for v in offsets), 1, 1, 8, 2)
    for name, offsets in OFFSETS.items()
}
SHAPES.update(
    {
        "deep": (12, 384, (1856,) * 12, 1, 1, 6, 2),
        "wide-shallow": (6, 768, (1600,) * 6, 1, 1, 12, 2),
    }
)


def parameters(profile):
    n, d, widths, e, k, q, g = SHAPES[profile]
    if (
        len(widths) != n
        or d != 64 * q
        or q % g
        or e != 1
        or k != 1
        or any(f <= 0 or f % 32 for f in widths)
    ):
        raise ValueError("Invalid dense profile")
    return d * (128 + 1 + n * (2 * d + 2 * g * 64 + 2) + 3 * sum(widths))
