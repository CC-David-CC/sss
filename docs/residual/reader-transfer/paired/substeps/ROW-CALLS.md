# A familiar chain can work after the first standalone read fails

On **at least 493 of 576 fresh starts** for reader 7612 with varying
practice layouts, all three things happened on the same table and key.

1. After [field practice](FIELDS.md), at 24,576 updates, the reader
   could give both the value of B and its translation into the next key
   when asked separately. At 196,608 it failed both standalone requests.
2. At 196,608 it could still follow BB, which applies B twice, on the
   original request, after changing the starting key to require a different
   answer, and after shuffling the rows to require the same answer.
3. Changing only the second instruction from B to A produced a wrong
   answer or stop. BA was absent from practice.

For 7613 with varying layouts the lower bound was **470**. Despite the
similar behavior, the readers ranked the right first row highest on
576 and zero BA starts respectively. An answer to BB does not establish
that the reader can return the intermediate result on demand. Losing that
ability does not tell us which computation produced the BB answer.

## Same first request, different uses

These are [saved development results](ROW-196608.md), analyzed after
inspection of that study and an interim reading of the 7612 extension.
No extension score enters this comparison. Each row has 576 starts
on 48 fresh tables. These tables were excluded from practice and
measured repeatedly. Every correct response includes its stop.

* Value and Key count correct standalone B responses at 196,608.
  Lost bounds starts with both responses correct at 24,576 and
  neither correct later. It compares the endpoints only.
* AA/AB counts starts correct on both familiar instructions. BB/BA
  counts starts correct on the familiar and the omitted instruction.
  Each contrast keeps the first operation and changes the required answer.
  Rank counts BA starts with the right first row highest at block four.
* Joint bounds the three events above. A lower bound of zero leaves
  the overlap unresolved. These ranges reflect missing intersections.

|Seed|Layout|Value|Key|AA/AB|BB/BA|Rank|Lost|Joint|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|original|34|0|547|63|549|529–542|376–508|
|7612|fixed|43|0|557|46|573|520–533|429–530|
|7612|varying|37|0|566|3|576|526–539|493–539|
|7613|original|46|0|7|4|108|528–530|0–19|
|7613|fixed|45|0|344|40|92|529–531|0–518|
|7613|varying|42|0|553|30|0|532–534|470–534|
|7614|original|42|0|560|6|542|531–534|465–534|
|7614|fixed|38|0|565|11|576|535–538|449–538|
|7614|varying|37|0|378|10|575|536–539|0–523|

On the separate validation panel, the joint ranges for varying layouts
were 480–531, 438–518 and 0–528 in seed order. The third reader's
[drop on familiar instructions](ROW-LOSS.md) leaves a wide range on
both panels. A zero lower bound also occurs with two other layouts.

## Does an outside caller fix it?

On fresh BA at 196,608 all three varying readers emitted a valid
stopped value on every first call. None emitted a valid stopped key
on the direct key prompt. Below, a caller translated the emitted value
and used it to ask A. Path requires two correct responses. Final counts
correct second responses even after a wrong first answer. Shift adds
one modulo twelve to the emitted key. Start reuses the starting key.
The [caller](../../../../../sss_integration/reader_substeps_eval.py)
joins predictions from the single-read census. This measures behavior
under supplied sequencing, without any oracle input or latency claim.

|Seed|Path|Final|Shift|Start|
|---:|---:|---:|---:|---:|
|7612|3|48|41|48|
|7613|2|48|39|38|
|7614|0|54|39|73|

## Reconstructing the lower bound

The [scorer](../../../../../tools/residual/reader_row_calls.py) verifies
the shared B request, both oracle paths and both BB edits on every
table and key. Each standalone A starts AA and AB. Each standalone B
starts BB and BA. Thus the sum of first-call hits across all four
programs must equal twice the standalone hit count. The scorer also
checks the solver and input-blind anchors.

For 7612 varying, the two early B prompts succeeded 572 and 567 times.
Later they succeeded 37 and zero times. At least
572 + 567 − 576 − 37 = 526 starts lost both.

There were 1,711 correct familiar originals. AA and AB together can
account for at most 576 + 566 of them, since 566 starts passed both.
That leaves at least 569 correct BB originals. Remove three BB/BA
successes and at most 16 changed-key and seven shuffled-row failures
among all correct familiar originals. At least 543 starts pass all three
BB views and miss BA. The two sets must overlap on at least
526 + 543 − 576 = **493** starts. The upper bound is 539 because
37 still passed the isolated value prompt. No independence assumption
or reconstruction of individual predictions is needed.

The [108 aggregate rows](row-calls-196608.csv) cover three readers,
three layouts, four endpoints and three panels. The
[tests](../../../../../sss_tests/test_reader_row_calls.py) enumerate
all two-start masks for the instruction and edit bounds. Follow the
[layout replay](../../SUBSTEPS-ROW-REPLAY.md) for the verified inputs.

```sh
D=docs/residual/reader-transfer/paired/substeps
python -BS -m unittest sss_tests.test_reader_row_calls
python -BS -m tools.residual.reader_row_calls 196608 | cmp - "$D/row-calls-196608.csv"
```
