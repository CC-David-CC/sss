# Can the controller choose B then A if we point to each instruction?

**At 12,288 updates all three controllers chose both operations and all six other action fields correctly for every starting key when we pointed to the two instructions in order. Left to choose where to look, all three still produced A then B.** A controller can make the correct choices with help while failing every unaided trial.

One controller changed late. With both positions supplied, 7614 improved from **4/12 to 12/12** while the unaided score stayed at zero. It had already learned enough to issue B first for all twelve keys under this intervention. Eight second choices were still B at the earlier reading. All eight changed to A.

![All six position settings on all three controllers at two checkpoints](positions.svg)

## What changed in the computation?

The two instruction slots each hold an operation embedding and its position. The [controller](../../../../sss_integration/learned/controller.py) usually computes two weights, one per slot. At a guided step we replaced those weights with 1 on the requested slot and 0 on the other. The same network then decided which table and relation to request, where to get the key and whether to ask for the final answer. We recomputed its recurrent state at each step. No weights were trained or changed.

The controller sees a starting key and two instructions. It never sees the table or the returned symbol. For this diagnostic the second decision assumes a usable symbol came back. Every first decision was eligible to make a second request. These are conditional choices, **without running the reader**. The [unassisted reader study](../E2-ONLINE/FINDINGS.md) measures what happened when the system actually executed the calls.

## A one-step correction leaves a different error

Each row below applies to every seed and reading unless stated. A complete pair requires all eight fields to be correct on that same starting key. The practiced orders were AA, AB and BB. BA was omitted from practice. The labels read from left to right.

| Attention setting | Operations issued for BA | Complete BA /12 | Complete practiced /36 |
| --- | --- | ---: | ---: |
| Learned | AB | 0 | 36 |
| First slot at the first step | BB | 0 | 36 |
| Second slot at the second step | AA | 0 | 36 |
| Both slots in order | BA | 12 | 36 |
| Both, reader 7614 at 9,216 only | 4 BA and 8 BB | 4 | 36 |
| Reverse | AB | 0 | 24 |
| Equal weights | AB | 0 | 36 |

All table, key-source and stop decisions remained correct. Only relation choices changed. Reverse pointing broke all twelve AB pairs while leaving AA and BB correct. With equal weights, the two mixed instructions produce the same context. Both elicited the practiced AB pair. This control shows that perfect performance on the practiced orders is compatible with an order-insensitive computation.

We also changed one instruction at a time while holding the key and the other instruction fixed. The score requires the relevant decision to be right on **both** sides of each change. Each column covers 24 matched pairs per controller and reading.

| Setting | First instruction /24 | Second instruction /24 |
| --- | ---: | ---: |
| Learned | 12 | 12 |
| First only | 24 | 12 |
| Second only | 12 | 24 |
| Both | 24 | 24 |
| Both, reader 7614 at 9,216 only | 24 | 16 |
| Reverse | 0 | 0 |
| Equal | 12 | 12 |

## Why the later reading matters

The first two percentages show how much attention went to the requested slot for BA in normal operation. The last three columns compare the score for A with the score for B on the second decision. Positive favors the correct choice A. Means and minima are across all twelve starting keys. These are raw logit differences, without probability calibration.

| Reader | Updates | First slot at step 1 | Second slot at step 2 | Learned mean | Guided mean | Guided minimum |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7612 | 9,216 | 11.32% | 0.053% | −13.1 | +9.702 | +9.263 |
| 7612 | 12,288 | 10.47% | 0.053% | −14.6 | +11.293 | +10.866 |
| 7613 | 9,216 | 12.99% | <0.002% | −13.2 | +3.828 | +3.583 |
| 7613 | 12,288 | 12.13% | <0.002% | −14.7 | +4.750 | +4.502 |
| 7614 | 9,216 | 10.27% | 0.014% | −12.8 | −0.036 | −0.227 |
| 7614 | 12,288 | 9.61% | 0.015% | −14.3 | +0.445 | +0.249 |

At the later reading the weakest correct second choice on guided 7614 cleared zero by only 0.249. The same controller favored the wrong second operation **more strongly** under learned attention. A rising guided score and a worsening native margin can coexist. These two readings cannot tell us exactly when the guided behavior emerged, how long it persists or whether unaided transfer will follow.

## Scope and controls

This [plan](PLAN.md) was frozen after the [action substitution](../E2-POLICIES/FINDINGS.md) was known and before these interventions. It covers three separately trained 24,648-parameter controllers paired with frozen 30,451,712-parameter readers. There are twelve distinct starting keys per order per controller. Reusing those keys over 48 tables does not provide 576 independent controller inputs. The counts exhaust the specified conditional inputs. The two checkpoints share training history. Only three seeds are represented.

The native computation had to agree with the original implementation and with a swap of the complete memory entries and their addresses. Equal weighting had to make AB and BA identical in logit space. There were no action ties. Pointing changes what the model receives and may create a context it never saw during training. The first intervention also changes the state used for the second. The improvement under this intervention supports a contribution from instruction selection. It cannot by itself establish a unique cause, success with actual reader errors or the ability to learn and retain independent control.

## Reproduce

[Aggregate measurements](policy.json) include every mode, order and reading. The [public checks](../../../../sss_tests/test_composition_position_report.py) need only the Python standard library. Use a new output file.

```sh
python3 -BS -m unittest sss_tests.test_composition_position_report
python3 -BS -m tools.residual.learned.position_report "$OUT/positions.svg"
```

The [intervention](../../../../sss_integration/learned/position.py) and [checkpoint reader](../../../../sss_integration/learned/position_run.py) require the local PyTorch integration environment. The first command uses synthetic weights. For the second, pass the six exact binary controller files at 9,216 and 12,288 updates in any order. It checks file and model identities against the published [E2 records](../E2-POLICIES/scores.json) before scoring. No model files or per-key traces are included.

```sh
python3 -B -m unittest sss_integration.learned.test_position sss_integration.learned.test_position_run
python3 -B -m sss_integration.learned.position_run "$A9" "$A12" "$B9" "$B12" "$C9" "$C12" --out "$OUT/policy.json"
```

[Study index](../README.md) · [Online outcomes](../E2-ONLINE/FINDINGS.md) · [Comparison plan](../PLAN.md)
