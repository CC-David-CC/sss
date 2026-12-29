# Continuing reminders preserved a skill the caller could use

**The three Target readers finished 288 of 288 fresh two-call paths when
reminders continued, versus 33 when the reminders stopped.** Requiring the
same reader to solve the original and all five edits gave **189 versus 0**
complete groups. Ask for the composition in a single prompt and those
strict scores were just **3 versus 0**, all three from one seed.

In [REHEARSE](REHEARSE.md) we saw the loss after stopping reminders.
Here we tested both choices from each saved state. The
comparison supports a causal effect of continued practice on retaining
the two reads under external direction. It leaves open how to teach
the reader to link them on its own.

## What the caller did

For B followed by A, a caller asked B for the next key, took its reply
and asked A for the value there. A successful path needed the right key
and the right value, each with its own generated stop. In **one prompt**
the reader saw both operations together and had to return the stopped
answer without an intervening call. It had practiced AA, AB and BB,
never BA. Each panel supplied 96 starts per program per seed. A strict
group required the original and edits to the key, first operation,
record order, alternative path and second operation.

At step 73,728 we restored each of nine 30,451,712-parameter packet
readers twice, including AdamW, random states and batch order. The
[paired design](../../SUBSTEPS-KEEP.md) kept composition practice and
the cost of computing both gradients fixed for 3,072 updates. Discard
ignored the reminder gradient. Keep added it before clipping and the
single optimizer step. Target practiced B's key and A's value. Swap
practiced B's value and A's key. Sham discarded the reminder in both
branches. Only branches **within** a seed and history share a parent.

## Which answers stayed correct?

Of the 282 fresh Target originals correct at the fork, **281 stayed
correct with Keep and 20 with Discard** at every check through 76,800.
Of the 187 strict groups correct at the fork, **123 versus 0** did so.
The remaining 66 strict successes at the Keep endpoint include returns
after a miss and gains on starts that failed at the fork.

The table shows **Discard → Keep** on fresh tables. Held counts require
success at the fork and every later reading. Every other score is at
the endpoint. The two one-prompt columns use no external help.

| History | Seed | Two calls | Strict two calls | Held strict / initially correct | One prompt | Strict one prompt |
| --- | --- | --- | --- | --- | --- | --- |
| Target | 7612 | 5 → 96 | 0 → 96 | 0 → 95 / 95 | 2 → 1 | 0 → 0 |
| Target | 7613 | 14 → 96 | 0 → 50 | 0 → 23 / 47 | 1 → 1 | 0 → 0 |
| Target | 7614 | 14 → 96 | 0 → 43 | 0 → 5 / 45 | 6 → 9 | 0 → 3 |
| Swap | 7612 | 33 → 76 | 3 → 49 | 0 → 9 / 28 | 1 → 3 | 0 → 0 |
| Swap | 7613 | 3 → 51 | 0 → 10 | 0 → 1 / 15 | 1 → 0 | 0 → 0 |
| Swap | 7614 | 15 → 61 | 0 → 25 | 0 → 3 / 78 | 0 → 1 | 0 → 0 |
| Sham | 7612 | 0 → 0 | 0 → 0 | 0 → 0 / 0 | 4 → 4 | 0 → 0 |
| Sham | 7613 | 0 → 0 | 0 → 0 | 0 → 0 / 0 | 3 → 3 | 0 → 0 |
| Sham | 7614 | 0 → 0 | 0 → 0 | 0 → 0 / 0 | 14 → 14 | 0 → 0 |

For example, of 7614's 43 strict Target successes with Keep, **5**
stayed correct, **27** returned and **11** had failed at the fork.
For 7612 Swap, Keep gained 48 and lost 2 relative to Discard at
the endpoint. A net gain of 46 hides those two regressions.

![Fresh two-call groups at each check and the subset held since the fork](keep-strict-fresh.svg)

On **validation**, in seed order 7612, 7613, 7614, Target held
96, 25 and 8 strict paths with Keep out of 96, 52 and 49 initially,
versus zero each with Discard. Swap held 4, 0 and 3 versus zero each.
The tie on 7613 matters. Under the [prior decision rules](../../SUBSTEPS-KEEP-GATES.md),
Target improved continuous retention on both original and strict paths
in all six seed and panel comparisons. Swap did so in five. Three
seeds with two linked panels give limited evidence about other readers.
The results do not establish that the two treatments differ.

**The early scores change the conclusion about current performance.**
At +128 Target tied on four of six original path comparisons. On fresh
7612 it even trailed 95 to 96 strict. At +1,536 and +3,072 it led on
both measures in all six comparisons. Neither lesson passed the rule
requiring a lead at all three checks. The full schedule was +0, 1, 8,
16, 32, 128, 512, 1,536 and 3,072. We cannot see losses between checks.

## What still failed?

