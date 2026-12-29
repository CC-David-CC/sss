"""Run software controls for the conditional second instruction. No model is loaded."""

from collections import Counter
import json
from random import Random

from sss.records import digest
from sss.suites.ascii_school.learned import key_choice as kc
from sss.suites.ascii_school.learned.diagnose import graph_valid, need


def controls():
    # A fixed random stream depends on no observation. Group all rows in the same order.
    rng = Random("key-choice-v1/router")
    return {
        "supplied": (kc.Rule.action, "real"),
        "fixed_C": (lambda rule, key: kc.C, "real"),
        "rule_only": (lambda rule, key: rule.rows[0][0], "denied"),
        "reversed": (lambda rule, key: kc.C + kc.D - rule.action(key), "real"),
        "shifted_key": (kc.Rule.action, "shifted"),
        "random": (lambda rule, key: rng.choice((kc.C, kc.D)), "denied"),
    }


def audit(split):
    policies = controls()
    counts = {name: Counter() for name in policies}
    by_view = {name: Counter() for name in policies}
    episodes = kc.episodes(split)
    n = 0
    for group in kc.groups(split):
        n += 1
        need(tuple(group) == kc.VIEWS, "View omitted")
        for name, (select, channel) in policies.items():
            summary = counts[name]
            paths = {}
            for view, case in group.items():
                attempt = kc.execute(case, kc.supplied_reader, select, channel=channel)
                grade = kc.score(case, attempt)
                summary.update(grade)
                paths[view] = grade["path"]
                by_view[name][view] += grade["path"]
            summary["strict"] += all(paths.values())
            for view in kc.VIEWS[1:]:
                summary["both_" + view] += paths["base"] and paths[view]
    requests = n * len(kc.VIEWS)
    need(n == len(episodes) * 96, "Incomplete groups")
    for name, summary in counts.items():
        need(summary["reads"] == 2 * requests and summary["key"] == requests, "Wrong read count")
        need(summary["answer"] == summary["instruction"] == summary["path"]
             == summary["follows"] == sum(by_view[name].values()), "Inconsistent grade")
    need(counts["supplied"]["strict"] == n and counts["reversed"]["answer"] == 0, "Oracle drift")
    for name in ("fixed_C", "rule_only"):
        need(all(total == n // 2 for total in by_view[name].values())
             and counts[name]["both_switch"] == counts[name]["strict"] == 0, "Leaky control")
    return dict(episodes=len(episodes), fingerprint=digest(episodes), groups=n,
                requests_per_control=requests, counts=counts, paths_by_view=by_view)


def report():
    seen, rules = set(), set()
    for split in kc.SPLITS:
        for left, right, side in kc.episodes(split):
            for rows, alternate in (left, right):
                pin = graph_valid(rows)
                need(pin not in seen and pin == graph_valid(alternate), "Topology leak")
                seen.add(pin)
            name = kc.orbit(side)
            need(name not in rules, "Membership overlap")
            rules.add(name)
    return dict(protocol="sss.conditional-key.v1", reader="symbolic", views=kc.VIEWS,
                panels={split: audit(split) for split in kc.SPLITS})


if __name__ == "__main__":
    print(json.dumps(report(), allow_nan=False, sort_keys=True, indent=2))
