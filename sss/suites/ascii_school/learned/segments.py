"""Deterministic E6 segment identities. Planning neither allocates nor claims work."""

from collections import Counter
import json
from math import isclose, isfinite

from sss.records import digest
from .diagnose import need
from .ledger import key, sha
from .sizes import (BATCH, END, EXPOSURE, TWIN, bank_identity, estimate, footprint,
                    geometry, histories, orders)

STRIDE = 3072
SHARED = "value_fields"
VERSION = "e6-bounded-v1"


def parent_at(arm, stop):
    """The two forks meet only at their identical value/field prefix."""
    need(type(stop) is int and STRIDE <= stop <= END and stop % STRIDE == 0,
         "Unregistered cursor")
    need(arm == "direct" or arm == SHARED and stop <= TWIN
         or arm in ("staged", "p4_fields") and stop > TWIN, "Wrong history at this cursor")
    if stop == STRIDE:
        return None
    return (SHARED if arm != "direct" and stop-STRIDE == TWIN else arm), stop-STRIDE


def lattice():
    return [(arm, n) for n in range(STRIDE, END+1, STRIDE)
            for arm in (("direct", SHARED) if n <= TWIN else ("direct", "staged", "p4_fields"))]


def protocol(parents, size, seed, code, runtime, device, recompute):
    """Original orders are anchors. A new 30M candidate is an independent model."""
    need(sha(code) and type(recompute) is bool and isinstance(runtime, str) and runtime
         and isinstance(device, str) and device, "Unpinned execution")
    bank = bank_identity()
    controls = dict(version=VERSION, stride=STRIDE, batch=BATCH, end=END, branch=TWIN,
                    reader_seed=seed, profile=size, geometry=geometry(size), bank=bank,
                    code=code, torch=runtime, device_name=device, recompute=recompute,
                    reference=json.loads(json.dumps(histories(parents, seed))), pilot=False)
    streams = orders(seed)
    streams[SHARED] = streams["staged"][:TWIN]
    controls["segment_pins"] = {f"{a}-{n}": digest(streams[a][n-STRIDE:n]) for a, n in lattice()}
    return controls, streams


def segment(controls, streams, arm, stop):
    predecessor = parent_at(arm, stop)
    start = stop-STRIDE
    data = streams[arm][:stop]
    scope = data[start:]
    count = Counter(task for task, _ in scope)
    need(len(count) == 1 and sum(count.values()) == STRIDE and len(data) == stop
         and all(len(ids) == BATCH for _, ids in scope), "Wrong update block")
    need(digest(scope) == controls["segment_pins"][f"{arm}-{stop}"], "Practice order changed")
    task = next(iter(count))
    history = EXPOSURE["staged" if arm == SHARED else arm]
    offset = 0
    for kind, n in history.items():
        if offset <= start < stop <= offset+n:
            break
        offset += n
    need(kind == task and offset <= start < stop <= offset+n, "Misplaced lesson")
    if predecessor:
        need(data[:start] == streams[predecessor[0]][:start], "Fork input changed")
    return dict(arm=arm, start=start, end=stop, task=task, seed=controls["reader_seed"],
                count=stop-start, examples=(stop-start)*BATCH, prefix=digest(data[:start]),
                order=digest(data), units=digest(scope), protocol=digest(controls))


def identify(controls, streams, arm, stop, parent=None):
    """A continuation consumes a verified previous commit, including cursor and moments."""
    batch = segment(controls, streams, arm, stop)
    prior = parent_at(arm, stop)
    if prior is None:
        need(parent is None, "Scratch start takes no checkpoint")
        anchor = digest(["scratch", controls["reader_seed"], controls["geometry"]])
    else:
        need(parent is not None and parent["status"] == "COMPLETE" and not controls["pilot"]
             and digest(parent["identity"]) == parent["run_id"]
             and parent["segment"] == segment(controls, streams, *prior)
             and parent["segment"]["order"] == batch["prefix"]
             and parent["step"] == batch["start"]
             and parent["optimizer_step"] == parent["step"]
             and all(sha(parent[k]) for k in ("checkpoint", "model", "initial", "run_id")),
             "Unverified segment predecessor")
        p = parent["identity"]
        expected = key("E6-reader", batch["protocol"], p["parent"], f"{prior[0]}-{prior[1]}",
                       controls["geometry"]["parameters"], batch["seed"], batch["prefix"],
                       digest(controls["bank"]))
        need(p == expected, "Predecessor identity changed")
        anchor = digest([parent["run_id"], parent["checkpoint"], parent["model"]])
    need(controls["version"] == VERSION and controls["pilot"] is False, "No pilot weights")
    name = key("E6-reader", batch["protocol"], anchor, f"{arm}-{stop}",
               controls["geometry"]["parameters"], batch["seed"], batch["order"],
               digest(controls["bank"]))
    return name, batch


def admitted_cost(pilot, controls):
    """Verify measured evidence on the same shape and execution stack. No throughput guess."""
    size = controls["profile"]
    evidence = pilot["control"]
    need(evidence["version"] == "pilot-only-v1" and evidence["pilot"] is True
         and evidence["continuation_parent"] is False and pilot["observations_for_quality"] == 0
         and pilot["device"] == controls["device_name"] and evidence["device"] == "cuda"
         and all(evidence[k] == controls[k] for k in ("code", "torch", "geometry",
                                                     "batch", "bank", "recompute")),
         "Different pilot setup")
    need(pilot["updates"] == 30 and pilot["split_test_updates"] == 3
         and pilot["timed_updates"] == 24 and evidence["warmup"] == 2
         and evidence["measured"] == 8 and pilot["seed"] == evidence["reader_seed"]
         and sha(pilot["initial"]) and sha(pilot["reader"])
         and pilot["initial"] != pilot["reader"], "Invalid pilot counts")
    for t in ("V", "F", "C"):
        row = pilot["training"][t]
        values = row["seconds_per_update"]
        need(len(values) == row["updates"] == 8 and all(type(x) in (float, int) and
             isfinite(x) and x > 0 for x in values) and isclose(sum(values), row["seconds"]),
             "Incomplete pilot timing sample")
    out = estimate(pilot, size, shared=True)
    payload = footprint(size)["adam_payload_B"]
    need(type(pilot["save_B"]) is int and pilot["save_B"] >= payload
         and pilot["peak_reserved_B"] >= pilot["peak_B"] and pilot["host_peak_B"] > 0,
         "Missing pilot storage measurements")
    # Raw payload only is a floor. A pilot has much smaller probe records.
    return dict(**out, physical_segments=len(lattice()), save_payload_floor_B=payload,
                retained_payload_floor_B=payload*len(lattice()),
                retained_at_pilot_size_B=pilot["save_B"]*len(lattice()),
                measured_host_peak_B=pilot["host_peak_B"],
                measured_reserved_B=pilot["peak_reserved_B"])
