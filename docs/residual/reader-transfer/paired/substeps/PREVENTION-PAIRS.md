# Can the same caller still handle an edit?

**At +32, reader 7614 with late practice solved 42 of 96 fresh
paths. Only 16 of those also worked when the starting key changed,
29 when the rows moved, and two across all five edits.** By +128,
no reader in any condition passed both paths on a changed key,
changed instruction or row shuffle on either panel.

The [practice schedules](../../SUBSTEPS-PREVENTION.md) teach two
separate calls. In the target condition B should return a key and
A should return a value. A caller asks for each in turn. Changing
the first instruction to A tests an A key. Changing the second
instruction to B tests a B value. These are the two roles in the
swapped practice control. An alternative path keeps the destination
key fixed while changing the first instruction and starting key.
Only reordering the rows leaves both instructions and the starting
key unchanged. This analysis uses the recorded development
observations from `d6d8a9c`. We specified the breakdown during the
run before reading the new scores.

## Fresh paths at +32

Original counts the free B→A path on the initial request. Each
edit column requires a correct path on that request **and** the
edited request. A change to the key or either instruction requires
a different final answer. Order and Alternative require the same
answer. All columns use the same 96 starts within a reader.

|Practice|Reader|Original|Key|First|Second|Order|Alternative|Strict|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|sham|7612|1|0|0|0|0|1|0|
|sham|7613|0|0|0|0|0|0|0|
|sham|7614|3|0|0|0|0|2|0|
|early|7612|28|8|7|16|22|26|0|
|early|7613|13|2|2|4|6|11|0|
|early|7614|1|0|0|0|0|1|0|
|late|7612|17|5|3|8|14|16|0|
|late|7613|11|2|1|3|8|6|0|
|late|7614|42|16|19|23|29|37|2|
|swap_early|7612|28|8|8|17|26|23|1|
|swap_early|7613|4|1|0|1|0|3|0|
|swap_early|7614|5|1|1|0|2|3|0|
|swap_late|7612|33|9|9|19|30|32|1|
|swap_late|7613|18|4|1|8|14|14|0|
|swap_late|7614|38|11|17|23|23|33|1|

Reader 7612 reached 28 originals under both early conditions. The
swapped prompts gave four more order pairs and three fewer
alternative pairs. Matching original counts can hide differences
between reordering the evidence and reaching it another way.

## Scoring the same starts

Each edit has 96 pairs per reader and panel. Both calls must succeed
with a stop on both versions. The five edits share the original
requests. Their counts cannot be added to count distinct starts.
The strict score requires the original and all five edits together.
Practice used no BA questions. The two development panels have been
inspected repeatedly. They share training histories and each table
contributes twelve starting keys.

The [probe](../../../../../sss_integration/reader_switch_probe.py)
already checked that when the free answer is a key, restricting the
same logits to key IDs generates that key and the same stop. A
successful restricted call passes exactly the key a correct caller
would supply. The second call reuses the same table of predictions.
These inclusions hold separately on the original and edit, hence
also when both must pass. We can count four disjoint cases by
subtraction, without recovering any individual record.

|Column|Outcome on the pair|
|---|---|
|paths|Both free paths pass|
|restriction_gain|Restricting the first answer to key IDs rescues the pair|
|supply_only|Only supplying the correct intermediate on each request rescues the pair|
|still_failed|At least one second answer fails even given the correct key|

The assisted counts diagnose access. Only the free caller earns
unassisted credit. Restriction can also change the generated stop
when the first symbol changes. Supplying the key removes the need
for the first stop. The opposite key control toggles its low bit.
That invalidates the first answer by construction, so compare
**finals** on both requests under that control.

Separately, the [edit checks](SWITCH-PAIRS.md) partition the same 96
pairs by behavior. Along with paths, they count correct finals
despite a wrong handoff, an expected response change or repetition
with at least one error, the opposite behavior, and rejection of
at least one handoff. Response comparisons include the stop.
The column `lost` counts original path successes that fail the edit.
This is a within-reading comparison. The aggregates do not show which
individual edited pairs changed across practice conditions.

## How much did supplying the next key help?

The table below counts **edit comparisons**, with all three readers,
both panels and five edits per start. The first four counts on each
row sum to 2,880. Wrong finals counts pairs of correct final answers
when supplied the incorrect key. Behavior only and Rejected describe
the free caller. Each row weights every reader and panel equally.
The default export below separates them.

|Update|Practice|Free|Added by restriction|Added by true key|Still failed|Wrong finals|Behavior only|Rejected|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|32|sham|7|20|592|2261|54|477|1973|
|32|early|215|29|515|2121|44|1248|836|
|32|late|390|6|554|1930|31|1717|67|
|32|swap_early|210|14|488|2168|43|1188|766|
|32|swap_late|487|7|595|1791|30|1674|70|
|64|sham|0|9|228|2643|87|2|2868|
|64|early|0|17|325|2538|68|18|2852|
|64|late|30|16|326|2508|77|1000|921|
|64|swap_early|0|14|336|2530|79|252|2306|
|64|swap_late|57|3|246|2574|82|996|837|
|128|sham|0|5|117|2758|76|0|2880|
|128|early|0|3|137|2740|77|0|2880|
|128|late|2|10|140|2728|82|481|1822|
|128|swap_early|0|9|189|2682|74|0|2880|
|128|swap_late|1|4|131|2744|88|532|1630|

At +32 the swapped late practice gave **487** free successes
against **390** with late target practice. Only six more target
pairs passed with a key-only vocabulary. Supplying the true key
added 554, but 1,930 pairs still failed. Even the second call
with a correct input often missed at least one answer.

At +64 the late target caller changed or repeated its response
as expected on 1,000 accepted pairs with at least one wrong final.
Only 30 pairs passed both paths. At +128 the only free successes
were on alternative paths. Correct behavior alone gives little
evidence of correct computation here.

## Reproduce

Use the [original generator and oracle](../../../../../sss/suites/ascii_school/reader_compose.py)
and [replay checks](../../SUBSTEPS-PREVENTION-REPLAY.md). The
[reducer](../../../../../tools/residual/reader_prevention_pairs.py)
verifies three aggregate digests and their parent records.
Run from the repository root.

~~~sh
python3 -BS -m unittest sss_tests.test_reader_switch_pairs sss_tests.test_reader_prevention_pairs
python3 -BS -m tools.residual.reader_prevention_pairs
python3 -BS -m tools.residual.reader_prevention_pairs --all
~~~

The default prints 450 BA rows for +32, +64 and +128. The full
export includes all four programs at eight readings, 4,800 rows.
Both include every reader, panel, schedule and edit.
