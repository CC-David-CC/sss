"""Check matched practice-only forward sensitivity measurements."""

from math import isfinite

from .residual_report import HASH, require


def directional(data, pilots):
    require(
        len(data) == 3 and len({r["items"] for r in data}) == 1,
        "Unmatched practice items",
    )
    for r, base in zip(data, pilots[::3], strict=True):
        require(
            HASH.fullmatch(r["items"])
            and r["source"] == base["checkpoint"]
            and r["seed"] == base["seed"]
            and r["matrix"] == "layers.0.o.weight",
            "Unexpected source",
        )
        ev = r["explained"]
        require(
            len(ev) == 8
            and sorted(ev, reverse=True) == ev
            and min(ev) > 0
            and sum(ev) <= 1.000001,
            "Invalid basis coverage",
        )
        require(
            all(
                isfinite(r[k]) and r[k] > 0
                for k in (
                    "fit_seconds",
                    "reverse_seconds",
                    "missing_norm",
                    "initial_loss",
                    "radius",
                )
            )
            and isfinite(r["full_delta"])
            and isfinite(r["short_delta"]),
            "Invalid directional baseline",
        )
        cells = r["records"]
        require(len(cells) == 12, "Missing repeat")
        for i, method in enumerate(("pca", "isotropic", "coordinates")):
            prev = 0
            for rank, m in zip((1, 2, 4, 8), cells[i * 4 : i * 4 + 4], strict=True):
                require(
                    m["method"] == method
                    and m["rank"] == rank
                    and m["basis_bytes"] == rank * 512 * 512 * 8
                    and prev - 1e-7 <= m["recovered"] <= 1.0000001
                    and isfinite(m["delta"])
                    and 0 <= m["max_error"] < 1e-3
                    and isfinite(m["seconds"])
                    and m["seconds"] > 0,
                    "Invalid direction or scale",
                )
                prev = m["recovered"]
    return data
