# Confidence often favored a useful spelling of the request

**For all three Target readers, taking the more confident reply improved
BA over the original prompt and over taking the less confident reply.**
That held on both panels at both checkpoints. But moving decisions
between questions often worked as well. No history passed the test for
using information specific to the current table and key. Every history
lost some familiar performance.

## What the caller supplied

We used the 18 frozen [REHEARSE](REHEARSE.md) states, first at the last
reminder (73,728) and then after 3,072 more composition updates without
reminders (76,800). These are the original withdrawal histories. The
[KEEP](KEEP.md) continuations with additional reminders do not enter
this test. The readers had practiced AA, AB and BB in one prompt. BA
was absent. Target reminders asked for B's next key and A's value,
Swap for the opposite fields. Sham computed and discarded the gradients.

A caller offered two equivalent versions of every prompt. **Direct**
uses the existing names. **Global** exchanges A and B in the instructions
and throughout the table without changing the answer. **Prefer** takes
the version with the higher joint probability of its two greedy tokens,
including the second token even on a failed stop. **Reverse** takes the
lower probability. Both break ties in favor of Direct. Neither uses
labels. **Caller** exchanges only actual BA requests, including edited
ones. **Oracle** counts success if either reply works on that view.
Only Oracle consults correctness.

Each panel has eight tables and twelve keys. We made one decision per
actual prompt, including the second row order, and reused it across
groups. Each cell below gives **correct originals / strict groups**,
each out of 96 fresh starts. Strict requires the right symbol and stop
on the original and all five edits. A fixed exchange and the BA-only
rule can agree on every original and differ on edits.

| Target seed | Step | Direct | Prefer | Reverse | Global | Caller | Oracle |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 7612 | 73,728 | 3 / 0 | 73 / 49 | 24 / 4 | 94 / 91 | 94 / 92 | 94 / 92 |
| 7613 | 73,728 | 6 / 0 | 67 / 32 | 25 / 2 | 86 / 59 | 86 / 58 | 87 / 65 |
| 7614 | 73,728 | 7 / 0 | 68 / 37 | 35 / 5 | 96 / 95 | 96 / 95 | 96 / 95 |
| 7612 | 76,800 | 2 / 0 | 80 / 61 | 18 / 1 | 96 / 94 | 96 / 96 | 96 / 96 |
| 7613 | 76,800 | 1 / 0 | 68 / 41 | 29 / 6 | 96 / 96 | 96 / 96 | 96 / 96 |
| 7614 | 76,800 | 6 / 0 | 60 / 29 | 33 / 4 | 87 / 67 | 87 / 69 | 88 / 77 |

On **validation**, Prefer gave 68 / 41, 68 / 36 and 61 / 32 at the
first checkpoint, then 70 / 49, 65 / 40 and 64 / 36 in seed order.
The two snapshots cannot establish retention between them.

## Was confidence useful for this question?

Take 7612 at 76,800 on fresh BA. The two versions were both correct
on two originals. Only Global worked on the other 94. Prefer made
78 right and 16 wrong choices there with no ties. On all 96 originals
a fixed exchange still did better than Prefer.

We held both replies fixed and moved only the choices. Seven cyclic
shifts moved choices across tables at the same key, and eleven across
keys on the same table. All preserved the program, row order and
frequency of exchange. These controls test whether putting a particular
choice on its original question mattered.

| 7612 fresh BA | Prefer | Mean over shifts | Best shift | Tied shifts | Oracle |
| --- | --- | --- | --- | --- | --- |
| Original, table | 80 | 557 / 7 | 80 | 4 | 96 |
| Original, key | 80 | 874 / 11 | 81 | 3 | 96 |
| Strict, table | 61 | 424 / 7 | 62 | 0 | 96 |
| Strict, key | 61 | 662 / 11 | 62 | 2 | 96 |

Prefer beat each mean in this example but never the strongest shift.
There was room to improve on both measures. This result is compatible
with a general preference for a familiar spelling. It cannot rule out
weaker question-specific information.

## The full comparison

Counts below are out of six paired seed and panel readings. An
improvement requires both original and strict wins against Direct
and Reverse. Specificity requires wins over every shift on both
measures. Harm flags any drop on a familiar program on either measure.

| Reminder history | Step | Improvement | Beats all shifts | Familiar harm |
| --- | --- | --- | --- | --- |
| Target | 73,728 | 6 | 0 | 6 |
| Target | 76,800 | 6 | 0 | 6 |
| Swap | 73,728 | 4 | 0 | 6 |
| Swap | 76,800 | 5 | 0 | 6 |
| Sham | 73,728 | 4 | 0 | 6 |
| Sham | 76,800 | 6 | 1 | 6 |

Only fresh Sham 7612 at 76,800 beat every shift. Even in that cell,
Prefer lost five and gained two familiar originals relative to Direct.
At the same step on fresh Target 7612, Prefer gained 78 BA originals
and lost none, but lost 15 AB originals and one AA original. Scoring
strict edits instead gave 54 gains and two losses on BB alone. An edit
of a familiar program can require BA.

These are linked observations on three seeds. The tests deliberately
require agreement across the panels. The caller still generated both
versions and paid for both decodes. Nothing here demonstrates a reader
that invents the rewrite or chooses a route in one pass.

[Scores and rows](prefer-readings.csv) · [Choices and ties](prefer-choices.csv) ·
[Same-start gains and losses](prefer-pairs.csv) · [Shifts](prefer-rotations.csv) ·
[Mean and strongest controls](prefer-controls.csv) · [Panel results](prefer-decisions.csv) ·
[All decisions](prefer-gates.csv) · [Both snapshots](prefer-snapshots.csv)

## Work and reproduction

For each state and panel the [frozen runner](../../../../../sss_integration/reader_prefer.py)
at `53961ca9` decoded 768 requests twice, in FP32 batches of 32. We
checked the original observations and the prior BA rewrite on the same
starts. All 18 states passed with no repeat dispatch. The three waves
occupied 136.32, 130.64 and 131.47 seconds including checks, counting
overlapping work once. The first two fall inside the wider
[KEEP clock](keep-throughput.csv) and are excluded from its charged
time. The last followed that comparison. These intervals exclude
shared checkpoint retrieval, waits between waves and report generation.

[Time and memory](prefer-cost.csv) separates setup, restore, both
passes, scoring and integrity checks. For example, Target 7612 at
76,800 took 26.06 s across both panels, including 7.31 s Direct,
7.06 s Global and 0.51 s scoring. The decoding order was fixed.

See the [selection protocol](../../SUBSTEPS-PREFER.md), [table guide](../../SUBSTEPS-PREFER-TABLES.md)
and verified aggregates for [7612](prefer-7612.json), [7613](prefer-7613.json)
and [7614](prefer-7614.json). The following checks use the
[verifier](../../../../../tools/residual/reader_prefer_verify.py) and
summary from `44ddb2fa` with the saved development results. No training
or blind evaluation is involved.

~~~sh
for seed in 7612 7613 7614; do
  python3 -BS -m tools.residual.reader_prefer_verify "$seed" --public "docs/residual/reader-transfer/paired/substeps/prefer-$seed.json"
done
python3 -BS -m tools.residual.reader_prefer_summary
~~~
