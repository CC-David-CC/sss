# Can a reader still give the key to another caller?

We checked the saved probes after seeing the [interim layout results](ROW-221184.md).
The test asks for a value in two ways. Prompt 26 requests the value
symbol itself. Prompt 30 requests the same information encoded as
a key for another read. Prompt 29 asks for a different field, the
destination recorded in that row. It uses the same alphabet as keys.
On fresh tables, **none of the nine readers got a single next-key symbol
right** at 221,184 updates. This still holds if we ignore the stop.
Reader 7613 with varying layouts ranked the correct row first and
stopped correctly on all 1,152 standalone requests. Every stopped
response was outside the 12-key alphabet. Asking for BA instead
produced a different failure on that same reader. The correct first row
ranked highest on zero of 576 requests.

For this table only, each reader has 576 A and 576 B requests.
Rank counts correct block-four row rankings for the direct key
prompt. Stop counts correct stops independently. Valid requires
any key in range plus stop. Changed counts symbol changes when
asking instead for the record's destination, restricted to the
1,072 cases where the two correct answers differ. No reader got
both stopped answers right on any of these conflicts.

|Seed|Layout|Rank|Stop|Valid|Changed|
|---:|---|---:|---:|---:|---:|
|7612|Original|1110|1152|0|40|
|7612|Fixed|1129|1152|0|205|
|7612|Varying|1143|1152|0|34|
|7613|Original|1127|1151|1|378|
|7613|Fixed|1151|1152|0|146|
|7613|Varying|1152|1152|0|83|
|7614|Original|1142|1152|0|20|
|7614|Fixed|1148|1144|0|14|
|7614|Varying|826|1152|0|203|

The single valid key on 7613 original was wrong. It came from A.
All nine readers had zero valid B keys. These are free responses.
The saved counts do not tell us how the reader ranked the 12
keys relative to each other. The results leave open what a different prompt or readout
could recover.

## Isolated B, an external caller and native BA

Each row below uses the same 576 fresh starts. Value counts correct
standalone B values with stop. A caller translates the emitted value
to a key, then asks A. Path requires two correct responses. Final
counts correct second answers even after an incorrect first one.
Shift advances the predicted key by one modulo twelve. Start reuses
the original key. The caller joins existing predictions, with no
teacher or extra training. The last three counts are from an
independent native BA request. They give the first and second row
rankings and the correct stopped answer. Rankings concern the
original question only.

|Seed|Layout|Value|Path|Final|Shift|Start|First|Second|BA|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|Original|46|4|55|45|35|576|27|17|
|7612|Fixed|40|3|63|52|52|576|60|43|
|7612|Varying|49|4|56|49|58|576|6|5|
|7613|Original|50|1|42|47|50|134|72|63|
|7613|Fixed|46|5|54|46|34|334|190|117|
|7613|Varying|36|2|49|41|49|0|8|14|
|7614|Original|39|1|44|45|7|546|1|11|
|7614|Fixed|39|0|38|49|7|569|0|0|
|7614|Varying|41|7|48|44|119|576|0|5|

The caller did not reliably improve over the controls. For example,
7614 varying gave 48 correct finals after translation and 119 with
the starting key. Only seven translated paths were right twice.

Apply the [same-start bounds](ROW-CALLS.md) to each varying reader.
At least **495, 497 and 511** starts respectively met all three
conditions below. The upper bounds were 527, 540 and 535.

1. Both standalone B responses (value and direct key) were correct at 24,576 and both failed at 221,184.
2. BB still worked at 221,184 on the original, changed key and shuffled table.
3. BA failed at 221,184 on the original.

The [54 new call comparisons](row-calls-221184.csv) also cover
practice and validation. These overlaps bound endpoint behavior.
They do not identify the internal computation or when it changed.
The [frozen exchange](../../SUBSTEPS-ROUTE-EXCHANGE.md) will test
access by substituting attention weights. It will measure the cost
on familiar AB separately. It does not pass the returned symbol to
a second call.

