# Can a 30M model learn which row to read?

## Registered screen

The primary comparison is D minus A on complete answers after two short practice rounds. Report the three seed differences separately. Compare D against G for alignment specificity. For loops compare F against I and H. Report retained and lost frozen answers across the other 20 skills alongside lookup. A lower spatial loss on its own cannot demonstrate a better answer. A plausible improvement must transfer beyond the training template and survive the negative control. No equivalence margin or promotion decision.

Use the [three sealed round-512 parents](dense512/sources.json) with their own AdamW states. Set the model rate to 0.0001375. Use FP32 throughout on the same RTX 3070. Update all 30,482,944 parameters. Each short round has 24 updates of 24 examples. Each practice table is presented with six different requests, unique initials and a training-only instruction suffix. Prespecify two rounds to screen immediate transfer and forgetting. This horizon cannot establish a ceiling. All arms get identical training IDs, sequence masks, order and step boundaries.

| Arm | Passes | Treatment |
| --- | ---: | --- |
| A | 1 | Token loss only |
| B | 1 | Also supervise head 1 on the two matching key positions |
| C | 1 | Also supervise head 2 on the first source value position |
| D | 1 | Both, equal weight |
| E | 1 | Learn a shared distribution over 56 distinct ordered head pairs |
| F | 2 | Key on pass one and value on pass two |
| G | 1 | Both on a different row, using a fixed cyclic derangement per table |
| H | 2 | Token loss only |
| I | 2 | Both on the final pass |

Number blocks and heads from zero. Observe block 4, with eight query heads sharing two KV heads. Use the final assistant role token immediately before the first answer character. Attention targets are derived exclusively from earlier characters. Mean token cross-entropy plus 0.10 times mean active target cross-entropy is the training objective. The key distribution is uniform on two positions. E uses 56 initially zero logits with AdamW at 0.05 and no decay. Its weights affect only the auxiliary loss. Both passes in F, H and I are differentiated. H and I isolate changed execution depth and the placement of the auxiliary gradient. This screen assigns no operator, operand or intermediate labels.

For assessment use the unchanged model with no positional labels, corrections, routing parameters or tools in its forward pass. The observer reads existing activations. For the intervention, zero one head immediately before its output projection, on every pass, keeping the other heads active. Evaluate 48 development tables with all six queries, the original 675 frozen items and eight fresh checks for each of 21 skills per round. The two training rounds and the initial state each have their own fresh panel. Previous successes are tracked on the frozen panel. Keep raw item IDs, weights and checkpoints private. No blind files are opened.

On each development table measure whole-answer success including the delimiter, correct first-character probability and advantage relative to asking the other five keys. Measure entropy, target cross-entropy, target mass, pairwise cross-entropy and Jensen–Shannon divergence in nats at the first answer decision. For causal evidence compare exact scores after muting heads 1, 2 and 7 separately. Treat tables as clusters, preserving the six related questions and paired seeds. Report hardware timing as shared with desktop graphics.
