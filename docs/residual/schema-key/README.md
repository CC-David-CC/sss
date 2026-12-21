# Enforcing a declared argument name during decoding

Precision correction. The historical CPU tool replays using Model.forward rounded input embeddings and rotary sine and cosine values to BF16 in evaluation. Setting eval_dtype alone did not override that path. The dense projections used FP32. All original counts are retained. See the round 2002 precision audit below.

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

## Fixed JSON opening replay

After an emitted CALL and an exact single-tool declaration, the opening policy supplies the fixed JSON prefix through the opening quote of the argument value. It leaves the actual value, closing syntax, subsequent calls and prose to the model. The replay uses the same sequential first-error test as the key policy.

| Seed 4201 round | Skill | Official | CPU mixed precision | Key only | Fixed opening |
|---|---|---:|---:|---:|---:|
| 1613 | Weather | 23 | 23 | 23 | 23 |
| 1613 | Paired tools | 0 | 0 | 0 | 0 |
| 1613 | Box reading | 31 | 32 | 32 | 32 |
| 1669 | Weather | 0 | 0 | 0 | 21 |
| 1669 | Paired tools | 31 | 31 | 31 | 31 |
| 1669 | Box reading | 31 | 31 | 31 | 31 |

Each row covers 32 transcripts. At round 1669 the first Weather error in every transcript was at supervised byte 10 of the first span, predicting a instead of n in the JSON field arguments. The model had already emitted CALL. The first mismatch at round 1613 in paired calls was much later, byte 83. None of those transcripts recovered. CPU replay differed from the official box score by one at round 1613. These are selected incidents, with no changes to training, production tools or official scores.

Reproduce with python -m tools.residual.replay_drop BANK EVENT_DIR ARCHIVE_DIR MANIFEST_SHA CHECKPOINT_SHA using verified event captures and their next archive.

## Closing the declared call

A separate diagnostic supplies both the opening and the fixed remainder of a single declared call after the model emits a complete JSON string argument. The model chooses CALL, the argument contents and the closing quote. The policy supplies the required tool name and namespace where applicable, closing braces and END_CALL. It leaves further actions and text to the model. This assumes the exact SSS declaration and canonical field order.

Seed 4201 round 1748 Weather scored 0/32 officially and on raw CPU replay. The key and opening rules both scored zero. Adding the fixed remainder recovered **11/32** complete transcripts. All first errors predicted ASCII a instead of e between positions 62 and 70 of span one. The other 21 transcripts still failed under the combined policy. Paired tools and box reading each scored 32/32 in all modes. This case was selected for failure and cannot estimate typical improvement. No live calls, model changes or grade adjustments.

Event checkpoint SHA-256 `ac798fc364d7db215d4bac3e93b6c02a6dc782c06c89209e7c4de15d7a38b5bd`. Use the round 1792 archive for the same seed with the replay command above. Run `python -BS -m unittest sss_tests.test_schema_key` for boundary checks.

## Round 1833 paired-tool collapse

The next captured incident used the existing rules without adjustment. CPU mixed precision exact matched the official scores in all three skills for seed 4201.

| Skill | Official | Key only | Opening | Full envelope |
|---|---:|---:|---:|---:|
| Weather | 1 | 1 | 31 | 31 |
| Paired tools | 0 | 0 | 0 | 32 |
| Box reading | 30 | 30 | 30 | 30 |
| Total /96 | 31 | 31 | 61 | 93 |

All 31 Weather misses first diverged at byte 21 in the first supervised span. In paired calls 31 missed a quote at byte 46 and one missed a quote at byte 30. The fixed envelope recovered all 32. The remaining two box failures began in the second span. The combined rule still required the model to emit the calls and supply their values. These are conditional replay results from a failure-selected checkpoint. They cannot establish a typical 62-answer gain or improved training speed.

Use the seed 4201 round 1856 archive manifest `0c5833a124142f466fa62b523da4aa684cb8b23ee728d340b15aa2567c0ef579` and event checkpoint `aa56c1bda10793523aa68b731618752c2f9250d11dda40cb9df8c53a05e5dc30`.

## Scheduled envelope checks

Use round 1792 as a retrospective reference and round 1856 as the next scheduled repeat. Both include every frozen Weather, paired-tool and box transcript across all three seeds, with no selection by task score. Keep the policy unchanged. Each checkpoint repeats the same 96 questions per seed. Report per-seed effects and separate official GPU results from mixed precision CPU differences. This is a protocol diagnostic, separate from training speed and fresh generalization.

| Round | Official | CPU | Key | Opening | Envelope | CPU gains by seed |
|---|---:|---:|---:|---:|---:|---|
| [1792](panel1792.csv) | 276 | 276 | 276 | 276 | 280 | 0, 3, 1 |
| [1856](panel1856.csv) | 273 | 273 | 273 | 273 | 273 | 0, 0, 0 |

At 1792 all four recoveries came from the closing fields. Seed 4202 recovered three paired calls and 4203 recovered one box transcript. No Weather grades changed.

```sh
python -B -m tools.residual.tool_drops "$BANK" "$ARCHIVE_ROOT" docs/residual/dense1792 1792 > replay.json
python -BS -m tools.residual.schema_panel replay.json docs/residual/dense1792/skills.csv 1792
```

At 1856 all 15 errors persisted under every policy. The two scheduled checkpoints together show four recoveries in 576 repeated transcript assessments, versus 62 in the single selected failure at 1833. The two scheduled checkpoints alone cannot estimate how frequently the model enters a failure state between checkpoints. Across both checks all 18 CPU scores matched their official counterparts. Reproduce the second check by substituting 1856 for 1792 in both commands.

## Round 1890 selected failure

