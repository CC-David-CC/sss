# How many examples help when some are wrong?

[Design before measurement](../CONTEXT-NOISE.md) · [Clean results](../choice-rtx-12288/README.md) · [Full table](DETAIL.md) · [Training comparison](../context-budget-12288/README.md)

Imagine a teacher sometimes using the other instruction on a worked example. If the next example is independent, it can correct a misleading clue. If the teacher made one mistake across the whole page, the next example can reinforce it.

We replayed three frozen 30.45M readers. A separate program knows two possible instructions. It scores each displayed answer under both, selects one instruction and asks the reader to answer a new question. All three histories for the same question must yield the right values and stops. A different instruction can change the right value. The experiment measures this combined procedure. [Direct generation](../CONTEXT-CUES.md) is a different test.

![Expected successes for both procedures](reliability.svg)

## Did seven help more than one?

These are expected counts out of 48 triples for each seed. The two panels show examples from the question's own table or a different table. **Gained** means a complete success at seven after failing at one. **Lost** is the reverse. Each row uses sums of log scores. Weights and denominators are unrounded, so totals can differ slightly from displayed components.

|Seed|Table|Error source|One|Seven|Gained|Lost|Change|
|---|---|---|---:|---:|---:|---:|---:|
|[7612](7612.json)|same|Independent|38.400|46.318|8.615|0.697|+7.918|
|[7612](7612.json)|same|Common|38.400|38.400|0.000|0.000|+0.000|
|[7612](7612.json)|other|Independent|38.400|46.304|8.605|0.700|+7.904|
|[7612](7612.json)|other|Common|38.400|38.400|0.000|0.000|+0.000|
|[7613](7613.json)|same|Independent|35.200|42.113|7.740|0.826|+6.913|
|[7613](7613.json)|same|Common|35.200|35.200|0.000|0.000|+0.000|
|[7613](7613.json)|other|Independent|34.400|42.144|8.527|0.783|+7.744|
|[7613](7613.json)|other|Common|34.400|35.200|0.800|0.000|+0.800|
|[7614](7614.json)|same|Independent|36.000|42.933|7.910|0.977|+6.933|
|[7614](7614.json)|same|Common|36.000|36.000|0.000|0.000|+0.000|
|[7614](7614.json)|other|Independent|36.000|43.074|7.948|0.874|+7.074|
|[7614](7614.json)|other|Common|36.000|36.000|0.000|0.000|+0.000|

## All three seeds together

Expected complete triples out of 144. **Log scores** weights confident preferences more. **Vote** gives each example the same say except when it is tied. Both pick A if the total is tied. The no-example prefix must fail at least one history. Neither the hidden instruction nor the identity of a bad example reaches the selector.

|Table|Mistakes|Procedure|0|1|2|3|4|5|6|7|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|same|Clean|Log scores|0.00|137.00|137.00|137.00|137.00|137.00|137.00|137.00|
|same|Clean|Vote|0.00|137.00|137.00|137.00|137.00|137.00|137.00|137.00|
|same|Independent|Log scores|0.00|109.60|96.48|121.09|115.84|127.98|125.42|131.36|
|same|Independent|Vote|0.00|109.60|87.68|122.50|112.26|128.88|123.31|132.20|
|same|Common|Log scores|0.00|109.60|109.60|109.60|109.60|109.60|109.60|109.60|
|same|Common|Vote|0.00|109.60|109.60|109.60|109.60|109.60|109.60|109.60|
|same|Repeat|Log scores|0.00|109.60|109.60|109.60|109.60|109.60|109.60|109.60|
|same|Repeat|Vote|0.00|109.60|109.60|109.60|109.60|109.60|109.60|109.60|
|other|Clean|Log scores|0.00|136.00|137.00|137.00|137.00|137.00|137.00|137.00|
|other|Clean|Vote|0.00|136.00|137.00|137.00|137.00|137.00|137.00|137.00|
|other|Independent|Log scores|0.00|108.80|93.92|121.60|115.58|128.00|125.44|131.52|
|other|Independent|Vote|0.00|108.80|87.68|121.98|111.69|128.57|122.99|132.02|
|other|Common|Log scores|0.00|108.80|109.60|109.60|109.60|109.60|109.60|109.60|
|other|Common|Vote|0.00|108.80|109.60|109.60|109.60|109.60|109.60|109.60|
|other|Repeat|Log scores|0.00|108.80|108.80|108.80|108.80|108.80|108.80|108.80|
|other|Repeat|Vote|0.00|108.80|108.80|108.80|108.80|108.80|108.80|108.80|

The three readers share 48 target tables. The other-table examples come from 24 reciprocal pairs. We enumerate all possibilities for one specific noise model. Each example has a one-in-five chance of showing the opposite instruction's answer except in the clean control. The three histories in a test always share the same corrupted positions. The independent condition randomizes each position separately. The common condition makes every position wrong or every position correct. Repeat copies the first displayed pair, including any mistake.

The fractional totals are exact weighted expectations before rounding. They are not new training examples or independent samples of real-world error rates. With equally strong voters, two contradictory examples tie. A tie always picks A and fails the strict comparison. A third vote can break that tie.

## Success per million processed positions

One uncached final request takes 200 × (n + 1) positions for n examples. Each triple needs three requests. We divide expected successes by the work for 144 triples. These are estimates for the uncached procedure. This experiment reused scores during enumeration, so its runtime cannot establish a serving speed.

|Table|Independent errors|1|2|3|4|5|6|7|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|same|Log scores|634.26|372.22|350.37|268.15|246.87|207.37|190.05|
|same|Vote|634.26|338.27|354.44|259.85|248.61|203.88|191.27|
|other|Log scores|629.63|362.35|351.85|267.56|246.91|207.40|190.28|
|other|Vote|629.63|338.27|352.96|258.55|248.02|203.36|191.00|

## Cost of this diagnostic

|Seed|Cached score queries|Two-pass generations|Evaluation s|Elapsed s|Allocated peak MiB|
|---:|---:|---:|---:|---:|---:|
|7612|8,064|576|8.33|11.65|527.8|
|7613|8,064|576|8.36|11.41|527.8|
|7614|8,064|576|8.34|11.56|527.8|

Elapsed time starts in the probe after process and device initialization. It includes reading the weights through the final identity checks. Allocation is the peak reported by PyTorch on one RTX 3070. There were zero optimizer steps. All probes used development tables.

## Verify the report

From the SSS root with the released summary files, use the following offline checks.

```sh
python -S -m unittest sss_tests.test_reader_noise_report
python -S -m tools.residual.reader_context_noise docs/residual/reader-transfer/paired/substeps/noise-rtx-12288 --check
```
