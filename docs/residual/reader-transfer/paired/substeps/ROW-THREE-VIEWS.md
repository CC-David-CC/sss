# Did the same answers survive both edits at both readings?

**Yes for at least 1,566 of 1,728 fresh familiar groups on reader
7613 with varying practice layouts.** With a fixed rearrangement
the upper bound was 414. The difference was at least 1,152 groups,
even without knowing which individual groups passed each edit.

This additional analysis followed the [interim report](ROW-172032.md).
We ask whether the **same starting request** passed its original,
a changed key requiring a different answer, and a reordered table
requiring the same answer, at both 159,744 and 172,032 updates.
Each of the six responses needs the correct symbol and stop.
These three views keep the requested operations unchanged.
The [registered strict test](../BA-VIEWS.md) also changes operations
and remains separate. Neither criterion establishes an internal mechanism.

## Bounds by reader and table set

The last two columns bound the difference between varying and fixed
practice layouts. A range spanning zero leaves the sign unresolved.
These are count bounds, with no sampling or independence assumption.
Familiar and omitted BA denominators are 2,304 and 768 on practice
tables, 1,728 and 576 on each development panel.

|Seed|Panel|Orders|Original|Fixed|Varying|Min difference|Max difference|
|---:|---|---|---:|---:|---:|---:|---:|
|7612|practice|familiar|2142–2223|2152–2241|2285–2294|44|142|
|7613|practice|familiar|61–356|63–1175|2278–2294|1103|2231|
|7614|practice|familiar|2218–2260|2171–2242|2252–2282|10|111|
|7612|practice|omitted|0|0–1|0|-1|0|
|7613|practice|omitted|0–1|0–5|0|-5|0|
|7614|practice|omitted|0|0|0|0|0|
|7612|validation|familiar|1382–1576|1586–1675|1671–1693|-4|107|
|7613|validation|familiar|0–12|5–392|1542–1642|1150|1637|
|7614|validation|familiar|1585–1659|1587–1670|1711–1719|41|132|
|7612|validation|omitted|0–4|0–2|0|-2|0|
|7613|validation|omitted|0–4|0–1|0|-1|0|
|7614|validation|omitted|0|0|0|0|0|
|7612|fresh|familiar|1326–1580|1571–1664|1675–1704|11|133|
|7613|fresh|familiar|0–15|6–414|1566–1662|1152|1656|
|7614|fresh|familiar|1593–1662|1556–1656|1698–1715|42|159|
|7612|fresh|omitted|0–3|0–1|0|-1|0|
|7613|fresh|omitted|0–1|0–2|1–2|-1|2|
|7614|fresh|omitted|0|0|0|0|0|

Every fresh familiar lower difference is positive. On validation
the effect is unresolved for 7612. For omitted BA the varying
readers kept **at most two fresh groups in total** across the three
histories. This contrast separates robust answers to familiar
instructions from executing a new order of operations.

Across the three histories, varying kept at least 4,939 fresh
familiar groups and fixed kept at most 3,734. Counting each seed
and start once and dividing by [successful wall seconds](rows-172032/rates.csv)
gives at least 2.08 such groups per second for varying and at most
1.60 for fixed, rounded outward. These counts include groups that
may already have passed before the fork. The rates exclude gaps,
share evaluation tables across seeds and do not count distinct new
tables learned. The [original cost accounting](ROW-172032.md#work-and-reproduction)
includes retries and gaps in the combined rate.

## Reproduce

Replay the [interim tables](../../SUBSTEPS-ROW-REPLAY.md) first.
Within a reading both kinds of correct pair are subsets of the exact
originals. Their overlap is at least the sum of their sizes minus the
number of correct originals. The [single-reading bounds](../../../../../tools/residual/reader_substeps_lag_panels.py)
also use the other edits and strict totals. Across readings the same
inclusion argument applies to the full panel. The known strict
intersection must fit inside the three-view intersection, and the strict
union must fit inside the three-view union. The
[retention calculation](../../../../../tools/residual/reader_substeps_program.py)
uses both restrictions. Subtracting opposite bounds avoids assuming
that the layouts solved the same requests.

Run from the repository root with Python and its standard library.
The same calculation with `end = 196608` will compare 184,320 and
196,608 after both readings are complete. It supplements the
[original reorder comparison](../../SUBSTEPS-ROW-ORDER.md).

```python
from csv import DictReader
from pathlib import Path
from tools.residual.reader_substeps_program import retained, span

end = 172032
d = Path(f"docs/residual/reader-transfer/paired/substeps/rows-{end}")
with (d/"readings.csv").open() as f:
    data = {(r["panel"], r["orders"], r["seed"], r["arm"], int(r["step"])): r
            for r in DictReader(f)}

def bounds(panel, family, seed, arm):
    a, b = (data[panel, family, seed, arm, t] for t in (end-12288, end))
    assert a["total"] == b["total"]
    assert int(a["strict"]) == int(b["lost"]) + int(b["retained"])
    def interval(row):
        return int(row["key_order_min"]), int(row["key_order_max"])
    return retained(int(a["total"]), interval(a), interval(b),
                    int(a["strict"]), int(b["strict"]), int(b["retained"]))

for panel in ("practice", "validation", "fresh"):
    for family in ("familiar", "omitted"):
        for seed in ("7612", "7613", "7614"):
            x, y, z = (bounds(panel, family, seed, arm)
                       for arm in ("original", "fixed", "varying"))
            print(seed, panel, family, span(x), span(y), span(z),
                  z[0]-y[1], z[1]-y[0], sep="|")
```
