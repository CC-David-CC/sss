"""Verify the crossing against the independently measured calls and original paths."""

from sss.suites.ascii_school.reader_key_rank import require
from .reader_key_verify import counts, fields
from .reader_recode import EDITS, EDIT_METRICS, METRICS, N, NAMES, RULES, prompts
from .reader_recode_limits import bounds
from .reader_recode_limits import counts as limits


def same(rows, metric, *rules):
    require(metric in ("both", "path_strict") and rules and len(set(rules)) == len(rules),
            "Invalid pairing")
    mask = sum(1 << RULES.index(rule) for rule in rules)
    return sum(n for x, y, n in rows if (y if metric == "path_strict" else x) & mask == mask)


def check_row(r):
    fields(r, METRICS)
    counts(r, METRICS, N)
    n, strict = r["both"], r["path_strict"]
    lo, hi = bounds(r["first"], r["true"])
    require(lo <= n <= hi and n+r["final_only"] == r["exact"]
            and r["first"]+r["final_only"] <= r["valid"]
            and r["kept_after_toggle"] <= min(n, r["wrong"], r["toggle"])
            and r["toggle"] <= r["valid"]
            and n+r["toggle"]-r["kept_after_toggle"] <= r["valid"],
            "Incoherent handoff")
    require(strict <= r["true_strict"] <= r["true"]
            and all(strict <= r[k] <= n for k in EDIT_METRICS)
            and n-sum(n-r[k] for k in EDIT_METRICS) <= strict, "Incoherent edit counts")


def check_bins(name, group):
    fields(group, ("n", "scores", "paired"))
    require(type(group["n"]) is int and group["n"] == N, "Changed start count")
    fields(group["scores"], RULES)
    labels = tuple(int(x == "B") for x in name)
    matches = [(r, prompts(r, labels)) for r in RULES[-2:]]
    entries = group["paired"]
    require(type(entries) is list and 0 < len(entries) <= N, "Invalid paired cells")
    total, last = 0, (-1, -1)
    for item in entries:
        require(type(item) is list and len(item) == 3 and all(type(x) is int for x in item),
                "Invalid pair")
        x, y, n = item
        require(0 < n <= N and last < (x, y) and 0 <= y <= x < 1 << len(RULES)
                and x & y == y, "Invalid or repeated pair")
        for a, b in matches:
            require(x >> RULES.index(a) & 1 == x >> RULES.index(b) & 1, "Unequal originals")
        total += n
        last = x, y
    require(total == N, "Incomplete paired starts")
    scores = group["scores"]
    for rule, r in scores.items():
        check_row(r)
        for field in ("both", "path_strict"):
            require(same(entries, field, rule) == r[field], "Different success counts")
        a, b = prompts(rule, labels)
        require(all(r[k] == scores[a+"V"][k] for k in ("first", "valid"))
                and all(r[k] == scores["K"+b][k] for k in ("true", "wrong")),
                "Inconsistent single calls")
    for a, b in matches:
        require(all(scores[a][k] == scores[b][k] for k in METRICS
                    if k not in ("path_strict", "true_strict", *EDIT_METRICS)), "Changed original route")


def match_source(name, group, panel):
    ops = panel["operations"]
    for rule, r in group["scores"].items():
        pair = prompts(rule, tuple(int(x == "B") for x in name))
        for i, k in enumerate(("first", "true")):
            source = ops[name[i]]
            ref = source["value"] if pair[i] == "V" else source["self"]["full"]
            require(r[k] == ref["exact"], "Different field answer")
            if not i:
                low, high = bounds(ref["in_range"], ref["stop"])
                require(low <= r["valid"] <= high, "Wrong stopped range")
    for rule, mode in (("KV", "self_full"), ("VV", "value")):
        anchor = panel["programs"][name]["arms"][mode]
        found = group["scores"][rule]
        require(all(anchor[k] == found[k] for k in
                    ("valid", "first", "exact", "final_only", "both", "path_strict"))
                and all(anchor["edits"][k]["path_both"] == found["edit_"+k] for k in EDITS),
                "Original path changed")


def verify_panel(output, reference=None):
    fields(output, NAMES)
    for name, group in output.items():
        check_bins(name, group)
        if reference is not None:
            match_source(name, group, reference)
    if reference is not None:
        allowed = limits(reference)
        for rule in ("kk", "vk"):
            x = output["BA"]["scores"][rule.upper()]["both"]
            require(allowed[rule+"_min"] <= x <= allowed[rule+"_max"], "Outside prior bounds")
    return output
