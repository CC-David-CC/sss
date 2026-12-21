"""Verify per-bit test membership against the corresponding P4 parent digest."""

from math import isclose, isfinite

from .residual_report import HASH, require

METHODS = ("gradient", "random", "low")


def check_bits(records, training):
    require(len(records) == 3, "Need all three bit screens")
    for row, src in zip(records, training[::3], strict=True):
        require(
            row["seed"] == src["seed"]
            and row["source"] == src["checkpoint"]
            and HASH.fullmatch(row["converted"])
            and row["matrix"] == "layers.0.o.weight",
            "Wrong source model or matrix",
        )
        trials = row["rows"]
        require(len(trials) == 12, "Expected 12 flips")
        for bit in range(4):
            group = trials[bit * 3 : bit * 3 + 3]
            picked = group[0]
            for name, t in zip(METHODS, group, strict=True):
                require(
                    t["bit"] == bit
                    and t["method"] == name
                    and t["group"] == picked["group"]
                    and 0 <= t["group"] < 8192
                    and (8 if bit < 2 else 24) <= t["slot"] < 32
                    and (name == "gradient" or t["slot"] != picked["slot"])
                    and 0 < t["alternatives"] == picked["alternatives"]
                    and t["predicted"] >= picked["predicted"]
                    and isfinite(t["predicted"]),
                    "Unmatched or protected bit",
                )
                for field, panel in (
                    ("measured", "practice"),
                    ("validation", "validation"),
                ):
                    values = t["by_panel"]
                    require(
                        isfinite(t[field])
                        and isclose(
                            t[field],
                            (values[panel + "_equal"] + values[panel + "_count"]) / 2,
                            abs_tol=1e-14,
                        ),
                        "Panel mismatch",
                    )
                require(
                    0 <= t["gained"]
                    and 0 <= t["lost"]
                    and t["gained"] + t["lost"] <= min(8, t["changed"]),
                    "Invalid answer transitions",
                )
    return records
