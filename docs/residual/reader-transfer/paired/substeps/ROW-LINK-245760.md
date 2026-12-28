# How many answers can the next call use?

The [last layout reading](ROW-245760.md) separates three different
ways to answer BA. Ask for both operations at once. Ask B for its
value and translate the response into a key for A. Or ask B to emit
the key directly. The same 576 fresh starts are used throughout.
These are retrospective comparisons of the existing development
probes. No reader received an additional hint or update.

## A legal key is rare even with accurate row rankings

At 245,760 updates, **one of nine readers returned one correct stopped
key** on the direct prompt. No direct key led to a complete BA path.
The [221,184 report](ROW-LINK-221184.md) had zero correct keys.

Each row covers 576 A and 576 B requests. Rank means the correct row
ranked first at block four. Symbol counts correct keys ignoring stop.
Stop counts correct stops independently. Valid requires an in-range
key and a stop. Exact also requires the right key. For the last two
columns, prompt 29 requests the destination and prompt 30 the next
key. Among 1,072 starts where they differ, Changed counts a different
predicted symbol across prompts. Both requires both stopped answers
correct.

|Seed|Layout|Rank|Symbol|Stop|Valid|Exact|Changed|Both|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|7612|Original|1119|0|1152|0|0|43|0|
|7612|Fixed|1133|0|1152|0|0|179|0|
|7612|Varying|1116|1|1152|1|1|26|0|
|7613|Original|1145|0|1152|1|0|347|0|
|7613|Fixed|1146|0|1152|0|0|135|0|
|7613|Varying|1152|0|1152|0|0|54|0|
|7614|Original|1145|0|1152|0|0|5|0|
|7614|Fixed|1144|0|1150|0|0|19|0|
|7614|Varying|1014|0|1152|0|0|62|0|

The one correct key came from a B request on 7612 varying. On
7613 varying, the reader ranked the correct row first and stopped
on all 1,152 single requests but never produced a valid stopped key.
On the two-operation BA prompt it missed the first ranking on all
576 starts. Neither score reveals which key had the highest logit
within the key alphabet. The [separate replay](../../SUBSTEPS-KEY-RANK.md)
tests that question on earlier field readers with a different history.

## Does passing a value help?

On prompt 26, Value requires a correct stopped B value. A caller
converts the returned value to a key for A. Path requires both
answers correct, while Final accepts the right stopped answer
after any legal handoff. Shift advances the returned key by one
modulo twelve. Start uses the initial key again. First, Second
and BA come from one native two-operation prompt. They count
correct first and second rankings and a correct stopped answer.
The caller joins existing responses and never supplies a true
key to the native reader.

|Seed|Layout|Value|Path|Final|Shift|Start|First|Second|BA|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|Original|39|2|44|53|35|572|23|18|
|7612|Fixed|40|3|43|53|52|576|57|42|
|7612|Varying|39|2|54|37|49|576|1|2|
|7613|Original|51|4|49|38|50|361|80|65|
|7613|Fixed|50|2|52|42|43|408|263|166|
|7613|Varying|39|1|54|49|50|0|10|16|
|7614|Original|39|1|47|49|6|550|0|13|
|7614|Fixed|39|0|45|50|12|575|0|4|
|7614|Varying|40|3|52|54|65|557|0|13|

**At most four of 576 translated paths worked** in any reader.
For varying 7613, translation gave 54 correct finals but just
one correct path. The two controls gave 49 and 50 finals.
For varying 7614 the controls both beat translation. Passing a
directly emitted key instead gave zero correct finals throughout.

For the varying layouts, between **508 and 537** starts for 7612,
**502 and 537** for 7613 and **512 and 536** for 7614 met all
three conditions below, using the [same-start bounds](ROW-CALLS.md).

1. B returned both the correct value and the correct key at 24,576 and missed both at 245,760.
2. BB still passed the original, changed key and reordered table at 245,760.
3. Native BA failed on the original at 245,760.

These [54 comparisons](row-calls-245760.csv) include the two
final readings across practice, validation and fresh tables. The
bounds describe behavior at the endpoints. They cannot establish
when the independent calls stopped working or why.

## When both individual calls miss

For fixed 7613, **at least 77 of 576 starts passed native BA
despite both standalone value calls failing**. Score A at the
true intermediate key independently of what B returned, as in
the [earlier component analysis](ROW-LINK-221184.md#did-native-ba-ever-work-where-both-separate-calls-failed).
B maps the twelve keys one to one on each table. Visiting the
true intermediate keys therefore visits every A input once.
B succeeded on 50 starts and A on 41. Both succeeded on two,
because after a correct B the translated path calls A at the true
key. So 50 + 41 − 2 = 89 passed at least one separate read and
487 missed both.

Native BA succeeded on 166 starts. Even if all 89 were among them,
166 − 89 = 77 successes would remain. Requiring both native ranks
correct leaves 143 successes and a lower bound of 54. For the 14
strict groups the lower bound is zero. The [component bounds](row-components-245760.csv)
cannot tell which starts these were. Different requests can elicit
different correct responses from the same weights. This does not
identify a hidden key or show that any ranking caused an answer.

## Reproduction

Use the [layout replay](../../SUBSTEPS-ROW-REPLAY.md) through 245,760.
The [call scorer](../../../../../tools/residual/reader_row_calls.py)
and [component scorer](../../../../../tools/residual/reader_row_components.py)
check the earlier readings too. Filter the two final readings to
compare with these supplements.

```sh
D=docs/residual/reader-transfer/paired/substeps
python -BS -m unittest sss_tests.test_reader_row_calls sss_tests.test_reader_row_components
python -BS -m tools.residual.reader_row_calls 245760 |
  awk -F, 'NR == 1 || $3 > 221184' | cmp - "$D/row-calls-245760.csv"
python -BS -m tools.residual.reader_row_components 245760 |
  awk -F, 'NR == 1 || $1 > 221184' | cmp - "$D/row-components-245760.csv"
```

For the first table each independent first call occurs twice
across AA, AB, BB and BA. Divide valid first calls by two and
cross-check the same identity for correct first calls. The
[caller](../../../../../sss_integration/reader_substeps_eval.py)
requires both an in-range key and a stop.

```python
from pathlib import Path
import json
root = Path("docs/residual/reader-transfer/paired/substeps")
for seed in (7612, 7613, 7614):
    for arm in ("original", "fixed", "varying"):
        stem = f"longer-{seed}" if arm == "original" else f"rows-{seed}-{arm}"
        row = json.loads((root/f"{stem}-245760.json").read_bytes())["rows"][-1]
        assert row["step"] == 245760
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
