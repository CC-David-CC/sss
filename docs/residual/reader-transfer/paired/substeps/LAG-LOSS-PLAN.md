# What would a rise in training loss have told us?

The three original 30M staged readers have known development results
through 98,304 updates. The [long continuation](../../SUBSTEPS-LAG.md)
fixes four further readings per seed. This descriptive analysis uses all
twelve future intervals. It does not alter training or consume a new
panel. No continuation result has been inspected.

## Questions in advance

1. When practice loss rises, has the reader already acquired the familiar
   skill under the original two-reading test? Check both current and
   previous acquisition. A rise after acquisition distinguishes a later
   regression from a skill that has never appeared.
2. When practice loss rises, does the next full reading bring any
   improvement on fresh requests? Count improvements, declines and ties
   for rises, falls and ties separately. A reader with all examples
   correct has no room to improve. Report the attainable gain at each
   start. Use the same tests on validation.
3. How many additional correct answers survive all six views? Compare
   that change with the number of original answers that are correct,
   and the number answered correctly with both locations correct.
   Follow the familiar programs and omitted BA separately.

## Which measurements come first?

Use the three histories with native packet operations, both location
targets, the original minibatch streams and no phase rotation. Define
one block as 12,288 updates. Use anchors at 98,304, 110,592, 122,880
and 135,168 updates. For every seed and anchor compare mean practice
loss during the block ending at that anchor with the preceding block.
The forecast window always ends before the next block begins. Predict
nothing from the final block until a subsequent comparison is specified.

The primary signal is answer and stop cross-entropy, field 0 returned
by the [training update](../../../../../sss_integration/reader_ordered.py).
Use the signed difference of the two block means, weighting by update
count. Each update here has eight requests. As a sensitivity check use
the reconstructed objective on those same blocks. Its components are
field 0 plus 0.25 times field 1 from the
[helper objective](../../../../../sss_integration/reader_compose.py),
plus 0.125 times the sum of location losses 8 and 9. The saved component
means have finite precision. Keep raw differences and ties at the
recorded precision. An upward last minibatch, a rise in development loss
and a larger clipped gradient are different measurements.

For each anchor record whether familiar practice and fresh originals
meet the existing 95% and 90% acquisition thresholds together at that
reading and the preceding one. Also record whether any such consecutive
pair has occurred through the anchor. Track the first observed and
first confirmed pair and any break in fit. Keep the original definition
of sustained late acquisition after low fresh accuracy at first fit.
These status fields never change which histories enter the comparison.

Measure changes from each anchor to the **next** reading of the same
history. Keep counts of complete original answers, strict successes,
strict gains and losses, native second locations and joint correct
answers with both locations. Report counts, denominators and the change
in answers per 1,000 updates. Present all matched histories with their
directions. Provide a provisional table at 122,880 containing the first
two forecast intervals per seed, then the full table at 147,456.
No ranking or subset selection from that interim reading.

Adjacent intervals and the two panels share a history. Do not infer
independent trial probabilities or population estimates. A rise followed by
improvement does not identify a mechanism. The test can show
whether a general rule about rising loss would have been right here.
The first observed change can only be located between measurements.
