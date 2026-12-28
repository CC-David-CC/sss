"""Frozen E2 position intervention, including actual stopped primitive responses."""

from time import monotonic

import torch

from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.statistics import report_change
from ..dnpa_probe import identity
from .controller import Policy
from .evaluate import evaluate
from .position import MODES, _apply


ORDERS = ("AA", "AB", "BA", "BB")
SETTINGS = (*MODES, "both_shift")
METRICS = ("original", "endpoint", "strict", "in_family")


class Directed(torch.nn.Module):
    """An evaluation adapter that changes attention without setting any action."""

    def __init__(self, policy, setting):
        super().__init__()
        need(type(policy) is Policy and not policy.training and setting in MODES, "Frozen E2 only")
        self.policy = policy
        self.setting = setting
        self.cursor = None
        self.eval()

    def memory(self, instructions):
        need(not self.training and instructions.ndim == 2 and instructions.shape[1] == 2
             and ((instructions == 0) | (instructions == 1)).all(), "Binary two-step requests only")
        self.cursor = 0
        return self.policy.memory(instructions)

    def forward(self, memory, key, status, state):
        need(not self.training and self.cursor in (0, 1) and not torch.is_grad_enabled(),
             "Require an active evaluation batch")
        select = MODES[self.setting][self.cursor]
        self.cursor += 1
        fields, next_state, _ = _apply(self.policy, memory, key, status, state, select)
        return fields, next_state


def paired(current, other):
    need(current and current.keys() == other.keys(), "Different original groups")
    both = sum(current[k] and other[k] for k in current)
    return dict(kept=both, lost=sum(current.values())-both, gained=sum(other.values())-both,
                neither=len(current)-sum(current.values())-sum(other.values())+both)


def flags(reading):
    records = {tuple(row[:4]): row[4] for row in reading["groups"]}
    need(len(records) == len(reading["groups"]) == reading["scores"]["all"]["groups"],
         "Missing or duplicate groups")
    return {order: {name: {k: v[name] for k, v in records.items() if k[2] == order}
                    for name in METRICS} for order in ORDERS}


def matched(before, after):
    """Paired changes on original paths. Preserve semantic table indices."""
    need(before.keys() == after.keys() and before, "Mismatched endpoints")
    summary = report_change(before, after)
    return {field: summary[field] for field in ("retained", "lost", "gained", "neither", "delta")}


def describe(row, supplied):
    need(row["ids"] == supplied["ids"] and row["cost"]["method"] == "offline_join"
         and not row["assisted"], "Different comparison or assisted key")
    reference = supplied["events"]
    actual = row["events"]
    need(len(actual) == len(reference), "Wrong number of requests")
    disagree = sum(x != y for x, y in zip(actual, reference))
    need((disagree == 0) == (row["decisions"] == supplied["decisions"]), "Trace mismatch")
    result = dict(lookups=row["cost"]["calls"], requests=len(actual), differences=disagree,
                  execution_s=row["cost"]["execution_s"], elapsed_s=row["cost"]["elapsed_s"],
                  orders={})
    for order in ORDERS:
        item = row["scores"][order]
        info = {k: item[k] for k in (*METRICS, "groups")}
        info["first"] = item.get("survived_1", 0)
        need(info["original"] <= info["first"] <= info["groups"],
             "Bad survival counts")
        result["orders"][order] = info
    return result


def one(policy, reader, episodes, name, *, check=None):
    need(name in SETTINGS, "Invalid attention condition")
    model = Directed(policy, "both" if name == "both_shift" else name)
    return evaluate(model, reader, episodes, "binary", token_shift=name == "both_shift", check=check)


def _public_check(row, cell):
    need(row["cost"]["calls"] == cell["costs"]["calls"], "Call total changed")
    for scope, counts in cell["counts"].items():
        need(row["scores"][scope] == counts, "Different "+scope+" reader outcomes")


@torch.inference_mode()
def compare(policies, reader, episodes, panel, online, expected, *, check=None):
    """Compare both steps for one seed and split. Never advance with the target key."""
    need(panel in ("validation", "fresh") and set(policies) == {9216, 12288} and len(episodes) == 48,
         "Both E2 checkpoints and an entire development panel are required")
    before = reader.lookups
    clock = monotonic()
    supplied = evaluate(None, reader, episodes, "binary", check=check)
    _public_check(supplied, online["supplied"]["binary"]["plain"])
    report = dict(panel=panel, supplied=describe(supplied, supplied), checkpoints={}, retention={})
    original = {}
    for step in sorted(policies):
        policy = policies[step]
        target = expected["models"][str(step)]
        first = identity(policy)
        need(first == target["model"], "Policy changed")
        start = expected["fingerprints"][str(step)][panel]
        cells = {}
        native = None
        for name in SETTINGS:
            row = one(policy, reader, episodes, name, check=check)
            need(row["ids"] == start["ids"] and row["shifted"] == (name == "both_shift"),
                 "Changed request IDs or transport")
            if name == "native":
                need(row["decisions"] == start["decisions"], "Native trace drift")
                _public_check(row, online["controller"]["binary"]["panels"][str(step)]["plain"])
            info = describe(row, supplied)
            sample = flags(row)
            if name == "native":
                native = sample
            info["from_native"] = {order: paired(native[order]["original"], sample[order]["original"])
                                   for order in ORDERS}
            if name == "both":
                info["ba_change"] = {k: matched(native["BA"][k], sample["BA"][k])
                                     for k in ("original", "strict")}
            if step == 9216:
                original[name] = sample
            else:
                report["retention"][name] = {o: {k: paired(original[name][o][k], sample[o][k])
                                                   for k in METRICS} for o in ORDERS}
            cells[name] = info
            del row
        need(first == identity(policy), "Controller mutation")
        report["checkpoints"][str(step)] = cells
    report["lookups"] = reader.lookups-before
    report["elapsed_s"] = monotonic()-clock
    need(report["lookups"] == report["supplied"]["lookups"] +
         sum(c["lookups"] for r in report["checkpoints"].values() for c in r.values()),
         "Unaccounted primitive lookups")
    return report
