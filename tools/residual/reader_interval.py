"""Summarize the dense retrospective replay without changing the training gates."""

import argparse
import csv
from io import StringIO
from pathlib import Path

from .reader_substeps import require
from .reader_substeps_zoom import (
    FLAGS, PINS, PROGRAMS, ROOT, STEP, STEPS, TOTALS, load_json, read, summarize, verify_orders,
)


def history(folder, seed):
    data = read(folder / f"timing-{seed}.json")
    extra = load_json(folder / f"instructions-{seed}.json")
    orders = verify_orders(data, extra)
    require(data["seed"] == seed, "Mislabeled training seed")
    return data, orders


def paired(steps):
    """Jointly track a correct stopped answer and both right row locations."""
    rows = []
    for r in steps:
        p, f = (r[name]["familiar"] for name in TOTALS)
        x = f["exact"]
        both = f["linked"]["now"]
        joint = f["linked_exact"]
        stopped = x["now"]
        rows.append(dict(
            step=r["step"],
            practice=p["exact"]["now"], fresh=stopped, strict=f["strict"]["now"],
            first=f["first"], second=f["second"], both=both, joint=joint,
            rows_only=both-joint, answer_only=stopped-joint,
            neither=f["n"]-stopped-both+joint,
            kept=x.get("kept"), gained=x.get("gained"), lost=x.get("lost"),
            up=f.get("tables_up"), down=f.get("tables_down"),
            train_two_positions=r.get("train_answer"),
            practice_symbol_loss=p["loss"], fresh_symbol_loss=f["loss"],
            shifted_strict=f["shifted_strict"],
        ))
    return rows


def deltas(records):
    """Include reversals and ties. For a flat or falling history the share is undefined."""
    require(len(records) >= 2, "No intervals")
    out = []
    total = records[-1]["fresh"] - records[0]["fresh"]
    for a, b in zip(records, records[1:]):
        net = b["fresh"] - a["fresh"]
        require(b["step"]-a["step"] == STEP and net == b["gained"]-b["lost"], "Unpaired change")
        out.append(dict(
            start=a["step"], end=b["step"], net=net, share=net/total if total > 0 else None,
            practice=b["practice"]-a["practice"], joint=b["joint"]-a["joint"],
            kept=b["kept"], gained=b["gained"], lost=b["lost"], up=b["up"], down=b["down"],
        ))
    return out


def persistent_links(cell):
    """Bound newly correct originals that had both right locations at both readings."""
    answer, linked, joint = (cell[k] for k in ("exact", "linked", "joint"))
    # J = answer & linked. Every new J that was linked before must be a
    # new answer. At most all newly linked questions can be exceptions.
    lower = max(0, joint["gained"]-linked["gained"])
    upper = min(answer["gained"], joint["gained"], linked["kept"]-joint["kept"])
    require(lower <= upper, "Incompatible joint and marginal gains")
    return lower, upper


def decomposition(row):
    cells = [row["fresh"][k] for k in PROGRAMS[:3]]
    bounds = [persistent_links(cell) for cell in cells]
    return dict(
        new_joint=sum(cell["joint"]["gained"] for cell in cells),
        new_links=sum(cell["linked"]["gained"] for cell in cells),
        already_linked_min=sum(lo for lo, _ in bounds),
        already_linked_max=sum(hi for _, hi in bounds),
    )


def paired_events(changes, orders):
    for change, reading in zip(changes, orders[1:], strict=True):
        require(change["end"] == reading["step"], "Order and aggregate clocks differ")
        require(change["gained"] == sum(reading["fresh"][k]["exact"]["gained"] for k in PROGRAMS[:3]),
                "Different fresh gains")
        yield dict(change, **decomposition(reading))


def by_order(curve, split):
    """Track fixed instructions separately from the edits crossing to a different rule."""
    for r in curve:
        for code in PROGRAMS:
            v = r[split][code]
            item = dict(step=r["step"], tables=split, program=code, n=12*TOTALS[split],
                        first=v["first"], second=v["second"])
            for flag in FLAGS:
                for measure in ("now", "kept", "gained", "lost"):
                    item[flag+"_"+measure] = v[flag].get(measure)
            bounds = None, None
            if r["step"] != STEPS[0]:
                bounds = persistent_links(v)
            item["already_linked_min"], item["already_linked_max"] = bounds
            yield item


