# Which differences survive changing the practice order?

In [address](ADDRESS.md) the packet row arm retained 0/1,152
complete validation groups on seed 7612 and 1,102 on seed 7614
in the first checkpoint checks. Seed 7613 was still running at
registration. Earlier results remain intact, including the failed
all-seed criterion. Separate the initial weights from the order
of training examples before treating either difference as a clue
about learning.

## A crossed intervention

Fix the exact same 64 practice and 48 development tables. Retain
the complete [address design](ADDRESS.md), PyTorch environment,
30,451,712 weights, initialization, ordinary and packet architectures,
FP32 and full credit, eight examples per update and 2,304 updates.
Each reading, both split measurements, all five views including
the original view, controls, helpers, losses and split restart are
unchanged. Each initialization sees the same examples and answers
on every epoch under all three permutations. Minibatch partners,
times and accidental collisions of shifted hints can change.

Use separate seeds for initial weights and order, each ranging over
7612, 7613 and 7614. Use all nine combinations. For each measure
packet row, packet shifted row, sequence row and sequence shifted
row. Use the 12 exact diagonal measurements already collected in
address, after its full audit. Add all 24 off-diagonal cells from
scratch. No choosing or dropping runs on fit, time to learning or
loss. Preserve the original table and schedule hashes and never
train on development data. All observations here are exploratory
and reuse the same development families.

Keep the device fixed within initialization. The result for changing
initialization also includes any residual device differences. For
each initialization use the next order cyclically, then the previous
order, for each of the four conditions in the order listed. Rotate
the four conditions one position per initialization, starting with
packet row on 7612. First report complete sets only. Mark pending
cells. Use the original one-hour and 400 MB per-cell caps. Queue this
after the first BA block. Do not displace the locked BA comparison.

## Primary estimates

Count retained strict groups at both 1,728 and 2,304. Show every
cell, every correct-minus-shifted difference, regression and recovery.
For each architecture construct the three-by-three matrix of those
differences, scaled by 1,152. Decompose its mean squared deviation
from the grand mean into variance of row means (initialization),
variance of column means (order) and mean squared residual interaction.
Use population denominators three and nine. These are descriptive
quantities over the exact grid. Perfectly constant differences have
all three components zero and no dominant factor.

The primary contrast is initialization variance minus order variance
for the packet model. Report the sequence contrast separately.
Give 2,000 paired bootstrap draws of 48 tables with seed 7660, retaining
the whole grid and 24 queries per table. These intervals omit uncertainty
over initializations, orders and choice of experiment. Call one factor
a follow-up lead only if its variance exceeds each other component,
its marginal range is at least five percentage points, and the interval
for the contrast excludes zero in the corresponding direction. Show
the interaction even when neither main effect qualifies. Inspect the
raw unshifted counts alongside the paired differences to distinguish a
change in the negative control. Also show practice answer fit, key and
relation changes, order and alternative path invariance, native
location, margins, time and positions per retained group where defined.

Require solver 100%, blind, constant, identity and shifted-table
controls at most 5% strict for every arm. Report learned successes and
failures separately at 90% retention. A reliable learned operation
would require that threshold in every unshifted cell, a gain of at
least five points over the matched shift in each cell and working
controls. This criterion already failed for the packet diagonal.
Do not infer reliability, causality of any individual parameter,
or independent confirmation from a variance decomposition.

## Execution

[Assignment](../../../sss/suites/ascii_school/reader_factors.py) ·
[Training](../../../sss_integration/reader_factors.py) ·
[Restart and initialization checks](../../../sss_integration/test_reader_factors.py) ·
[Reduction](../../../tools/residual/reader_factors.py) ·
[Axis and interaction controls](../../../sss_tests/test_reader_factors.py)

Use training revision `72ff916` and the [address environment](ADDRESS.md#execution).
The reducer and its tests first appear in `0b6cd51`. Use the tree at
`bbeae79` or later for all the files together, including the
[30-run reference and assembly command](paired/ADDRESS.md#tenth-rotation).
For every triple from `schedule(8)` run one cell in a new directory.
Use the same device per initialization as in address. The dense
weight seed is recorded directly and the epoch permutation is
identified by its digest, which the reducer independently rebuilds.
Use the complete 30-run reference in rotation order. Earlier partial
reductions must include a complete set of three starts per rotation
and use the corresponding `--rounds` argument. The component interval
is only available for a complete pair of grids.

```sh
python -B -m unittest sss_integration.test_reader_factors sss_integration.test_reader_address sss_integration.test_reader_credit
python -BS -m unittest sss_tests.test_reader_factors sss_tests.test_reader_address_report sss_tests.test_reader_credit
mkdir -p "$ROOT/$seed/$permutation"
python -Bu -m sss_integration.reader_factors "$ROOT/$seed/$permutation/$cell" --seed "$seed" --permutation "$permutation" --cell "$cell" --device cuda
python -BS -m tools.residual.reader_factors "$OUT/factors.jsonl" --reference "$OUT/address10.jsonl" --source "$ROOT"
```
