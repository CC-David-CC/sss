"""Join immutable direct-reader and system observations without a training dependency."""

import argparse
import json
from pathlib import Path

from .depth_pairs import matched_depth

from sss.records import digest
from sss.suites.ascii_school.learned.comparisons import (ScoreRow, bridge_contrast, compare, depth_contrast,
                                                         four_arms, pair, select)
from sss.suites.ascii_school.learned.curriculum import READINGS, SEEDS
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.grading import METRICS
from sss.suites.ascii_school.reader_compose import KEYS
from sss.suites.ascii_school.learned.ledger import key, put, stable

ROOT = Path(__file__).resolve().parents[3]/"docs/residual/learned-composition"
READ = READINGS[-2:]
PANELS = ("validation", "fresh")
PAYLOADS = {"learned": ["plain", "token"], "supplied": ["plain", "token"],
            "depth": ["token", "latent"], "depth-reference": ["plain", "oracle"],
            "ordinary": ["token", "onehot", "latent"], **dict.fromkeys(("zero", "shift", "donor"),
                                                                       ["token", "latent"])}
REFERENCE = {"supplied", "depth-reference"}


def pin_config(config, parent, bank, model):
    split, length, step = config["panel"], config["length"], config["step"]
    bundle, arm = config["bundle"], config["arm"]
    need(config["version"] == "frozen-comparison-v1" and bundle in PAYLOADS and
         arm in ("binary", "concentrated", "balanced", "curriculum") and step in READ and
         length in (2, 3, 4, 8) and (length == 2 or bundle.startswith("depth")) and
         split in (*PANELS, "confirm", "practice"), "Unregistered experiment")
    need(parent["schedule"] == "p4_fields" and parent["step"] == 49152 and
         parent["model"] == config["reader"], "Wrong reader")
    if bundle in REFERENCE:
        need(model is None and config["controller"] is None and step == READ[-1], "Wrong supplied control")
    else:
        need(model and model["pin"] == config["controller"], "Different policy checkpoint")
    return key("online-"+bundle, digest(config), parent["checkpoint"], arm, parent["parameters"],
               parent["seed"], digest([split, length, step]), bank[f"{'binary' if arm == 'binary' else length}/{split}"])


