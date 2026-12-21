# Does lookup follow the requested key?

At round 1472 the model gave the same first character to six different queries on **117 of 144 table and seed combinations**. Each table has six distinct target initials. At round 512 this happened on 114 of 144. These are repeated observations on 48 synthetic development tables, without tool declarations, across three seeds.

| Change | Expected target | Correct at 512 /864 | Correct at 1472 /864 | Same prediction as original at 1472 /864 |
|---|---|---:|---:|---:|
| Original | Original | 84 | 93 | 864 |
| Move keys only | Changed | 82 | 90 | 616 |
| Move values only | Changed | 84 | 64 | 84 |
| Move entire rows | Unchanged | 76 | 71 | 100 |

Moving means rotating by three of six positions with the requested key held fixed. An ideal lookup would change its prediction on every key-only and value-only intervention and preserve it on every whole-row intervention. Even selecting a fixed displayed row guarantees 144 correct initials across the complete original panel. The model fell below that reference. Its original predictions included 309 characters outside the candidate initials at round 1472.

Among 555 original predictions matching some row initial, 428 kept the same initial after moving keys only. Moving the complete rows preserved that initial in just 89 cases, and followed the original physical position in 33. This rejects a simple always-pick-one-row explanation. The result supports investigating how to teach the association between query and value. It cannot identify a unique internal mechanism.

[Round 512](512.csv) · [Round 1472](1472.csv) · [Intervention code](../../../tools/residual/binding.py)

Run `python -B -m tools.residual.binding ARCHIVE 1472` and repeat with 512. The runner verifies weights and candidate identity against the dense report, reconstructs each intervention with SSS and rechecks all queries with the independent table oracle. CPU FP32 prediction receives only the prompt. Scores cover the first character. Full-answer scores on rotating fresh panels use a different denominator. No changes to training or official scores.
