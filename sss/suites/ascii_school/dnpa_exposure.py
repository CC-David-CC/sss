"""Does practice with the sibling visible change later free use?"""

from . import dnpa_share as base

OPEN = 16
LEARNED = ("ste", "exact", "reader", "shift", "mean")
ARMS = ("always", "never", "oracle", "shuffle", "zero", *LEARNED, *("open_"+a for a in LEARNED))


def generate(splits):
    return base.generate(splits, exposure=True)


def select(curves):
    for t in base.STEPS[1:-1]:
        if t <= OPEN:
            continue
        a, b = (next(r["groups"] for r in curves[k] if r["step"] == t) for k in ("oracle", "never"))
        if a >= 48 and a-b >= 20:
            return t, True
    return 48, False
