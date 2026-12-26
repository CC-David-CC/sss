# Fresh 24-row answers after longer training

Separate follow-up, locked after interim validation through 6,144.
Repeated practice with teaching on packet seed 7311 rose from 0 to
47 strict groups out of 48 while fit rose. Both new-practice runs
(sequence 7312, packet 7313) stayed at zero. These are unmatched.
This motivates testing generalization on the same fixed schedules
and matched seeds. Preserve the original validation-only report.

At 12,288, assess the 24 frozen main endpoints specified in
[the protocol](PROTOCOL.md). Check model and checkpoint fingerprints,
restart receipts, cursor, and practice identity. Use the original
24-record generator with a separate 96-family panel. Reconstruct the
768 reserved families by replaying the first 6,144 practice families
and validation in the exact order of the replication. Exclude every
24-family block used by its [assessment](../replication/PROTOCOL.md)
and take the first four unused complete blocks. The 128-block practice
generator excludes the entire reserved pool including its edited graph
topologies before extending practice. Require the pinned full practice
digest, independent replay and all split checks. No optimization on
this panel. No effect on earlier stopping points or selection of rows.

Primary outcome is strict free generation through stop, across all eight
variants. Pair repeat minus new for taught packet readers. Require
a mean difference of at least five percentage points, positive in all
three seeds and a positive lower limit in the paired 95% interval.
Use 2,000 crossed seed and family bootstrap draws with seed 7311.
Report every seed, the matched ordinary contrast, the off arms, the
interaction and all failed controls including the original copy checks.
Only the primary contrast is confirmatory. Apply the behavioral gates
of the [replication](../replication/PROTOCOL.md), including key and
relation pairs, to any ranking. A floor on one side precludes ranking.
Report task success separately from the difference. Reliable success
requires at least 90% strict in every seed, all positive controls,
and at least five points over each negative.

Measure pass-wise effects, answers on meaningful and nuisance edits,
forced correct versus wrong evidence, format and diversity. Keep neural
use separate from direct extraction. A fixed endpoint confirms neither
the timing of acquisition nor sustained generalization after fit.
If the candidate succeeds, predeclare a new panel for subsequent tests.
If it fails, test practice-specific dependence, initialization, and
supervision changes independently while preserving these results.

## Reproduction

Use the [original environment](../README.md). First run the following
checks once per source bundle on CPU. The generator replay must produce
`6ef2c455201889f6df60d616f7674b8461b8f2a16242cf3e839b362bf25010e6`.
The new panel fingerprint is
`985c9037d7c84064d54247e16e05ad36ceef34d9563157b69cab4b242981e1c3`.

```sh
python -B -m unittest sss_integration.test_structured_confirmation
python -B -c 'from sss_integration.structured_confirmation import replay, fresh, fingerprint; print(replay(), fingerprint(fresh()[0]))'
```

For each eligible model set RUN to the original completed directory
and OUT to a fresh private output file. Select the same device as the
training run and repeat for each matched design.

```sh
python -Bu -m sss_integration.structured_confirmation "$RUN" "$OUT" \
    --device cuda --seed 7311 --cell packet_on --mode repeat
```
