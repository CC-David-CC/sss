"""Post hoc six-view comparison of B→A successes with a perfect reversed reader.

Build the small input index from verified development reports. On the host
holding the matching logs, compare the private flags and emit only counts.
No checkpoint, inference, example export or training dependency is needed.
"""

import argparse
from copy import deepcopy
from functools import lru_cache
from itertools import product
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import NAMES, need
from sss.suites.ascii_school.learned.ledger import put, regular, sha, stable
from sss.suites.ascii_school.reader_address import SEEDS
from sss.suites.ascii_school.reader_compose import KEYS, OMIT, functions, shortcuts, views
from sss.suites.ascii_school.reader_substeps import panels
from sss.suites.ascii_school.reader_substeps_row_order import ARMS, ENDS, STEP
from .learned.attest import strip_change
from .reader_compose import turnover
from .reader_substeps import aggregates
from .reader_substeps_compare import read

# Frozen table order used by reader_compose_eval.prepare and both controls.
PANEL_DIGEST = "8bf63e4620ab4e5770d10b668e86cea0bc38cbaa62693000005603eda595610e"
EXPECTED = {"practice": (768, 78, 10), "validation": (576, 51, 3), "fresh": (576, 68, 11)}


def reversal(pair, key):
    """Classify cases by the first probe that rules out reversing the operations."""
    group = views(pair, key, OMIT)
    need(tuple(group) == NAMES, "Changed six-view order")
    correct = tuple(shortcuts(req)["reversed"] == req.answer() for req in group.values())
    # Independent check. The two instruction edits and the alternate path are
    # AA or BB. Only the original, the reorder and the changed key can differ.
    a, b = functions(pair[0])
    equal = tuple(a[b[i]] == b[a[i]] for i in (key, (key+1) % len(KEYS)))
    need(correct == (equal[0], equal[1], True, equal[0], True, True), "Changed control semantics")
    return 2 if all(correct) else int(correct[0])


@lru_cache(maxsize=1)
def reference():
    bank = panels()
    need(OMIT == (1, 0) and KEYS == tuple(range(12)), "Changed omitted task")
    need(digest(bank) == PANEL_DIGEST and set(bank) == set(EXPECTED), "Changed ordered panels")
    result = {}
    for name, pairs in bank.items():
        # prepare() visits tables, then the single withheld program, then keys.
        labels = tuple(reversal(pair, key) for pair in pairs for key in KEYS)
        need((len(labels), len(labels)-labels.count(0), labels.count(2)) == EXPECTED[name],
             "Changed reversal counts")
        result[name] = labels
    return result


def overlaps(labels, flags):
    """Categories 0, 1 and 2 partition strict passes, including zero-pass readers."""
    need(len(flags) == len(labels) > 0, "Wrong group count")
    need(all(type(v) is int and v in (0, 1, 2) for v in labels), "Invalid class")
    need(all(type(v) is int and v in (0, 1) for v in flags), "Invalid pass flag")
    different, key_only, both = (sum(f for label, f in zip(labels, flags, strict=True) if label == value)
                                 for value in range(3))
    return dict(groups=len(flags), reversed=labels.count(2), reader=sum(flags),
                shared=both, reader_only=different+key_only, reversed_only=labels.count(2)-both,
                neither=len(flags)-labels.count(2)-different-key_only,
                original_distinguishes=different, key_distinguishes=key_only)


def stem(seed, arm, step):
    return f"longer-{seed}-{step}" if arm == "original" else f"rows-{seed}-{arm}-{step}"


def archived_name(seed, arm, step):
    """Match sealed log directories. Published report names never get retry suffixes."""
    name = stem(seed, arm, step)
    if (seed, arm, step) in {(7612, "fixed", 159744), (7612, "original", 172032)}:
        return name+"-retry1"
    return name


def records(end):
    need(end in ENDS, "Unregistered checkpoint")
    return product(SEEDS, (s for s in ENDS if s <= end), ARMS)


def identity(meta, row):
    """Bind timing, checkpoint, ordered panels, model and all reduced terminal scores."""
    return digest([meta, strip_change(row)])


def bind(report, seed, arm, step):
    d = report["design"]
    rows = report["rows"]
    need((d["seed"], d["arch"], d["parameters"], d["panels"], d["omitted"]) ==
         (seed, "packet", 30451712, PANEL_DIGEST, list(OMIT)) and d["mini"] is False, "Wrong run")
    need(d["start"] == step-STEP and d["steps"] == [r["step"] for r in rows]
         == list(range(step-STEP+3072, step+1, 3072)), "Wrong checkpoint")
    layout = d.get("presentation")
    if arm == "original":
        need("presentation" not in d, "Changed original")
    else:
        need((layout["arm"], layout["seed"], layout["end"]) == (arm, seed, step), "Wrong fork")
    need(sha(report["sha256"]) and report["archive"]["sha256"] == report["sha256"], "Missing archive")
    meta = {k: v for k, v in report.items() if k not in ("archive", "rows")}
    row = rows[-1]
    movement = {}
    for split, (n, exact, strict) in EXPECTED.items():
        cell = row["scores"][split]["native"]["cells"]["omitted"]
        rev = cell["controls"]["reversed"]
        need((cell["membership"]["n"], rev["exact"], rev["strict"]) ==
             (n, exact, strict), "Wrong reversal control")
        need(cell["controls"]["solver"]["strict"] == n and cell["controls"]["blind"]["strict"] == 0
             and cell["controls"]["constant"]["strict"] == 0, "Invalid controls")
        need(cell["membership"]["strict"] == cell["stages"][-1]["strict"], "Wrong strict total")
        movement[split] = cell["change"]
    return dict(seed=seed, arm=arm, step=step, identity=identity(meta, row), movement=movement)


