# Find a 30M comparison and check its evidence

[Packet evidence](DNPA-EVIDENCE.md) · [Search](../../tools/residual/search_30m.py) · [Branch audit](../../sss/adapters/branch_trajectory.py) · [Regression tests](../../sss_tests/test_branch_trajectory.py)

Run these commands locally from the checkout. The search prints each matching report, generator and test path. All terms must match. A protocol link describes a planned comparison. A measurement link points to recorded outcomes, including failed controls and development pilots.

```sh
python -BS -m tools.residual.search_30m packet withdrawal
python -BS -m tools.residual.search_30m reader --kind protocol
python -BS -m tools.residual.search_30m --kind measurements
python -BS -m unittest sss_tests.test_branch_trajectory
```

| Question | First comparison | What to inspect next |
| --- | --- | --- |
| Can it use the right record? | [Four vs 24 records](structured-teaching/calibration/README.md) | [Forced right and wrong reads](structured-teaching/locator/README.md) |
| Did practice generalize? | [Carry or reset optimizer history](structured-teaching/full-tuning/README.md) | [Longer training protocol](structured-teaching/full-tuning/POST-FIT.md) |
| Does it retain what explanations taught? | [Sequence and packet schedules](structured-teaching/dialogue/README.md) | [Retention curves](structured-teaching/dialogue/retention.svg) |
| Does a reader transfer? | [Requested side vs display order](reader-transfer/README.md) | [New symbols](reader-transfer/INTERFACE.md) and [frozen routing protocol](reader-transfer/ROUTING.md) |
| Does another pass of credit help? | [K2 vs K3](t3-r32/README.md) | [Session lessons](../session-lessons/README.md) |

These studies use different tasks, vocabularies and panels. Compare methods within matched cells. Keep the frozen Level 0 checks separate. The index covers selected controlled studies and can grow independently of the benchmark.

## Can a stored association survive a reset or accept a correction?

Run `python -BS -m tools.residual.search_30m coherence`. The
[CL-01 through CL-06 pilot](coherence-lattice/README.md) uses the same
public tables with a fixed CPU reader. It measures the memory rule in
isolation. CL-06 covers coordinate alignment. Transfer between trained
checkpoints has yet to be tested.

## When does practice transfer?

Run the same search for both sides of a question. For example, `7310 fixed`
and `7310 varied` lead to different continuations of the same readers.

| Question | Evidence | Comparison |
| --- | --- | --- |
| Can a late gain be missed? | The [helper on seed 7311](structured-teaching/delayed/UPDATE-7311.md) first located every requested row across all edits at update 384. The model passed 47 of 48 complete validation groups at 6,144 and all 48 at 12,288. | [Fresh graphs on other runs](structured-teaching/replication/README.md) distinguish locating the record from generating the answer. |
| Is more fixed practice enough? | [Seed 7310 at 49,152](structured-teaching/post-fit/README.md) and [through 1,032,192 updates](structured-teaching/post-fit/FIT10752.md) had no complete validation families in either history. | The [helper switch](structured-teaching/switch/README.md) separates changes in features from changes in how the model reads those features. |
| Does changing the practice help? | [Eight runs from 294,912](structured-teaching/rebinding/JOINT.md) vary positions, value codes, both or neither. Every run received another 49,152 updates. | On [fresh tables](structured-teaching/rebinding/TRANSFER-RESULTS.md) the six varied runs each passed 96 of 96 families. Both unchanged controls passed zero. All eight fit the 768 original practice questions. |

The eight runs are two histories on one seed. Compare each change with
its own fixed replay. The checks bound when a gain became visible.
They cannot identify the exact learning step or predict an eventual
jump on another task.

## Which part of a read transferred?

Start with [two records](reader-transfer/paired/README.md), then check
[unfamiliar symbols](reader-transfer/paired/INTERFACE.md) and a
[second pass](reader-transfer/paired/READBACK.md). Compare
[removing a read](reader-transfer/paired/RECOVERY.md) with
[restoring it](reader-transfer/paired/COMPENSATION.md).

* For a supplied rule that connects several calls, compare the
  [overlapping graph](reader-transfer/paired/FANOUT.md) with
  [fresh tables](reader-transfer/paired/FANOUT-FRESH.md). For learned
  routing, check the [command controllers](reader-transfer/paired/COMMANDS.md).
