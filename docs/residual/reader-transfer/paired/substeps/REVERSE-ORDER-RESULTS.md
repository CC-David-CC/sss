# Which B→A successes rule out running A then B?

**None of the 21 complete B→A successes on fresh tables could be explained by always executing A→B.** Across 36 evaluations of the same 576 groups, the readers passed 21 of 20,736 attempts. A group can count more than once. Reversing the instructions failed on the original key in 18 cases and on the changed key in the other three. Only once did a group pass consecutive checks for the same reader and schedule. No group did so across the final two. This rules out one shortcut for those passes. It leaves other shortcuts and chance open.

**Why check this?** Sometimes the same two operations give the same answer in either order. A reader that always performs the wrong order can still pass all six versions of a question. Eleven fresh groups have this property. Comparing total scores with eleven does not identify any of those groups. We checked which individual groups passed under both rules.

The question came up after the first varying-order result for reader 7613. On that branch the four fresh scores were **9, 1, 1, 2**. Of those, **0, 0, 0, 0** also passed with the operations reversed. This is a post hoc check on development questions. It does not change the [registered comparison](../../SUBSTEPS-ROW-ORDER.md).

[How the control works](REVERSE-ORDER-CONTROL.md) · [All 108 rows](reverse-order-counts.csv) · [Matched training results](ROW-196608.md)

## How to read each row

The four numbers in each series are for 159,744, 172,032, 184,320 and 196,608 updates. Each pass requires correct answers and stops on all six versions. The last two columns compare the same groups at **184,320 and 196,608**.

- **Also pass with reversal** counts groups that the reader and the reversed rule both solve. These successes cannot distinguish the rules.
- **Rule out reversal** counts groups the reader solves and the reversed rule fails. Each is evidence against perfect reversal on that group. Other shortcuts remain possible.
- **Kept** counts groups solved at both last readings. **Kept outside overlap** counts the subset that also rule out reversal.

Every seed and practice schedule uses the same tables within a panel. Adding rows would count the same questions repeatedly. The original schedule keeps the original fact order. Fixed gives each table one different order. Varying changes it each pass.

## Fresh tables

Each run uses 576 B→A groups. Perfect reversal passes 11 of them.

| Seed | Training order | All passes | Also pass with reversal | Rule out reversal | Kept | Kept outside overlap |
|---:|---|---:|---:|---:|---:|---:|
| 7612 | Original | 2 / 0 / 2 / 1 | 0 / 0 / 0 / 0 | 2 / 0 / 2 / 1 | 0 | 0 |
| 7612 | Fixed | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7612 | Varying | 0 / 1 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 1 / 0 / 0 | 0 | 0 |
| 7613 | Original | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7613 | Fixed | 0 / 0 / 0 / 2 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 2 | 0 | 0 |
| 7613 | Varying | 9 / 1 / 1 / 2 | 0 / 0 / 0 / 0 | 9 / 1 / 1 / 2 | 0 | 0 |
| 7614 | Original | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7614 | Fixed | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7614 | Varying | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |

## Validation tables

Each run uses 576 B→A groups. Perfect reversal passes 3 of them.

| Seed | Training order | All passes | Also pass with reversal | Rule out reversal | Kept | Kept outside overlap |
|---:|---|---:|---:|---:|---:|---:|
| 7612 | Original | 3 / 0 / 2 / 2 | 0 / 0 / 0 / 0 | 3 / 0 / 2 / 2 | 0 | 0 |
| 7612 | Fixed | 1 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 1 / 0 / 0 / 0 | 0 | 0 |
| 7612 | Varying | 1 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 1 / 0 / 0 / 0 | 0 | 0 |
| 7613 | Original | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7613 | Fixed | 0 / 2 / 1 / 2 | 0 / 0 / 0 / 0 | 0 / 2 / 1 / 2 | 1 | 1 |
| 7613 | Varying | 2 / 0 / 0 / 1 | 0 / 0 / 0 / 0 | 2 / 0 / 0 / 1 | 0 | 0 |
| 7614 | Original | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7614 | Fixed | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7614 | Varying | 1 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 1 / 0 / 0 / 0 | 0 | 0 |

## Practice tables

Each run uses 768 B→A groups. Perfect reversal passes 10 of them.

| Seed | Training order | All passes | Also pass with reversal | Rule out reversal | Kept | Kept outside overlap |
|---:|---|---:|---:|---:|---:|---:|
| 7612 | Original | 2 / 0 / 1 / 3 | 0 / 0 / 0 / 0 | 2 / 0 / 1 / 3 | 0 | 0 |
| 7612 | Fixed | 1 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 1 / 0 / 0 / 0 | 0 | 0 |
| 7612 | Varying | 2 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 2 / 0 / 0 / 0 | 0 | 0 |
| 7613 | Original | 0 / 1 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 1 / 0 / 0 | 0 | 0 |
| 7613 | Fixed | 1 / 0 / 1 / 1 | 0 / 0 / 0 / 0 | 1 / 0 / 1 / 1 | 0 | 0 |
| 7613 | Varying | 7 / 2 / 0 / 1 | 1 / 0 / 0 / 0 | 6 / 2 / 0 / 1 | 0 | 0 |
| 7614 | Original | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7614 | Fixed | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |
| 7614 | Varying | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 |

## Recheck the counts

The [diagnostic](REVERSE-ORDER-CONTROL.md#reproduction) matches each public checkpoint report to the private step logs. It pairs the group flags with the reversed rule by table and starting key. No additional training or reader calls were used. The public CSV contains counts. Reconstructing which individual groups passed requires the original logs.

The CSV also separates the cases distinguished by the original key from those only distinguished by the adjacent key. The initial retention columns are blank because this comparison starts at 159,744. At each later save, retention uses the preceding reading of the same schedule and seed.

Run the following at the repository root to check the arithmetic on all published rows.

```python
import csv
from pathlib import Path

base = Path("docs/residual/reader-transfer/paired/substeps")
with (base / "reverse-order-counts.csv").open(newline="") as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == 108
previous = {}
for row in rows:
    key = row["seed"], row["arm"], row["panel"]
    step = int(row["step"])
    c = {k: int(v) for k, v in row.items() if v.isdecimal()}
    assert c["reader"] == c["shared"] + c["reader_only"]
    assert c["reversed"] == c["shared"] + c["reversed_only"]
    assert c["groups"] == c["reader"] + c["reversed_only"] + c["neither"]
    assert c["reader_only"] == c["original_distinguishes"] + c["key_distinguishes"]
    if key in previous:
        last = previous[key]
        assert step == last["step"] + 12288
        assert c["retained"] == c["retained_shared"] + c["retained_distinct"]
        assert c["retained_distinct"] <= min(c["reader_only"], last["reader_only"])
        assert c["retained_shared"] <= min(c["shared"], last["shared"])
    else:
        assert step == 159744 and row["retained"] == ""
    previous[key] = c
assert len(previous) == 27 and all(r["step"] == 196608 for r in previous.values())
```
