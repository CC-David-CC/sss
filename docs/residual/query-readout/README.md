# Can a separate reader identify the requested key?

At the third block of the round-1536 model, a reader given a single prompt state selected the correct two-character key **324/864** times. Subtracting the mean state across six queries of the same table raised that to **862/864**. The second procedure has extra context. Neither measurement is the model's own lookup accuracy.

| Round | Layer | Key with one prompt | Key with six-query centering |
|---|---:|---:|---:|
| 512 | 3 | 289/864 | 857/864 |
| 1536 | 3 | 324/864 | 862/864 |

At round 1536 the single-query counts were 110, 103 and 111 out of 288 for seeds 4201–4203. The six-query counts were 287, 288 and 287. By contrast the single-query reader predicting the **row position directly** scored 17.25% at layer three. The direct value-initial reader scored 16.90%. A uniform pick among six scores 16.67% in expectation.

## Round 1536 by block

| Block | Single key % | Centered key % | Single row % | Single value initial % |
|---|---:|---:|---:|---:|
| 1 | 25.00 | 96.64 | 16.55 | 16.72 |
| 2 | 33.33 | 99.65 | 17.13 | 17.01 |
| 3 | 37.50 | 99.77 | 17.25 | 16.90 |
| 4 | 36.81 | 99.65 | 16.90 | 17.13 |
| 5 | 30.79 | 99.31 | 15.97 | 16.38 |
| 6 | 29.75 | 99.19 | 17.13 | 16.78 |
| 7 | 26.85 | 99.31 | 16.78 | 16.20 |
| 8 | 24.31 | 96.88 | 17.01 | 16.67 |

## Interpretation and reproduction

These descriptive comparisons use the same 48 six-row development tables on three seeds. Layer three was highlighted after examining the results. For each frozen model and layer, capture the last prompt state before the answer. Four folds hold out entire tables by index modulo four. Fit separate ridge regressions on 36 tables per fold with a penalty of one tenth the training Gram matrix's mean diagonal. Single mode subtracts the training-fold mean from every state. Centered mode subtracts each table's own six-query mean at fit and test time. Changing that preprocessing also changes the penalty scale.

Each reader ranks six candidates from the table, with fractional credit for ties. Joint key ranking adds letter and digit scores for each candidate key. Duplicate digits limit digit-only credit to 227/288 even with perfect digit identification. The row reader receives no candidate key mapping. There is no training on the frozen suite or blind examples and no model update. Information visible after centering may be hard to use during one ordinary query. A linear probe cannot prove causal use or absence of information. Next test a fixed neutral query as a second pass to isolate shared table effects without enumerating the six real queries.

Run `python -B -m tools.residual.query_readout ARCHIVE 1536` with or without `--single`. Repeat for 512. CPU FP32, frozen checkpoint digests and model identities verified. The CSV files include fractional hits on each fold.

[Single 512](single512.csv) · [Single 1536](single1536.csv) · [Centered 512](512.csv) · [Centered 1536](1536.csv) · [Model behavior](../binding/README.md)

## One masked reference per table

Replace only the two requested key characters with ?? and subtract the resulting last-prompt state at the same layer from the original. Fit and apply the reader as in single mode, including centering differences by their training-fold mean. The masked reference can be reused across requests for an identical table. It adds one forward pass on a cache miss. No inference speedup was measured.

| Layer three | Single | Masked reference | Six-query centering |
|---|---:|---:|---:|
| Round 512 | 289/864 | 849/864 | 857/864 |
| Round 1536 | 324/864 | 848/864 | 862/864 |

At round 1536 the masked key reader scored 284, 286 and 278 of 288 per seed. Direct row and value-initial readers each scored 142/864. The key reader has access to the six candidate keys and uses the reader's learned letter and digit scores to rank them. This experiment tests whether the change in state reveals which key was requested. A parser can read that key directly from the prompt. The open research question is how to use that signal to retrieve the associated value within the network. No lookup answer scores changed.

Run with `--neutral` for [round 512](neutral512.csv) and [round 1536](neutral1536.csv). These measurements reuse the development tables and the previously highlighted layer.

## Matching without providing candidate key identities

At round 1536 a separately fitted matcher selected the requested row **838/864** times (97.0%) using layer 3 states at the two key characters and the difference between actual and masked final prompt states. The single prompt scored 293/864. The same 48 development tables were reused for each seed, so these are paired exploratory measurements. The layer was selected after earlier analysis.

