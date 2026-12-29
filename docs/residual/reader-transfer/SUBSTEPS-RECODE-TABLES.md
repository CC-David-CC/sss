# How to tell when changing the caller helped

Use the [six rules](SUBSTEPS-RECODE.md) on exactly the same requests.
A program name gives the order of operations. A rule gives the
fields requested at those operations. BA always starts with B.

## A concrete way to fail the edit test

Suppose a reader can supply B's key and A's value on every table,
but never B's value or A's key. Calling it with KV would solve all
96 BA starts. Changing the first instruction to A would ask for
A's key. Changing the second to B would ask for B's value.
Every strict group would fail.

If the caller instead asks for a key whenever it sees B and a value
whenever it sees A, all six views could pass. The original BA calls
are identical. The change is entirely in which questions the caller
asks on edits. This is a constructed positive control for a reusable
field interface. It gives no credit for learning how to choose the
questions.

For any of the six rules, each edit that changes the first or second
instruction visits all starts of that neighboring program once.
This follows from the [table permutations](SUBSTEPS-RECODE-LIMITS.md).
It also holds for the alternative start. Within a table that edit
applies one permutation followed by the inverse of the other.

Consequently BA strict successes cannot exceed the smallest of
the BA, AA and BB original path counts for the same rule. The
difference from BA to this bound is a minimum unavoidable drop
given the other two counts. A further drop can arise because the
right calls succeed on different starts or fail under row reordering.
The counts alone do not identify a cause. The same calculation
works for the two neighboring programs of any original instruction.

## Read the eight exports

All files have the prefix `recode-` in
[the existing results directory](paired/substeps/README.md). The
[table builder](../../../tools/residual/reader_recode_tables.py)
requires three complete, verified reader reports. Each count of 96
comes from eight tables and twelve starts. Never pool overlapping
programs, repeated checkpoints or multiple rules as independent trials.

| CSV | Rows | Interpretation |
| --- | ---: | --- |
| paths | 864 | One rule on one program, snapshot, reader, lesson and panel |
| pairs | 2,160 | Same starts for all 15 pairs of rules per program |
| coverage | 144 | How far could even an answer-informed choice reach? |
| crossing | 12 | Within-lesson differences and their interaction on BA |
| tags | 24 | Matching tags against the fixed field pair, including familiar declines |
| decisions | 2 | All six reader and panel comparisons at each snapshot |
| reuse | 36 | Minimum strict score and lead over both controls, by snapshot |
| cost | 18 | One observation per frozen state including both panels |

In `paths`, `valid` and `first` count accepted and correct first replies.
`true` and `wrong` give the second call the correct key or its neighbor.
`exact` counts the correct final answers after the generated handoff,
including `final_only` accidents. The remaining successes are `both`.
`toggle` changes a valid generated handoff. `kept_after_toggle`
counts originally complete paths whose final answer still passes.
`path_strict` requires all six views. `true_strict` supplies the
correct second input separately on all six. Each `edit_` count requires
both the original and that edit. `first_change` and `second_change`
are totals on the two neighbors. `forced_drop` and `remaining_drop`
split the loss relative to originals at the `strict_cap` described above.

In `pairs`, gains and losses refer to switching from old to new.
`shared` counts successes under both rules. Positive differences
alone can hide lost starts. In `coverage`, compare the largest
single rule total with the union of successful starts under any
rule. Strict coverage requires a single rule to pass every view
of a given start. Choosing a rule after seeing the correct result
is an upper bound, never measured reader performance. The bound
and the neighboring totals are descriptive follow-ups. They do
not change the three decisions in the protocol.

A crossing requires two positive gaps. A strict crossing must
also pass on originals. A tag benefit requires the corresponding
strict advantage on BA in all six comparisons. `tags` shows
changes on the three familiar programs separately. Decline totals
count reader, panel and program combinations with net losses out
of 18. Some familiar strict groups include an unfamiliar edit.
Reliable reuse requires 87 of 96 strict groups and positive
final-answer leads over both interventions in each comparison.
`repeated` requires both snapshots. Times are seconds and peaks
are allocated bytes. Simultaneous measurements do not add up
to elapsed wall time across devices.

## Reproduce locally

The [tests](../../../sss_tests/test_reader_recode_tables.py) cover
the constructed reader, an opposite assignment, an exact solver,
one failing panel, a tied control and rejection of partial inputs.
The export requires the verified prior study and the three report
files. Use `--write` only in a copy without these eight CSVs.

```sh
python3 -BS -m unittest sss_tests.test_reader_recode_tables
python3 -BS -m tools.residual.reader_recode_tables
```