* For reuse, check which [cached records](reader-transfer/paired/CACHE.md)
  changed and what happened after [clearing the old value](reader-transfer/paired/ERASURE.md).
* For a failure baseline, see the [constant replies](reader-transfer/paired/COMPOSE.md).
  Compare the [first read intervention](reader-transfer/paired/CREDIT.md)
  with [three new seeds](reader-transfer/paired/ADDRESS-RESULTS.md).
  The [two-read diagnostic](reader-transfer/paired/BA-DIAGNOSTIC.md)
  and [longer run](reader-transfer/paired/BA49152-8.md) report different
  stages of the omitted-order study.

### Can the second lookup see the first one?

Keep the candidate rows in A unchanged. Edit B so the required A row
changes. A helper that only scores each A row in isolation gives those
rows the same ranking after the edit. On the [matched contrasts](reader-transfer/TRACE-VISIBILITY.md)
that restricts the helper to at most 1,152 of 8,104 correct second
locations. The answer prompt sees more information. The bound applies
only to the helper.

* The [linked score](reader-transfer/TRACE-LINK.md) lets a row interact
  with the earlier prompt state. At initialization the scores could
  move without reversing the candidate order by the test tolerance.
* [Cutting the gradient](reader-transfer/TRACE-CREDIT.md) kept the
  forward losses the same. The distance between two AdamW updates
  was 18.9% of the linked step length on one practice batch. A changed
  update leaves the question of useful learning open.
* To inspect trained readers, start with the
  [ordered protocol](reader-transfer/COMPOSITION-CREDIT.md) and
  [its first 24 runs](reader-transfer/paired/ORDERED.md). All 24
  failed the familiar controls, so failure on the withheld order
  alone cannot diagnose a problem with composition.

The earlier DNPA studies provide separate checks on credit assignment.
The [64-step replay](dnpa-chunks/README.md) used an exact derivative
at a cut. The [optimizer replay](dnpa-v8-drift/README.md) compared
predicted, exact and zero future credit at shared points. The
[access timing study](dnpa-v13/README.md) fixed the number of requests
shared between readers. These experiments used different setups from
the 30M studies. Keep their measurements separate.

## Follow two linked reads

Think of two tables, A and B. In the order BA, look up a key in B.
Use the result to look up the answer in A. A caller can handle the
handoff, or the reader can get both instructions in one prompt.
Count a correct stopped answer on the original separately from a
complete group that also passes edits.

```sh
python -BS -m tools.residual.search_30m linking caller --kind measurements
python -BS -m tools.residual.search_30m linking interleaved 61440 73728
python -BS -m tools.residual.search_30m linking reminders
python -BS -m tools.residual.search_30m linking frozen --kind protocol
python -BS -m tools.residual.search_30m linking second row
python -BS -m tools.residual.search_30m 245760
python -BS -m tools.residual.search_30m 2+2
python -BS -m tools.residual.search_30m memory field
python -BS -m tools.residual.search_30m Qwen4
python -BS -m unittest sss_tests.test_search_30m sss_tests.test_branch_trajectory
```

Search uses case-insensitive substrings of each JSON row. Spaces between
terms mean that every term must occur somewhere in the row. Use update
counts without commas. The `generator` field points to the task source
or the experiment's probe. The `tests` field lists an entry point in
each available test suite. The report describes what those checks cover.

| Question | Start here | Compare with |
| --- | --- | --- |
| Did the practice order matter? | [One read](reader-transfer/paired/substeps/PAIR.md) | [Direct](reader-transfer/paired/substeps/DIRECT-PAIR.md), [interleaved](reader-transfer/paired/substeps/INTERLEAVED-PAIR.md) and [later calls](reader-transfer/paired/substeps/CALL-WINDOWS.md) |
| Did a late gain on two calls last? | [Same groups through 73,728](reader-transfer/paired/substeps/INTERLEAVED-73728.md) | [Original criteria](reader-transfer/SUBSTEPS-INTERLEAVED-EXTENSION.md) and [four readings per group](reader-transfer/paired/substeps/interleaved-history.csv) |
| Did the right record yield a usable key? | [Key emission](reader-transfer/paired/substeps/KEY-EMISSION.md) | [Supplying the key](reader-transfer/paired/substeps/KEYS.md) |
| Which answers came back after more practice? | [Following each start](reader-transfer/paired/substeps/ORDER-73728.md) | [Longer training](reader-transfer/paired/substeps/LONGER-245760.md) and [varying row order](reader-transfer/paired/substeps/ROW-245760.md) |
| Can a reader keep using a skill when reminders end? | [Shorter reminders](reader-transfer/paired/substeps/SUSTAIN.md) | [Longer reminders](reader-transfer/paired/substeps/REHEARSE.md) and the [paired continuation plan](reader-transfer/SUBSTEPS-KEEP.md) |
| Does the caller have to choose the wording? | [Exchanging A and B](reader-transfer/paired/substeps/RELABEL.md) | Plans to [choose using confidence](reader-transfer/SUBSTEPS-PREFER.md) or [change the requested fields](reader-transfer/SUBSTEPS-RECODE.md) |

