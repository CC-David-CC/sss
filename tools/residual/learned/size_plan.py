"""Validate E6 history membership and print a design manifest. No scheduler or checkpoint access."""

import argparse
import json
from pathlib import Path

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.sizes import (END, SEEDS, WIDTHS, bank_identity, exposure, footprint,
                                                   geometry, histories)

HERE = Path(__file__).resolve().parents[3]/"docs/residual/learned-composition"


def design():
    parents = json.loads((HERE/"parents.json").read_bytes())
    controls = json.loads((HERE/"controller.json").read_bytes())
    need(len(parents) == 21 and len([p for p in parents if p["step"] <= END]) == 15,
         "Missing historical controls")
    need(controls["controller_parameters"] == 24648 and
         sorted(map(int, controls["seeds"])) == list(SEEDS), "Unmatched controller")
    plan = dict(
        version="learned-size-screen-v1", stage="design", horizon=END,
        profiles={k: dict(**geometry(k), **footprint(k)) for k in WIDTHS},
        histories={str(seed): histories(parents, seed) for seed in SEEDS},
        training=bank_identity(), parents=digest(parents), controller=digest(controls),
        pilot_required=True, controller_parameters=controls["controller_parameters"],
        shared=exposure(shared=True), distinct=exposure(shared=False),
        optimizer=dict(name="AdamW", lr=.0003, betas=[.9, .95], eps=1e-8, weight_decay=.01,
                       foreach=False, clip_norm=1., storage="float32"),
        objective=dict(V="route", F="route", C="both"),
        controller_readings=controls["readings"], confirmation="sealed")
    return dict(protocol=digest(plan), plan=plan)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compact", action="store_true", help="Print only the manifest digest")
    args = parser.parse_args()
    manifest = design()
    print(manifest["protocol"] if args.compact else json.dumps(manifest, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
