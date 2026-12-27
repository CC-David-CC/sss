"""Follow identical strict groups across the four registered composition readings."""

from .reader_substeps import require
from .reader_substeps_order_pairs import dispersion, paired

READINGS = (36864, 49152, 61440, 73728)


def encode(masks):
    """Encode each group's four passes in time order with the first in the high bit."""
    require(len(masks) == 4 and len(masks[0]) > 0
            and all(len(m) == len(masks[0]) and all(type(v) is int and v in (0, 1) for v in m)
                    for m in masks), "Missing or invalid strict masks")
    return [8*a+4*b+2*c+d for a, b, c, d in zip(*masks, strict=True)]


def summarize(counts, n):
    """Describe persistence after the 49,152 checkpoint and a return after a loss."""
    require(type(counts) is list and len(counts) == 16 and type(n) is int and n > 0
            and all(type(v) is int and v >= 0 for v in counts) and sum(counts) == n,
            "Wrong four-reading census")
    # Combine histories differing only at the earliest reading.
    a = [counts[i]+counts[i+8] for i in range(8)]
    return dict(start=sum(a[4:]), both=a[7], first_only=a[6], returned=a[5], neither=a[4],
                new_at_start=counts[7], all_four=counts[15], later_pair=a[3],
                earlier_return=counts[11], first_at_third=counts[3])


def check(counts, cells):
    """Match all four marginals and the three adjacent intersections."""
    require(len(cells) == len(READINGS), "Incomplete composition history")
    n = cells[0]["membership"]["n"]
    result = summarize(counts, n)
    for shift, cell in enumerate(reversed(cells)):
        bit = 1 << shift
        current = sum(v for i, v in enumerate(counts) if i & bit)
        require(cell["membership"] == dict(n=n, strict=current), "Wrong strict total")
        if shift < 3:
            previous = sum(v for i, v in enumerate(counts) if i & (bit << 1))
            kept = sum(v for i, v in enumerate(counts) if i & bit and i & (bit << 1))
            require(cell["change"] == dict(retained=kept, gained=current-kept, lost=previous-kept),
                    "Wrong adjacent overlap")
    return result


def compare(zero, rotated, width):
    """Reduce the private observations, preserving the table order for dispersion."""
    a, b = encode(zero), encode(rotated)
    result = dict(base=[a.count(i) for i in range(16)], shifted=[b.count(i) for i in range(16)])
    result["pair"] = paired([int(x in (7, 15)) for x in a], [int(x in (7, 15)) for x in b], width)
    return result


def audit(result, reference, rotation, tables, width):
    require(set(result) == {"base", "shifted", "pair"}, "Unknown comparison")
    left, right = check(result["base"], reference), check(result["shifted"], rotation)
    n = tables*width
    require(sum(result["base"]) == sum(result["shifted"]) == n, "Wrong panel")
    a, b = left["both"], right["both"]
    sd = dispersion(result["pair"], a, b, tables, width)
    return dict(base=left, shifted=right, change=b-a, points=100*(b-a)/n, sd=sd)