### What changed after update 73,728?

Start from the [long rehearsal](reader-transfer/paired/substeps/REHEARSE.md).
Each reader has two saved states, 3,072 updates apart. Three studies ask
different questions about those states.

* [KEEP](reader-transfer/paired/substeps/KEEP.md) repeats the same updates
  twice from the earlier state. Compare keeping and discarding the field
  gradient within a reader. Check familiar tasks for losses. The
  [counting rules](reader-transfer/SUBSTEPS-KEEP-COST.md) distinguish
  an answer correct at every reading from an initial miss corrected
  at both of the last two readings.
* [PREFER](reader-transfer/paired/substeps/PREFER.md) compares ways to
  choose the spelling of a request using a frozen reader. Look at
  the cost of a second spelling and the harm to familiar orders.
* [RECODE](reader-transfer/paired/substeps/RECODE.md) changes which
  fields a caller asks for and translates between keys and values.
  Inspect the first answer, the second answer with a supplied key,
  and the complete path after changing the handoff.

The last two studies reuse the original saved states. A reader that
works with a particular caller may still fail a single prompt. Two
snapshots cannot establish what the reader did between them.

### Check the task before comparing scores

* [Arithmetic probes after language practice](transfer/ARITHMETIC.md)
  and [interleaved arithmetic lessons](transfer/RESULTS.md) use different
  checkpoints. A correct answer in a table task cannot establish how
  either model responds to a spoken or written arithmetic question.
* [External memory](episodic-memory/MILLION.md) lets the reader ask for
  more information. Compare [the second request](episodic-memory/LINKS.md)
  with [targeted practice](episodic-memory/FIELD-RESULTS.md) and
  [new wording](episodic-memory/FIELD-WORDING-RESULTS.md).
* [Engram reuse](engram-reuse/README.md) measures next-token loss on a
  frozen core with a trained adapter. It has no two-call score.

The reports linked here cover distinct histories and panels. Even
within BA, a study using 576 starts and a study using 96 starts can
differ in their readers, practice and scoring. Use the controls and
denominator from the same report.

## Audit a proposed branch choice

The optional CPU adapter accepts `workflows.branch.v1` receipts for one task. Each numbered event carries a parent, any explicitly imported dependencies, a model number, access class, lifecycle state, elapsed seconds when known, reserved output and settled usage when available. The common starting context has ID zero. A bounded goal is a chain. The schema excludes prompts, answers, file paths and native conversation handles. Keep original logs and verdicts private.

Supply independent verifier outcomes keyed by integer event ID for this exact trace. For example, if tests accept candidates 4 and 5 and reject candidate 6, call `audit(trace, {4: True, 5: True, 6: False})`. A completed response alone carries no correctness label. Do not score a missing receipt, cancellation or worker failure as a model mistake. Use the same acceptance tests for all candidates.

The synthetic test has two paths that share a 10 CC computation. One candidate imports both paths at costs of 5 and 6 CC and adds 1 CC. Its total is 22 CC. The independent alternative costs 23 CC. The verifier rejects another candidate costing 1 CC. Increase the imported cost by 2 CC and the correct selection switches. Remove verification and the scorer abstains. Ties return all cheapest verified IDs. The cost of the whole search includes paid failed attempts. A candidate's path cost counts each of its dependencies once and excludes the common base.

This checks accounting and labels. It does not measure model proficiency, establish a cache speedup or authorize training on evaluation records. Keep failed alternatives available for analysis. For practice, generate fresh synthetic tasks with independent checks and hold out entire task families for evaluation.