def csv_text(records):
    rows = list(records)
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def highlights(observations):
    counts = paired(observations)
    changes = deltas(counts)
    timing = summarize(observations)
    low = min(c["net"] for c in changes)
    high = max(c["net"] for c in changes)
    require([r["end"] for r in changes if r["net"] == high] == timing["largest_gain_ends"],
            "Timing and turnover disagree")
    return counts, changes, dict(
        **timing, smallest_change=low, smallest_ends=[c["end"] for c in changes if c["net"] == low],
        change=counts[-1]["fresh"]-counts[0]["fresh"],
        gains=sum(r["gained"] for r in changes), losses=sum(r["lost"] for r in changes),
    )


def view(folder):
    result = {}
    for seed in PINS:
        data, orders = history(folder, seed)
        observations = data["readings"]
        counts, changes, events = highlights(observations)
        require(events["gains"]-events["losses"] == events["change"], "Net change mismatch")
        result[seed] = dict(
            counts=counts, changes=changes, events=events, observations=observations, orders=orders,
            replay=data["replay_s"], peak=data["peak_B"],
            observing=sum(r["observation_s"] for r in observations),
        )
    return result


def tables(verified):
    records = (dict(seed=s, **r) for s, v in verified.items() for r in v["counts"])
    changes = (dict(seed=s, **r) for s, v in verified.items()
               for r in paired_events(v["changes"], v["orders"]))
    orders = (dict(seed=s, **r) for s, v in verified.items() for k in TOTALS
              for r in by_order(v["orders"], k))
    return {"answers.csv": csv_text(records), "changes.csv": csv_text(changes),
            "instructions.csv": csv_text(orders)}


def crossing(step):
    if step is None:
        return "—"
    if step == STEPS[0]:
        return f"≤{step:,}"
    return f"{step:,}"


def header(lines, title, cols):
    lines.extend(["", "## "+title, "", "| "+" | ".join(cols)+" |",
                  "|---" + "|---:"*(len(cols)-1)+"|"])


def add(lines, *values):
    lines.append("| "+" | ".join(map(str, values))+" |")


def overview(verified):
    """Describe the largest net interval without selecting on practice success."""
    events = [(seed, ev) for seed, study in verified.items()
              for ev in paired_events(study["changes"], study["orders"])]
    best = max(e["net"] for _, e in events)
    leaders = [(s, e) for s, e in events if e["net"] == best]
    if best <= 0 or len(leaders) != 1 or leaders[0][1]['already_linked_min'] <= 0:
        return []
    seed, e = leaders[0]
    first, last = e["start"], e["end"]
    text = [
        f'**The largest jump came in seed {seed}.** Between {first:,} and {last:,} updates, '
        f'it gained {e["gained"]:,} correct answers and lost {e["lost"]:,} on the same 1,728 '
        f'fresh questions, a net gain of {best:,}. At least {e["already_linked_min"]:,} '
        'of those gains came on questions where both correct records already ranked first '
        'and stayed there. The reader could locate the records before it answered reliably.',
        "",
    ]
    for s, study in verified.items():
        a, b = study["counts"][0], study["counts"][-1]
        if a["practice"] < b["practice"] and a["fresh"] > b["fresh"]:
            text.extend([
                f'Seed {s} improved on practice from {a["practice"]:,} to {b["practice"]:,} '
                f'of 2,304 but fell from {a["fresh"]:,} to {b["fresh"]:,} on fresh questions. '
                'The same training interval produced very different outcomes. '
                'The [later study](../../../SUBSTEPS-LAG.md) follows all three histories.',
                "",
            ])
    return text


