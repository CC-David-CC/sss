# Dense 30.48M through round 3072

The latest 64 rounds averaged **135.18 of 168 fresh whole answers** (80.47%)
across the three seeds. The preceding 64-round mean was 135.13. This is one
continuation, not a comparison of changes: it cannot identify a winning
treatment. The scheduled next plateau assessment remains at round 4096.

![Frozen and fresh learning curves against tokens and update seconds](curves.svg)

| Seed | Prior 64 fresh /168 | Latest 64 fresh /168 | Latest frozen /675 | Latest familiar /168 | Runner seconds | Fresh change per runner second |
|---|---:|---:|---:|---:|---:|---:|
| 4201 | 137.56 | 137.86 | 548.06 | 164.70 | 206 | +0.00144 |
| 4202 | 134.56 | 134.22 | 534.88 | 163.36 | 209 | −0.00164 |
| 4203 | 133.27 | 133.47 | 536.80 | 163.17 | 213 | +0.00095 |

The latest-window equal-seed mean has a descriptive 95% Student-t interval of
129.35–141.02 answers, computed from only three seed means. It assumes seeds
represent independent draws and is conditional on the shared panel generator;
the repeated rounds and common questions are not independent seed replicates.
The interval does not establish a trend. The runner interval starts at the
runner's `fresh` event and ends after checkpoint verification. It includes
training, evaluation and checkpointing, but excludes launch before that event,
queueing, archive transfer and external analysis. Whole-second timestamps and
shared serving affect timing. The numerator is the difference between two
64-round means on rotating panels, not the count of retained fresh item IDs.

The last block had 5,139 frozen-answer losses and 5,136 gains over successive
rounds, including repeated changes on the same item. Latest-window lookup got
137/1,536 fresh answers and 1,466/1,536 familiar answers across the seeds and
rounds. The gap suggests a transfer problem but does not alone distinguish
memorization from differences in panel difficulty. All 21 skills are in the
[window table](windows.csv).

## Lookup practice and query sensitivity

The original practice bank contains 1,152 lookup lessons. In rounds
3009–3072, seeds 4201, 4202 and 4203 used 8,846, 8,795 and 9,250 lookup
presentations respectively. Each seed saw every lesson: individual lessons
appeared seven or eight times in each of the first two seeds and eight or nine
times in the third. [Practice exposure for all 21 skills](practice-exposure.csv)
is reconciled to the training selection digests and source manifests. Reuse
and the familiar–fresh gap motivate a matched diversity test; these descriptive
counts do not show that repetition caused the gap.

On the existing 48-table development panel, change only the requested key and
score each of six queries. The following is a separate CPU FP32 replay of the
three verified round-3072 checkpoints, not the official GPU assessment.

| Seed | Tool declaration | Constant initial /48 tables | Correct initial /288 | Whole answer /288 |
|---|---|---:|---:|---:|
| 4201 | No | 41 | 17 | 17 |
| 4202 | No | 40 | 26 | 24 |
| 4203 | No | 39 | 29 | 23 |
| 4201 | Yes | 46 | 24 | 24 |
| 4202 | Yes | 43 | 26 | 24 |
| 4203 | Yes | 46 | 22 | 17 |

Without a declaration, the first prediction stayed constant for all six keys
on 120/144 table–seed combinations. No table had six whole answers correct in
either condition. The same tables are reused across seeds and checkpoints,
and these aggregates do not supply an independent-seed significance test.
The [round-1472 intervention](../binding/README.md) saw 117/144 constant
initials without a declaration; these descriptive counts do not establish a
change between checkpoints or identify the mechanism. The [round-784 query-pair
training screen](../needle-784/README.md) already found fewer present-value
retrievals in all three treatment seeds, so it should not be mistaken for an
untested positive lead.

## Recovery and delayed learning

Seed 4203's frozen paired-call score fell from 32/32 at round 2879 to 0/32 at
2880, then recovered to 32/32 at 2881. It was 31/32 at 3072. This locates a
failure and recovery, not its cause. Across rounds 2561–3072 the established
[zero-onset screen](../dense2560/README.md) found 24 paired-call, 16 weather and
four bracket events; 43 recovered to the threshold in one round and one in two.
The screen requires both frozen and fresh zero at onset and omits gradual or
partial failures. [Event records](zero-runs.csv) retain the definitions and
follow-up. Assessments use teacher-forced exact matches; they are not an
end-to-end tool execution test.

