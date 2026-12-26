# Familiar programs and the withheld BA order

**Two thirds of familiar six-view groups include a BA request.**
The original [two-operation comparison](ORDERED.md) assigns each
group by its original program. That assignment measures robustness
across edits, including a change to the computation itself. To
diagnose acquisition separately, read the original, changed key
and reordered table on their own. All three keep the program fixed.

This is a descriptive audit after the 2,304-step comparison and
during the first long packet rotation. It reuses existing scores.
All [registered endpoints and gates](../BA-LONG.md) stay fixed.
No new prompts or changes to training, evaluation or eligibility.

[Views and oracle](../../../../sss/suites/ascii_school/reader_compose.py) ·
[Independent census](../../../../tools/residual/reader_ba_views.py) ·
[Tests](../../../../sss_tests/test_reader_ba_views.py)

## Which requests cross the boundary?

A and B are the two operations. Each program has 12 starting keys
per table. An alternative path changes the first operation and
starting key together while preserving the correct endpoint.

| Original, key and order | First operation changed | Alternative path | Second operation changed |
|---|---|---|---|
|AA|BA|BA|AB|
|AB|BB|BB|AA|
|BB|AB|AB|BA|
|BA|AA|AA|BB|

A reader correct on every familiar request and wrong on every BA
request would complete only the AB third of the familiar groups.
The fixture checks this directly. The first edit on AA and the
second edit on BB each require the BA answer for the same starting
key. With M originals per program and D correct BA originals, at
most M + 2D familiar groups can pass. Thus 90% familiar validation
strictness requires at least 490/576 correct BA originals even
before retention is considered. Original accuracy and the two
within-program pairs can expose earlier acquisition.

## Frozen 2,304-step benchmark

Under-acquisition is visible even without any BA edits. Across
all 24 runs, the largest number of correct familiar originals was
236/2,304 on practice and 161/1,728 on validation. At most 20
practice key pairs and five validation key pairs had both answers
correct. The key pair requires a changed answer. Row order requires
the same answer. Both include stop. Counts below cover every
reader that changed any familiar validation response on either
of those edits. The remaining 20 each scored 144 originals, zero
key pairs and 144 order pairs, with no flips on either.

| Seed and reader | Familiar originals | Key both / flips | Order both / flips | BA originals | BA key both / flips | BA order both / flips |
|---|---:|---:|---:|---:|---:|---:|
|7613 Sequence Trace|142|0 / 6|138 / 85|46|0 / 10|44 / 83|
|7614 Packet Trace|161|4 / 1,060|112 / 545|40|2 / 300|31 / 127|
|7614 Packet Both|142|5 / 672|133 / 81|48|0 / 0|48 / 0|
|7614 Packet Shift|149|0 / 258|142 / 62|46|1 / 116|42 / 51|

The validation denominators are 1,728 familiar and 576 BA in
every column. These are marginal pair counts. The aggregates do
not identify the exact intersection of both within-program tests.
A flip alone can reflect a brittle output.

## Replay

Build BA8.jsonl as in [the original report](ORDERED.md#first-24-runs).
Pass successive audited long block files after that reference to
display the last supplied block. Add `--all` for each reading and
layer. The census checks all 112 tables. Each view except reordering
permutes the original requests across the four programs. This
bounds how many reordered answers can be correct given the six-view
total, original answers and observed flips. The checks cover all
four stages and controls on both splits.

```sh
python -BS -m tools.residual.reader_ba_views "$OUT/BA8.jsonl"
python -BS -m unittest sss_tests.test_reader_ba_views
```
