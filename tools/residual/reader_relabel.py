"""Measure the effect of exchanging operation names without changing a two-read program."""

from collections import Counter

from sss.suites.ascii_school.reader_compose import KEYS, PROGRAMS, Request, functions, solve, views
from sss.suites.ascii_school.reader_key_rank import require
from sss.suites.ascii_school.structured_teaching import STOP

NAMES = ("AA", "AB", "BA", "BB")
EDITS = ("original", "key", "first", "order", "alternative", "second")
POLICIES = ("direct", "global", "to_ab", "to_ba")
METRICS = ("symbol", "stop", "exact", "strict", "first", "second", "both_rows", "rows_and_exact",
           "first_trace", "second_trace", "key", "first_edit", "second_edit", "order", "alternative")
COMPARED = ("exact", "strict", "both_rows")
CROSSED = ("direct", "renamed", "query", "rows", "same_reply", "same_wrong", "same_first",
           "same_second", "both_correct", "gain", "loss", "both_wrong", "query_and_rows",
           "query_flip", "query_joint",
           "gain_with_controls", "gain_with_rows", "all_four", "query_old", "rows_old")


def exchange(table):
    """Change only relation tags 12 and 13. Keys, destination IDs and payloads keep their roles."""
    require(len(table) == 24 and all(r[1] in (12, 13) for r in table), "Unexpected table")
    return tuple((k, tag ^ 1, d, v) for k, tag, d, v in table)


def other(ops):
    require(ops in PROGRAMS, "Expected a two-read program")
    return tuple(op ^ 1 for op in ops)


def choose(policy, ops):
    """The policy sees only the instructions on this actual request, even for an edit."""
    require(policy in POLICIES and ops in PROGRAMS, "Unknown rewrite")
    return (policy == "global" or (policy == "to_ab" and ops == (1, 0))
            or (policy == "to_ba" and ops == (0, 1)))


def mirror(pair):
    result = tuple(map(exchange, pair))
    require(len(pair) == 2 and pair[0] != pair[1] and sorted(pair[0]) == sorted(pair[1]),
            "Expected two orders of one table")
    for table, changed in zip(pair, result, strict=True):
        require(functions(table)[::-1] == functions(changed) and exchange(changed) == table,
                "Relabeling changed the functions")
    return result


def requests(pairs):
    """Match reader_compose_eval.prepare with single=False, including the second row order."""
    return [Request(table, key, ops) for pair in pairs for table in pair
            for ops in PROGRAMS for key in KEYS]


def check_inputs(pairs, bank, relabeled):
    """Check the two aligned native input tensors and targets as CPU lists, in exact order."""
    base = requests(pairs)
    require(base and len(bank) == 4 and len(relabeled) == 2, "Expected inputs, operations and targets")
    for req, x, op, y, loc, new, new_op in zip(base, *bank, *relabeled, strict=True):
        require((tuple(x), op) == req.inputs() and tuple(loc) == req.trace()
                and tuple(y) == (req.answer(), STOP), "Original bank is misaligned")
        alt = Request(exchange(req.table), req.key, other(req.ops))
        require((tuple(new), new_op) == alt.inputs(), "Relabeled bank is misaligned")


def checked(pairs):
    """Validate the six views and their aligned references before scoring a prediction."""
    for i, pair in enumerate(pairs):
        maps = functions(pair[0])
        swapped = mirror(pair)
        for name, ops in zip(NAMES, PROGRAMS, strict=True):
            require("".join("AB"[j] for j in ops) == name, "Different instruction order")
            for key in KEYS:
                group = views(pair, key, ops)
                transformed = views(swapped, key, other(ops))
                require(tuple(group) == tuple(transformed) == EDITS, "Different view order")
                for edit, req in group.items():
                    alt = transformed[edit]
                    require(alt == Request(exchange(req.table), req.key, other(req.ops))
                            and alt.trace() == req.trace() and alt.answer() == req.answer()
                            and req.answer() == solve(maps, req.key, req.ops), "Changed meaning")
                query = Request(pair[0], key, other(ops))
                rows = Request(swapped[0], key, ops)
                req = group["original"]
                require(query.trace() == rows.trace() and query.answer() == rows.answer() and
                        all(x != y for x, y in zip(query.trace(), req.trace(), strict=True)),
                        "Broken one-sided controls")
                yield i, name, tuple(group.values()), query


def read(bank, prediction):
    """Convert the three CPU lists from native_decode. Never place individual replies in the output."""
    require(len(prediction) == 3 and all(len(c) == len(bank) for c in prediction), "Wrong prediction count")
    result = {}
    for req, values in zip(bank, zip(*prediction, strict=True), strict=True):
        for pair, size in zip(values, (32, 24, 24), strict=True):
            require(len(pair) == 2 and all(type(v) is int and 0 <= v < size for v in pair),
                    "Expected a vocabulary symbol or a row index")
        result[req] = tuple(map(tuple, values))
    return result