## Did native BA ever work where both separate calls failed?

**Yes, on at least 42 of 576 starts for 7613 fixed.** This further
retrospective check follows the [earlier field-switch audit](KEY-EMISSION.md).
It compares originals at 221,184. Ask B for a value and separately
score A at the *true* intermediate key even when B was wrong. Use
only the existing independent calls. No key was given to the native
two-operation reader.

On each table B permutes the 12 keys. The true intermediate keys
therefore visit every independent A input once. B was correct on
46 starts and A on 34. Five passed both, since when B is right the
translated path calls A at exactly that key. Thus 46 + 34 − 5 = 75
starts passed at least one separate read. The native reader got 117
originals right with stops, so at least 117 − 75 = 42 passed despite
both standalone misses. At least 83 passed despite the A miss alone
or together with a B miss.

On 86 starts the native answer and both row rankings were correct.
Even within that subset at least 11 passed despite both standalone
misses. For the ten strict successes the lower bound is zero. The
saved counts cannot tell whether any of those ten had this property.
These comparisons concern what the reader returned on different
prompts. They cannot identify a hidden key, show that the rankings
caused the answer or establish transfer from the original alone.

The [component scorer](../../../../../tools/residual/reader_row_components.py)
checks the permutations, program alignment and controls across every
layout, seed, panel and full reading since the fork. The
[162 comparisons](row-components-221184.csv) give separate bounds
for each intersection. The [tests](../../../../../sss_tests/test_reader_row_components.py)
enumerate all three-start response sets consistent with the required
subsets. Use the same commands with 245760 once all later inputs exist.

```sh
python -BS -m unittest sss_tests.test_reader_row_components
D=docs/residual/reader-transfer/paired/substeps
python -BS -m tools.residual.reader_row_components 221184 | cmp - "$D/row-components-221184.csv"
```

## Reproduce the counts

Use the [layout replay](../../SUBSTEPS-ROW-REPLAY.md) through 221,184.
The [call scorer](../../../../../tools/residual/reader_row_calls.py)
at `0948067` verifies the common starts, oracle paths and controls.
The first command includes earlier comparisons. Keep only the two
new readings to reproduce this supplement.

```sh
D=docs/residual/reader-transfer/paired/substeps
python -BS -m tools.residual.reader_row_calls 221184 |
  awk -F, 'NR == 1 || $3 > 196608' | cmp - "$D/row-calls-221184.csv"
```

For the first table, a single first call appears twice in AA, AB,
BB and BA together. Divide the sum of valid first calls across
familiar and omitted by two. Check that the same calculation for
correct calls gives the exact standalone count. The
[caller](../../../../../sss_integration/reader_substeps_eval.py)
checks the symbol range and the stop before accepting a key. The
following also prints correct symbols, exact answers and both-correct
conflicts so the zeros can be checked independently.

```python
from pathlib import Path
import json
root = Path("docs/residual/reader-transfer/paired/substeps")
for seed in (7612, 7613, 7614):
    for arm in ("original", "fixed", "varying"):
        stem = f"longer-{seed}" if arm == "original" else f"rows-{seed}-{arm}"
        row = json.loads((root/f"{stem}-221184.json").read_bytes())["rows"][-1]
        assert row["step"] == 221184
        s = row["scores"]["fresh"]
        q, u = s["fields"]["30"], s["reuse"]["30"]["free"]
        z = q["stages"][-1]
        j = s["selection"]["conflict"]
        valid = sum(r["valid"] for r in u.values())
        assert valid % 2 == 0 and valid <= 2*z["stop"]
        assert sum(r["first"] for r in u.values()) == 2*z["exact"]
        print(seed, arm, q["block4"]["right"], z["parts"]["symbol"],
              z["stop"], valid//2, z["exact"], j["changed"], j["both"])
```
