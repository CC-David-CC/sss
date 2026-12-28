"""Paired E4 summary from the existing, verified online screen. No model or raw examples in output."""

import argparse
import json
from pathlib import Path

from sss.records import file_sha256
from sss.suites.ascii_school.learned.comparisons import bridge_contrast, compare
from sss.suites.ascii_school.learned.curriculum import SEEDS
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import publish, put, stable

from .online import PANELS, PAYLOADS, READ, ROOT, four_counts, load_panel

EDITS = ("ordinary", "zero", "shift", "donor")
CHANNELS = ("token", "latent")
SETS = ("BA", "held", "common", "familiar")


def audit_change(row, baseline):
    """Use all views for the perturbation denominator and only unambiguous transfers for the new target."""
    edit = row["intervention"]
    raw = row["counterfactual"]
    n = len(row.endings)
    need(n == len(baseline.endings) and row["ids"] == baseline["ids"], "Unpaired transport")
    changed = sum(a != b for a, b in zip(row.endings, baseline.endings, strict=True))
    if edit not in ("shift", "donor"):
        need(not raw, "Unexpected counterfactual")
        return dict(views=n, changed=changed)
    fields = ("eligible", "no_bridge", "missing_donor", "collision", "unused", "responded", "original")
    v = {k: raw.get(k, 0) for k in fields}
    need(set(raw) <= set(fields) and all(type(x) is int and x >= 0 for x in v.values()) and
         sum(v[k] for k in fields[:5]) == n and v["responded"] + v["original"] <= v["eligible"] and
         (edit == "donor" or not v["missing_donor"]) and v["eligible"] <= row["received"]["used"],
         "Inconsistent intervention coverage")
    return dict(views=n, changed=changed, **v)


def matched(data, *, tables=12):
    """The two-step controller cannot see the packet. Only the second read can respond to its content."""
    def get(step, edit):
        return data["balanced", step, edit, 2]

    need(all(("balanced", s, e, 2) in data for s in READ for e in EDITS), "Missing E4 receipt")
    n = tables * 16 * 12
    ids, readings = set(), {}
    for step in READ:
        base = get(step, "ordinary")
        rows = {}
        for edit in EDITS:
            pair = get(step, edit)
            need(set(pair) == set(PAYLOADS[edit]), "Incomplete channel control")
            channels = {}
            for label, row in pair.items():
                ids.add(row["ids"])
                scores = four_counts(row, "balanced")
                usage = row["received"]
                need(scores["all"]["groups"] == n and len(row.endings) == n*6 and
                     not row["assisted"] and not row["shifted"] and row["channel"] == label and
                     row["intervention"] == ("unchanged" if edit == "ordinary" else edit) and
                     row["cost"]["method"] == "online", "Wrong channel or cohort")
                need(usage["representation"] == "torch.float32" and usage["dimension"] > 0 and
                     usage["vector_bytes"] == 4*usage["dimension"] and usage["symbol_bytes"] == 8 and
                     0 <= usage["different"] <= usage["used"] <= usage["emitted"] and
                     0 <= usage["certainty_999"] <= usage["used"], "Inconsistent packet accounting")
                if (edit, label) in (("ordinary", "onehot"), ("zero", "latent")):
                    other = pair["token"]
                    need(row["decisions"] == other["decisions"] and row.members == other.members,
                         "One-hot or zeroed path mismatch")
                if edit == "ordinary" and label != "latent":
                    need(usage["different"] == 0, "Explicit key differs at the embedding boundary")
                channels[label] = dict(change=audit_change(row, base[label]),
                                       stopped=scores["all"]["endpoint"], strict=scores["all"]["strict"],
                                       calls=row["cost"]["calls"], seconds=row["cost"]["execution_s"])
                if edit == "ordinary":
                    channels[label]["usage"] = usage
            rows[edit] = channels
        readings[step] = rows
    need(len(ids) == 1, "Different E4 episode order")
    token, latent = [[get(s, "ordinary")[label] for s in READ] for label in CHANNELS]
    summary = bridge_contrast(token, latent)
    for label, pair in zip(CHANNELS, (token, latent), strict=True):
        metric = compare(*pair, (*SETS, "familiar_only", "familiar_crossing", "held_only", "held_crossing"))
        side = "left" if label == "token" else "right"
        for family in SETS:
            need(summary["contrasts"][family][side] == metric[family]["strict"]["retained"],
                 "Mismatched intersections")
        summary[label] = metric
    return dict(ids=ids.pop(), groups=n, readings=readings, paired=summary)


def eligible_folders(root, parent, bank):
    """Filter completion metadata before the loader opens any private payload."""
    for home in root.iterdir():
        marker = home/"complete.json"
        if home.is_symlink() or marker.is_symlink() or not marker.is_file():
            continue
        item = json.loads(marker.read_bytes())["identity"]
        if (item["bank"] == bank and item["parent"] == parent["checkpoint"] and
                item["arm"] == "balanced" and item["experiment"] in {"online-"+e for e in EDITS}):
            yield home


