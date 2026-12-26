# What happens when the other row contains a familiar answer?

**The two grounded packet readers favored familiar symbols in free generation, even when asked for the other row.** They answered all 96 base requests correctly but only zero and four of 96 copy-only requests. Reusing the model's final row choice at every layer in a second pass rescued all 96 copy-only originals in both. One model lost six base originals. The 7513 reader solved every edited group under this intervention. Its matched unexposed control identified all rows in software yet failed to generate a single correct copy-only answer.

[Design and reproduction](../MIXED.md) · [Data and parser](../../../../sss/suites/ascii_school/reader_mixed.py) · [Frozen model assessment](../../../../sss_integration/reader_mixed.py) · [Aggregate](mixed1.jsonl) · [Audit](../../../../tools/residual/reader_mixed.py) · [Checks](../../../../sss_tests/test_reader_mixed.py)

## Demand and use

This new development panel uses 192 groups and seven views per group. Each input contains one base value and one additional value. Only grounded training used the latter on one-row copy calls. Answers include the generated stop. Each pair below gives **base / additional** correct originals, out of 96 each. Hard uses the final top row in a second pass. The margin is the mean true logit minus the competing row's value logit for additional-value requests, before and after hard selection. Other tokens can still win.

| Seed, learner | Copy exposure | Free | Hard | Margin free → hard |
|---|---|---:|---:|---:|
|7511 sequence taught|Yes|82 / 12|80 / 44|−3.16 → 5.22|
|7511 sequence taught|No|96 / 0|78 / 0|−16.10 → −19.98|
|7512 packet taught|Yes|96 / 0|90 / 96|−2.08 → 18.84|
|7512 packet taught|No|96 / 0|96 / 0|−9.04 → −9.30|
|7513 packet answer only|Yes|96 / 4|96 / 96|−3.00 → 18.46|
|7513 packet answer only|No|96 / 0|96 / 0|−7.21 → −6.05|

All six scored **zero strict groups** in free generation. The next table counts groups correct across all seven views out of 192. Direct takes the value at the learned top row in software. Hard, normalized soft weights, the helper and the oracle all run the same neural second pass. Only the oracle receives the true row index. Free plus extra seconds refer to the ordinary answer and the added hard selection and decode for all 1,344 inputs. Total includes all alternatives, separate margin replays, setup and integrity checks.

| Seed | Exposure | Direct | Hard | Soft | Helper | Oracle | Free + extra s | Total CPU wall s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
|7511|Yes|130|0|0|0|0|14.62 + 14.24|167.24|
|7511|No|0|0|0|0|0|14.33 + 14.94|174.85|
|7512|Yes|170|170|166|192|192|15.09 + 14.07|166.70|
|7512|No|182|0|0|0|0|14.72 + 15.40|179.84|
|7513|Yes|192|192|74|0|192|15.14 + 16.08|185.50|
|7513|No|192|0|0|0|0|15.08 + 14.62|170.55|

With hard selection the three grounded readers solved both instruction directions in 72, 180 and 192 pairs. They flipped 24, six and zero answers under irrelevant changes, and 120, four and zero under row reordering. Both reversals, constant first and wrong reads solved zero groups throughout. An equal mixture solved four on grounded 7511 and eight on grounded 7512. Software positives and negatives passed their checks. The 7511 helper extracted all 192 groups directly but generated zero strict, even when supplied the true row. The same last-layer location score can accompany different behavior.

The 7513 hard versus soft gap changed from zero on [same-kind extra pairs](READBACK.md) to 118 groups on mixed pairs. This comparison changes the panel composition and denominator. It motivates [testing the timing of the read](../LAYERS.md). The six endpoints represent three different learner and seed combinations with matched exposure controls. Eighteen endpoints remain pending. No three-seed contrast, independent confirmation, speed advantage or architecture ranking follows.

## Reproduce the aggregate

Follow the [commands](../MIXED.md) at `e60456d` for each of the first [grounding models](ground1.jsonl), preserving each output under its specified filename. Audit at this report revision.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m tools.residual.reader_mixed "$OUT/mixed1.jsonl" "$D/ground1.jsonl" --block 1 --source "$OUT"
python -BS -m tools.residual.reader_mixed "$D/mixed1.jsonl" "$D/ground1.jsonl" --block 1
python -BS -m unittest sss_tests.test_reader_mixed sss_tests.test_reader_readback
```

## Second rotation

[Six additional frozen measurements](mixed2.jsonl) · [Same-kind pairs](READBACK.md#second-rotation) · [Regression](../../../../sss_tests/test_reader_readback.py)

The grounded 7511 endpoint is the first to solve any complete mixed
groups in ordinary generation. Reusing its own top choice increased
strict success from 38 to 117 of 192. It retained 28, gained 89
and lost ten. Additional originals rose from 58 to 96 of 96 while
familiar originals fell from 88 to 76. Reusing the helper solved all
192 groups. There is no license to choose an intervention per item.

| Reader | Exposure | Free base / extra | Hard base / extra | Free strict | Hard strict | Soft strict | Helper strict | Oracle strict | Total s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7511 packet taught|Yes|88 / 58|76 / 96|38|117|112|192|192|185.29|
|7511 packet taught|No|96 / 0|80 / 0|0|0|0|0|0|180.39|
|7512 sequence taught|Yes|96 / 0|83 / 44|0|32|0|186|186|159.35|
|7512 sequence taught|No|96 / 0|48 / 0|0|0|0|0|0|176.53|
|7513 sequence answer only|Yes|96 / 0|40 / 32|0|0|0|0|8|171.73|
|7513 sequence answer only|No|96 / 0|83 / 0|0|0|0|0|0|177.97|

On the three grounded models, hard selection solved both directions of
152, 86 and zero switches. Irrelevant changes flipped 23, 79 and 99
answers. Reordering flipped 16, 50 and 192. The 7513 intervention
introduced extreme order sensitivity. Reversed choices passed three
groups on grounded 7512 and zero elsewhere. Equal mixtures, reversed
helpers, first row and forced wrong all passed zero. None of the six
met the primary hard-selection gate. The two exposed taught models
both show a helper advantage, still exploratory on this reused panel.
Repeat the commands above for the [second rotation](GROUNDING.md#second-rotation)
with `--block 2`, `ground2.jsonl` and `mixed2.jsonl`.