def scores(group, predictions, policy):
    def get(req):
        return predictions[choose(policy, req.ops)][req]
    req = group[0]
    reply, (left, right), (a, b) = get(req)
    first, second = req.trace()
    hits = {k: get(r)[0] == (r.answer(), STOP) for k, r in zip(EDITS, group, strict=True)}
    exact = hits["original"]
    both = left == first and right == second
    return dict(symbol=reply[0] == req.answer(), stop=reply[1] == STOP, exact=exact, strict=all(hits.values()),
                first=left == first, second=right == second, both_rows=both, rows_and_exact=both and exact,
                first_trace=a == first, second_trace=b == second, key=exact and hits["key"],
                first_edit=exact and hits["first"], second_edit=exact and hits["second"],
                order=exact and hits["order"], alternative=exact and hits["alternative"])


def crossed(req, partner, predictions):
    """Query alone equals direct on the partner. Rows alone equals global on that partner."""
    direct, renamed = predictions
    x, a, _ = direct[req]
    y, b, _ = renamed[req]
    u, v = direct[partner][0], renamed[partner][0]
    old, new = (req.answer(), STOP), (partner.answer(), STOP)
    hit, fixed = x == old, y == old
    controls = u == v == new
    key = "equal" if old == new else "different"
    return key, dict(direct=hit, renamed=fixed, query=u == new, rows=v == new,
                     same_reply=x == y, same_wrong=x == y and not hit,
                     same_first=a[0] == b[0], same_second=a[1] == b[1],
                     both_correct=hit and fixed, gain=fixed and not hit, loss=hit and not fixed,
                     both_wrong=not (hit or fixed), query_and_rows=controls, query_flip=x != u, query_joint=hit and u == new,
                     gain_with_controls=fixed and not hit and controls,
                     gain_with_rows=fixed and not hit and b == req.trace(),
                     all_four=hit and fixed and controls, query_old=u == old, rows_old=v == old)


def counter(keys):
    return Counter(dict.fromkeys(("n", *keys), 0))


def measure(pairs, direct, renamed):
    """Two original predictions per request suffice for all four policies and both controls."""
    bank = requests(pairs)
    require(bank and len(set(bank)) == len(bank), "Duplicate or empty bank")
    predictions = read(bank, direct), read(bank, renamed)
    answer = {name: {p: counter(METRICS) for p in POLICIES} for name in NAMES}
    overlap = {name: {p: counter(COMPARED) for p in POLICIES[1:]} for name in NAMES}
    changes = {name: {k: counter(CROSSED) for k in ("equal", "different")} for name in NAMES}
    for _, name, group, partner in checked(pairs):
        baseline = scores(group, predictions, "direct")
        for policy in POLICIES:
            hits = baseline if policy == "direct" else scores(group, predictions, policy)
            answer[name][policy].update(n=1, **hits)
            if policy != "direct":
                joint = {m: baseline[m] and hits[m] for m in COMPARED}
                overlap[name][policy].update(n=1, **joint)
        kind, values = crossed(group[0], partner, predictions)
        changes[name][kind].update(n=1, **values)
    return reconcile(dict(scores=answer, kept=overlap, controls=changes), sizes(pairs))


def counts(row, metrics, n):
    require(set(row) == {"n", *metrics} and row["n"] == n
            and all(type(v) is int and 0 <= v <= n for v in row.values()), "Invalid tally")


def intersection(r, x, y, xy):
    require(max(0, r[x]+r[y]-r["n"]) <= r[xy] <= min(r[x], r[y]), "Impossible intersection")