def collect(private, seed, cohort):
    """Consume immutable receipts of exactly one reader at a time. Never open a confirmation panel."""
    parents = json.loads((ROOT/"parents.json").read_bytes())[18:]
    parent, = [p for p in parents if p["seed"] == seed]
    run = cohort[f"{seed}-balanced"]
    settings = json.loads((ROOT/"controller.json").read_bytes())
    registered = settings["seeds"][str(seed)]
    need(run["arm"] == "balanced" and run["reader_parameters"] == 30_451_712 and
         run["controller_parameters"] == settings["controller_parameters"] == 24_648 and
         run["matched_order"] == registered["requests_by_arm"]["balanced"] and
         all(run["models"][str(s)]["code"] == settings["source_digest"] for s in READ),
         "Unregistered E3 policy")
    banks = json.loads((ROOT/"banks.json").read_bytes())
    result = {}
    for panel in PANELS:
        bank = banks[f"2/{panel}"]
        data, costs = load_panel(eligible_folders(private, parent, bank), parent, panel, cohort)
        for step in READ:
            need(run["fingerprints"][str(step)].get(panel), "Missing E3 fingerprint")
        packet_costs = {k: v for k, v in costs.items() if v["bundle"] in EDITS}
        need(len(packet_costs) == len(READ)*len(EDITS) and
             len({r["source"] for r in packet_costs.values()}) == 1, "Mixed or incomplete E4 receipts")
        result[panel] = dict(matched(data), bank=bank, costs=packet_costs)
        del data
    need(len({v["ids"] for v in result.values()}) == 1 and len({v["bank"] for v in result.values()}) == 2,
         "Different panel layout or reused bank")
    return dict(seed=seed, parent=parent["checkpoint"], reader=parent["model"],
                controllers={s: run["models"][str(s)]["pin"] for s in READ}, panels=result)


def render(report):
    lines = [f'# Transfer by emitted key or continuous packet · seed {report["seed"]}', "",
             "Both channels use the frozen reader’s full-vocabulary predictions and stops. "
             "Each group must keep all six paths at 9,216 and 12,288 controller updates. "
             "The range resamples whole tables within this training seed. "
             "A change in retained paths can be smaller than the number of switches.", "",
             "| Development | Orders | Groups | Token | Packet | Only token | Only packet | Difference in pp (95% range) |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for panel, cell in report["panels"].items():
        for family in SETS:
            r = cell["paired"]["contrasts"][family]
            d = r["delta"]
            span = ("single table" if d["interval"] is None else
                    ", ".join(f"{100*x:+.2f}" for x in d["interval"]))
            lines.append(f'| {panel} | {family} | {r["n"]} | {r["left"]} | {r["right"]} | '
                         f'{r["lost"]} | {r["gained"]} | {100*d["mean"]:+.2f} ({span}) |')
    lines.extend(["", "## Did the second read actually receive different information?", "",
                  "Differences below compare a consumed probability mixture to the embedding of its emitted key. "
                  "The certainty count uses probability at least 0.999 among the twelve keys. "
                  "The response count compares last action type, symbol and stop across all views.", "",
                  "| Panel | Update | Packets used | Vectors different | High certainty | Responses different / views |",
                  "|---|---:|---:|---:|---:|---:|"])
    for panel, cell in report["panels"].items():
        for (step, row), observed in zip(cell["readings"].items(), cell["paired"]["observed"], strict=True):
            u = row["ordinary"]["latent"]["usage"]
            lines.append(f'| {panel} | {step} | {u["used"]} | {u["different"]} | {u["certainty_999"]} | '
                         f'{observed["different_responses"]}/{observed["views"]} |')
    lines.extend(["", "## What changed under intervention?", "",
                  "The one-hot control reproduces the token path. Both channels also agree when zeroed. "
                  "The original answer column covers the original requests with the original target. "
                  "Changed targets cover all eligible views and exclude missing, unused and ambiguous transfers. "
                  "A zero vector has no defined counterfactual target.", "",
                  "| Panel | Update | Edit | Channel | Original answers | Stopped changed target / eligible |",
                  "|---|---:|---|---|---:|---:|"])
    for panel, cell in report["panels"].items():
        for step, row in cell["readings"].items():
            for edit in EDITS:
                for label in CHANNELS:
                    m = row[edit][label]
                    c = m["change"]
                    effect = f'{c["responded"]}/{c["eligible"]}' if "eligible" in c else "—"
                    lines.append(f'| {panel} | {step} | {edit} | {label} | {m["stopped"]}/{cell["groups"]} | {effect} |')
    return "\n".join(lines+["", "[Aggregate scores, exposure, costs and exclusions](scores.json)", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private", type=Path)
    parser.add_argument("policies", type=Path)
    parser.add_argument("digest")
    parser.add_argument("seed", type=int, choices=SEEDS)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    cohort = json.loads(stable(args.policies, args.digest))["runs"]
    report = collect(args.private, args.seed, cohort)
    text = render(report)
    args.destination.mkdir()
    report["policies"] = args.digest
    report["reducer"] = file_sha256(__file__)
    put(args.destination/"scores.json", report)
    publish(args.destination/"README.md", text.encode())


if __name__ == "__main__":
    main()
