# Requiring a key did not restore a reliable second read

Before composition practice, each packet reader completed **576 of 576**
fresh B→A paths when an external caller asked B for a key and passed it
to A. After 3,072 composition updates the free B response was never a
legal key. Restricting B to the twelve legal keys recovered **two
complete paths per reader** and **zero complete groups** across edits.
Only seed 7613 beat both key controls on both panels. Even a supplied
correct key left A with 20 to 45 correct fresh responses.

These are six frozen measurements on three histories. The
[registered comparison](../../SUBSTEPS-KEY-RANK.md) used an external
caller for the two reads. Native two-operation answers were measured
separately. Nothing here estimates a ceiling or shows that information
has been erased.

## Which key ranks highest?

Each row below covers 576 starts on 48 tables after the switch.
**Row** counts correct top-ranked B rows on the direct key prompt.
**Full** uses all 32 symbols. **Best key** scores the highest logit
among IDs 0–11. **Stopped** requires the correct key and the stop
regenerated from that key. The shifted target toggles the true key's
low bit. The other control always returns key zero and stops, scoring
48 on every row. **Row forced** and **Wrong row** score stopped keys
after supplying the correct or an incorrect prompt attention position.
The last columns average the true key minus the best other key and
the best key minus the best non-key, in logits.

|Seed|Panel|Row|Full legal|Full exact|Best key|Stopped|Shift|Shift stopped|Row forced|Wrong row|Key gap|Type gap|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|fresh|576|0|0|41|41|76|76|41|53|-2.27|-7.67|
|7612|validation|576|0|0|46|46|68|68|46|55|-2.19|-7.72|
|7613|fresh|576|0|0|64|64|45|45|64|56|-2.45|-9.09|
|7613|validation|576|0|0|55|55|50|50|55|64|-2.46|-9.21|
|7614|fresh|576|0|0|30|30|74|74|30|49|-2.97|-7.28|
|7614|validation|574|0|0|27|27|71|71|28|48|-2.87|-7.31|

All six full and restricted B decodes stopped on every start.
There were no maximum ties for either comparison on Self. On the
536 fresh starts where key and destination conflicted, the restricted
choice matched the key 39, 58 and 28 times and the destination 40, 39
and 41 times in seed order. Giving the correct position never beat
both the ordinary and wrong-position counts. The [A results](key-rank/decoding.csv)
also show a control advantage only for 7613 on both panels. Its
stopped A counts were 56 fresh and 57 validation against shifted
counts of 46 and 51. See [all control decisions](key-rank/controls.csv).

## Which call fails?

![Two calls on the same starts before and after the switch](key-rank/components.svg)

Each bar separates correct first responses from A responses at the
true intermediate key. With restricted B on fresh tables, the
[component counts](key-rank/components.csv) for 7612 were 2 both,
39 B alone, 36 A alone and 499 neither. For 7613 they were
2, 62, 18 and 494. For 7614 they were 2, 28, 43 and 503.
The correct first response determines exactly which A call follows,
so this intersection is observable without assuming independent errors.

The first two columns after panel score individual value calls.
**Value path** converts the B value to a key. **Full path** and
**Restricted** ask B directly for the key. **Toggled** changes the
accepted restricted prediction before forwarding it. **Wrong row**
uses the incorrect B attention position and the restricted decoder.
All five path counts require both stopped responses. **Final** scores
only the restricted caller's final answer. **All views** requires
both calls on the original and five edits. **Native** scores the
unchanged two-operation request, with its own strict final-answer test.

|Seed|Panel|B value|A if true|Value path|Full path|Restricted|Toggled|Wrong row|Final|All views|Native|Native strict|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|fresh|19|38|1|0|2|7|3|39|0|45|1|
|7612|validation|16|43|1|0|2|7|5|45|0|45|1|
|7613|fresh|18|20|0|0|2|2|1|46|0|27|0|
|7613|validation|28|18|1|0|3|0|6|50|0|24|0|
|7614|fresh|71|45|9|0|2|5|6|42|0|51|0|
|7614|validation|57|63|10|0|2|4|8|43|0|45|0|

For example, 7613 returned 46 correct fresh final answers with the
restricted caller, including 44 after incorrect first calls. When given
the deliberately swapped true intermediate key, A returned the
original target 53, 53 and 47 times on fresh tables, and followed
the changed key to its own target 38, 20 and 45 times. These are
distinct targets by construction. No reader passed the [registered
path comparison](key-rank/utility.csv). On familiar AB, the same
restricted caller completed just 1, 2 and 4 fresh originals.
The failure extended to an order used in practice.

Changing the starting key flipped 423, 356 and 431 restricted BA
final responses on the fresh panel. **Zero pairs had both paths
correct** for any reader. Reordering the same records flipped 183,
292 and 280 responses and left only 1, 0 and 2 pairs with both paths
correct. The [call table](key-rank/calls.csv) includes instruction
changes, alternative paths and accepted pairs. The [joint table](key-rank/joint.csv)
separates location, key identity, stop and second response.

Native BA also had zero correct second locations on fresh originals
for each seed. Its first location was correct 576, 576 and 26 times,
respectively. This uses the original native stage readings in the
[switch records](switch-49152-52224.jsonl), distinct from single-call
B attention. In particular, 7614's correct standalone B rank does
not establish a correct first location inside a composed prompt.

## Retention and cost

Before the switch, B returned the correct stopped key on all 576
starts per panel for every seed. The restricted fresh caller passed
571, 576 and 576 complete BA groups. All of those groups were lost.
Of the 576 original paths per reader, two were retained and 574 lost
on fresh, with zero gains. On validation the retained counts were
2, 3 and 2, also with zero gains and no retained strict groups.
The [480 matched transitions](key-rank/retention.csv) use the same
starts before and after practice. The [within-state comparisons](key-rank/pairs.csv)
pair callers on those same starts.

The [adapter clocks](key-rank/timing.csv) totalled 4,255.89 seconds
over six serial replays, including 2,685.36 seconds for the original
assessments. The two additional panels took 128.11–128.48 seconds
each per state. [External timings](key-rank/overhead.csv) separately
record three child transfers (46.54 seconds combined), dispatch
through return including guard checks, and verification through
handback. Parent files were already staged. Summed work including
those costs was 4,354.71 seconds, excluding gaps and subsequent
table production. The exhaustive census reuses responses across
paths. These clocks do not measure interactive latency.

## Reproduction and limits

Start with the [field endpoints](p4-49152.jsonl) after 12,288 value
and 36,864 field updates. Follow each with its own child after 3,072
AA, AB and BB updates. No BA practice entered these histories. Each
reader has 30,451,712 parameters. The [replay instructions](../../SUBSTEPS-KEY-REPLAY.md)
give the generator, checks and commands for adapter `4047a1c` and
the table code through `a2b3b5d`. Use the original deterministic
FP32 stack with PyTorch 2.7.1+cu118 and batches of 32. All six restored
the expected model, reproduced the initial assessment including
memberships, and retained the same model digest after diagnosis.
The [aggregate record](key-rank/summary.json) excludes individual
memberships. Checking the joins from scratch requires private replay.

The validation and fresh panels are separate, repeatedly examined
development data. The twelve starts on one table are related. Three
matched seeds reveal disagreement and do not support a population
estimate. These endpoints cannot date the decline. A separate
[early replay](../../SUBSTEPS-SWITCH-EARLY.md) specifies the intermediate
checks and the [timeline method](../../SUBSTEPS-SWITCH-TIMELINE.md)
describes their limits. No blind data were opened.
