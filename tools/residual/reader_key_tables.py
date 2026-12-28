"""Export only checked aggregate counts for the frozen key comparison."""

import argparse
from itertools import combinations
import json
from pathlib import Path

from sss.suites.ascii_school.reader_key_rank import POSITIONS, STEPS, readings, require
from .reader_key_verify import (
    ARMS, EDITS, EVENTS, PANELS, PROGRAMS, across, check_change, fields, verify,
)
from .reader_substeps_lag_loss import csv_bytes


def decisions(panel):
    """The primary symbol and stopped comparisons concern B. A is separate."""
    for name in ("A", "B"):
        op = panel["operations"][name]
        row, control = (op[p]["keys"]["exact"] for p in ("row", "wrong"))
        yield dict(operation=name, symbol=op["self"]["beats_symbol"],
                   stopped=op["self"]["beats_stopped"],
                   row_improves=row > max(control, op["self"]["keys"]["exact"]))


def advantage(arms):
    result = {}
    for event, key in EVENTS.items():
        baseline = max(arms[a][key] for a in ("self_full", "value", "toggled"))
        result[event+"_delta"] = arms["self_keys"][key]-baseline
    return dict(**result, useful=all(v > 0 for v in result.values()))


def compare(reader, previous):
    """Read aggregate intersections in the same order in which the masks were joined."""
    require(reader["step"] == STEPS[1] and previous["step"] == STEPS[0]
            and reader["seed"] == previous["seed"] and reader["parent"] == previous["checkpoint"]
            and reader["panels"] == previous["panels"], "Wrong previous endpoint")
    for split in PANELS:
        for program in PROGRAMS:
            for mode in ARMS:
                for kind, field in EVENTS.items():
                    def number(item):
                        return item["scores"][split]["programs"][program]["arms"][mode][field]
                    yield dict(seed=reader["seed"], panel=split, program=program, arm=mode,
                               event=kind, before=number(previous), after=number(reader))


def check_retention(rows, grid):
    labels = (label for (step, seed), item in grid.items() if step == STEPS[1]
              for label in compare(item, grid[STEPS[0], seed]))
    for row, label in zip(rows, labels, strict=True):
        fields(row, (*label, "kept", "lost", "gained"))
        require(all(row[k] == v for k, v in label.items()), "Wrong transition identifiers or counts")
        change = {k: row[k] for k in ("kept", "lost", "gained")}
        check_change(change, label["before"], label["after"])


def collect(folder, sources):
    """Read private records only on the assessment host. Never serialize the masks."""
    data, masks, retention = {}, {}, []
    for i, (job, source) in enumerate(sources.items()):
        raw = json.loads((folder/f"reader-{i}"/"private.json").read_bytes())
        fields(raw, ("report", "private_masks"))
        data[job] = verify(raw["report"], source, raw["private_masks"])
        step, seed = job
        if step == STEPS[0]:
            masks[seed] = raw
        else:
            retention.extend(across(masks.pop(seed), raw))
    require(not masks, "Missing child")
    check_retention(retention, data)
    return dict(readers=list(data.values()), retention=retention)


def operation_rows(op):
    for p in POSITIONS:
        x = op[p]
        counts = {k: x[k] for k in ("n", "row", "key_ties", "type_ties", "identity_margin",
                                    "type_margin", "fixed", "shifted", "shifted_stopped")}
        for mode in ("full", "keys"):
            counts.update({mode+"_"+k: x[mode][k] for k in ("in_range", "correct", "stop", "exact")})
            counts.update({mode+"_on_conflict_"+k: x["conflict"][mode][k] for k in ("key", "destination")})
        yield dict(position=p, **counts, conflict=x["conflict"]["n"],
                   value_symbol=op["value"]["symbol"], value_stop=op["value"]["stop"],
                   value_exact=op["value"]["exact"], beats_symbol=x["beats_symbol"],
                   beats_stopped=x["beats_stopped"])


def records(panel, tables, label):
    for d in decisions(panel):
        name = d["operation"]
        for row in operation_rows(panel["operations"][name]):
            tables["decoding"].append(dict(**label, operation=name, **row))
        tables["controls"].append(dict(**label, **d))
    tables["utility"].append(dict(**label, **advantage(panel["programs"]["BA"]["arms"])))
    for name in PROGRAMS:
        prog = panel["programs"][name]
        keys = dict(**label, program=name)
        for mode in ARMS:
            scores = prog["arms"][mode]
            values = {k: scores[k] for k in ("n", "valid", "first", "both", "final_only", "exact",
                                              "stop", "follows_swap", "strict", "path_strict")}
            for edit in EDITS:
                for k in ("both", "path_both", "flips", "accepted", "accepted_flips"):
                    values[edit+"_"+k] = scores["edits"][edit][k]
            tables["calls"].append(dict(**keys, arm=mode, **values))
        for position in POSITIONS:
            cells = {f"cell_{i:04b}": n for i, n in enumerate(prog["joint"][position])}
            tables["joint"].append(dict(**keys, position=position, **cells))
        for a, b in combinations(ARMS, 2):
            for event in EVENTS:
                values = prog["changes"][a+"_to_"+b][event]
                tables["pairs"].append(dict(**keys, source=a, target=b, event=event,
                                            **{k: values[k] for k in ("kept", "lost", "gained")}))


def tables(summary, sources):
    fields(summary, ("readers", "retention"))
    grid, result = {}, {k: [] for k in ("controls", "utility", "decoding", "calls", "joint", "pairs", "timing")}
    for (job, source), item in zip(sources.items(), summary["readers"], strict=True):
        grid[job] = verify(item, source)
        label = dict(step=job[0], seed=job[1])
        for split in PANELS:
            records(item["scores"][split], result, dict(**label, panel=split))
        seconds = {s+"_s": item["diagnostic_s"][s] for s in PANELS}
        result["timing"].append(dict(**label, checkpoint=item["checkpoint"], model=item["model"],
                                     setup_s=item["setup_s"], restore_s=item["restore_s"],
                                     replay_s=item["replay_s"], **seconds, elapsed=item["elapsed"],
                                     peak_bytes=item["peak_bytes"]))
    check_retention(summary["retention"], grid)
    result["retention"] = summary["retention"]
    require([len(rows) for rows in result.values()] == [24, 12, 72, 480, 144, 4320, 6, 480],
            "Incomplete replay")
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--source", type=Path, help="Private replay root, needed only to construct the summary")
    cli.add_argument("--write", action="store_true", help="Write new files exclusively, then compare")
    args = cli.parse_args()
    sources = readings(Path("docs/residual/reader-transfer/paired/substeps"))
    path = args.folder/"summary.json"
    if args.source:
        summary = collect(args.source, sources)
        raw = (json.dumps(summary, allow_nan=False, separators=(",", ":"))+"\n").encode()
        if args.write:
            with path.open("xb") as f:
                f.write(raw)
        require(raw == path.read_bytes(), "Changed aggregate")
    for key, rows in tables(json.loads(path.read_bytes()), sources).items():
        out = args.folder/(key+".csv")
        payload = csv_bytes(rows)
        if args.write:
            with out.open("xb") as f:
                f.write(payload)
        require(payload == out.read_bytes(), "Changed "+key)
        print(key, len(rows))


if __name__ == "__main__":
    main()
