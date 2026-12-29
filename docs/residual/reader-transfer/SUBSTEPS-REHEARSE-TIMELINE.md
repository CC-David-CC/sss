# Reading nine rehearsal histories

This is a scoring guide for the [longer practice schedule](SUBSTEPS-REHEARSE.md).
It implements the [decisions fixed before training](SUBSTEPS-REHEARSE-GATES.md).
A high final score can mean that the same questions stayed correct,
that previously missed questions were learned or that a lost skill
returned. Look at the paired counts before interpreting a total.

## Which answer did the reader produce?

* **One prompt** asks for B followed by A. The program was held out of
  combined practice. The columns are `BA` and `BA_strict`.
* **Two calls** ask for B's key and then ask A about the generated
  key. Both replies must be correct and end properly. The columns
  are `path` and `strict`. Also check A with the correct key supplied.
* **With help**, a caller rewrites each BA prompt and table as AB
  following the [renaming rule](SUBSTEPS-RELABEL.md). We compare
  this with one prompt at each of two endpoints. An edit may change
  which rule the caller applies.

There are 96 starting questions per program and panel. Strict success
requires a correct original and five correct edits. The first three
edits change the desired answer. The last two preserve it. A flip on
its own receives no credit. Validation and fresh are both development
panels. The same starting questions recur across arms, readings and
seeds. These paired counts describe three training seeds.

## Following a question

Suppose one question passes at the last reminder, fails at the
following check and passes again by the end. It contributes to
`shared` and `returned` in the final withdrawal row. It cannot
contribute to `protected`. Another question that failed at the
last reminder and passes at the end contributes to `acquired`.
It may have passed before the chosen anchor.

At each time, `protected + returned + acquired` equals the current
correct count. Add `missing` (currently wrong after a success) and
`never` (no success since this anchor) to get 96. The columns
`kept`, `gained` and `lost` compare adjacent readings. They are
blank at the anchor. `first_pass` counts previously unseen successes
since the anchor. `first_loss` counts the first break for the
questions that started correct. Continuous means at every reported
check. The reader could have changed between checks.

Offsets count updates after the same 49,152-step field reader for
each seed. The first anchor includes all 24 readings. The second
starts at +24,576 immediately after the last reminder and includes
nine readings. Keep the two windows separate.

## Tables

Run the two readers below from the repository root once all three
verified `rehearse-{seed}.json` aggregates are available in
`docs/residual/reader-transfer/paired/substeps`. The commands
check the saved CSVs byte for byte. For a first export into an
empty destination for that set, append `--write`. An existing
output blocks creation. No training, GPU or private membership
files are needed for these comparisons.

~~~sh
python3 -BS -m tools.residual.reader_rehearse_timeline
python3 -BS -m tools.residual.reader_rehearse_assistance
~~~

The [timeline](../../../tools/residual/reader_rehearse_timeline.py)
builds ten tables. Each name below takes the prefix `rehearse-`
and suffix `.csv`.

|Name|Rows|What to inspect|
|---|---:|---|
|series|432|Original and strict counts, B alone, A given the correct key, failures on either or both calls and practice exposures|
|practice|216|Unedited AA, AB and BB on practice tables and the totals on both development panels|
|fit|9|Two-milestone acquisition, first practice fit, lag to consecutive successes, subsequent losses and late acquisition|
|joint|864|Two calls and one prompt on the same starts, originals and strict groups separately|
|history|8,316|Twelve measures and two intersections for each anchor and time|
|milestones|252|Success on the same starts at +12,288 and +24,576, regardless of intervening readings|
|effects|5,184|Gains and losses for each matched comparison, with the named control subtracted|
|signs|864|Direction across the six seed and panel combinations, including ties|
|gates|8|Smallest Target advantage over each control, for each interface and retention requirement|
|late|36|Common strict successes at the final two readings versus the earlier high through +24,704|

The [caller comparison](../../../tools/residual/reader_rehearse_assistance.py)
builds five more.

|Name|Rows|What to inspect|
|---|---:|---|
|shortcuts|28|Solver and six fixed rules rerun on the two actual panels before and after renaming|
|caller|72|One prompt with and without the caller, both row probes, their intersection with correct answers and the strict margin over shortcuts|
|edits|360|Correct original and edit together, and raw changes in replies|
|rewrites|72|Kept, gained, lost and neither under a rewrite of the same question|
|transfer|72|Strict counts against 87 of 96 and every shortcut, with the common decision across all six comparisons in an arm|

In `transfer`, native and external use the **intersection** at the
two milestones. Assisted counts refer to a single endpoint each.
No cross-time overlap is known for those assisted answers. The
fixed rules score the final answer alone while the two-call measure
also requires the correct key. Transfer, a Target advantage and
a delayed rise are separate outcomes. None controls the run length.

The [tests for retention](../../../sss_tests/test_reader_rehearse_timeline.py)
and [tests for assistance](../../../sss_tests/test_reader_rehearse_assistance.py)
use synthetic counts, including failures in a single comparison,
to test the decisions independently of training.
