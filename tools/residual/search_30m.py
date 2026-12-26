"""Find 30M experiments, controls, evidence and local checks in this checkout."""

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
STRUCT = "structured-teaching/"
# The classification describes what the linked artifact establishes.
INDEX = (
    ("credit", "measurements", "t3-r32/README.md", "t3_lookup", "t3_round32_evidence",
     "K2 K3 recurrence 3 passes credit depth session lessons"),
    ("support", "measurements", STRUCT + "README.md", "structured_teaching",
     "structured_smoke", "packet sequence teaching on off 24 records copy controls"),
    ("difficulty", "measurements", STRUCT + "calibration/README.md", "structured_selection",
     "structured_calibration", "packet sequence 4 vs 24 distractors positive negative controls"),
    ("locator", "measurements", STRUCT + "locator/README.md", "structured_teaching",
     "structured_locator", "packet forced wrong correct read oracle intervention helper"),
    ("copy", "measurements", STRUCT + "delayed/README.md", "structured_schedule",
     "structured_horizon", "one record packet sequence 3 seeds copy stop positive control"),
    ("fit", "measurements", STRUCT + "full-tuning/README.md", "structured_schedule",
     "structured_delayed", "packet hints withdrawal continued full fine tuning 12288 grokking"),
    ("long", "protocol", STRUCT + "full-tuning/POST-FIT.md", "structured_schedule",
     "structured_postfit", "packet hints continued full fine tuning 49152 grokking"),
    ("replication", "protocol", STRUCT + "replication/PROTOCOL.md", "structured_replication",
     "structured_replication", "packet sequence teaching 4 24 distractors new families seeds"),
    ("switch", "protocol", STRUCT + "switch/PROTOCOL.md", "structured_schedule",
     "structured_switch", "packet hints withdrawal probes retention head state"),
    ("reader", "measurements", "reader-transfer/README.md", "reader_transfer",
     "reader_evidence", "packet sequence left right reader consumption changed payload nuisance"),
    ("interface", "protocol", "reader-transfer/INTERFACE.md", "reader_transfer",
     "reader_interface", "packet sequence new symbols recoding decoding substitution"),
    ("circuits", "protocol", "reader-transfer/ROUTING.md", "reader_routing",
     "reader_routing", "packet sequence frozen reader circuit synthesis substitution controls"),
    ("dialogue", "measurements", STRUCT + "dialogue/README.md", "move_dialogue",
     "dialogue_results", "packet sequence TinyStories TinyDialogues hints withdrawal retention reasons"),
)


def search(terms=(), kind=None):
    for key, group, doc, generator, test, axes in INDEX:
        checks = [f"{folder}/test_{test}.py" for folder in ("sss_tests", "sss_integration")]
        row = dict(id=key, kind=group, axes=axes, report="docs/residual/" + doc,
                   generator=f"sss/suites/ascii_school/{generator}.py",
                   tests=[p for p in checks if (ROOT / p).is_file()])
        if kind and group != kind:
            continue
        if all(term.casefold() in json.dumps(row).casefold() for term in terms):
            yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="*", help="Match all terms, ignoring case")
    parser.add_argument("--kind", choices=("protocol", "measurements"))
    args = parser.parse_args()
    print(json.dumps(list(search(args.terms, args.kind)), indent=2))