def usage(raw):
    """Separate generated vectors from vectors consumed by the next call."""
    need(raw["cost"]["method"] == "online", "Need online profiling")
    totals = dict(emitted=0, used=0, different=0, certainty_999=0)
    entropy, high = 0., 0.
    if raw["channel"] == "plain":
        return None
    # Screen v1 uses exactly 192 complete groups in each full batch.
    size = 192*6
    need(len(raw["transport"]) == (len(raw["events"])+size-1)//size, "Different batch layout")
    for t, traces in enumerate(raw["transport"]):
        rows = raw["events"][t*size:(t+1)*size]
        for j, call in enumerate(traces):
            for i, ent, top, different in zip(call["valid"], call["entropy"], call["top"],
                                                call["different"], strict=True):
                events = rows[i]
                need(events[j][9] and not events[j][4] and 0 <= ent <= 2.485 and
                     1/12-1e-6 <= top <= 1, "Invalid projection")
                totals["emitted"] += 1
                if len(events) > j+1 and events[j+1][3] and events[j+1][8]:
                    totals["used"] += 1
                    totals["different"] += int(different)
                    totals["certainty_999"] += int(top >= .999)
                    entropy += ent
                    high += top
    n = totals["used"]
    need(raw["valid_bridges"] == totals["emitted"], "Mismatched transfer count")
    return dict(totals, mean_entropy_nats=entropy/n if n else None, mean_top=high/n if n else None,
                vector_bytes=raw["vector_bytes"], symbol_bytes=raw["symbol_bytes"],
                representation=raw["dtype"], dimension=raw["width"])


def verify_scores(result, cfg, earlier=None):
    """Refuse shifted rows marked as main results, extra oracle calls or discontinuous sham paths."""
    bundle = cfg["bundle"]
    shift = bundle == "learned" and cfg["arm"] == "binary"
    expected = PAYLOADS[bundle]+(["shifted"] if shift else [])
    need(sorted(result) == sorted(expected), "Missing online arm")
    out = {}
    for label, row in result.items():
        edit = ("shift" if label == "shifted" or bundle == "supplied" and label == "token" else
                bundle if bundle in ("zero", "donor", "shift") else "unchanged")
        channel = {"oracle": "plain", "shifted": "token"}.get(label, label)
        need(row["cost"]["method"] == "online" and row["cost"]["elapsed_s"] >= row["cost"]["execution_s"] >= 0
             and row["assisted"] == (label == "oracle") and not row["shifted"] and
             row["channel"] == channel and row["intervention"] == edit, "Channel mismatch")
        need(0 <= row["cost"]["calls"] <= cfg["length"]*len(row["events"]), "Call limit")
        out[label] = ScoreRow(row)
        out[label]["received"] = usage(row)
    need(len({s["ids"] for s in out.values()}) == 1, "Misaligned program identities")
    checks = {"learned": ("plain", "token"), "ordinary": ("token", "onehot")}
    if bundle in checks:
        a, b = [out[k] for k in checks[bundle]]
        need(a["decisions"] == b["decisions"] and a.members == b.members and
             a["cost"]["calls"] == b["cost"]["calls"], "Sham or one-hot disagreement")
        if earlier is not None:
            need(earlier["decisions"] == a["decisions"] and earlier["ids"] == a["ids"],
                 "Offline/online discrepancy")
    return out


def load_panel(folders, parent, split, policies):
    """Read one seed and split. The public result contains no individual responses."""
    banks = json.loads((ROOT/"banks.json").read_bytes())
    data, costs, claims = {}, {}, set()
    for home in folders:
        marker = home/"complete.json"
        if not marker.exists():
            continue
        receipt = json.loads(marker.read_bytes())
        record = receipt["identity"]
        if record["parent"] != parent["checkpoint"] or not record["experiment"].startswith("online-"):
            continue
        name = digest(record)
        need(not home.is_symlink() and not marker.is_symlink() and name == receipt["run_id"] == home.name
             and receipt["status"] == "COMPLETE" and receipt["save"] == parent["checkpoint"]
             and receipt["step"] == 49152, "Unverified online claim")
        row = json.loads(stable(home/"private.json", receipt["summary"]["sha256"]))
        config = row["config"]
        if config["panel"] != split:
            continue
        arm, step, bundle, length = [config[k] for k in ("arm", "step", "bundle", "length")]
        tag = arm, step, bundle, length
        need(tag not in data and name not in claims, "Duplicate treatment")
        claims.add(name)
        if bundle in REFERENCE:
            model, earlier = None, None
        else:
            source = policies[f'{parent["seed"]}-{arm}']
            model = source["models"][str(step)]
            need(model["model"] == row["policy"] and source["seed"] == parent["seed"] and
                 (source["parent"] == parent["checkpoint"] if arm != "curriculum" else
                  source["parent"] == policies[f'{parent["seed"]}-balanced']["models"]["12288"]["pin"]),
                 "Unpaired policy")
            earlier = source["fingerprints"][str(step)].get(split)
        need(record == pin_config(config, parent, banks, model)
             and row["reader"] == parent["model"] and row["source"] == receipt["code"], "Wrong online identity")
        checks = verify_scores(row["results"], config, earlier)
        need(row["calls"] == sum(v["cost"]["calls"] for v in checks.values()), "Missing inference cost")
        data[tag] = checks
        costs[name] = dict(arm=arm, step=step, bundle=bundle, length=length, receipt=receipt["summary"]["sha256"],
                           **{k: row[k] for k in ("source", "calls", "setup_s", "evaluation_s",
                                                 "peak_B", "reserved_B", "hardware")})
    return data, costs


def four_counts(row, arm):
    """Check the sixteen ordered programs against their group IDs before publishing counts."""
    pairs = [a+b for a in "ABCD" for b in "ABCD"]
    tables = {k[0] for k in row.members}
    need(tables and tables == set(range(len(tables))) and
         len(row.members) == len(tables)*len(KEYS)*len(pairs) and
         all(t in tables and k in KEYS and seq in pairs and seq == label
             for t, k, seq, label in row.members), "Expected a complete four-operation panel")
    result = {}
    for name in (*pairs, "all", "familiar", "held", "same_table", "cross_table", "common"):
        selected = select(row.members, name, arm)
        counts = {metric: sum(v[metric] for v in selected.values()) for metric in METRICS}
        counts["groups"] = len(selected)
        if name == "common":
            # The original scorer has no aggregate for these five orders.
            result[name] = counts
            continue
        existing = row["scores"].get(name, {})
        need(all(type(existing.get(k)) is int and existing[k] == v for k, v in counts.items()),
             f"Wrong path total for {name}")
        result[name] = existing
    return result


def stopped_control(entries, reference=None, *, arm="binary"):
    """Keep interventions, original gold and changed targets separate."""
    controls = {}
    for label, row in entries.items():
        scores = row["scores"]
        out = (four_counts(row, arm) if arm != "binary" else
               {k: scores[k] for k in ("all", "held", "familiar", "BA", "common") if k in scores})
        controls[label] = dict(counts=out, costs=row["cost"], against_changed=row["counterfactual"],
                               valid_bridges=row["valid_bridges"], vector_bytes=row["vector_bytes"],
                               entropy_nats=row["entropy_nats"], different=row["different"], received=row["received"])
        if reference is not None:
            a, b = reference[label].endings, row.endings
            controls[label]["endpoint_changes"] = sum(x != y for x, y in zip(a, b, strict=True))
    return controls


def endpoint_turnover(plain, shifted):
    """Measure the same original requests before and after shifting a returned key.

    Endpoint means the stopped symbol against the original requested answer.
    A counterfactual target and a correct stopped path are separate measurements.
    """
    need(plain["ids"] == shifted["ids"] and list(plain.members) == list(shifted.members)
         and plain["intervention"] == "unchanged" and shifted["intervention"] == "shift"
         and not plain["assisted"] and not shifted["assisted"], "Unmatched key intervention")
    answers = {}
    for i, gid in enumerate(plain.members):
        # The first of the six views is the original. Count changed endings even on two misses.
        answers[gid] = plain.endings[i*6] != shifted.endings[i*6]
    result = {}
    for name in ("all", "familiar", "BA"):
        a, b = [select(item.members, name, "binary") for item in (plain, shifted)]
        counts = pair(a, b, "endpoint")
        plain_hits, shifted_hits = [item["scores"][name]["endpoint"] for item in (plain, shifted)]
        changed = sum(answers[k] for k in a)
        need(plain_hits == counts["retained"]+counts["lost"] and
             shifted_hits == counts["retained"]+counts["gained"], "Changed endpoint counts")
        result[name] = dict(n=len(a), plain=plain_hits, shifted=shifted_hits, changed_ending=changed,
                            correctness=counts)
    return result


def consolidate(data):
    """Keep missing readings explicit. No standalone or online claim by interpolation."""
    out = dict(supplied={}, controller={}, pairs=None, transfers={}, depth={}, pending=[])
    def pair(arm, bundle, length, channel):
        return [data[arm, s, bundle, length][channel] for s in READ]
    for arm in ("binary", "balanced"):
        tag = arm, READ[-1], "supplied", 2
        if tag not in data:
            out["pending"].append(list(tag))
            continue
        out["supplied"][arm] = stopped_control(data[tag], arm=arm)
    callers = {}
    for arm in ("binary", "concentrated", "balanced", "curriculum"):
        missing = [(arm, s, "learned", 2) for s in READ if (arm, s, "learned", 2) not in data]
        if missing:
            out["pending"].extend(map(list, missing))
            continue
        rows = callers[arm] = pair(arm, "learned", 2, "plain")
        names = ["all", "BA", "held", "familiar", "familiar_only", "familiar_crossing"]
        if arm != "binary":
            names.extend(["common", "same_table", "cross_table"])
        value = compare(*rows, names, arm=arm)
        out["controller"][arm] = dict(retention=value, panels={s: stopped_control(data[arm, s, "learned", 2], arm=arm)
                                                              for s in READ})
        if arm == "binary":
            out["controller"][arm]["key_shift"] = {
                s: endpoint_turnover(data[arm, s, "learned", 2]["plain"],
                                     data[arm, s, "learned", 2]["shifted"]) for s in READ}
    if {"concentrated", "balanced"}.issubset(callers):
        out["pairs"] = four_arms(callers["concentrated"], callers["balanced"])
    for edit in ("ordinary", "zero", "shift", "donor"):
        tags = [("balanced", s, edit, 2) for s in READ]
        if not all(k in data for k in tags):
            out["pending"].extend([list(k) for k in tags if k not in data])
            continue
        out["transfers"][edit] = {s: stopped_control(data[tag],
                                      data.get(("balanced", s, "ordinary", 2)) if edit != "ordinary" else None,
                                      arm="balanced")
                                  for s, tag in zip(READ, tags, strict=True)}
        if edit == "ordinary":
            token, latent = (pair("balanced", edit, 2, k) for k in ("token", "latent"))
            out["transfers"]["comparison"] = bridge_contrast(token, latent)
    for length in (2, 3, 4, 8):
        ref = ("balanced", READ[-1], "depth-reference", length)
        if ref not in data:
            out["pending"].append(list(ref))
        for arm in ("balanced", "curriculum"):
            for step in READ:
                tag = arm, step, "depth", length
                if tag not in data:
                    out["pending"].append(list(tag))
                if ref not in data or tag not in data:
                    continue
                supplied, oracle = data[ref]["plain"], data[ref]["oracle"]
                out["depth"][f"{arm}-{step}-{length}"] = {
                    channel: depth_contrast(supplied, oracle, data[tag][channel], length)
                    for channel in ("token", "latent")}
    if any(k[2] == "depth" for k in data):
        out["depth_pairs"] = matched_depth(data)
    return out


def render(cells):
    lines = ["# Online control of a frozen reader", "",
             "A dash means the observation is still pending. Each retained group passed all six views "
             "at both controller readings. Oracle-assisted and changed-key requests stay separate.", "",
             "| Seed | Panel | Controller | Retained BA | Familiar | Supplied BA |",
             "|---:|---|---|---:|---:|---:|"]
    def rate(row, key):
        if not row:
            return "—"
        v = row["retention"][key]
        return f'{v["strict"]["retained"]}/{v["n"]}'
    for name, cell in cells.items():
        seed, split = name.split("/")
        for arm in ("binary", "concentrated", "balanced", "curriculum"):
            row = cell["controller"].get(arm)
            control = cell["supplied"].get("binary" if arm == "binary" else "balanced")
            if control:
                ba = control["plain"]["counts"]["BA"]
                n = f'{ba["strict"]}/{ba["groups"]}'
            else:
                n = "—"
            lines.append(f'| {seed} | {split} | {arm} | {rate(row, "BA")} | {rate(row, "familiar")} | {n} |')
    lines.extend(["", "## Retained differences on common episodes", "",
                  "Positive differences favor balanced over concentrated training or a continuous packet over a "
                  "generated token. Uncertainty is clustered within a seed by table. Inspect seed signs separately.",
                  "", "| Seed and panel | Balanced − concentrated BA | Five-order mean | Latent − explicit BA |",
                  "|---|---:|---:|---:|"])
    def difference(x):
        return f'{x["right"]-x["left"]:+d}/{x["n"]}' if x else "—"
    for name, cell in cells.items():
        a, b = cell["pairs"], cell["transfers"].get("comparison")
        delta1 = difference(a["matched"]["BA"] if a else None)
        delta2 = difference(b["contrasts"]["BA"] if b else None)
        macro = f'{100*a["macro"]:+.2f} pp' if a else "—"
        lines.append(f"| {name} | {delta1} | {macro} | {delta2} |")
    lines.extend(["", "## Unassisted and supplied paths by length", "",
                  "Final controller reading. A strict success requires every step, including its stop, in every edit.",
                  "", "| Seed and panel | Training | Length | Groups | Supplied | Oracle keys | Explicit | Latent |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"])
    for name, cell in cells.items():
        for arm in ("balanced", "curriculum"):
            for length in (2, 3, 4, 8):
                observed = cell["depth"].get(f"{arm}-{READ[-1]}-{length}")
                data = ["—"]*5
                if observed:
                    normal = observed["token"]["all"]
                    data = [normal[k] for k in ("n", "supplied", "oracle", "learned")]
                    data.append(observed["latent"]["all"]["learned"])
                lines.append(f"| {name} | {arm} | {length} | "+" | ".join(map(str, data))+" |")
    lines.extend(["", "[Paired evidence, failure locations and measured costs](scores.json) · "
                  "[Comparison plan](../PLAN.md)", ""])
    return "\n".join(lines)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("policies", type=Path)
    p.add_argument("destination", type=Path)
    p.add_argument("--confirmation", action="store_true", help="Require a complete, jointly locked panel")
    args = p.parse_args()
    cohort = json.loads(args.policies.read_bytes())["runs"]
    panels = ("confirm",) if args.confirmation else PANELS
    cases = {}
    for entry in json.loads((ROOT/"parents.json").read_bytes())[18:]:
        for panel in panels:
            rows, costs = load_panel(args.root.iterdir(), entry, panel, cohort)
            cell = consolidate(rows)
            need(not args.confirmation or not cell["pending"], "Incomplete confirmation")
            cases[f'{entry["seed"]}/{panel}'] = dict(cell, costs=costs)
            del rows
    args.destination.mkdir()
    put(args.destination/"scores.json", cases)
    with (args.destination/"README.md").open("x") as f:
        f.write(render(cases))
