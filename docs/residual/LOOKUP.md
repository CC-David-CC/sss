# Does changing the requested key change the right answer?

[Aggregate evidence](fixture-v1/same-table.json) · [Scorer](../../sss_integration/ascii_same_table.py) · [Paired analysis](../../sss/suites/ascii_school/lookup_replay.py) · [Longer training](DENSE512.md)

**The models became better at predicting initials without reliably using the requested key.** Across five snapshots, two schema conditions, 48 tables and six questions per table, there were zero exact six-character answers in 2,880 checks. These repeated observations share tables and models.

| Matched seeds 4201 and 4202 | Round | Constant / 96 | Pairs changed / 1,440 | Correct initials / 576 | Whole answers / 576 |
|---|---:|---:|---:|---:|---:|
| No schema | 32 | 75 | 157 | 10 | 0 |
| No schema | 128 | 80 | 102 | 54 | 0 |
| Schema shown | 32 | 89 | 47 | 17 | 0 |
| Schema shown | 128 | 89 | 45 | 57 | 0 |

The average probability of the correct initial rose by 3.88 percentage points without the schema and 3.74 with it. But an initial can become more probable even when it belongs to a different key. Subtract the probability assigned to the same initial on the other five queries and the improvement nearly vanishes. The change in that advantage was −0.003 percentage points without the schema (95% table interval −0.066 to +0.060), and +0.009 with it (−0.016 to +0.034). Neither interval resolves a direction. This pattern is consistent with better prediction of the character set and weak binding between a key and its value.

Seed 4203 at round 128 also scored zero exact. Its initial prediction stayed fixed on 38/48 tables without a schema and 46/48 with it. It is excluded from all paired effects because there is no sealed round-32 model for this seed. Across all three seeds the round-128 count is 253/288 constant. This is a separate cohort from the 255/288 historical observation.

Next test single-character values at the same positions and move each key and value together to another row. This separates first-character binding, row preference and multi-character copying. Retain the longer control because the [512-round results](DENSE512.md) show later gains elsewhere.

## Protocol

Select the sealed adaptive 30.48M dense models from rounds 32 and 128. Both exist for seeds 4201 and 4202. Only the later checkpoint was available for 4203. Check the parent digest, reconstructed candidate, step counter and round. Run the same 48 generated development tables for each model with and without a tool schema. Each table contains six distinct keys and six values of length six with distinct initial characters. Each request selects a different row. The tool condition supplies a description only. The answer is text, and no application runs.

Parse the key and value independently, splitting on only the first equals sign in a row because an answer can itself contain that character. Check the first prediction using the prefix alone against the shifted causal prediction with the complete transcript. Require equal argmax and matching logits within absolute and relative tolerances of 0.0001. Score a whole answer only when every supervised token including the terminator matches. Inference uses one FP32 CPU pass through the trained model. It does not update any weights.

For each fixed table, count the number of distinct initial predictions, whether all six remain identical and how many of the 15 unordered key pairs produce different predictions. Record correct initials, complete answers, all-six successes and correct-initial probability. The probability advantage subtracts the mean probability for that same target initial when asking for each of the other five keys. A positive value favors the requested key. A response change can still be wrong.

Each paired effect is round 128 minus round 32. Average the two matched seeds within each table, then resample whole tables with replacement 4,000 times using seed 524128. The reported percentile interval is conditional on these two seeds and this generator. A zero-width interval after zero successes cannot establish a true zero success probability. No blind templates or evaluation answers entered training.

The [round-96 archive](../benchmarks/lookup96/README.md) compared different training interventions and used a different numerical backend. The 255/288 observation there remains a distinct historical result. This replay tests the same question on other checkpoints.

## Reproduction

Use a private directory with the five named subdirectories listed in the PINS mapping, each containing a read-only, independent `parent.pt` and `parent.sha256`. The output directory must be new. On an allocated single CPU with PyTorch 2.10 CPU and at least 6 GiB available, run the following command.

```sh
python -m sss_integration.ascii_same_table "$PARENTS" "$OUTPUT"
```

The original measurement used revision cd96020. Apply the standalone aggregate and review functions to the five private JSON files. Later revisions call the same aggregation after the final checkpoint. The explorer offers both the checkpoint summaries and the paired changes under **Fast screens → Lookup keys**.
