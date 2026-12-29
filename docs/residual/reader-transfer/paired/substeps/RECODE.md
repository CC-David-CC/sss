# The caller could reuse a field choice across changed instructions

**At the last reminder, asking for a field by operation improved strict
BA on all three Swap readers on both panels.** That advantage passed
the [predeclared comparison](../../SUBSTEPS-RECODE.md) at 73,728 updates.
It failed after another 3,072 updates without reminders. No rule met the
reliable reuse criterion across all readers and panels at either step.

## Why the same answer can need a different prompt

In this [table generator](../../../../../sss/suites/ascii_school/reader_compose.py),
key 3 and value 17 encode the same link. A caller can convert by adding
or subtracting 14. It cannot use the separate destination identifier
to do this. K asks for a key and V for a value. For BA the caller asks
B first, converts the generated reply to a key if necessary, then asks
A and converts its reply to a value if necessary. Both replies must be
correct and stopped. We reject an out-of-range or unstopped first reply.
The reader chooses freely among all 32 tokens.

The Swap lesson rehearsed B's value and A's key. A caller asking **VK**
by position asks for exactly those fields on BA. If the first operation
changes to A, that same caller still asks VK. A caller using **Swap
tags** asks A for a key both times, so the pair becomes KK. The two
rules make identical calls on original BA. Any strict difference comes
from edits. The caller supplies the rule, the conversion and the second
request. No result here shows the reader learning to choose them.

## Same originals, different edit results

We tested both frozen [REHEARSE](REHEARSE.md) snapshots, using the
original withdrawal histories. Each comparison has 96 BA starts on
eight tables, twelve keys per table. Strict requires a correct path
on the original, key change, first and second instruction changes,
reordered table and alternative start. The counts below compare
**fixed VK → Swap tags** on the same strict groups.

| Seed | Panel | Originals at 73,728 | Strict at 73,728 | Gained / lost at 73,728 | Originals at 76,800 | Strict at 76,800 |
| --- | --- | --- | --- | --- | --- | --- |
| 7612 | Fresh | 96 | 38 → 96 | 58 / 0 | 76 | 6 → 44 |
| 7613 | Fresh | 95 | 31 → 92 | 61 / 0 | 0 | 0 → 0 |
| 7614 | Fresh | 96 | 87 → 96 | 9 / 0 | 48 | 1 → 5 |
| 7612 | Validation | 96 | 47 → 96 | 49 / 0 | 82 | 1 → 52 |
| 7613 | Validation | 90 | 34 → 79 | 45 / 0 | 1 | 0 → 0 |
| 7614 | Validation | 95 | 89 → 91 | 4 / 2 | 57 | 0 → 12 |

For fresh Swap 7613 at 73,728 the fixed pair passed 95 originals.
But only 57 groups passed with the first instruction changed. The
[neighboring program counts](../../SUBSTEPS-RECODE-TABLES.md) already
limited strict performance to 57. Of the 64 misses relative to the
95 originals, at least 38 follow from that limit. Another 26 remain.
With operation tags the first edit count rose to 93 and 92 groups
passed all edits. The result depends on how we ask for each field.

**The handoff mattered.** In that example the caller received 96
correct first replies. A on the true key yielded 95 correct answers.
Flipping the low bit of the supplied key gave zero matches to the
original answer. Flipping that bit on the generated handoff also
gave zero. At 76,800 only 37 first replies were correct, A on the
true key managed two and no original path passed. Even allowing an
answer-informed caller to pick any of the six rules per start could
cover just one strict group there.

## Did each lesson favor the fields it practiced?

Target practiced B's key and A's value. A crossing requires KV to
beat VK after Target and VK to beat KV after Swap. The table shows
original paths in the order **KV / VV / VK / KK** on fresh tables.
VV translates a value between calls and KK translates the final key.
Sham discarded the reminder gradients.

| Seed | Step | Target | Swap | Sham |
| --- | --- | --- | --- | --- |
| 7612 | 73,728 | 96 / 95 / 95 / 96 | 61 / 61 / 96 / 96 | 0 / 1 / 0 / 0 |
| 7613 | 73,728 | 90 / 58 / 58 / 90 | 54 / 57 / 95 / 90 | 0 / 0 / 0 / 0 |
| 7614 | 73,728 | 96 / 46 / 45 / 95 | 91 / 91 / 96 / 96 | 0 / 0 / 0 / 0 |
| 7612 | 76,800 | 5 / 1 / 5 / 11 | 33 / 32 / 76 / 82 | 0 / 0 / 0 / 0 |
| 7613 | 76,800 | 14 / 20 / 2 / 4 | 3 / 18 / 0 / 0 | 0 / 0 / 0 / 0 |
| 7614 | 76,800 | 14 / 3 / 6 / 37 | 15 / 12 / 48 / 58 | 0 / 1 / 0 / 0 |

