# Answer supervision at two depths

**None of the eight extra answer objectives retained a validation
group over the final interval.** One negative control, shifted
answers at block six on the packet model, ended with 228 complete
groups out of 1,152. It lost all four groups it had solved one
reading earlier. Its learning curve warrants follow-up despite failing
the [locked retention criterion](../CREDIT.md#fixed-screen).

[Eight additional trajectories](credit-depth.jsonl) · [Six matched references](CREDIT.md) · [Generator and oracle](../../../../sss/suites/ascii_school/reader_compose.py) · [Training](../../../../sss_integration/reader_credit.py) · [Reducer](../../../../tools/residual/reader_credit.py) · [Tests](../../../../sss_tests/test_reader_credit.py)

## Same seed, schedule, inputs and trace teacher

Each run used 30,451,712 parameters, seed 7611, FP32 on P4, 2,304
updates of eight examples each. All kept correct supervision for the
final answer and stop. At one additional depth the first symbol carried
0.25 times cross entropy with the true label or the preceding batch
member's label, wrapping around at the start. At the last interval
370/4,608 shifted answers still agreed by chance. Both baselines
had zero additional weight. Only the packet model with native row
supervision retained any groups among all 14 cells (1,143).

Fit is correct original practice answers out of 1,536. Validation
originals, complete five-view groups and final helper locations each
have denominator 1,152. Distinct counts generated responses across
all 5,760 views. Loss is validation first-symbol cross entropy.

| Model | Block | Target | Fit | Originals | Complete | Helper | Distinct | Loss |
|---|---:|---|---:|---:|---:|---:|---:|---:|
|Packet|2|Correct|134|99|0|1,152|4|2.4920|
|Packet|2|Shift|140|86|0|1,142|3|2.4936|
|Packet|6|Correct|128|96|0|1,145|1|2.4921|
|Packet|6|Shift|992|751|228|1,151|10|.7035|
|Sequence|2|Correct|128|96|0|115|1|2.4909|
|Sequence|2|Shift|131|92|0|511|2|2.4963|
|Sequence|6|Correct|128|96|0|95|1|2.4898|
|Sequence|6|Shift|128|96|0|97|1|2.4944|

All early minus late and correct minus shifted **retention**
differences were zero in every paired table resample. The solver
passed all groups. Blind, shifted-table, constant and identity controls
solved none. Both correct sequence objectives and the correct late
packet objective returned just one response. Their practice counts
also stayed near chance. These are failures of answer acquisition,
even with near-perfect helper location on the packet model.

## An unexpected rise under shifted labels

| Step | Practice fit | Correct originals | Strict | Top location at 4 | Top location at 6 | True margin | Seconds |
|---:|---:|---:|---:|---:|---:|---:|---:|
|0|0|0|0|50|18|−1.24|70.97|
|96|128|96|0|49|49|−1.01|147.88|
|288|128|94|0|23|96|−1.05|236.17|
|576|128|96|0|268|749|−.51|336.48|
|1,152|127|94|0|894|982|−.24|474.66|
|1,728|302|222|4|1,148|1,152|−.41|608.80|
|2,304|992|751|228|1,121|1,097|1.06|742.35|

At 576 the correct late packet learner also fit 128 and answered 96
originals with zero strict. Its fit stayed at 128. A comparison at
the later high fit is unavailable. At the shifted endpoint, the
block-two, four, six and eight decoders answered 97, 88, 96 and
751 originals. Location began improving well before free output.
The gain in validation coincided with improving practice answers.
It gives no evidence of delayed generalization *after* fit.

At 2,304 key and relation edits flipped 1,069 and 1,062 answers,
with just 477 and 472 both correct. Reordering and alternate valid
paths flipped 83 and 208 answers, with 703 and 648 both correct.
Each contrast has 1,152 pairs. These failures and the four lost
groups prevent treating the rise as reliable reuse. A [separate
three-seed design](../DEPTH.md) tests noise, uniform supervision
and label smoothing with time and practice-fit comparisons. This is
a single selected observation without a regularization claim.

## Costs and reproduction

Training revision `abc44d6`, reducer `69d60d8`. Use the [credit
commands](../CREDIT.md#local-execution) and the [streaming
procedure](../CREDIT.md#streamed-checkpoints), PyTorch 2.7.1+cu118.
Through-probe seconds include training, setup and all measurements.
Save times include the in-memory reload and transfer to the staging
process. Subsequent archive and checksum verification ran sequentially.
No arm had a positive denominator for time per retained group.

| Model | Block | Target | Training s | Through probe s | Save s | Archive s |
|---|---:|---|---:|---:|---:|---:|
|Packet|2|Correct|275.00|725.02|2.66|33|
|Packet|2|Shift|266.30|713.72|2.65|35|
|Packet|6|Correct|308.48|759.67|2.58|35|
|Packet|6|Shift|291.72|742.35|3.04|34|
|Sequence|2|Correct|208.81|664.09|2.69|35|
|Sequence|2|Shift|211.17|668.12|2.56|35|
|Sequence|6|Correct|207.90|663.14|3.00|37|
|Sequence|6|Shift|212.05|669.35|2.70|38|

Join the two aggregate files in protocol order in a new temporary
file. Each cell occurs once.

```sh
dir=docs/residual/reader-transfer/paired
combined=$(mktemp)
cat "$dir/credit-route.jsonl" "$dir/credit-depth.jsonl" >"$combined"
python -BS -m unittest sss_tests.test_reader_credit sss_tests.test_reader_compose_report
python -BS -m tools.residual.reader_credit "$combined" --block later
```
