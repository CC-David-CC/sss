# Does the reader use the value in the row it found?

This follow-up was designed after seeing a striking split in the [worked-example experiment](CONTEXT-CUES.md). On single questions with the instruction visible, the 7614 explicit reader ranked the right row first 1,140 times out of 1,152 at update 12,288. It returned only 97 exact answers including the stop token. Only 95 were on a correctly located row. It used just two different answer symbols. This observation motivated the experiment. It is exploratory evidence.

A row can get a high score for its key or its instruction. The score sums attention across **four** positions, then averages across heads in block four. The last position holds the answer token. Neither the row score nor attention on the last position establishes causal use. Test whether changing the input changes the answer, then intervene inside the reader and ask which responses change. All interventions run after training.

## Fixed readers and questions

Use the nine 30,451,712-parameter causal sequence readers frozen at 12,288 updates. For each seed in order 7612, 7613 and 7614, start with the [isolated reader](CONTEXT-DEPTH.md) as a positive comparison, then test local explicit and local latent. A local explicit reader always received the instruction during practice. A local latent reader practiced without the instruction on half the packs. Both trained on eight examples together with an attention penalty across example boundaries. Here all readers receive a single complete question, with the instruction present and no worked example.

Use the same development census, with 48 fresh tables and all 24 key and instruction combinations per table. Each key identifies one row under each of the two instructions. Those rows have distinct destinations and distinct answers. All trials share the census. Results within a table are dependent. There are three training seeds. There is no new training or blind evaluation.

## Change the input

1. **Original.** Replay the registered prediction. Require the number of locations, ties, emitted symbols, exact answers, stops, joint successes and distinct symbols to match. Check the mean location and answer probabilities to within 0.000002.
2. **Relevant change.** Take the two destinations reached by the query key under the two instructions. Exchange their answer labels wherever they occur. All four appearances must be updated. This leaves the graph fixed and preserves the permutation of the twelve answer labels. The correct answer becomes the other row's original answer.
3. **Unrelated change.** Exchange the labels of two other destinations chosen cyclically after the requested one, skipping both destinations in step 2. Both possible answers for the key stay the same.
4. **Reordering.** Use the original study's alternative row ordering on the same graph. The correct answer stays the same.

Independently reconstruct each graph's functions and answer. A changed answer alone is insufficient. Report how often the same question is answered correctly before and after each edit. Check both necessary change and appropriate stability. Keep label changes on the input separate from changes to internal activations.

## Change the read

Measure native attention on the key, relation, destination and payload at the true row. These measures include no renormalization. At the input to the fourth block's attention output projection, intervene **only** at the answer prompt. All other positions, residuals, learned parameters and later layers are unchanged by the intervention itself. The reader generates its answer greedily, receives its own answer token and predicts stop. Repeat the same intervention during both forwards.

- **Native and sham.** Run the untouched model and repeat it with hooks installed and the projection input copied exactly. Require identical answer logits, stop logits and pre-intervention row probabilities for every request on all four panels.
- **Full replacement.** In each head replace the answer-prompt read with that head's value vector at the last token of the correct row. Repeat with the last token of the other row for the same key, and with the instruction token of the correct row. All three use unit weight. This can perturb the scale of a read.
- **Matched weight.** Leave the rest of the attention sum intact. Subtract the original four contributions of the correct row. Put that head's original total weight on the correct payload vector, the other row's payload vector or the instruction vector of the correct row. When the original weight is small this is deliberately a small intervention.

Apply these six replacements on the original and relevant-change panels. The unrelated and reordered panels use only the native and sham runs. This gives 20 evaluations with two forwards per request. Neither the answer token nor the correct stop is supplied as the reader's generated response. A forced read uses privileged row information. Its performance is a diagnostic, never a free-running capability claim.

## Comparisons fixed before the interventions

Compare exact answers and stops under correct payload, wrong payload, instruction and native reads separately at each weight level. Report the number of jointly correct original and changed answers. Compare gains and losses, per-table wins, ties and losses, emitted symbol diversity, probability of the target, and its logit margins over the strongest alternative and the other row's answer. Positive margin favors the target. Also count how often the other row's answer is emitted with a stop. Stratify the measurements by the **original unmodified** location decision, even after an edit. Keep empty strata empty.

An increase under the correct vector alone is evidence of access through this intervention. A matching increase under the wrong vector would weaken that interpretation. If neither helps, this does not distinguish a poor internal representation, an ineffective intervention or failure later in the network. The value vector at a token is contextual and can already mix several records. Free responses to changed data and the isolated readers provide independent checks.

## Reproduce on local hardware

Use the [input checks](../../../../../sss/suites/ascii_school/reader_cue_values.py), [frozen probe](../../../../../sss_integration/reader_cue_values.py) and [CPU tests](../../../../../sss_integration/test_reader_cue_values.py). The tests use tiny CPU models, confirm the original panel, compare the unit-weight read to the existing block intervention, check every head on a uniform-attention example and verify that the model and random state are unchanged. They do not need the original model files.

```sh
OMP_NUM_THREADS=1 python -B -m unittest sss_integration.test_reader_cue_values
```

For a full reading, use the original 3070 runtime, one device and one reader at a time. Supply the matching private checkpoint and aggregate run receipt, and an unused output path in a separate directory. The probe checks the checkpoint hash, original design, complete trajectory, optimizer step, model identity and random state. There is no optimization. The file contains aggregate measurements only.

```sh
export OMP_NUM_THREADS=1 CUBLAS_WORKSPACE_CONFIG=:4096:8
python -Bu -m sss_integration.reader_cue_values "$CHECKPOINT" "$RECEIPT" "$OUTPUT" \
    --seed 7612 --cell grouped-single
```

For the other cells use `local-explicit` or `local-latent` and the matching seed. Keep all private weights and any generated input tables outside the repository.
