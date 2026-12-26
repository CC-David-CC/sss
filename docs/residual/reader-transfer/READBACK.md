# Can a reader use its own row decision?

Exploratory validation branch within [copy grounding](PORTS.md).
Locked after examining the first six endpoints. In two grounded packet
cells, reading the top row directly and forcing the correct row through
the model each succeeded on every additional-symbol confirmation group
at 2,304. Free generation solved none. This contrast motivates testing
whether a self-selected read works. No new confirmation probe here.
Do not use these failures to promote a reader to modular substitution.

## Frozen intervention

Use all 24 scheduled 2,304 endpoints, starting with the six available
from the first rotation. Keep them in their existing order. Verify
endpoint and model digest before use and model digest afterward. CPU
FP32, deterministic, batch 64, ten minutes and 3 MB per cell. Use the
same two-record validation groups on the base and extra alphabets
(192 and 48) with all seven views. No training, generated symbol
substitution or target input to either learned selection. Compare
whole generated answers including stop. Verify unpatched, oracle and
wrong against the original GPU measurements and flag numerical changes.
Report disagreements before claiming rescue.

First run the unaltered model. On each input take the mean over heads
of last-block attention for each record. A sequence model sums attention
within the record first. Normalize over the two records. Use the
following decisions for another complete pass over the same input.

* Native hard picks the larger weight. Native soft keeps the normalized
  weights. Helper hard uses the larger final row logit. Break ties by
  the first index. Report ties and direct extraction separately.
* Reverse each hard decision. Use an equal mixture as a further control.
  Score the same constant first row on every input. Fixed first-row
  success under order edits is a shortcut check.
* Oracle and wrong force the requested and opposite row. Only these
  two interventions use the known request-to-record mapping.

Inject the selected mixture of **learned value vectors** into the
answer prompt at all eight layers, using the same decision when
predicting stop. Both architectures use the same intervention.
The second pass adds work and changes ordinary token attention to a
payload-only read. It can also change what earlier blocks write to
the prompt. Success does not identify soft attention as the sole
cause or imply a faster implementation.

Primary contrast is native hard minus free strict groups on extra
symbols. Also compare hard minus soft, reversed, equal and first-row
reads, and helper versus its reverse. Require at least five percentage
points over free, at least 95% strict on both alphabets, no more than
5% strict on each reversed decision and wrong, successful copy and
oracle positives, and the original software controls in every seed
to motivate fresh replication. Keep all failures. Show both-correct
changes, nuisance invariance, flips, paired gained, lost and retained,
paired cost, per-seed effects and crossed sensitivity for the primary
contrast as in version 2. This reuses development data and will never
serve as a new independent test.
