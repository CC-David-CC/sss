# Does competing against five distractors improve lookup?

Follow the [position experiment](ATTENTION.md). Reuse its three sealed round-512 parents, generator, masks, token loss, learning rate, evaluation and 48 updates. Run fresh controls on the same RTX 3070. Keep the historical nine-arm report unchanged.

| Arm | Auxiliary loss on head 2 of layer index 4 |
|---|---|
| A | None |
| C | Correct first value position among all visible tokens |
| L | Cyclically displaced position among all visible tokens |
| J | Correct first value position among six first-value bytes |
| K | Cyclically displaced position among the same six candidates |

J and K renormalize the six log probabilities for each query separately. A deterministic nonzero cyclic shift within each training table assigns deliberately wrong rows for K and L. No candidate restriction is applied at evaluation. All runs update the complete model. Keep the original auxiliary multiplier and record the observed loss. Equal multipliers need not imply equal gradient norms.

Compare J against C and K at round two on exact whole answers to all six queries per development table, reporting the summed number of correct answers and complete tables separately per seed. Check target share among six candidates, attention mass, initial-character accuracy and retention outside lookup. Require a positive whole-answer change against both comparisons across seeds before prioritizing a longer run. A higher target share alone is insufficient. Compare C and L against A for position-only effects. This is exploratory on an existing development panel. No blind tasks or promotion. Rotate run order across seeds and restart the first J run after round one.

## Result after 48 updates

[Verified aggregate observations](fixture-v1/row-study.json) · [Trainer](../../sss_integration/ascii_head_screen.py) · [Independent replay](../../tools/residual/head_selectivity.py) · [Checkpoint verifier](../../tools/residual/row_report.py)

The six-way objective J failed the prespecified gate. It scored 36 exact answers against 42 for C and 37 for K. All treatments solved zero complete tables. The correct and deliberately displaced position labels gave identical exact counts within each seed. No treatment reliably selected the requested row.

| Arm | Whole answers by seed /288 | First character /864 | Target mass | Target share | Ranked first | Other skills kept /1438 | Fresh /504 |
|---|---|---:|---:|---:|---:|---:|---:|
| A tokens | 21, 12, 0 | 81 | 2.556% | 16.634% | 16.898% | 1301 | 333 |
| C position | 23, 19, 0 | 87 | 5.282% | 16.644% | 16.782% | 1300 | 336 |
| L shifted position | 23, 19, 0 | 87 | 5.285% | 16.643% | 16.782% | 1299 | 336 |
| J six rows | 21, 15, 0 | 80 | 1.548% | 16.629% | 16.898% | 1286 | 328 |
| K shifted six rows | 22, 15, 0 | 80 | 1.550% | 16.628% | 17.014% | 1289 | 328 |

Mass is the fraction of head 2 attention on the requested first value byte. Share divides that mass by the total across the six candidate bytes within each query. Equal allocation gives 16.667%. First rank gives fractional credit for ties. Other skills kept counts frozen successes retained from the parent outside lookup. The same 48 development tables recur across seeds. The aggregate denominators count repeated observations.

A short intervention at this layer did not establish that the query identity reaches the representation used for retrieval. Next compare a query-key matching probe across layers before committing to a larger training run. The shifted labels are essential to distinguish generic attention to values from identifying the requested one.

Use trainer revision e3512c7970bb6d014c6f2bd359158d5f8675218f and the [existing launch procedure](ATTENTION.md#reproduce) in a new output directory. Run 4201 J to round 1 then JCLKA to round 2, 4202 LKACJ and 4203 AKJLC to round 2. With the updated analysis code replay and verify using

```sh
python -m tools.residual.head_selectivity "$OUTPUT" "$REPLAY" --row-study --reserved-until "$UNTIL"
python -m tools.residual.row_report "$BANK" "$OUTPUT" "$REPLAY" "$REPORT"
```
