# The later output still works with the earlier reader

Take a reader that can follow B→A. Teach it other two-step tasks
for 3,072 updates. Now ask B for a key and pass that key to A for a
value. Where did the ability to do this go?

**The side that reads the request made the larger difference.**
All three earlier readers completed **576/576** fresh paths even
when we gave them the later output weights. All three later
readers completed **0/576** when we gave them the earlier output
weights. The earlier output did help one reader emit a legal key
on 201 starts. Only five of those keys were right. None led to a
complete path.

![Earlier and later output weights on both readers, fresh tables](output-fresh.svg)

## What the exchange tests

The [plan](../../SUBSTEPS-OUTPUT.md) and [decision rule](../../SUBSTEPS-OUTPUT-CONTRASTS.md)
preceded these scores. P is the parent after 49,152 updates on
single reads. C is its child after 3,072 more updates on AA, AB
and BB. Training omitted BA. Each seed supplies a pair of frozen
30,451,712-parameter packet readers.

The first letter names the body, including the input embeddings and
all the blocks. The second names the output normalization and the
token matrix used to score each next symbol. We change those last two
operations together. The token matrix also supplies input embeddings
in the original model. In a crossed test the body keeps its own input
embeddings, including for the symbol it just generated. Each cell
predicts its own stops.

An external caller tells B to return a key, accepts a stopped key
from 0 to 11, then asks A for the value at that key. The free decoder
can pick any of 32 symbols. A complete path requires **both correct
answers and both stops**. Strict success requires that path on the
original and all five edits. Each panel has 48 table pairs with 12
starts each. Starts on the same table share records. Both panels are
development data that we have examined before.

## Who kept which paths?

Each count is out of 576. For each seed and panel, **PP → PC kept
all 576 original paths** with no losses or gains. CC started at zero
on all six readings. The only gain in CC → CP was a single validation
path for 7613. It failed the strict test. Toggle flips the low bit of
CP’s accepted **restricted** key. It can accidentally correct an error.

|Reader|Panel|CC|CP|Toggle|CP short of PP|Strict PP|Strict PC|Strict CC|Strict CP|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|Fresh|0|0|0|576|571|574|0|0|
|7613|Fresh|0|0|2|576|576|576|0|0|
|7614|Fresh|0|0|0|576|576|576|0|0|
|7612|Validation|0|0|2|576|572|576|0|0|
|7613|Validation|0|1|3|575|576|576|0|0|
|7614|Validation|0|0|0|576|576|576|0|0|

For strict PP → PC, 7612 kept 571 fresh groups and gained three,
then kept 572 validation groups and gained four. No seed lost any
strict groups. The other two kept all 576 on each panel. Strict CC,
CP and Toggle each scored zero throughout. **No seed on either panel
passed the planned rule** of beating both CC and Toggle on both
measures. See the [matched changes](output-pairs.csv),
[signed differences](output-differences.csv) and
[decision checks](output-decisions.csv).

## What a legal key conceals

Fresh B→A paths with the child body. The first two columns of scores
test free B responses. The next asks A separately using the correct
key. Final only counts right answers reached after a wrong first
call. The last two columns count complete paths if we restrict B’s
choices to keys or translate a value response back into a key.

|Reader|Cell|B legal|B correct with stop|A given true key|Final only|Restricted path|Value path|
|---|---|---:|---:|---:|---:|---:|---:|
|7612|CC|0|0|38|0|2|1|
|7612|CP|201|5|19|15|3|0|
|7613|CC|0|0|20|0|2|0|
|7613|CP|6|3|27|1|5|2|
|7614|CC|0|0|45|0|2|9|
|7614|CP|0|0|0|0|0|0|

All three child bodies ranked the correct B record first on
576/576 fresh originals in both cells. With the earlier output,
limiting B to keys gave **59, 56 and 53** correct stopped keys.
A fixed zero gets 48 correct identities. The shifted control with a
stop gets **41, 42 and 59** respectively. Only the first two readers
beat both comparisons. For 7612 an evaluator looking only at final
answers would have counted 15 successes with CP. **All 15 used a
wrong first key.** Even supplying the true key left A with only
19/576 correct stopped values for that reader.

On the practiced AA, AB and BB requests, neither child cell completed
a single original free path on fresh tables for any seed. For the
earlier reader 7612, changing PP to PC moved AA and AB from 574
to 575 each and kept BB at 576. The other two earlier readers kept
576 on all three. This tests asking for the two operations separately.
The model’s own response to a combined prompt is a different task.
The [path counts](output-paths.csv) include the six callers, edits
and answer flips for all four programs. The [key diagnostics](output-keys.csv)
and [component counts](output-counts.csv) separate selection, symbol
type, identity and stopping.

![All four readouts on validation tables](output-validation.svg)

## What to test next

Restoring just these output weights at this checkpoint would leave
the main problem in place. The later output can still use the earlier
states. A different readout might work on the later states. A
representation can change its code while keeping information. This
experiment cannot establish that the information was erased or tell
us which updates caused the change.

The [early replay](SWITCH-EARLY.md) finds failures within eight
updates. Start from the same parent, preserve its optimizer and
batch sequence, and vary which teaching signals accompany the
answer from the first update. Measure whether both reads stay
usable while the practiced combined answers improve.

## Cost and reproduction

Every pair completed one attempt. Both native cells matched the
[frozen reference](KEY-RANK.md), including which paths succeeded.
Each run checked the native logits, first-pass states, record rankings
and model and output identities. Each used 2,880 forward calls in
FP32 and peaked at 454,608,384 allocated device bytes. Times below
are in seconds, rounded to three decimals. Total includes setup,
restore, the four cells and verification. The launch clock also
includes process startup and exit. The last column adds only the
subsequent wait and checks, reported separately.

|Reader|Setup|Restore|PP|PC|CC|CP|Verify|Total|Launch to exit|After exit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|[7612](output-7612.json)|4.011|7.043|54.335|54.013|54.136|53.939|0.647|228.122|239.445|5.591|
|[7613](output-7613.json)|3.513|6.984|54.366|54.013|54.152|54.007|0.661|227.696|239.588|6.840|
|[7614](output-7614.json)|3.898|6.969|54.291|53.934|54.050|53.918|0.620|227.679|237.004|10.692|

From the repository root these local checks verify the three
aggregates, all 1,368 data rows and both charts. Repeating the
model passes separately requires the original six checkpoints.
No model files or individual responses are included.

~~~sh
d=docs/residual/reader-transfer/paired/substeps
python3 -B -m unittest sss_tests.test_reader_output sss_tests.test_reader_output_contrasts sss_tests.test_reader_output_figure
python3 -B -m tools.residual.reader_output_contrasts
for panel in fresh validation
do
    python3 -B -m tools.residual.reader_output_figure "$d/output-counts.csv" "$panel" | cmp - "$d/output-$panel.svg"
done
~~~
