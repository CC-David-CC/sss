# Enforcing a declared argument name during decoding

A paired-tool failure at [round 1355](../dense1408/README.md) motivated a narrow rule. Apply it only when the supplied declaration is exactly the single SSS read_box or Weather tool, the model already chose CALL and emitted the JSON opening through the first argument's opening quote. Restrict the next characters to the declared name, label or city. Leave values, call counts, task decisions, tool names and all other outputs to the model.

The [rule](../../../tools/residual/schema_key.py) takes the preceding prefix and unconstrained next choice. The scorer uses causal argmax on the fixture transcript, comparing tokens in order and stopping at the first disagreement. It never credits a later repair after a wrong prefix. Results are exact-match diagnostics conditional on the SSS fixture environment. No tool executes. The official frozen grade remains unchanged.

## Selected incidents

| Seed | Round | Skill | Raw /32 | With rule /32 |
|---|---:|---|---:|---:|
| 4202 | 1336 | Weather | 0 | 0 |
| 4202 | 1336 | Paired tools | 32 | 32 |
| 4202 | 1336 | Box reading | 32 | 32 |
| 4202 | 1355 | Weather | 14 | 14 |
| 4202 | 1355 | Paired tools | 0 | 32 |
| 4202 | 1355 | Box reading | 8 | 32 |

The 56 recovered items shared a premature closing quote in the key. The [round 1336 Weather incident](../dense1344/README.md) involved the city value, outside the rule. Selecting failures inflates the apparent benefit.

## Scheduled checkpoints

At [round 1408](../dense1408/skills.csv), seeds 4201, 4202 and 4203 scored 93, 96 and 93 out of 96 under both policies. No items changed grade. These repeated questions do not estimate average gains across training.

Run the replay commands in each linked incident report with this revision. For each skill, constrained exact equals unchanged plus rescued. For scheduled checkpoints, use `python -m tools.residual.tool_drops BANK ARCHIVE docs/residual/dense1408 1408`. The diagnostic covers the ASCII School serialization only and does not measure deployed decoding latency.

## Additional seed with the rule unchanged

Seed 4201 at round 1452 failed all 32 paired calls. The first disagreement in each was at position 67 of span one, with d instead of b in the second argument key. The same rule recovered 31/32. One case had a second error. Box reading and Weather remained at 31/32 each. This checkpoint was selected for failure and shares the frozen bank with the original experiment.

Use `python -m tools.residual.replay_drop BANK CAPTURE ARCHIVE MANIFEST_SHA CHECKPOINT_SHA` with seed 4201 round 1472 archive manifest `85bf763a1781797abc181dc93cd02a60566c4a6c6bf11afd53c948c4ce1e708c` and round 1452 checkpoint `03ff3224a1a83a24e7cbbdd08ce787d4fa3c146c91539d419a1c01d0b306ac0d`.
