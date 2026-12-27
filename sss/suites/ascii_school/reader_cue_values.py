"""Counterfactual inputs for one frozen reader, on the existing fresh graphs."""

from dataclasses import replace

from sss.records import digest
from .reader_compose import Request, functions, training
from .reader_substeps import panels
from .structured_teaching import PAYLOAD

SCHEMA = "sss.reader-cue-values.v1"
FIELDS = ("key", "relation", "destination", "payload")
VIEWS = ("original", "swap", "unrelated", "order")
MODES = ("native", "sham", "payload", "other", "relation", "weighted_payload",
         "weighted_other", "weighted_relation")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def counterpart(r):
    require(r.ops in ((0,), (1,)), "Expected a single read")
    return replace(r, ops=(1-r.ops[0],))


def exchange(r, d, e):
    """Exchange two destination labels at all four occurrences. Keep edges fixed."""
    maps = functions(r.table)
    labels = {dst: value for _, _, dst, value in r.table}
    require(len(labels) == 12 and d in labels and e in labels and d != e, "Bad swap")
    require(all(labels[dst] == value for _, _, dst, value in r.table), "Inconsistent labels")
    labels[d], labels[e] = labels[e], labels[d]
    rows = tuple((key, rel, dst, labels[dst]) for key, rel, dst, _ in r.table)
    require(sum(a != b for a, b in zip(r.table, rows, strict=True)) == 4, "Incomplete edit")
    result = replace(r, table=rows)
    new = functions(rows)
    require(new != maps and result.answer() == PAYLOAD+new[r.ops[0]][r.key], "Bad relabel")
    return result


def views(r, reordered):
    """One counterfactual with a changed answer and two with unchanged answers."""
    other = counterpart(r)
    right = r.table[r.trace()[0]][2]
    wrong = r.table[other.trace()[0]][2]
    # Two other destinations, chosen cyclically without consulting model behavior.
    rest = [(right+i) % 12 for i in range(1, 12) if (right+i) % 12 != wrong]
    swap = exchange(r, right, wrong)
    neutral = exchange(r, *rest[:2])
    order = replace(r, table=reordered)
    require(sorted(order.table) == sorted(r.table) and order.table != r.table, "Wrong reordering")
    require(r.answer() != other.answer() and swap.answer() == other.answer()
            and counterpart(swap).answer() == r.answer(), "Non-discriminating swap")
    for same in (neutral, order):
        require(same.answer() == r.answer() and counterpart(same).answer() == other.answer(),
                "Nuisance edit changed an answer")
    return r, swap, neutral, order


def questions():
    pairs = panels()["fresh"]
    orders = dict(pairs)
    require(len(orders) == 48, "Repeated table")
    original = training({"practice": pairs}, single=True)
    paired = [views(r, orders[r.table]) for r in original]
    require(len(paired) == 1152, "Wrong population")
    return dict(zip(VIEWS, zip(*paired, strict=True), strict=True))


def fingerprints(groups):
    return {key: digest([r.inputs() for r in groups[key]]) for key in VIEWS}


def enrolled(view):
    require(view in VIEWS, "Unregistered panel")
    return MODES if view in ("original", "swap") else MODES[:2]


def pins():
    from .reader_context_choice import PINS
    return {
        **{(k, "grouped-single"): v for k, v in PINS.items()},
        (7612, "local-explicit"): "ae64b3dd98e4f0f104995fd00aaa1652de5f7146e990de2cbc56c0f33c82526b",
        (7612, "local-latent"): "a9fd19ff83232a4f569c5f751659a8c541d211a463c4afa2a19b8062f30f2a54",
        (7613, "local-explicit"): "e7471d4142c17d17ead0b10ca4eae9078d71a1fcc738a2cf53a020675949cdd2",
        (7613, "local-latent"): "c041851411dd447ba75ed533c132bd6a5f8a5d585c3befb41e10dfb5ea534b25",
        (7614, "local-explicit"): "b27defd8a65d344c631504ac408dd50868b45015bcf02dcaaf3571deafd9af3f",
        (7614, "local-latent"): "7a23cb3ad63bb4f475b57ddc500204ae028cefa458408847148246af5c63a012",
    }
