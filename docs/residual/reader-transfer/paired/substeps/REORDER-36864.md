# When should the answer change?

**The fresh score for one packet reader dropped by five after a row
shuffle. It lost 156 correct answers and gained 151 others.** Only
80 of its 236 original successes survived. A second reader kept every
one of its 192 successes but also left 2,111 wrong responses
unchanged. These are different problems.

![Fresh packet readers after row and key edits. The staged 7612 reader kept 1,738 answers and got both key responses right on 1,727 pairs. No other reader exceeded 23 correct key pairs.](reorder-36864.svg)

Each run answers the same 2,304 fresh requests. The charts cover AA,
AB, BB and the withheld combination BA. Reordering the records leaves
the target fixed. Changing the starting key always changes it.
A correct response includes the answer and stop. A flip means at least
one of those two output tokens changed.

* **Direct 7612** changed its response only twice when the starting
  key changed. Neither pair had both responses right. Keeping an answer
  can be as simple as repeating a mistake.
* **Direct 7613** changed its response on 2,056 key edits, yet got both
  responses right on only 23. Direct 7614 managed 21 such pairs out of
  2,034 flips. Both readers also changed their responses on more than
  1,500 harmless reorderings.
* **Staged 7612** got the original, changed key and reordered table
  right together on 1,722–1,723 requests. Only **one** of those came
  from the 576 BA requests. Staged 7613 and 7614 could have passed
  at most 19 and 9 of the three-view groups respectively.

The clearest next test is to follow these same three responses on
familiar and BA programs separately at the next reading. If key
pairs improve, check whether the same requests also survive reordering.
This diagnosis leaves the [registered six-view tests](../../SUBSTEPS.md)
and stopping rules unchanged.

## What the columns measure

Compare the [paired 36,864-update histories](DIRECT-PACKET-36864.md).
Each seed shares starting weights across plans. Direct used all 36,864
updates on composition. Staged used 12,288 each on value, field and
composition. This matches total updates. Differences can reflect both
task order and composition exposure. The fresh and validation panels
are development data. This comparison uses no protected evaluation.

Kept, lost and gained compare correctness before and after reordering.
Original successes equal kept plus lost. Reordered successes equal
kept plus gained. [Five views](../BA-VIEWS.md) permute the original
requests across the four programs, so the reordered count equals the
six-view total minus five times original successes across all programs.
Same wrong counts unchanged wrong pairs after reordering. Subtract
order flips and kept from the number of groups. It does not require
all those groups to have produced one common answer.

Key both requires correct responses to the original and changed key.
Three views adds the reordered table. The public counts give bounds
because the two successful pairs can overlap. Within each family, both
sets are subsets of the original successes. Add the pair counts and
subtract original successes for a lower bound, raised to at least the
six-view successes. The smaller pair count is an upper bound.
Sum these bounds across familiar and BA. For staged 7612 on fresh
BA the pair counts are 1 and 16, with one six-view success, so the
three-view count is exactly one.

|Panel|Seed|Practice plan|Groups|Kept|Lost|Gained|Order flips|Same wrong|Key flips|Key both|Three views|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|practice|7612|staged|3072|2314|11|10|46|712|3059|2302|2299–2302|
|practice|7612|direct|3072|255|0|1|1|2816|2|0|0|
|practice|7613|staged|3072|271|82|77|852|1949|2393|38|0–38|
|practice|7613|direct|3072|301|767|164|2252|519|2763|432|8–289|
|practice|7614|staged|3072|181|104|115|1315|1576|1668|24|0–24|
|practice|7614|direct|3072|232|431|176|1975|865|2719|172|2–172|
|validation|7612|staged|2304|1738|5|10|33|533|2300|1723|1720–1723|
|validation|7612|direct|2304|191|0|1|2|2111|4|0|0|
|validation|7613|staged|2304|150|50|52|618|1536|1771|13|0–13|
|validation|7613|direct|2304|67|146|160|1708|529|2072|24|0–24|
|validation|7614|staged|2304|120|70|80|933|1251|1249|13|0–13|
|validation|7614|direct|2304|80|159|136|1519|705|2047|27|0–27|
|fresh|7612|staged|2304|1738|12|10|48|518|2301|1727|1722–1723|
|fresh|7612|direct|2304|192|0|0|1|2111|2|0|0|
|fresh|7613|staged|2304|160|52|51|612|1532|1737|19|0–19|
|fresh|7613|direct|2304|80|156|151|1706|518|2056|23|0–23|
|fresh|7614|staged|2304|116|72|83|883|1305|1151|9|0–9|
|fresh|7614|direct|2304|83|146|138|1532|689|2034|21|0–21|

## Rebuild

From the repository root the [reducer](../../../../../tools/residual/reader_substeps_reorder.py)
checks the histories, shared budgets and view census. Its
[tests](../../../../../sss_tests/test_reader_substeps_reorder.py)
match all 18 rows against the original order audit and reproduce the
chart and table.

```sh
python -BS -m tools.residual.reader_substeps_reorder
python -BS -m tools.residual.reader_substeps_reorder --svg > reorder-36864.svg
python -BS -m unittest sss_tests.test_reader_substeps_reorder
```
