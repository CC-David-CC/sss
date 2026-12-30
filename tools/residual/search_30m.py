"""Find 30M experiments, controls, evidence and local checks in this checkout."""

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
STRUCT = "structured-teaching/"
READER = "reader-transfer/"
PAIRED = READER + "paired/"
STEPS = PAIRED + "substeps/"
MEMORY = "episodic-memory/"
WORLD = "sss/suites/episodic_memory/"

# The classification describes what the linked artifact establishes.
INDEX = (
    ("coherence-lattice", "measurements", "coherence-lattice/README.md", "coherence_lattice",
     "coherence_lattice", "CPU mechanism only, no trained checkpoint. Oscillator coupling "
     "CL-01 retention CL-02 reset CL-03 reversal CL-04 composition CL-05 interference "
     "CL-06 coordinate alignment control. Transfer between models remains open."),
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
    # Validation progress, independent answer generation and the changed practice controls.
    ("late-answers", "measurements", STRUCT + "delayed/UPDATE-7311.md", "structured_schedule",
     "structured_wave", "packet seed 7311 helper location hints delayed learning 384 6144 12288 "
     "grokking earlier stopping fixed practice validation fresh assessment"),
    ("location-replication", "measurements", STRUCT + "replication/README.md",
     "structured_replication", "structured_replication",
     "packet sequence location answer replication hints 24 rows fresh graphs"),
    ("switch-results", "measurements", STRUCT + "switch/README.md", "structured_schedule",
     "structured_switch", "packet hints withdrawal 768 helper readout input features"),
    ("long-results", "measurements", STRUCT + "post-fit/README.md", "structured_schedule",
     "structured_postfit", "packet seed 7310 fixed practice teaching full tuning grokking 49152"),
    ("million-updates", "measurements", STRUCT + "post-fit/FIT10752.md", "structured_teaching",
     "structured_continuation", "packet seed 7310 fixed practice teaching full tuning 1032192 "
     "updates grokking helper location memorization answer"),
    ("rebind", "measurements", STRUCT + "rebinding/JOINT.md", "structured_teaching",
     "structured_rebinding", "packet seed 7310 fixed vs varied practice row order values "
     "permutation replay 294912 344064 memorization"),
    ("rebind-fresh", "measurements", STRUCT + "rebinding/TRANSFER-RESULTS.md",
     "structured_rebinding_transfer", "structured_rebinding_transfer",
     "packet seed 7310 varied practice row order values 344064 transfer fresh eight calls "
     "external caller linking"),
    # Independent operations and externally linked calls have different scoring rules.
    ("paired-reader", "measurements", PAIRED + "README.md", "reader_transfer", "reader_matrix",
     "packet sequence left right reader transfer single two records retention"),
    ("symbols", "measurements", PAIRED + "INTERFACE.md", "reader_transfer", "reader_interface",
     "packet unseen symbols location selection attention generation stop"),
    ("read-again", "measurements", PAIRED + "READBACK.md", "reader_ports", "reader_readback",
     "packet frozen inferred row second pass reversal control copy exposure"),
    ("read-removal", "measurements", PAIRED + "RECOVERY.md", "reader_recovery", "reader_recovery",
     "packet read removal recovery substitution block four answer only"),
    ("read-return", "measurements", PAIRED + "COMPENSATION.md", "reader_compensation",
     "reader_compensation", "packet read removal intervention adaptation restore dependency"),
    ("overlap", "measurements", PAIRED + "FANOUT.md", "reader_fanout", "reader_fanout",
     "packet linking four calls overlapping composition fan-out routing supplied"),
    ("overlap-fresh", "measurements", PAIRED + "FANOUT-FRESH.md", "reader_fanout_fresh",
     "reader_fanout_fresh", "packet linking four calls overlapping composition fan-out "
     "routing supplied fresh content"),
    ("commands", "measurements", PAIRED + "COMMANDS.md", "reader_commands", "reader_commands",
     "packet linking routing controllers commands frozen readers roles"),
    ("cache", "measurements", PAIRED + "CACHE.md", "reader_cache", "reader_cache_audit",
     "packet reuse cached records write update changed request"),
    ("erase", "measurements", PAIRED + "ERASURE.md", "reader_erasure", "reader_erasure_audit",
     "packet cache old value erasure shared state stale information"),
    ("constant", "measurements", PAIRED + "COMPOSE.md", "reader_compose", "reader_compose_report",
     "packet linking single operation constant response collapse controls"),
    ("row-credit", "measurements", PAIRED + "CREDIT.md", "reader_compose", "reader_credit",
     "packet attention row supervision single seed 7611 location shifted control"),
    ("row-credit-repeat", "measurements", PAIRED + "ADDRESS-RESULTS.md", "reader_address",
     "reader_address_report", "packet attention row supervision 7612 7613 7614 replication location"),
    ("ba-diagnostic", "measurements", PAIRED + "BA-DIAGNOSTIC.md", "reader_compose",
     "reader_ba_diagnostic", "packet linking BA 2304 row location attention second handoff"),
    ("ba-fourth", "measurements", PAIRED + "BA49152-8.md", "reader_address",
     "reader_ba_fourth", "packet linking BA 49152 reordering key changes 24 readers"),
    # A score can respond to the first read even when the answer stays wrong.
    ("ordered-plan", "protocol", READER + "COMPOSITION-CREDIT.md", "reader_ordered",
     "reader_ordered", "packet sequence credit linking BA withheld operations exact gradients"),
    ("ordered", "measurements", PAIRED + "ORDERED.md", "reader_ordered", "reader_ordered",
     "packet sequence linking BA withheld two operations 24 readers controls failed"),
    ("trace-visibility", "measurements", READER + "TRACE-VISIBILITY.md", "reader_visibility",
     "reader_visibility", "packet linking second row ranking visibility contrast auxiliary head bound"),
    ("trace-link", "measurements", READER + "TRACE-LINK.md", "sss_integration/reader_trace_link",
     "reader_trace_link", "packet linking second row scoring interaction gradient untrained probe"),
    ("trace-credit", "measurements", READER + "TRACE-CREDIT.md",
     "sss_integration/reader_trace_credit", "reader_trace_credit",
     "packet linking second row gradient optimizer AdamW detached single update untrained probe"),
    # A prompt-only arithmetic probe is separate from numerical practice.
    ("arithmetic-probe", "measurements", "transfer/ARITHMETIC.md",
     "sss_integration/arithmetic_probe", "arithmetic_probe",
     "packet sequence TinyStories TinyDialogues chat math before explicit practice addition 2+2 two plus two"),
    ("number-mix", "measurements", "transfer/RESULTS.md", "number_stories",
     "packet_number_results", "packet TinyStories TinyDialogues interleaved math 2+2 two plus two "
     "addition subtraction counting digits words colors random continuation"),
    ("number-selection", "measurements", "transfer/ROW-REPLICATION.md", "evidence_numbers",
     "packet_replication", "packet math transfer counting addition select row answer withdrawal"),
    ("engram", "measurements", "engram-reuse/README.md", "sss_integration/engram_reuse",
     "engram_reuse", "packet sequence frozen Qwen4 associative memory n-gram BF16 IQ4_NL "
     "adapter wrong row compute data budget"),
    ("memory-scale", "measurements", MEMORY + "MILLION.md", WORLD + "worlds",
     "episodic_memory", "packet sequence external episodic memory SQL SQLite compact retrieval "
     "unseen combinations 1000000"),
    ("memory-links", "measurements", MEMORY + "LINKS.md", WORLD + "second_call",
     "memory_second_call", "external episodic memory SQL linking second call record id field"),
    ("memory-fields", "measurements", MEMORY + "FIELD-RESULTS.md", WORLD + "field_practice",
     "field_practice", "episodic memory linking targeted field practice delayed updates"),
    ("memory-wording", "measurements", MEMORY + "FIELD-WORDING-RESULTS.md", WORLD + "field_wording",
     "field_wording", "episodic memory field second call transfer question wording"),
    # Early and later readings have different denominators. Keep their reports distinct.
    ("single", "measurements", STEPS + "PAIR.md", "reader_substeps",
     "reader_substep_overlap", "packet sequence linking one read paired retention 12288"),
    ("direct", "measurements", STEPS + "DIRECT-PAIR.md", "reader_substeps",
     "reader_substep_compare_report", "packet sequence linking two reads direct training BA 12288"),
    ("interleaved", "measurements", STEPS + "INTERLEAVED-PAIR.md", "reader_substeps",
     "reader_substep_interleaved", "packet sequence linking interleaved fields composition BA 12288"),
    ("fields", "measurements", STEPS + "FIELDS.md", "reader_substeps",
     "reader_substep_fields_report", "packet linking key emission field practice retention 24576"),
    ("call-persistence", "measurements", STEPS + "INTERLEAVED-73728.md", "reader_interleaved",
     "reader_call_persistence", "packet sequence linking VFCC interleaved caller value key BA "
     "handoff retention 49152 61440 73728"),
    ("call-windows", "measurements", STEPS + "CALL-WINDOWS.md", "reader_substeps",
     "reader_call_windows", "packet linking interleaved staged external caller BA handoff 49152"),
    ("supplied-key", "measurements", STEPS + "KEYS.md", "reader_substeps",
     "reader_substep_keys", "packet linking supplied key second row location answer"),
    ("key-emission", "measurements", STEPS + "KEY-EMISSION.md", "reader_compose",
     "reader_key_emission", "packet linking handoff first row stopped key caller"),
    ("key-rank", "measurements", STEPS + "KEY-RANK.md", "reader_key_rank",
     "reader_key_rank", "packet linking handoff decoder restriction legal key"),
    ("order", "measurements", STEPS + "ORDER-73728.md", "reader_substeps_order",
     "reader_substep_order_outcomes", "packet linking BA retention strict groups 49152 73728"),
    ("late-link", "measurements", STEPS + "LAG-LINK.md", "reader_substeps_lag",
     "reader_substep_lag_link", "packet linking late training second row location 122880"),
    ("longer", "measurements", STEPS + "LONGER-245760.md", "reader_substeps_longer",
     "reader_substep_longer", "packet linking grokking delayed transfer practice threshold 245760"),
    ("row-order", "measurements", STEPS + "ROW-245760.md", "reader_substeps_row_order",
     "reader_substep_row_report", "packet linking nuisance fixed varying row order BA 245760"),
    ("early-switch", "measurements", STEPS + "SWITCH-EARLY.md", "reader_switch_early",
     "reader_switch_early", "packet linking handoff early updates first key failure"),
    ("answer-gradient", "measurements", STEPS + "SIGNAL.md", "reader_signal",
     "reader_signal", "packet linking switch answer gradient loss controls"),
    ("coast", "measurements", STEPS + "COAST.md", "reader_coast",
     "reader_coast", "packet linking optimizer AdamW reset history weight decay"),
    ("output", "measurements", STEPS + "OUTPUT.md", "reader_output",
     "reader_output", "packet linking swap output weights handoff"),
    ("prevention", "measurements", STEPS + "PREVENTION.md", "reader_prevention",
     "reader_prevention", "packet linking reminders recovery retention"),
    ("sustain", "measurements", STEPS + "SUSTAIN.md", "reader_sustain",
     "reader_sustain", "packet linking reminders withdrawal handoff 3072"),
    ("relabel", "measurements", STEPS + "RELABEL.md", "reader_compose",
     "reader_relabel", "packet linking operation names spelling swap BA AB frozen caller"),
    ("rehearse", "measurements", STEPS + "REHEARSE.md", "reader_rehearse",
     "reader_rehearse", "packet linking BA caller reminders withdrawal Target Swap Discard sham "
     "field handoff 73728 76800"),
    ("keep", "measurements", STEPS + "KEEP.md", "sss_integration/reader_keep",
     "reader_keep_tables", "packet linking paired reminders gradient replay retention acquisition "
     "BA withdrawal Target Swap Discard 73728 76800"),
    ("prefer", "measurements", STEPS + "PREFER.md", "sss_integration/reader_prefer",
     "reader_prefer_tables", "packet linking frozen caller spelling confidence controls "
     "BA AB Target Swap Discard 73728 76800"),
    ("recode", "measurements", STEPS + "RECODE.md", "sss_integration/reader_recode",
     "reader_recode_tables", "packet linking frozen caller handoff key value fields BA "
     "KV VK KK VV Target Swap Discard 73728 76800"),
    # These entries are plans even when the same study has a separate results file.
    ("call-persistence-plan", "protocol", READER + "SUBSTEPS-INTERLEAVED-EXTENSION.md",
     "reader_interleaved", "reader_interleaved", "packet sequence linking VFCC interleaved "
     "caller value key BA handoff retention 49152 61440 73728"),
    ("keep-plan", "protocol", READER + "SUBSTEPS-KEEP.md", "reader_rehearse",
     "reader_keep", "packet linking paired reminders BA withdrawal gradient replay 73728 76800"),
    ("prefer-plan", "protocol", READER + "SUBSTEPS-PREFER.md", "reader_compose",
     "reader_prefer", "packet linking frozen caller spelling confidence rotation controls"),
    ("recode-plan", "protocol", READER + "SUBSTEPS-RECODE.md", "reader_compose",
     "reader_recode", "packet linking frozen caller handoff key value fields BA KV VK"),
)


def search(terms=(), kind=None):
    # Normalize once. A caller may supply an iterator of terms.
    words = tuple(term.casefold() for term in terms)
    for key, group, doc, generator, test, axes in INDEX:
        if kind and group != kind:
            continue
        # Most generators live in ASCII School. Some experiments reuse
        # the memory suite or supply their own probe in the integration code.
        source = generator if "/" in generator else f"sss/suites/ascii_school/{generator}"
        checks = [f"{folder}/test_{test}.py" for folder in ("sss_tests", "sss_integration")]
        row = dict(id=key, kind=group, axes=axes, report="docs/residual/" + doc,
                   generator=source + ".py",
                   tests=[p for p in checks if (ROOT / p).is_file()])
        text = json.dumps(row).casefold()
        if all(word in text for word in words):
            yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="*", help="Match all terms, ignoring case")
    parser.add_argument("--kind", choices=("protocol", "measurements"))
    args = parser.parse_args()
    print(json.dumps(list(search(args.terms, args.kind)), indent=2))
