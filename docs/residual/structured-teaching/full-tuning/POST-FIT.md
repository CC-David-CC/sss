# Measuring transfer after high practice accuracy

This exploratory extension was specified after we observed the original
[pilot](README.md), before evaluating any steps past 12,288. Both main
methods reached at least 95% practice accuracy by then. Continuing with
teaching first met that threshold at the final reading. We need time
after high practice fit to measure a lag.

Continue the original taught packet model and its full fine-tuning
counterpart. Keep seed 7310, schedule, 30,451,712 parameters, AdamW,
768 repeated examples and all 48 development families. Rebuild each
trajectory deterministically. Verify all 12 earlier model digests,
losses, fit counts, location scores, answers, edit counts and forced-row
results before taking any step past 12,288. Reject any mismatch.

Train each to exactly **49,152 updates**, or 512 epochs. Measure at
15,360, 18,432, 21,504, 24,576, 30,720, 36,864, 43,008 and 49,152.
Keep both original stopping budgets in the historical record. Preserve
the same [criteria and controls](PROTOCOL.md), including the independent
solver, learned copy checks, masked and permuted evidence, constant and
changing-wrong responses. Keep tracking every measured regression.
Neither loss nor accuracy shortens the schedule. For a capacity or
runtime interruption, record the incomplete reading and replay. Report
time and memory separately.

Primary comparison is the paired difference in groups that pass at both
43,008 and 49,152. Also report the first observed and first confirmed
50% strict crossing and whether it follows high practice fit with low
validation accuracy. Require at least 24 of 48 complete groups at two
successive measurements and a gain of at least five percentage points
over blind and permuted strict controls. An isolated spike is insufficient.
The auxiliary locator can succeed while the natural answer fails.
No independent test split enters this development run. A delayed rise
would be a candidate for replication on untouched families and seeds.

Run in the [same environment](../README.md) with fresh private output
paths and the released pilot aggregate available.

```sh
python -Bu -m sss_integration.structured_delayed "$OUT/continue.jsonl" continue --device cuda --post-fit
python -Bu -m sss_integration.structured_delayed "$OUT/full_ft.jsonl" full_ft --device cuda --post-fit
```
