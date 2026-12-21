# Which blocks should repeat?

## Design before replay

Keep both patterns. The default remains full-stack recurrence. With the opt-in inner pattern, blocks 1–2 run once to encode the input. Their output anchors the loop through blocks 3–6. The first traversal starts with that anchor and subsequent traversals add it to the previous state. Blocks 7–8 then run once. In full mode the anchor is the original embedding and every traversal executes blocks 1–8. Both patterns embed once, use shared weights and read the output once. Truncation detaches the older state while retaining a path through the anchor and both outer pairs.

Compare the three sealed 30.48M dense models at round 512 in FP32. This measures changing execution on **fixed weights**. Do not train, promote or select the parents. First verify equality at one pass and reproduce the one- and two-pass scores from the attention screen. Compare two inner traversals with two full traversals at the same number of passes, then three inner with two full at the same 16 block applications. Primary outcome is paired change in whole answers on the frozen 675. Also compare three and four passes, with matched counts at 24 and 32. These are equal block counts, with different inputs and numbers of additions.

Report the same 168 fresh checks from the starting assessment and 288 key changes on 48 development tables separately. Count lost and gained answers on common IDs. Rotate the condition order across seeds. For latency, alternate the order over four decode runs per condition per seed. Each run uses the same fixed prompt, two warmups and 32 greedy tokens without a KV cache. Use the median per seed. Timing shares the device with desktop graphics. Preserve all earlier results as full-stack measurements. No blind cases.

## Measured replay

Three seeds, 4201 through 4203. Each model was trained with a single traversal. The following are sums of correct answers across those same three models. Each timing is the median of the three per-seed medians, measured on an RTX 3070. Frozen losses and gains are relative to the same seed at one pass.

| Blocks repeated | Passes | Block calls | Frozen /2,025 | Fresh /504 | Lookup /864 | Lost | Gained | Tokens/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 1 | 8 | 1,443 | 364 | 45 | 0 | 0 | 149.4 |
| Middle four | 1 | 8 | 1,443 | 364 | 45 | 0 | 0 | 149.1 |
| Middle four | 2 | 12 | 1,272 | 320 | 40 | 225 | 54 | 103.4 |
| All | 2 | 16 | 1,349 | 339 | 43 | 128 | 34 | 78.5 |
| Middle four | 3 | 16 | 936 | 236 | 8 | 559 | 52 | 78.4 |
| All | 3 | 24 | 1,266 | 316 | 36 | 219 | 42 | 52.0 |
| Middle four | 5 | 24 | 505 | 126 | 0 | 988 | 50 | 54.1 |
| All | 4 | 32 | 1,171 | 285 | 25 | 321 | 49 | 39.4 |
| Middle four | 4 | 20 | 686 | 175 | 0 | 806 | 49 | 62.1 |
| Middle four | 7 | 32 | 350 | 96 | 0 | 1,131 | 38 | 39.5 |

Repeating only the middle at two passes was about 32% faster and cost 77 answers compared with repeating the whole model twice. With equal block counts at 16, the rates were nearly identical and the middle-only variant lost 413 answers relative to full. **This measures the cost of changing execution after training.** The model never practiced either route or learned when to stop. Compare separately with [learning to continue](LEARNED-LOOPS.md).

[Aggregate measurements, skill counts, call order and checkpoint fingerprints](fixture-v1/loop-scope.json). Reproduce in an independent GPU allocation with verified 512-round copies, the pinned bank, an empty destination and an expiry in Unix seconds.

```sh
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m sss_integration.ascii_loop_compare \
  "$BANK" "$PARENTS" "$OUT/replay.json" --reserved-until "$EXPIRY" \
  --revision 9ebf179b5cec95a94bac9fb9d3713db802821b0e
```
