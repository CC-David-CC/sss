# Can a familiar first read help the same reader finish BA?

Register a frozen intervention before running it. At
[196,608 updates](paired/substeps/ROW-FIRST.md), changing only the
second operation from B to A broke all 576 fresh first rankings on
one reader and none on another. Both still failed most BA requests.
They had also [lost the isolated B response](paired/substeps/ROW-CALLS.md)
on many of the same starts where BB worked. Ranking a row first says
little about what the rest of the network did with it.

## Checkpoints and gates

Use every staged packet seed 7612–7614 and practice layout original,
fixed, varying, in that order within each seed. First use all nine
at 196,608, then all nine at [245,760](SUBSTEPS-ROW-RECOVERY.md).
The first native results and all original-layout controls are known.
The second time point tests persistence on the same development
panels. It provides no independent confirmation. Finish the registered
training and its archive checks first.

Use read-only, digest-verified checkpoints, one at a time. Verify
seed, layout, step, model, parent, panel and snapshot identity. Use
the original deterministic FP32 execution stack and batch size 32.
Require exact native replay including group memberships and the
positive solver and negative blind and shifted controls. Verify the
model identity before and after. No training, sampling, blind test,
checkpoint writes or changes to the training clocks. Record missing
or failed cells and their cause. A replay or sham mismatch blocks
the intervention comparison for that endpoint.

## Exchange just the attention weights

For a BA request ask the same frozen network BB at the same starting
key on the same ordered table. Take only the block-four weights from
each attention head at the answer prompt. Apply them to **BA's own
values** at that layer. Keep the BA residual, record states and
instructions. Do this for both the symbol and the stop forward
passes, feeding back each condition's own generated symbol. Only
replace the prompt read. The stop position keeps its own read.

Generalize the rule to every scored request XY by using XX as the
donor. It needs neither labels nor a predicted key. AA and BB are
identity controls. AB is the learned switch control. Also run each
of the following first reads.

|First read|Prompt weights at block four|
|---|---|
|Self|Use this request's own weights|
|Repeat|Use XX weights as above|
|Shift|Use XX weights from the next starting key modulo twelve|
|Row|Put all weight on the correct first row|
|Wrong|Put all weight on the first row for the next starting key|

Cross each with three second reads at block six. Keep the native
second read, allow only the two records indexed by the correct
intermediate key, or allow only the two for that key with its low
bit toggled. Use the [earlier key intervention](paired/substeps/KEYS.md)
without revealing the second operation's row or supplying its
payload. This latter pair is an oracle diagnostic. Row and Wrong
also use a supplied location. Only Repeat and Shift with the
unrestricted second read use a second learned prompt alone.

Run a separate untouched forward. Self with all rows allowed must
match the native outputs, symbol logits and both routes exactly.
Verify each donor uses the same records in the same order and the
requested operation. Verify shifted first sources give a different
first value and final answer. Check that either restricted second
read keeps both operations and exactly the intended sources.
Report the extra evaluations separately. Reusing weights collected
from the exhaustive census is an offline intervention and gives
no deployment timing.

## What counts as evidence?

Use [the existing edits and grader](SUBSTEPS.md) separately on the
validation and fresh panels. Each has 48 tables and 576 starts per
program. Keep AA, AB, BB and BA separate. For each cell report
correct stopped answers, first and second row ranks, joint ranks,
correct answers with both ranks, true symbol margins, correct pairs
and response flips under changes to key, first or second instruction,
row order and the alternative path. Score all six views together.
Measure gained, lost and retained correct responses and complete
groups on the same starts. Keep the original learned-positive and
negative controls.

The main comparison is **Repeat versus Self and Shift**, with the
second read free. Count a net rescue on BA at one checkpoint only if
Repeat beats both on stopped originals **and** correct original plus
reordered pairs. Require the same signs on both panels. Report
changes to AB alongside it and flag a loss on either measure.
Compare Row against Self and Wrong by the same rule. Preserve all
ties and reversals across endpoints. A conclusion about all seeds
within a layout requires the result on every seed at both endpoints.

Separately test whether a correct second key helps more than its
matched wrong key and the unrestricted read, within each first
condition. Score how often the model follows the swapped destination.
If a better first ranking does not improve answers, report the
remaining location and output failures. A route change can affect
later states. A failed intervention cannot by itself identify an
absent skill or establish a ceiling.