* **The crossing failed the six-comparison rule.** At the first
  snapshot five passed on originals and strict groups. On validation
  7612 Target all four pairs tied at 96 on both measures. At the
  second snapshot three crossed on originals and none also crossed
  on strict groups. On fresh 7613 after withdrawal, Target favored
  KV by 12 but Swap also favored KV, by 3. Adding the two signed
  contrasts would have hidden this reversal.
* **Changing the caller helped selectively.** Target tags ask B for
  a key and A for a value regardless of position. They improved on
  fixed KV in five comparisons at the first snapshot and one at the
  second. Swap tags improved on VK in six and then four. At 76,800
  the corresponding tag rules reduced familiar original totals in
  4 of 18 Target and 6 of 18 Swap comparisons across programs, seeds
  and panels. Neither showed net losses in familiar strict totals.
  The 7614 validation gain of two strict BA groups for Swap at
  73,728 included four gains and two losses.
* **No rule cleared the reuse threshold.** We required 87 of 96
  strict paths and more correct final answers than under both wrong-key
  interventions in each of the six comparisons. Swap tags passed five
  at the first snapshot. Validation 7613 missed with 79. At the later
  snapshot they passed none. Counting final answers alone can overstate
  performance. Fresh 7614 Target tags at 76,800 gave 15 correct final
  answers, one after a wrong handoff.

There are three seeds, two linked panels and only two snapshots here.
Earlier results informed the questions. The comparisons cannot establish
continuous retention between snapshots or transfer to tables without
the exact key and value conversion.

[Paths, edits and interventions](recode-paths.csv) · [Rule pairs](recode-pairs.csv) ·
[Coverage](recode-coverage.csv) · [Crossing](recode-crossing.csv) ·
[Tag contrasts](recode-tags.csv) · [Decisions](recode-decisions.csv) · [Reuse](recode-reuse.csv)

## What the earlier totals could tell us

The [retrospective calculation](../../SUBSTEPS-RECODE-LIMITS.md) uses
the original 24 readings per history. For these permutations a correct
first call would visit each true second key once. With `b` and `a`
correct stopped replies, the number of successful paths lies between
`max(0, b + a - 96)` and `min(b, a)`. This avoids assuming independent
errors. On fresh Swap 7613 at 73,728 the relevant totals for VK were
96 and 95. They forced 95 original successes. After withdrawal they
were 37 and 2, allowing zero to two. The actual count was zero.
The [single-call totals](recode-limits.csv) and
[ranges for the crossing](recode-crossover.csv) cannot establish which
starts survived all edits.

## Work and checks

The [runner](../../../../../sss_integration/reader_recode.py) at
`1ad5ddfa` restored all 18 frozen states and reproduced the KV and
VV observations, including the original KV membership on BA. Each
panel used a bank of 384 single-call requests. Each state cost 120
forward batches of 32 across two panels, including a restricted pass
unused by these rules. The three waves occupied 119.67, 121.72 and
121.68 seconds including checks with no repeat dispatch. The first
two were inside the wider [KEEP clock](keep-throughput.csv) and
excluded from its charged time. These intervals exclude shared reads,
waits between waves and report generation.

[Elapsed work by state](recode-cost.csv) includes setup and verification.
For example, Swap 7613 at 73,728 took 21.26 s, including 4.60 s
validation and 4.42 s fresh decoding. Generating the whole bank does
not estimate the latency of two calls on demand.

Use the [table guide](../../SUBSTEPS-RECODE-TABLES.md) and the
aggregates for [7612](recode-7612.json), [7613](recode-7613.json)
and [7614](recode-7614.json). The checks at `44ddb2fa` use the original
development records. No blind data or new training enters the audit.

~~~sh
python3 -BS -m tools.residual.reader_recode_limits
for seed in 7612 7613 7614; do
  python3 -BS -m tools.residual.reader_recode_verify "$seed" --public "docs/residual/reader-transfer/paired/substeps/recode-$seed.json"
done
python3 -BS -m tools.residual.reader_recode_tables
~~~