def index(root, end):
    """Use a complete prefix of a separately verified, published set of reports."""
    prior, parents, receipts, seen = {}, {}, [], set()
    for seed, step, arm in records(end):
        name = stem(seed, arm, step)
        report = json.loads((root/(name+".json")).read_bytes())
        item = bind(report, seed, arm, step)
        design = report["design"]
        parent = (design["parent"], design["boundary"])
        if step == ENDS[0]:
            need(parents.setdefault(seed, parent) == parent, "Fork parents differ")
        else:
            need(parent == prior[seed, arm], "Broken continuation")
        need(report["sha256"] not in seen, "Repeated checkpoint")
        seen.add(report["sha256"])
        prior[seed, arm] = report["sha256"], report["rows"][-1]["model"]
        receipts.append(item)
    return dict(end=end, entries=receipts)


def flags_at(folder, entry):
    """Verify all four private step digests before comparing the terminal group flags."""
    need(folder.is_dir() and not folder.is_symlink(), "Use the archived run directory")
    meta = folder/"run.json"
    step = entry["step"]
    files = [meta]+[folder/f"step-{i}.json.gz" for i in range(step-STEP+3072, step+1, 3072)]
    before = [regular(f) for f in files]
    need(all(0 < info[2] <= 8_000_000 for info in before), "Unexpected log size")
    manifest = json.loads(meta.read_bytes())
    need(manifest["design"]["steps"] == list(range(step-STEP+3072, step+1, 3072))
         and len(manifest["row_digests"]) == 4 and all(map(sha, manifest["row_digests"])),
         "Wrong private steps")
    # read() verifies digest(row) against each entry in the private manifest.
    run = read(folder)
    need(before == [regular(f) for f in files], "Changing receipt")
    last = run.pop("rows")[-1]
    need(last["step"] == step and manifest["row_digests"][-1] == digest(last), "Wrong terminal row")
    flags = {name: last["scores"][name]["native"]["cells"]["omitted"]["groups"] for name in EXPECTED}
    public = deepcopy(last)
    aggregates(public["scores"], {})
    need(identity(run, public) == entry["identity"], "Different private and public readings")
    return flags


def comparison(labels, flags, prior, change):
    result = overlaps(labels, flags)
    need(change["retained"] + change["gained"] == result["reader"], "Unmatched group count")
    if prior is None:
        # There are no pre-fork membership vectors in this study.
        result.update(retained=None, retained_shared=None, retained_distinct=None)
    else:
        need(turnover(prior, flags) == change, "Unmatched turnover at the checkpoint")
        same = [x*y for x, y in zip(flags, prior, strict=True)]
        retained = overlaps(labels, same)
        result.update(retained=retained["reader"], retained_shared=retained["shared"],
                      retained_distinct=retained["reader_only"])
    return result


def analyze(pins, original, forks):
    controls = reference()
    prior, out = {}, []
    for entry, (seed, step, arm) in zip(pins["entries"], records(pins["end"]), strict=True):
        need((entry["seed"], entry["step"], entry["arm"]) == (seed, step, arm), "Changed cohort")
        folder = (original if arm == "original" else forks)/archived_name(seed, arm, step)
        flags = flags_at(folder, entry)
        for split, labels in controls.items():
            k = seed, arm, split
            counts = comparison(labels, flags[split], prior.get(k), entry["movement"][split])
            out.append(dict(seed=seed, arm=arm, step=step, panel=split, **counts))
            prior[k] = flags[split]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    build = commands.add_parser("index", help="Bind a complete prefix of the verified public reports")
    build.add_argument("reports", type=Path)
    build.add_argument("end", type=int, choices=ENDS)
    audit = commands.add_parser("audit", help="Analyze private logs locally")
    audit.add_argument("index", type=Path)
    audit.add_argument("index_sha256")
    audit.add_argument("original", type=Path)
    audit.add_argument("forks", type=Path)
    for cmd in (build, audit):
        cmd.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.mode == "index":
        result = index(args.reports, args.end)
    else:
        result = analyze(json.loads(stable(args.index, args.index_sha256)), args.original, args.forks)
    print(put(args.output, result))


if __name__ == "__main__":
    main()
