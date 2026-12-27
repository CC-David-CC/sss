"""Compare three schedules after the identical first 12,288 composition batches."""

import argparse
from collections import Counter
from math import fsum, isfinite

from sss.records import digest
from sss.suites.ascii_school.reader_substeps import FIELDS, SIZES, batches
from .reader_substeps_control_pairs import EDITS, NEGATIVES
from .reader_substeps_curricula import ARCHES, SEEDS, cohort, linked, locations, require, table
from .reader_substeps_program import bounds, retained, span

STEPS = {"direct": 12288, "interleaved": 24576, "staged": 36864}


def exposure(seed):
    """Account for partial epochs. Compare ordered minibatches, including partners."""
    plans = {k: batches(seed, k, v) for k, v in STEPS.items()}
    staged = plans["staged"]
    out = {}
    for schedule, plan in plans.items():
        counts = Counter()
        for task in "VFC":
            batches_seen = [ids for name, ids in plan if name == task]
            reference = [ids for name, ids in staged if name == task]
            require(batches_seen == reference[:len(batches_seen)] and
                    all(len(ids) == 8 for ids in batches_seen), "Different ordered examples")
            if task == "F":
                counts.update(FIELDS[k//SIZES["V"]] for ids in batches_seen for k in ids)
            else:
                counts[task] = 8*len(batches_seen)
        require(counts["C"] == 98304 and sum(counts.values()) == 8*STEPS[schedule]
                and counts["V"] == sum(counts[k] for k in FIELDS), "Exposure mismatch")
        out[schedule] = digest(plan), counts
    return out


def within_history(blocks, family):
    """Native probes occur every 12,288 updates. Prior composition exposure differs."""
    last = blocks[-1]["rows"][-1]["scores"]["fresh"]["native"]["cells"][family]
    both, located = bounds(last)
    if len(blocks) == 1:
        require("change" not in last, "No prior native reading")
        return span(both), span(located), "—", "—"
    prior = blocks[-2]["rows"][-1]["scores"]["fresh"]["native"]["cells"][family]
    n = last["membership"]["n"]
    kept = last["change"]["retained"]
    limits = retained(n, bounds(prior)[0], both, prior["membership"]["strict"], last["membership"]["strict"], kept)
    return span(both), span(located), span(limits), kept


def composition_means(blocks):
    """Weight each C batch once, excluding all V and F losses."""
    parts = []
    for block in blocks:
        previous = block["design"]["start"]
        for row in block["rows"]:
            counts = {k: v["count"] for k, v in row["interval"].items()}
            n = row["step"] - previous
            if block["design"]["schedule"] == "interleaved":
                expected = Counter("VFCC"[i % 4] for i in range(previous, row["step"]))
            else:
                expected = Counter(C=n) if n else {}
            require(n >= 0 and counts == dict(expected), "Wrong task counts")
            previous = row["step"]
            if "C" in counts:
                values = row["interval"]["C"]["mean"]
                require(len(values) == 14 and all(isfinite(v) for v in values), "Invalid C loss")
                parts.append((counts["C"], values))
    require(sum(n for n, _ in parts) == 12288, "Incomplete composition practice")
    return tuple(fsum(n * values[k] for n, values in parts) / 12288 for k in range(14))


def value_curve(seed, blocks):
    """The only question measured at every intermediate reading was prompt 26."""
    out = []
    for row in [blocks[0]["rows"][-1], *blocks[1]["rows"]]:
        panels = row["scores"]
        cells = [panels[p]["fields"]["26"] for p in ("practice", "validation", "fresh")]
        fresh = cells[-1]
        q = fresh["stages"][-1]
        losses = [f'{row["interval"][k]["mean"][0]:.4f}' for k in "VFC"]
        out.append((seed, row["step"], *losses, cells[0]["stages"][-1]["exact"],
                    *(c["membership"]["strict"] for c in cells), cells[1]["change"]["retained"],
                    *(fresh["change"][k] for k in ("retained", "lost", "gained")),
                    fresh["block4"]["right"], q["exact"], q["edits"]["key"]["both"],
                    q["edits"]["order"]["both"]))
    return out


def report(arch):
    require(arch in ARCHES, "Unknown architecture")
    runs = {name: cohort(arch, name, step) for name, step in STEPS.items()}
    budget, singles, answers, edits, controls, losses = [], [], [], [], [], []
    times, reads, paths = [], [], []
    for seed in SEEDS:
        ledger = exposure(seed)
        reference = None
        for name, end in STEPS.items():
            blocks = runs[name][seed]
            for x, ref in zip(blocks, runs["staged"][seed]):
                linked(x, ref)
            order, count = ledger[name]
            block = blocks[-1]
            d, row = block["design"], block["rows"][-1]
            require((d["seed"], d["arch"], d["schedule"], row["step"], d["order"]) ==
                    (seed, arch, name, end, order), "Wrong endpoint")
            key = seed, name
            means = composition_means(blocks[-1:] if name == "staged" else blocks)
            if reference is None:
                reference = means[3:8]
            require(all(abs(a-b) < 1e-6 for a, b in zip(means[3:8], reference, strict=True)),
                    "Different example overlaps")
            losses.append((*key, *(f"{means[k]:.4f}" for k in (0, 1, 8, 10, 9, 11, 2))))
            budget.append((*key, end, count["V"], *(count[k] for k in FIELDS), count["C"],
                           f'{sum(b["rows"][-1]["train_s"] for b in blocks):.1f}',
                           f'{sum(b["elapsed"] for b in blocks):.1f}',
                           f'{sum(b["archive"]["seconds"] for b in blocks):.1f}'))
            panels = row["scores"]
            fresh = panels["fresh"]
            fields = fresh["fields"]
            reuse = fresh["reuse"]["30"]
            if name == "interleaved":
                costs = [block[k] for k in ("setup_s", "restore_s", "boundary_s", "split_s")]
                costs.extend((row["train_s"], sum(r["probe_s"] for r in block["rows"]), block["save_s"],
                              block["elapsed"], block["archive"]["seconds"]))
                times.append((seed, *(f"{v:.3f}" for v in costs)))
                for prompt in FIELDS:
                    field = fields[str(prompt)]
                    stage = field["stages"][-1]
                    reads.append((seed, prompt, field["block4"]["right"], field["block4"]["right_exact"],
                                  stage["parts"]["symbol"],
                                  stage["stop"], stage["exact"], stage["strict"], field["change"]["retained"],
                                  stage["common"]["distinct"], stage["common"]["most_common"],
                                  *(field["controls"][k]["strict"] for k in
                                    ("solver", "constant", "blind", "shifted", "identity"))))
                for prompt, calls in fresh["reuse"].items():
                    path = calls["free"]["omitted"]
                    paths.append((seed, prompt, *(path[k] for k in
                                  ("valid", "first", "both", "lost_after_first", "exact")),
                                  path["membership"]["strict"], path["change"]["retained"],
                                  *(calls[k]["omitted"]["exact"] for k in ("shift", "original"))))
            conflict = fresh["selection"]["conflict"]
            singles.append((*key, fields["26"]["block4"]["right"], *(fields[str(k)]["membership"]["strict"]
                            for k in FIELDS), conflict["changed"], conflict["both"], conflict["agree"], conflict["membership"]["strict"],
                            reuse["free"]["omitted"]["membership"]["strict"],
                            reuse["shift"]["omitted"]["exact"], reuse["original"]["omitted"]["exact"]))
            for family in ("familiar", "omitted"):
                cell = fresh["native"]["cells"][family]
                last = cell["stages"][-1]
                loc = locations(cell, "native")
                exact = [panels[k]["native"]["cells"][family]["stages"][-1]["exact"]
                         for k in ("practice", "validation", "fresh")]
                answers.append((*key, family, *exact, loc["first"], loc["second"], loc["both"], loc["exact_both"],
                                last["strict"], *within_history(blocks, family)))
                edits.append((*key, family, *(last["edits"][k][v] for k in EDITS for v in ("both", "flips")),
                              last["stop"], f'{last["margin"]:.2f}', last["common"]["distinct"]))
                controls.append((*key, family, *(cell["controls"][k]["strict"] for k in ("solver", *NEGATIVES))))
    return dict(
        budget=table("Seed|Schedule|Updates|V|F value|F destination|F key|C|Train s|Run s|Relay s", budget),
        singles=table("Seed|Schedule|Row|Value|Destination|Key|Changed|Both fields|Agree|Conflict|Path|Shift|Start", singles),
        answers=table("Seed|Schedule|Family|Practice|Replay|Fresh|Row 1|Row 2|Both|Exact there|Strict|"
                      "Three|Located|Kept three|Kept strict", answers),
        edits=table("Seed|Schedule|Family|Key|Flips|Op 1|Flips|Op 2|Flips|Order|Flips|Alt|Flips|"
                    "Stop|Margin|Distinct", edits),
        controls=table("Seed|Schedule|Family|Solver|Constant|Blind|Shift|ID|First|Last|AB|Reverse", controls),
        losses=table("Seed|Schedule|Answer|Helper|First|Shift 1|Second|Shift 2|Norm", losses),
        values=table("Seed|Updates|V loss|F loss|C loss|Fit|Practice|Replay|Fresh|Replay kept|Kept|Lost|New|"
                     "Row|Exact|Key|Order", [item for s in SEEDS for item in value_curve(s, runs["interleaved"][s])]),
        times=table("Seed|Setup|Restore|Replay|Split|Training|Probes|Save|Elapsed|Archive", times),
        reads=table("Seed|Prompt|Row|Exact there|Symbol|Stop|Exact|Strict|Kept|Distinct|Mode|"
                    "Solver|Constant|Blind|Shift|ID", reads),
        paths=table("Seed|Prompt|Valid|First|Both|Lost after first|Final|Strict|Kept|Shift|Start", paths))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("arch", choices=ARCHES)
    print("\n\n".join(report(parser.parse_args().arch).values()))