def narrative(verified):
    lines = [
        "# When did correct answers start to carry over to fresh tables?",
        "",
        *overview(verified),
        "For each 30M packet reader, we replayed 12,288 updates from its original "
        "checkpoint. Each column in the figures follows one seed. "
        "We chose this interval after seeing the endpoints. "
        "These readings locate changes in those histories. "
        "They do not predict when another reader will improve.",
        "",
        "![Practice and transfer, linking the two rows, and answer turnover](learning.svg)",
    ]
    header(lines, "First observed crossings", [
        "Seed", "Practice", "Fresh", "Both", "Exits", "Both through the end",
    ])
    for seed, v in verified.items():
        e = v["events"]
        add(lines, seed, crossing(e["practice"]), crossing(e["fresh"]), crossing(e["joint"]), e["exits"],
            crossing(e["through_end"]))
    lines.extend([
        "",
        "The practice threshold is 2,189/2,304. The fresh threshold is 1,556/1,728. "
        "Both count the correct value and stop on original AA, AB and BB requests. "
        "Each time is the end of a 384-update interval. A leading ≤ marks a pass at the "
        "first reading. A dash means no such reading here. Ties reveal no ordering within "
        "an interval. An exit is a drop below either threshold after passing both. "
        "The last column requires at least two consecutive readings through 73,728. "
        "The [longer confirmation rule](../TIMING-61440.md) still uses full readings "
        "12,288 updates apart.",
    ])
    header(lines, "How much changed on the same fresh questions?", [
        "Seed", "Start → end", "Net", "Gains", "Losses", "Smallest interval", "Largest interval",
    ])
    for seed, v in verified.items():
        c, e = v["counts"], v["events"]
        add(lines, seed, f'{c[0]["fresh"]:,} → {c[-1]["fresh"]:,}', f'{e["change"]:+,}',
            f'{e["gains"]:,}', f'{e["losses"]:,}', f'{e["smallest_change"]:+,}', f'{e["largest_gain"]:+,}')
    lines.extend([
        "",
        "Gains and losses count switches across all 32 intervals. One question can switch "
        "several times. Their difference equals the endpoint change. An answer and stop "
        "can both be correct even when the highest scoring row is wrong.",
    ])
    header(lines, "All intervals tied for largest net improvement", [
        "Seed", "Updates", "Practice Δ", "Fresh Δ", "Both rows and answer Δ",
        "Fresh retained", "Gained", "Lost", "Tables up / down", "Share of net",
    ])
    for seed, v in verified.items():
        for c in v["changes"]:
            if c["net"] == v["events"]["largest_gain"]:
                share = "—" if c["share"] is None else f'{c["share"]:.1%}'
                add(lines, seed, f'{c["start"]:,}–{c["end"]:,}', f'{c["practice"]:+,}', f'{c["net"]:+,}',
                    f'{c["joint"]:+,}', c["kept"], c["gained"], c["lost"], f'{c["up"]} / {c["down"]}', share)
    lines.extend([
        "",
        "Table counts compare original answers across 48 fresh tables. Flat tables can hide "
        "swaps between questions. Net share divides the interval change by the full gain and "
        "can exceed 100% after a reversal. It is undefined for a flat or declining history.",
        "",
        "![Original and fixed instruction scores](orders.svg)",
    ])
    header(lines, "Did the newly correct answers already have both locations?", [
        "Seed", "Interval end", "Newly correct", "Newly joint", "Newly linked",
        "Already linked, lower–upper", "Minimum share",
    ])
    for seed, v in verified.items():
        for c in paired_events(v["changes"], v["orders"]):
            if c["net"] == v["events"]["largest_gain"]:
                lo, hi = c["already_linked_min"], c["already_linked_max"]
                share = f'{lo/c["gained"]:.1%}' if c["gained"] else "—"
                add(lines, seed, f'{c["end"]:,}', c["gained"], c["new_joint"],
                    c["new_links"], f"{lo}–{hi}", share)
    lines.extend([
        "",
        "Linked means both correct rows ranked first. Joint adds a correct answer and stop. "
        "Consider questions that became joint. If the rows were already linked, "
        "the earlier answer must have been wrong. At most the number of newly linked "
        "questions can be exceptions. Subtract newly linked from newly joint, floor at "
        "zero for each practiced instruction, then sum. This gives a lower bound on "
        "answer gains where both locations were correct at both readings.",
        "",
        "The upper bound uses the smallest of the new answer count, new joint count and "
        "retained links without a retained joint success, again per instruction. "
        "These are conservative bounds from aggregate counts. They need not be tight. "
        "The denominator for the share is all gains before subtracting losses. "
        "We developed this analysis after reviewing the first replay. "
        "The test measures co-occurrence. Causal use requires an intervention.",
    ])
    header(lines, "What carried over to new tables?", [
        "Seed", "Program", "Original", "Same instruction", "All six", "Both rows", "Both and answer",
    ])
    for seed, v in verified.items():
        a, b = (v["orders"][i]["fresh"] for i in (0, -1))
        for code in PROGRAMS:
            add(lines, seed, code, *(f'{a[code][m]["now"]} → {b[code][m]["now"]}' for m in FLAGS))
    lines.extend([
        "",
        "Each cell compares 61,440 with 73,728 updates on 576 questions per order. "
        "AA, AB and BB were practiced on other tables. BA was withheld, including on the "
        "practice tables. Same instruction requires the original, a different key and "
        "a row permutation, all answered correctly. The six-view test also changes "
        "operations. On AA and BB it includes an unseen BA edit. The both-rows count uses the "
        "highest scoring locations at both hops. Location alone does not prove causal use.",
    ])
    header(lines, "Do the answers and the locations agree?", [
        "Seed", "Updates", "Both and correct", "Both, wrong answer", "Answer only", "Neither", "Shifted strict",
    ])
    for seed, v in verified.items():
        for r in v["counts"][::8]:
            add(lines, seed, f'{r["step"]:,}', r["joint"], r["rows_only"],
                r["answer_only"], r["neither"], r["shifted_strict"])
    lines.extend([
        "",
        "![First and second locations and correct answers](rows.svg)",
        "",
        "The four middle columns partition 1,728 fresh familiar questions. Answer only "
        "means at least one location was wrong. Shifted strict counts groups correct on "
        "all six views after moving predictions to a different table. Exact symbol and "
        "stop are always required for answer success.",
        "",
        "![Losses during training and on fresh tables](loss.svg)",
    ])
    header(lines, "What happened when loss rose?", [
        "Seed", "Panel", "Loss rose", "More correct", "No change", "Fewer correct",
    ])
    for seed, v in verified.items():
        for panel in ("practice", "fresh"):
            rows = v["counts"]
            key = panel + "_symbol_loss"
            delta = [b[panel]-a[panel] for a, b in zip(rows, rows[1:]) if b[key] > a[key]]
            add(lines, seed, panel, f"{len(delta)}/{len(rows)-1}", sum(n > 0 for n in delta),
                delta.count(0), sum(n < 0 for n in delta))
    lines.extend([
        "",
        "The last three columns partition intervals in which mean cross-entropy for the "
        "correct first symbol rose on that panel. Answer counts require the symbol and stop. "
        "A few very confident errors can move the mean loss even when more answers become "
        "correct. The table compares simultaneous changes on the same questions. "
        "It does not estimate the chance of a later jump.",
    ])
    header(lines, "Replay cost and verification", [
        "Seed", "Replay seconds", "Observation seconds included", "Peak allocated MiB", "Inputs",
    ])
    for seed, v in verified.items():
        refs = f"[Readings](timing-{seed}.json) · [Orders](instructions-{seed}.json)"
        add(lines, seed, f'{v["replay"]:.2f}', f'{v["observing"]:.2f}', f'{v["peak"]/2**20:.2f}', refs)
    lines.extend([
        "",
        "These times include the extra measurements. They cannot estimate the speed of "
        "ordinary training. The original validator checked the training trajectory at "
        "64,512, 67,584, 70,656 and 73,728. The [public checker]"
        "(../../../../../../tools/residual/reader_substeps_zoom.py) compares the "
        "aggregate readings to the original published records and verifies turnover. "
        "Private responses and training checkpoints stay outside this repository.",
        "",
        "Download [counts and losses](answers.csv), [interval changes](changes.csv) "
        "and [instruction counts](instructions.csv). Empty first-reading interval cells "
        "have no predecessor. The 33 readings per reader repeat the same questions. "
        "The three histories are the replication units. No sealed assessment was used.",
        "",
        "Run locally from the repository root to check the published aggregates and figures.",
        "",
        "~~~sh",
        "python -BS -m tools.residual.reader_interval",
        "~~~",
        "",
    ])
    return "\n".join(lines)


def files(verified):
    from .reader_interval_chart import chart
    return {**tables(verified), "README.md": narrative(verified),
            **{kind+".svg": chart(verified, kind) for kind in ("learning", "orders", "rows", "loss")}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=ROOT/"timing-61440")
    parser.add_argument("--write", action="store_true", help="Write new figures and tables beside verified inputs")
    args = parser.parse_args()
    verified = view(args.folder)
    bundle = files(verified)
    if args.write:
        require(all(not (args.folder/key).exists() for key in bundle), "Output exists")
        for key, text in bundle.items():
            with (args.folder/key).open("x", encoding="utf-8", newline="") as f:
                f.write(text)
    for key, text in bundle.items():
        path = args.folder/key
        require(path.is_file() and not path.is_symlink() and path.read_bytes() == text.encode(), "Stale "+key)
    print("Verified", len(PINS), "seeds at", len(STEPS), "readings each")


if __name__ == "__main__":
    main()