| Row representation | Query | 4201 | 4202 | 4203 | Total | Rotated links |
|---|---|---:|---:|---:|---:|---:|
| Equals sign | Single | 65 | 75 | 80 | 220 | 145 |
| Equals sign | Difference | 156 | 169 | 172 | 497 | 70 |
| Both key positions | Single | 106 | 93 | 94 | 293 | 117 |
| Both key positions | Difference | 283 | 287 | 268 | 838 | 3 |

Each fold fits two ridge maps on 36 tables. One represents each query as coefficients over training queries. The other represents each row as coefficients over the corresponding training rows. Their dot product scores the match on 12 held-out tables. Only training correspondences supply labels. At test time the parser provides row boundaries and the query mask. Row features always come from a masked pass, so the single-query control also pays for that pass. Rotated links move all scores one row before grading. Uniform choice expects 144 hits.

This measures access to a row. Copying the six value characters, end-to-end answer quality and learning speed still need independent checks. No model parameters changed. [Seed measurements](matching.csv)

```sh
python -B -m tools.residual.row_match "$ARCHIVE_ROOT" 1536
python -B -m unittest sss_integration.test_row_match sss_integration.test_query_readout
```

### Round 1600 repeat

Re-running the same procedure with round 1600 checkpoints on the same development tables gave 852/864 for both key positions with reference subtraction (286, 286, 280), 296/864 without subtraction and 1/864 with rotated links after subtraction. Each checkpoint gets its own fitted maps. This checks reproducibility across training time on a shared bank. Independent generalization to new tables remains open. [Measurements](matching1600.csv)

## Six-character retrieval on new tables

A separate learned readout recovered **845/864 complete values (97.8%)** from round 1600 frozen hidden states. It fitted on 36 new practice tables and tested on 48 separately generated tables with six queries each. All three seeds used the same tables. [Results](copy1600.csv)

| Seed | Single query exact | Difference exact | Difference row correct | Decoder exact given right row |
|---|---:|---:|---:|---:|
| 4201 | 92 | 288 | 288 | 288 |
| 4202 | 101 | 279 | 280 | 287 |
| 4203 | 96 | 278 | 279 | 287 |
| Total | 289 | 845 | 847 | 862 |

The parser identifies the question mask, key positions and six value slots per row. Both modes use masked table activations. The difference mode subtracts the masked final prompt state from the query state. A separate shared linear character decoder reads the six value activations in the selected row. No test answers enter the fit. This structured reader benefits from knowing the layout and the fixed answer length. An exact string parser could solve this format directly. These results establish recoverability with external structure and leave native generation, retention and speed open. The reader has no role in frozen benchmark scoring.

Run with the archived round 1600 checkpoints using `python -B -m tools.residual.row_copy "$ARCHIVE_ROOT" 1600`.

## One pass per query

The [one-pass reader](../../../tools/residual/one_pass.py) uses one unmasked forward call per prompt in batches of 12. Both arms fit on 36 practice tables and evaluate on the same 48 new tables (split new-single) per seed. The previous masked experiment used different tables. This screen measures accuracy only.

The last-state arm uses the final prompt position. The span arm takes both requested key positions at layer three, concatenates their states and matches against the two key positions in each row. A shared decoder fits characters at known practice value positions. Only practice rows use the correct row index to fit maps. Test row numbers enter scoring only. Moving the selected link by one row gives a negative control.

Round 1600 span selected 864/864 rows and decoded 862/864 complete answers. Shifting the links scored 0/864. Last-state retrieval selected 300/864 rows and decoded 299/864 answers. [Individual runs](span1600.csv)

```sh
python -B -m tools.residual.one_pass "$ARCHIVE_ROOT" 1600
python -B -m tools.residual.one_pass --random
python -B -m unittest sss_integration.test_one_pass
```

### The random backbone control changes the interpretation

| Backbone | Final position exact | Query span exact | Shifted span link exact |
|---|---:|---:|---:|
| [Random initialization](random141.csv) | 674/864 | 864/864 | 0/864 |
| [Round 1600](span1600.csv) | 299/864 | 862/864 | 0/864 |

The **backbone** was random in the control. The readout still learned from 216 practice questions per seed and received layout information. No training of the backbone was necessary for perfect span retrieval on this sample. The strong result is attributable to the combined structured method and available features. It cannot demonstrate acquisition of a lookup algorithm during SSS training. Final-position performance also dropped substantially after training under this particular fit. The readout is refitted per model, so this measures accessibility under the chosen method. It cannot establish that the training erased information. Neither external result contributes to native learning per second. A useful follow-up would remove positional annotations at inference and measure complete generated strings against matched training time.