Seed 4201 scored 0/32 paired tools. Each transcript had exactly one supervised error, a premature quote in place of e at byte 68 of the first span. The original key-only rule recovered all 32, as did both broader policies. Weather stayed at 31/32 and box reading at 32/32. CPU raw matched the official scores. Counting the 32 failures as independent evidence for the rule would overstate the result because they share a single output pattern.

Event checkpoint `7a6c91c656db11680293c670646df3de831da9af7b3f4669a67f8c5b1c1b0809`, round 1920 seed 4201 archive manifest `44c7abe9ded89472222ce3755873398471afec8e23b77dcc14f130ff3a398398`.

## Round 1943 selected Weather failure

For seed 4201 all 32 Weather transcripts initially missed a quote in the first span. In 22 cases the first error occurred at byte 47–50 and in ten cases at byte 67–68. Key and opening constraints each recovered zero. The envelope recovered 28/32. Both paired calls and box reading remained 32/32. The unconstrained CPU scores matched the official counts. This checkpoint was selected because of a collapse. Its recovery rate cannot be extrapolated to scheduled checkpoints.

Event checkpoint `376faf4b8388d2f93381dad20cf2a45a44d55b1995d3761e8c8a4c455b94e906`, round 1984 seed 4201 archive manifest `10bd4449c7cd2fc97dded71df5b6bab5df9ed77b37a4ae564773a009772dbfb8`.

## Round 2002 selected joint failure

Seed 4202, selected for a collapse. CPU teacher-forced replay matched the official zero hits for both Weather and paired tools. In 31 Weather items and every paired item the first disagreement was a quote versus ASCII s. Key-only and opening policies recovered zero. Enforcing the envelope recovered 30/32 Weather and 32/32 paired items. The box task scored 8/32 on CPU versus 9/32 officially, so the CPU rescue of 24 box items cannot be attributed to the official run. These repeated formatting errors share a pattern. The diagnostic changes neither official scores nor promotion eligibility. No tools executed.

Event checkpoint `67d585895665cbb5f191bb4d9561ce926bb05fd9d63c48f3bc728184e0c0744b`, round 2048 seed 4202 archive manifest `aa2a7147d72f18dfd9e50c13049aae39a82b89715a441cb81b2c0c9f43e6fa4d`.

## Round 2050 selected continuation failure

Seed 4201, teacher-forced CPU replay. All 32 paired calls missed exactly one supervised token, position 49 of span one. The target was CALL and the prediction was END_TURN. All three formatting interventions recovered zero. Weather and box stayed 32/32. All raw counts agreed with the official evaluation. The remaining tokens match given the correct prefix, which cannot establish successful autonomous continuation. These 32 misses share one decision and do not represent 32 independent failure mechanisms.

Next contrast for a training fork — keep examples and token budget matched, compare ordinary supervision with extra weight on continuation boundaries, and check both premature stopping on paired calls and extra calls on single-call items. Never provide the expected number of calls to the decoder. Evaluate both fresh generalization and the rate of newly stable items.

Event checkpoint `9bc7ae0e475243c7687b19e6d07a1e4678e1566948230b3649265717f4b80189`, round 2112 seed 4201 archive manifest `9a89d9b48ee87d4a03ce6d07a0c6ec5c320768201a41343d2d02c09aa0aece95`.

## Does the instruction control the second call?

Seed 4201, CPU mixed precision, same 32 frozen pairs across checkpoints. Given the correct first call through END_CALL, score the next unrestricted token. The original requests two boxes. Two diagnostic instructions use the same labels and differ only by one equal-length word, as in `Read box A0 and B1.` versus `Read box A0 not B1.`. Expected actions are CALL and END_TURN respectively. The input ends before the choice. No tools execute.

| Round | Original continue /32 | Short and continue /32 | Short not stop /32 | Both short choices correct /32 | Mean CALL minus END_TURN logits, original / and / not |
|---|---:|---:|---:|---:|---|
| 2048 | 32 | 0 | 32 | 0 | +10.88 / −14.06 / −14.31 |
| 2050 | 0 | 0 | 32 | 0 | −2.51 / −15.25 / −15.29 |
| 2112 | 32 | 0 | 32 | 0 | +16.72 / −2.32 / −2.03 |

The original decision recovered. Neither short instruction elicited a second call at any tested checkpoint. Always stopping gets half the individual short decisions correct and zero pairs correct. The short templates change length, singular wording and the answer instruction compared with the original. The test cannot isolate which of those cues drives the difference. One selected seed and repeated labels limit generalization. Preserve these probes for evaluation only. A training comparison should vary phrasing and call count independently on separate practice examples.

Run `python -B -m tools.residual.call_choice BANK SLOT SHA256` per checkpoint with the pinned SSS bank. The ordered slot digests are

- 2048 `a593a8cd8f69a2b748def1653700d336204b2be7a1de4bbc8c3e27a4545d2041`
- 2050 `9bc7ae0e475243c7687b19e6d07a1e4678e1566948230b3649265717f4b80189`
- 2112 `e03a389b35a42d125e970b071253148c54352af07e13f045796f1ee6b0f9de49`

## Round 2002 precision audit

[First-error counts](precision2002.csv) use span / position / target ID / predicted ID. Reproduce with `python -B -m tools.residual.replay_precision BANK ARCHIVE_ROOT` using the two sealed directories for seed 4202 and the hashes above. The runner checks actual embedding and rotary dtypes entering the first block and verifies FP32 logits exactly against a one-pass training-mode forward with gradients disabled.

Both CPU modes returned identical first-error histograms. A quote (34) became s (115) on 31/32 Weather, 32/32 paired and 24/32 box examples. Box stayed 8/32 in both modes versus the official 9/32. The input rounding difference alone therefore fails to explain this disagreement. This selected earlier event does not establish the cause of the later eight joint failures. No blind items, tool executions or score changes.
