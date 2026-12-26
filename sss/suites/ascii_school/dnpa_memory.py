"""Fixed recurrence conditions and validation-only calibration for dnpa.v8."""

ARMS = ("exact", "chunk", "suffix", "mean", "dni", "context", "shifted", "semantic", "shuffle")
DEPTHS = (4, 16, 64, 128)
CUTS = tuple(range(4, 64, 4))


def select(curves):
    for step in (16, 24, 32):
        exact, chunk = [next(x["validation"]["groups"] for x in curves[k] if x["step"] == step)
                        for k in ("exact", "chunk")]
        if exact >= 48 and exact-chunk >= 20:
            return step, True
    return 24, False