**Did the same starts succeed both ways?** At the fresh Target Keep
endpoint, 11 originals worked both ways. Yet none of the three strict
one-prompt successes were among the 189 strict two-call successes.
The [shared histories](keep-progress.csv) show zero strict overlaps
on fresh Target at all nine readings on both branches. On validation
two groups did pass both ways at the Keep endpoint. With so few
one-prompt successes, the fresh result cannot establish interference.

* **Independent linking.** Neither active lesson showed a common
  one-prompt improvement. On fresh tables every active reader started
  with zero strict BA successes. The retention test there had nothing
  to protect. Of 288 initial Target misses, just one passed at both
  +1,536 and +3,072 under Keep and none under Discard. Swap had zero
  both ways. On strict two-call paths the corresponding counts were
  31 versus 0 of 101 eligible Target starts and 28 versus 0 of 167
  Swap starts. These are two late observations of acquisition.
* **Using the key.** At the fresh endpoint Target Discard returned the
  correct B key on 31, 15 and 49 starts. Even supplying the correct key
  to A gave just 16, 78 and 26 successes. Keep scored 96 on each of
  those component probes for all three seeds. A separate caller that
  exchanged the operation names on BA prompts and table tags obtained
  96, 94 and 94 strict groups with Keep. That intervention supplied
  a choice the reader did not have to learn.
* **Familiar trade-offs.** On the 288 familiar fresh originals per
  seed, Target's net changes were 0, −2 and +18. For 7614 this included
  20 gains and 2 losses. Swap's were 0, +5 and +1. At least one
  familiar program declined for Target 7613 and Swap 7612 and 7614
  on both panels. Strict familiar groups can contain BA edits.

[All readings](keep-readings.csv) · [Membership counts](keep-partition.csv) ·
[Persistence and return](keep-progress.csv) · [Familiar programs](keep-familiar.csv) ·
[Signs](keep-signs.csv) · [Decisions](keep-gates.csv) · [Late gains](keep-acquisition.csv)

| Curves | Fresh | Validation |
| --- | --- | --- |
| Two calls | [Original](keep-path-fresh.svg) · [Strict](keep-strict-fresh.svg) | [Original](keep-path-validation.svg) · [Strict](keep-strict-validation.svg) |
| One prompt | [Original](keep-BA-fresh.svg) · [Strict](keep-BA_strict-fresh.svg) | [Original](keep-BA-validation.svg) · [Strict](keep-BA_strict-validation.svg) |
| Components | [B key](keep-b_returned-fresh.svg) · [A given key](keep-true_a-fresh.svg) | [B key](keep-b_returned-validation.svg) · [A given key](keep-true_a-validation.svg) |

## Cost and checks

The 18 branches used 55,296 optimizer steps, 884,736 examples and
88,473,600 training positions, including discarded work. The
[wall ledger](keep-wall.json) spans 11,683.090867 seconds. Removing
only occupied time for PREFER (266.967833 s) and RECODE (241.389825 s)
leaves **11,174.733209 seconds**, or 79.17 verified examples/s.
This includes 763.40 s for checkpoint reads, 5,035.93 s for successful
parallel runs, 125.98 s for audits, 853.12 s of failed attempts and
4,396.31 s of gaps. A read stopped under pressure. Three overlapping
first-wave runs stopped on a storage headroom check. We repeated all
three from the same verified inputs. No partial score counted.

Across all histories the signed difference in continuously correct
strict fresh groups was **+136 two-call groups** (123 Target, 13 Swap)
or **+0.01217 per charged second**, and **zero for one prompt**.
These are contributions to the whole paired experiment. The same
starts recur across histories. Discard always ran first, so branch
times include order effects. The clock excludes making the parents.

[Cost rules](../../SUBSTEPS-KEEP-COST.md) · [Branches](keep-cost.csv) ·
[Pairs](keep-dispatch.csv) · [Throughput](keep-throughput.csv)

## Reproduce the aggregate checks

The [runner](../../../../../sss_integration/reader_keep.py) at
`4b563c92` uses the [original streams and loss](../../SUBSTEPS-REHEARSE.md)
and deterministic FP32 P4 stack. Each split restart passed. Discard
reproduced the withdrawal at all nine readings including model identity
and start membership, and matched the archived final parameters, optimizer
and random state. Both Sham branches agreed. These checks used the
original states and ordered starts before aggregation.

The [verifier](../../../../../tools/residual/reader_keep.py) and
[table checks](../../SUBSTEPS-KEEP-TABLES.md) at `44ddb2fa` cover
[7612](keep-7612.json), [7613](keep-7613.json) and [7614](keep-7614.json).
The aggregates preserve paired history counts without individual
identities. This is development evidence. No blind test was used.
Run from the repository root and use the [figure commands](../../SUBSTEPS-KEEP-CURVES.md)
to regenerate the twelve plots in a separate directory.

~~~sh
for seed in 7612 7613 7614; do
  python3 -BS -m tools.residual.reader_keep "$seed" --public "docs/residual/reader-transfer/paired/substeps/keep-$seed.json"
done
python3 -BS -m tools.residual.reader_keep_summary
python3 -BS -m tools.residual.reader_keep_cost
~~~
