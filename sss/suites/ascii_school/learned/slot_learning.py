"""Registered two-slot selection screen. Practice never contains BA."""

from sss.records import digest

from .curriculum import READINGS, SEEDS
from .diagnose import need
from .ledger import key

LABEL = "E2-slot-v1"
PROTOCOL = dict(version=LABEL, schedule="one-field-linear-withdrawal", full=3072, off=9216,
                scale=.25, target="zero-based reached instruction position",
                objective="mean position CE over reached decisions plus original action objective",
                selection="always learned", endpoint="retained BA paths at both final readings",
                panels=["fresh", "validation"], readings=list(READINGS))


def coefficient(completed):
    """Zero-based update. A full final interval must use action loss alone."""
    need(type(completed) is int and 0 <= completed < READINGS[-1], "Bad completed update")
    return .25 * min(1., max(0., (9216-completed)/6144))


def identify(control):
    need(control["experiment"] == "E2" and control["arm"] == "binary" and control["size"] == 30451712
         and control["seed"] in SEEDS, "Requires the matched frozen P4 controller")
    plan = digest(dict(control=digest(control), treatment=PROTOCOL))
    return key(LABEL, plan, control["parent"], "binary", control["size"], control["seed"],
               control["order"], control["bank"])


def validate_interval(interval, start):
    stop = start + interval["steps"]
    r = interval["selector"]
    decisions = r["decisions"]
    need(interval["steps"] == 256 and 0 <= start < stop <= READINGS[-1] and start % 256 == 0
         and r["first"] == coefficient(start) and r["last"] == coefficient(stop-1)
         and r["supervised"] == sum(coefficient(j) > 0 for j in range(start, stop))
         and 8*r["supervised"] <= decisions <= 16*r["supervised"],
         "Wrong hint schedule or number of decisions")
    need((decisions == 0) == (r["slot_ce"] is None), "Absent position loss needs a zero denominator")
    need(not decisions or 0. <= r["slot_ce"] < float("inf"), "Invalid slot loss")
    need(0 <= r["action_ce"] <= interval["loss"] + 1e-6 < float("inf")
         and (r["supervised"] or interval["loss"] == r["action_ce"]), "Invalid loss accounting")
