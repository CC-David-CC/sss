# Which two-call answers survived an edit?

After eight composition updates, reader 7612 changed its final
response on **84 of 96** fresh key changes. Only **12** pairs
had two correct paths. Three more pairs had two correct finals
despite a wrong handoff. On the other 69 changes at least one
final was wrong. With rows shuffled instead, it repeated 87
responses. **48 were repeated mistakes.**

This is a retrospective breakdown of the [early replay](SWITCH-EARLY.md).
An external caller asks B for a key and A for the value at the
returned key. Every path needs both answers and both stops.
The caller never supplies the true key in these tables.

## Same 96 starts per row

Original counts correct paths on the unchanged BA request. Each
edit column counts starts with a correct path on **both** versions.
Changing the starting key or either operation must change the
answer. Shuffling rows must preserve it. Alternative changes the
starting key and first operation together to reach the same
intermediate key. Strict still requires all six paths.

|Offset|Seed|Panel|Original|Key|First|Second|Order|Alternative|Strict|
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
|8|7612|fresh|39|12|13|17|37|37|2|
|8|7612|validation|37|17|19|21|34|37|2|
|8|7613|fresh|77|60|62|64|72|76|43|
|8|7613|validation|77|61|62|66|71|74|41|
|8|7614|fresh|70|52|46|62|58|62|25|
|8|7614|validation|69|48|48|64|57|62|27|
|32|7612|fresh|2|0|1|0|1|2|0|
|32|7612|validation|1|0|0|0|1|1|0|
|32|7613|fresh|0|0|0|0|0|0|0|
|32|7613|validation|0|0|0|0|0|0|0|
|32|7614|fresh|4|1|1|0|2|4|0|
|32|7614|validation|3|0|0|0|0|3|0|

By +32 the same low paired accuracy concealed different failures.
On fresh key edits 7613 failed to admit two second calls on all
96 pairs. Reader 7614 admitted both calls on 94 pairs and changed
its final response on 58 of those. Just one pair had both paths
right. These counts cannot identify the effect of a particular
training loss. Each panel reuses eight development tables with
twelve starts per table. The edits overlap and the two panels
have been examined repeatedly.

## Reproduce from the repository root

Use [the generator and oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and the [registered replay](../../SUBSTEPS-SWITCH-EARLY.md). The
[reducer](../../../../../tools/residual/reader_switch_pairs.py)
pins all three aggregates from `2f8eb61` and reruns the original
verifier. It needs no model or individual outputs.

```sh
python3 -BS -m unittest sss_tests.test_reader_switch_pairs
python3 -BS -m tools.residual.reader_switch_pairs
python3 -BS -m tools.residual.reader_switch_pairs --all > pairs.csv
```

The full export has 5,760 rows covering eight readings, three
seeds, two panels, four programs, six callers and five edits.
Use `self_full` for the free path. Compare with the value bridge,
restricted keys, toggled keys and the supplied true or swapped
key. For each edit the final five columns partition 96 pairs.

* **paths** counts two correct paths.
* **finals_only** counts two correct finals with at least one incorrect handoff.
* **behavior_only** counts accepted pairs that flipped or stayed
  equal as required but missed at least one final.
* **opposite** counts accepted pairs that behaved the other way.
* **rejected** counts pairs missing at least one valid stopped
  handoff. Matching failure markers give no invariance credit.

Flips compare the complete final token pair, including the stop.
The [tests](../../../../../sss_tests/test_reader_switch_pairs.py)
check the edit permutations and inconsistent counts. The key edit
cycles through every start. Each operation edit and alternative
path maps onto a full census of another program, and reversing
that edit recovers the same pairs. Subtracting those four final
totals and the originals from the six-view total gives the
reordered final count. The saved pair counts directly measure
overlap. No independence assumption or additional training is needed.