David asked to continue beyond the initial ten rounds. **“Had we stopped when
validation loss started climbing, we would have missed substantial
improvement.”** In this history validation loss rose from round 10 to 11 for
seeds 4202 and 4203, while their frozen exact scores eventually rose from 50
and 55 at round 10 to 530 and 538 at round 3072. These two observations support
the warning against stopping at that rise, not a claim that the rise caused the
later improvement or that this trajectory proves a particular grokking
mechanism. The [literature coverage log](../LITERATURE.md) records relevant
primary work and open comparisons.

## Check the published counts locally

From the repository root, run these commands with Python 3.11 or newer.
The check uses the standard library and the checked-in aggregate tables.
It needs no weights, private records, network access or GPU.

```sh
python3 -BS -m tools.residual.audit_dense3072
python3 -BS -m unittest tools.residual.test_audit_dense3072
```

The [audit](../../../tools/residual/audit_dense3072.py) sums the 21 skill
rows at each of 9,216 seed–round pairs, reconciles gains and losses, and
recalculates the two 64-round means, recent lookup counts and constant
initials in the query replay. The [tests](../../../tools/residual/test_audit_dense3072.py)
compare those numbers with the report and reject incomplete or inconsistent
observations. The checks establish internal agreement of the public tables.
They cannot rerun the original models or verify the private archive.

The [packet lookup pilot](../DNPA-EVIDENCE.md) tests how changing a query
or a fact affects a separate student. Its generated tasks and routing
conditions differ from this study. Compare treatments within each study.

## Evidence and reproduction

[Round aggregates](rounds.csv) · [Per-skill aggregates](skills.csv) ·
[Training-time windows](speed.csv) · [Recent reconciled elapsed windows](recent-elapsed.csv) ·
[Checkpoint and manifest digests](sources.json) · [Earlier decisions](decisions.json) ·
[Lookup replay](lookup.jsonl)

The three heads and assessment records were checked against the existing
runner and sidecars. Independent read-only copies contain the full set of
training and assessment records, checkpoint and manifest for each seed. The
collector verified every manifest entry, candidate and optimizer state,
reconciled the complete history and reproduced the published round-2048 prefix.
Separate versioned Archive2 copies matched their manifests and a checksum
dry-run. Private records and checkpoint payloads are not published. No blind
evaluation or promotion decision was made.

With those sealed sources and the repository checkout, reproduce the interim
report using the three manifest digests in `sources.json`, in seed order:

```sh
python -BS -m tools.residual.dense_history "$SEALED_ROOT" "$NEW_OUTPUT" \
  "$SEED_4201_MANIFEST" "$SEED_4202_MANIFEST" "$SEED_4203_MANIFEST" \
  --end 3072 --interim
python -BS -m tools.residual.dense_speed "$NEW_OUTPUT/rounds.csv" > speed.csv
python -BS -m tools.residual.dense_windows "$NEW_OUTPUT/skills.csv" windows.csv 3072
python -BS -m tools.residual.zero_runs "$NEW_OUTPUT" 3072 > zero-runs.csv
python -BS -m tools.residual.recent_elapsed "$NEW_OUTPUT/rounds.csv" < "$COMPLETED_FOLLOWUP_LOG" > recent-elapsed.csv
python -BS -m tools.residual.practice_exposure "$BANK" "$SEALED_ROOT" "$NEW_OUTPUT/sources.json" 3072 64 > practice-exposure.csv
python -B -m tools.residual.dense_lookup "$SEALED_ROOT" 3072 > lookup.jsonl
```

The elapsed collector checks every logged round against the verified aggregate
history. The log must contain complete, nonoverlapping runner intervals; it is
private and is not part of this repository. The interval excludes external
archive costs, so use the fuller cost boundary in the literature log when
choosing a future intervention. Continue toward 100% without inferring a
theoretical ceiling from these observations.
