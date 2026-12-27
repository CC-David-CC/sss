"""Read only the original step receipts. Emit commitments, never the private masks."""

import argparse
from copy import deepcopy
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import regular, stable
from tools.residual.reader_substeps import aggregates
from tools.residual.reader_substeps_compare import read


def strip_change(row):
    if isinstance(row, list):
        return [strip_change(x) for x in row]
    if isinstance(row, dict):
        return {k: strip_change(x) for k, x in row.items() if k != "change"}
    return row


def commit(scores):
    ids = {name: {k: digest(panel["native"]["cells"][k]["groups"])
                  for k in ("familiar", "omitted")} for name, panel in scores.items()}
    public = deepcopy(scores)
    aggregates(public, {})
    return dict(raw=digest(scores), reduced=digest(strip_change(public)), membership=ids)


def attest(folder, pin):
    """The saved manifest has independent SHA-256 and contains the step digests."""
    path = folder/"run.json"
    manifest = json.loads(stable(path, pin["metadata"]))
    need("row_digests" in manifest and pin["checkpoint"] == manifest["sha256"]
         and digest(manifest["design"]) == pin["design"], "Wrong training metadata")
    files = [folder/f"step-{step}.json.gz" for step in manifest["design"]["steps"]]
    before = [regular(f) for f in files]
    original = read(folder)
    row = original["rows"][-1]
    result = dict(id=pin["id"], metadata=pin["metadata"], model=row["model"], step=row["step"],
                  **commit(row["scores"]))
    stable(path, pin["metadata"])
    need(before == [regular(f) for f in files], "Active writer")
    return result


def evidence(pins, entries, roots):
    out = {}
    for entry in entries:
        pin, = [p for p in pins["runs"] if p["checkpoint"] == entry["checkpoint"]]
        name = f'{entry["seed"]}-packet-{entry["schedule"]}-{entry["step"]}'
        candidates = [root/name for root in roots if (root/name/"run.json").is_file()]
        need(len(candidates) == 1 and not candidates[0].is_symlink(), "Missing or ambiguous original "+name)
        result = attest(candidates[0], pin)
        need(result["step"] == entry["step"] and result["model"] == entry["model"], "Invalid endpoint")
        need(pin["id"] not in out, "Duplicate claim")
        out[pin["id"]] = result
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pins", type=Path)
    parser.add_argument("parents", type=Path)
    parser.add_argument("roots", nargs="+", type=Path)
    args = parser.parse_args()
    rows = evidence(json.loads(args.pins.read_bytes()), json.loads(args.parents.read_bytes())[:18], args.roots)
    need(len(rows) == 18, "Incomplete reference")
    print(json.dumps(rows, separators=(",", ":"), sort_keys=True))