def reconcile(result, census):
    """Check aggregate constraints, including rewrites that must equal unmodified requests."""
    require(set(result) == {"scores", "kept", "controls"} and
            all(set(block) == set(NAMES) for block in result.values()), "Incomplete result")
    for name, ops in zip(NAMES, PROGRAMS, strict=True):
        table, kept, arms = (result[k][name] for k in ("scores", "kept", "controls"))
        require(set(table) == set(POLICIES) and set(kept) == set(POLICIES[1:])
                and set(arms) == {"equal", "different"}, "Incomplete comparison")
        n = sum(census[name].values())
        base = table["direct"]
        for p in POLICIES:
            r = table[p]
            counts(r, METRICS, n)
            for triple in (("symbol", "stop", "exact"), ("first", "second", "both_rows"),
                           ("both_rows", "exact", "rows_and_exact")):
                intersection(r, *triple)
            edits = [r[k] for k in METRICS[-5:]]
            require(max(0, sum(edits)-4*r["exact"]) <= r["strict"] <= min(edits) <= max(edits)
                    <= r["exact"], "Invalid strict score")
            if p == "direct":
                continue
            counts(kept[p], COMPARED, n)
            for m in COMPARED:
                require(max(0, base[m]+r[m]-n) <= kept[p][m] <= min(base[m], r[m]), "Wrong pairing")
            require(kept[p]["strict"] <= kept[p]["exact"], "Unmatched strict pairing")
            if p == "global":
                continue
            use = "global" if choose(p, ops) else "direct"
            require(all(r[k] == table[use][k] for k in METRICS
                        if k not in ("strict", "first_edit", "second_edit", "alternative")),
                    "Rewrite depends on more than the actual instruction")
            for k in ("exact", "both_rows"):
                require(kept[p][k] == (base[k] if use == "direct" else kept["global"][k]),
                        "Incorrect rewrite overlap")
            if name == p[3:].upper():
                require(r == base and kept[p]["strict"] == r["strict"], "Unnecessary rewriting")
        for kind, c in arms.items():
            counts(c, CROSSED, census[name][kind])
            intersection(c, "direct", "renamed", "both_correct")
            intersection(c, "query", "rows", "query_and_rows")
            require(c["direct"] == c["both_correct"]+c["loss"] and
                    c["renamed"] == c["both_correct"]+c["gain"] and
                    c["n"] == c["direct"]+c["gain"]+c["both_wrong"] and
                    c["same_reply"] == c["both_correct"]+c["same_wrong"] and
                    c["same_wrong"] <= c["both_wrong"] and c["gain_with_rows"] <= c["gain"],
                    "Broken control totals")
            intersection(c, "direct", "query", "query_joint")
            require(c["query_joint"] <= (c["n"]-c["query_flip"] if kind == "equal" else c["query_flip"]),
                    "Impossible order control")
            require(c["query_joint"] >= c["all_four"], "Impossible four-way agreement")
            intersection(c, "both_correct", "query_and_rows", "all_four")
            intersection(c, "gain", "query_and_rows", "gain_with_controls")
            require(c["all_four"]+c["gain_with_controls"] <= c["query_and_rows"],
                    "Incompatible control subsets")
            partner = result["controls"][NAMES[3-NAMES.index(name)]][kind]
            require((c["query"], c["rows"], c["query_and_rows"], c["all_four"]) ==
                    (partner["direct"], partner["renamed"], partner["both_correct"], partner["all_four"]),
                    "Unmatched one-sided controls")
            require((c["query_flip"], c["query_joint"]) == (partner["query_flip"], partner["query_joint"]),
                    "Order control is not symmetric")
            for alt in ("query", "rows"):
                value = c[alt+"_old"]
                require(value == c[alt] if kind == "equal" else value+c[alt] <= c["n"],
                        "Wrong truth for a one-sided change")
        for k, v in (("direct", base["exact"]), ("renamed", table["global"]["exact"]),
                     ("both_correct", kept["global"]["exact"])):
            require(sum(c[k] for c in arms.values()) == v, "Mismatched control panel")
    return result


def check_reference(result, native):
    """Reconcile the untouched reader with its original two-read evaluation at the same step."""
    direct = {name: block["direct"] for name, block in result["scores"].items()}
    for family, names in (("omitted", ("BA",)), ("familiar", ("AA", "AB", "BB"))):
        stages = native["cells"][family]["stages"]
        require(len(stages) == 4, "Expected four readouts")
        summed = sum((Counter(direct[key]) for key in names), Counter())
        for field in ("exact", "stop", "strict"):
            require(summed[field] == stages[-1][field], "Direct replies changed")
        for field in EDITS[1:]:
            key = field+"_edit" if field in ("first", "second") else field
            require(summed[key] == stages[-1]["edits"][field]["both"], "Direct edits changed")
        for i, target in enumerate(("first", "second")):
            require(stages[i+1]["native"][i] == summed[target] and
                    stages[i+1]["helper"][i] == summed[target+"_trace"], "Direct locations changed")
    for kind, r in result["controls"]["BA"].items():
        require(native["order"][kind] == dict(n=r["n"], both=r["query_joint"], flips=r["query_flip"]),
                "Direct comparison changed")


def sizes(pairs):
    """Stratify by whether changing both instructions also changes the answer."""
    result = {p: dict(equal=0, different=0) for p in NAMES}
    for pair in pairs:
        maps = functions(pair[0])
        for ops, name in zip(PROGRAMS, NAMES, strict=True):
            for k in KEYS:
                same = solve(maps, k, ops) == solve(maps, k, other(ops))
                result[name]["equal" if same else "different"] += 1
    return result
