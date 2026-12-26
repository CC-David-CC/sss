# Record alignment helps one reader, but swapping weights fails

In the 7611 packet row reader, moving **values** from a reordered
copy of the same table preserved both correct answers on 16/48 pairs
by slot and **48/48** by matching records. Moving the aligned values
one record over dropped this to 7/48. This passed the alignment test.
On the same reader, moving **attention weights** between requests
transferred both answers on zero key pairs and zero relation pairs.
Neither strong reader passed the test for separating address from
content. All four other readers failed the free-answer prerequisite.

[Locked contrasts and execution](../BINDING.md) ·
[Inputs and oracle](../../../../sss/suites/ascii_school/structured_teaching.py) ·
[Edit generator](../../../../sss/suites/ascii_school/dnpa_pairs.py) ·
[Earlier whole-read and removal controls](INTERVENTIONS.md) ·
[Six complete measurements](binding.json) ·
[Audit](../../../../tools/residual/reader_binding.py) ·
[Tests](../../../../sss_tests/test_reader_binding.py)

## Same table, different positions

Free requires a correct original and all seven edits, including
stop. Other columns require both directions on the order pair only.
Sham reconstructs the local read. Slot uses values from matching
positions. Aligned uses a known permutation matching all four fields.
Offset moves the aligned values by one record. Every denominator is
48. Seconds include verification and all interventions per reader.

| Reader | Free | Sham | Slot | Aligned | Offset | Seconds |
|---|---:|---:|---:|---:|---:|---:|
|7611 packet baseline|0|0|1|0|2|407.6|
|7611 sequence baseline|0|4|4|4|4|421.0|
|7611 packet row|47|47|16|48|7|392.1|
|7611 sequence row|0|3|3|2|4|446.5|
|7311 packet repeat|48|48|48|48|48|398.7|
|7311 packet new stream|0|4|4|4|4|406.3|

The 7611 packet row gain was 32 pairs [25, 38] over slot and
41 [36, 45] over offset in 2,000 paired draws of 48 families.
For the original recipient, the relative change in the read before
projection averaged 1.031 by slot, 0.026 aligned and 1.171 with the
offset. Matching records by software supplies correspondence. The
test cannot establish that the model itself can resolve an unknown
permutation. The 7311 repeat reader tolerated all three changes.
It also survived [removal of this read](INTERVENTIONS.md). Its lack
of contrast gives no evidence for the proposed role at block four.

## Same positions, different requests or facts

Both original readers that qualified for intervention solved both
directions of every unmodified relevant pair. Counts below are
**transferred / preserved** for the 7611 packet row reader. Transfer
means each recipient returned the other answer. Preservation means
each returned its own correct answer. Every column has 48 pairs.
Many pairs did neither.

| Edit | Weights | Values | Both | Moved values |
|---|---:|---:|---:|---:|
|Key|0 / 4|0 / 42|4 / 3|1 / 5|
|Relation|0 / 7|0 / 17|5 / 4|0 / 5|
|Needed fact|0 / 48|2 / 9|2 / 9|0 / 7|

For key and relation changes, the mean per-head L1 distance between
attention distributions rounded to 2.0000. It rounded to 0.0000 on
the needed-fact edit. The predicted carrier advantage on transferred
pairs was zero [0, 0] on both request edits and two [0, 5] on the
fact edit. The 7311 repeat reader preserved 48 and transferred zero
under every relevant intervention. The four failed readers transferred
zero in each primary comparison. The two readers differ in content
exposure, seed, training length and supervision. A dependency at
one layer need not be sufficient to rewrite a recipient's answer.

## Verification

Use `0106fd2`, deterministic CPU FP32, PyTorch 2.7.1+cu118, two
threads, batch eight. The free and complete exchange counts matched
the original runs on all six frozen 30,451,712-parameter readers.
Sham preserved every generation. Software positives passed 48/48
and all negatives passed zero. The aggregate includes the three
remaining nuisance edits, both directions, margins and conditional
counts. This is development evidence on reused families.

```sh
D=docs/residual/reader-transfer/paired
python -BS -m unittest sss_tests.test_reader_binding sss_tests.test_reader_exchange sss_tests.test_reader_credit
python -BS -m tools.residual.reader_binding "$D/binding.json"
python -BS -m tools.residual.reader_binding "$OUT/replay.json" --source "$OUT"
```
