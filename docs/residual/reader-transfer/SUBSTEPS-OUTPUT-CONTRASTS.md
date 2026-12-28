# Testing the output step on the same three packet readers

The [output study](SUBSTEPS-OUTPUT.md) asks whether a reader can still answer a question
after the lesson changes. Can its earlier output weights use that
information? What happens if we give the earlier reader its later
output weights?

## What moves

Each seed contributes two saved states. **P** is the parent at
49,152 updates. **C** is its child after 3,072 more composition
updates. The first letter names the model that processes the request.
The second names the model whose final normalization and token table
score the response. The input table stays with the first model, even
when processing the symbol just generated to ask for a stop.

|Cell|Who reads the input?|Who scores the output?|
|---|---|---|
|PP|Parent|Parent|
|PC|Parent|Child|
|CP|Child|Parent|
|CC|Child|Child|

The [matched endpoints](paired/substeps/KEY-RANK.md) are known.
PP already solved all 576 original B→A paths per panel for each
reader with free output. CC solved none. Consequently CP cannot
score below CC, and PC cannot score above PP on this measure.
The size of the difference and the paired outcomes matter.

## Comparisons

Use counts out of 576 for each seed and panel separately. A path
requires both correct calls and both stops. B supplies the key that
A will use. The caller supplies the order of operations. Compare
complete original paths first. Also check each path on the original
and all five edits, and count cases where the final answer was
correct after the wrong first call.

|Difference|What it measures|
|---|---|
|CP − CC|What the old output recovers on the child|
|PP − PC|What the later output costs on the parent|
|PP − CP|What changing the body costs with the earlier output|
|PC − CC|What changing the body costs with the later output|
|CP − PC|Which of the two crossed states scores higher|
|(CP − CC) − (PP − PC)|How the advantage of the earlier output changes with the body|

A negative cost means a gain. The last row is also (PC − CC) −
(PP − CP). Use (PP − CP) + (CP − CC) to recover the total change from CC to PP.
The first two rows each hold a different body fixed.

When comparing a reader with its own output to the same reader
with the other output, count retained, lost, gained and missed
starts. Equal totals can hide a complete change in which requests
succeed. Keep the comparison directions PP → PC and CC → CP.
The signed changes are therefore PC − PP and CP − CC respectively.

### What qualifies as an advantage

Check two comparisons for the child with the parent output (CP).
On original B→A paths with both stops, CP must score strictly above
CC and strictly above the control that toggles CP’s restricted key.
Require both inequalities again on complete groups. The toggle
changes the low bit of the accepted prediction among twelve keys.
The primary count lets B choose freely. An invalid handoff fails.

Record every reader’s decision separately. A shared advantage
requires passing all four comparisons in all three readers on
both panels. Also report the gap to PP for each comparison. The
parent and child each contribute to a single matched history per
seed. The six panel readings are not six independent models.

## Interpretation

Recovery with the earlier output would show that the child can
support those external calls using a known readout. It would leave
open whether training can keep both functions available and whether
the model can initiate the sequence itself. Failure of one borrowed
readout does not establish erasure. Its features may have shifted
relative to the earlier weights. The intervention moves the output
normalization and scoring table together and cannot separate them.

These are frozen comparisons across three related pairs. The two
development panels have been inspected before. The twelve starting
keys on each table share records. No blind data enter the study.

## Reproduction

Run the [verifier](../../../tools/residual/reader_output.py) on each
aggregate. The [scorer](../../../tools/residual/reader_output_contrasts.py)
runs it again before reducing all three together. The
[local tests](../../../sss_tests/test_reader_output_contrasts.py)
check the directions of the contrasts, cases where aggregate accuracy
hides complete turnover and the decision rule. The
[chart tests](../../../sss_tests/test_reader_output_figure.py)
check both panels against the source counts. Both use unchanged
diagonals as a control for readout substitution.

```sh
python3 -B -m unittest sss_tests.test_reader_output_contrasts sss_tests.test_reader_output_figure
python3 -B -m tools.residual.reader_output_contrasts
```

The default command verifies the tables byte for byte. In a clean
tree with the three reports and no derived files, use `--write` once
to create six CSVs under `docs/residual/reader-transfer/paired/substeps`.
Each filename starts with `output-`.

|Table|Rows|Contents|
|---|---:|---|
|counts|24|B→A components, final answers and paths per condition|
|keys|48|A and B separately, including the fixed and shifted controls|
|paths|576|All four programs and six ways to pass a key, including edited views|
|pairs|576|Original and strict paired changes at fixed body|
|differences|138|Four counts and six differences per measure|
|decisions|6|The four required inequalities and distance from the parent|

The [chart generator](../../../tools/residual/reader_output_figure.py)
takes `output-counts.csv` and either `fresh` or `validation`.
It requires all 24 rows and outputs one SVG. For example, this
checks the fresh chart against its saved version.

```sh
d=docs/residual/reader-transfer/paired/substeps
python3 -B -m tools.residual.reader_output_figure "$d/output-counts.csv" fresh | cmp - "$d/output-fresh.svg"
```

The commands with tables and charts require the completed results.
The local tests run before any crossed scores are available.
