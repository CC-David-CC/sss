# Which blocks should repeat?

## Design before replay

Keep both patterns. The default remains full-stack recurrence. With the opt-in inner pattern, blocks 1–2 run once to encode the input. Their output anchors the loop through blocks 3–6. The first traversal starts with that anchor and subsequent traversals add it to the previous state. Blocks 7–8 then run once. In full mode the anchor is the original embedding and every traversal executes blocks 1–8. Both patterns embed once, use shared weights and read the output once. Truncation detaches the older state while retaining a path through the anchor and both outer pairs.

Compare the three sealed 30.48M dense models at round 512 in FP32. This measures changing execution on **fixed weights**. Do not train, promote or select the parents. First verify equality at one pass and reproduce the one- and two-pass scores from the attention screen. Compare two inner traversals with two full traversals at the same number of passes, then three inner with two full at the same 16 block applications. Primary outcome is paired change in whole answers on the frozen 675. Also compare three and four passes, with matched counts at 24 and 32. These are equal block counts, with different inputs and numbers of additions.

Report the same 168 fresh checks from the starting assessment and 288 key changes on 48 development tables separately. Count lost and gained answers on common IDs. Rotate the condition order across seeds. For latency, alternate the order over four decode runs per condition per seed. Each run uses the same fixed prompt, two warmups and 32 greedy tokens without a KV cache. Use the median per seed. Timing shares the device with desktop graphics. Preserve all earlier results as full-stack measurements. No blind cases.
