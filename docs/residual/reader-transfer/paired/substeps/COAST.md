# Resetting AdamW cost all three readers more paths after eight updates

The new lesson alone had already disrupted a two-call skill in
[SIGNAL](SIGNAL.md). We replayed the switch from every 49,152-update
field checkpoint. **Keeping optimizer history gave 47, 74 and 90
correct fresh paths out of 96 after eight answer updates. Resetting
it gave 32, 38 and 56.** All three comparisons went the same way on
validation too. By update 128 every reader applying new answer
gradients scored zero paths under every optimizer treatment.

Old optimizer state could also move a reader away from a solution.
One reader lost 14 fresh paths in eight steps with **zero new
gradients applied**. The other two lost none. This seed dependence
matters for the [primary comparison](../../SUBSTEPS-COAST.md).

## How to read the test

Each starting reader had 30,451,712 parameters. We asked B for a
key, required it to stop, then gave its key to A and required the
correct stopped value. A path needs both answers on the same start.
The A control supplies the true key. A correct final value after
a wrong key earns no path credit. The strict test adds five edits.

Each reader saw the same first 128 batches of eight familiar AA, AB
or BB questions in all six conditions. These are single combined
prompts. B→A used two separate calls in assessment only. Neither
development panel entered practice. There are 96 starts per reader
on each panel. All six conditions began with 96 paths on both.

|Update rule|What happens after computing the answer gradient|
|---|---|
|Frozen|Skip the optimizer step|
|Decay|Clear both moments once, keep the clock and apply explicit zero gradients|
|Coast|Keep both moments and the clock and apply explicit zero gradients|
|Answer|Apply the new gradient with inherited state|
|Clear first|Clear only the first moment once and apply new gradients|
|Reset|Clear both moments and restart the clock before applying new gradients|

## The new gradient and the old state had different effects

![Fresh counts and displacement by reader after eight composition updates](coast-fresh.svg)

![Validation counts and displacement by reader after eight composition updates](coast-validation.svg)

The entries below count successes out of 96 in seed order 7612,
7613 and 7614. Each comparison uses the same starting weights,
questions and evaluation starts within a seed.

|At +8|Fresh B|Fresh A given the key|Fresh path|Validation B|Validation A given the key|Validation path|
|---|---|---|---|---|---|---|
|Frozen|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|
|Decay|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|
|Coast|87 / 96 / 96|91 / 96 / 96|82 / 96 / 96|88 / 96 / 96|92 / 96 / 96|84 / 96 / 96|
|Answer|74 / 91 / 92|57 / 78 / 94|47 / 74 / 90|74 / 93 / 92|55 / 79 / 95|41 / 77 / 91|
|Clear first|85 / 91 / 92|61 / 78 / 94|55 / 74 / 90|83 / 93 / 92|59 / 79 / 95|54 / 77 / 91|
|Reset|68 / 78 / 79|45 / 47 / 68|32 / 38 / 56|68 / 75 / 78|46 / 50 / 70|31 / 38 / 55|

**Primary result.** On Coast minus Decay, 7612 lost 9 B keys and
14 paths on fresh tables, 8 keys and 12 paths on validation.
The other four reader-panel comparisons tied. Neither outcome
met the registered common-direction rule. Decay and Frozen tied
on all seven measured outcomes at every reading.

**Using the new gradients.** Answer minus Coast lost 3–14 B keys,
1–37 true-key A answers and 5–43 paths at +8. All six comparisons
were negative on each metric and on strict paths. This direction
held at +32 and +128. These differences compare training trajectories.
They cannot partition a single update into additive causes.

**Changing the initial state.** At +8 Reset minus Answer lost
6–18 B keys, 9–31 true-key A answers and 10–39 paths. For instance,
on validation for 7612, Reset kept 30 of Answer's 41 paths, lost
11 and gained one. Reset also lost 23–39 paths relative to Clear
first. It changes the second moment and bias-correction clock
together. Clearing only the first moment bought 7612 eight fresh
paths and 13 validation paths over Answer. The other two readers
tied on count. The small early benefit did not persist.

## One reader still found every row as its keys disappeared

|Fresh paths|+1|+8|+32|+128|
|---|---|---|---|---|
|Frozen and Decay, each|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|96 / 96 / 96|
|Coast|96 / 96 / 96|82 / 96 / 96|19 / 96 / 96|13 / 96 / 96|
|Answer|95 / 96 / 96|47 / 74 / 90|1 / 0 / 3|0 / 0 / 0|
|Clear first|95 / 96 / 96|55 / 74 / 90|1 / 0 / 3|0 / 0 / 0|
|Reset|91 / 96 / 96|32 / 38 / 56|1 / 0 / 0|0 / 0 / 0|

At +128 on Coast, 7612 still ranked the correct B row first
and stopped on all 96 fresh starts. It emitted only **16 legal
keys**, 14 correct. Supplying A with the correct key gave 87
answers. Restricting the first output to keys raised the path
total from 13 to 58. There were 37 free paths on validation.
The other two readers still completed 96 on each panel.

This reader moved further under Coast. At +8 the distance from the
parent divided by its weight norm was 0.50350%, 0.01786% and
0.00955%, respectively. At +128 it was 1.04241%, 0.05104% and
0.04155%. Decay alone reached 0.03814% for all three. These norms
measure displacement. They do not identify which weights matter.

Under all three rules applying new gradients, by +32 there were at
most three paths and zero strict paths for any reader on either
panel. The Clear first advantage over Answer reversed by one path
on 7614 validation. At +128 all these rules stopped on every B
request but emitted **zero legal keys**. Even supplying the true
key to A gave only 6–18 correct answers per 96.

## What to keep for the next lesson

Clearing the first moment did yield 1–4 more correct native AB
answers than Answer on each reader and panel at +128. The counts
were still just 7–12 of 96. No such shared direction appeared on
AA or BB. This is weak evidence for progress on the new task,
alongside a complete loss of the old path.

Keep the inherited state as a reference. Test short reminders
of the two separate calls, measure on the same starts while the
reminders are present and after withdrawal, and track native skills
alongside retention. These five early readings do not settle later
recovery, and three seeds with reused tables cannot establish a
general optimizer preference.

## Evidence and elapsed seconds

The [replay](../../SUBSTEPS-COAST-REPLAY.md) and
[analysis](../../SUBSTEPS-COAST-CONTRASTS.md) specify the controls.
All three restart checks and 18 branches completed on the first live
attempt. Answer reproduced the 128 earlier update records per seed
and all five measured states. The [7612](coast-7612.json),
[7613](coast-7613.json) and [7614](coast-7614.json) aggregate files
back the [two-call readings](coast-series.csv),
[native readings](coast-native.csv), [matched starts](coast-pairs.csv),
[signed effects](coast-effects.csv), [directions](coast-signs.csv)
and [weight movement](coast-motion.csv).

|Seed|Setup|Load|Split|Restore|Train|Probes|Verify|Other|Total|Launch to exit|After exit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|7612|6.056|2.278|4.229|7.186|86.565|458.118|1.308|0.620|566.361|575.245|10.948|
|7613|6.260|2.329|4.132|7.410|87.043|460.317|1.326|0.668|569.487|576.622|16.727|
|7614|6.339|2.204|4.054|6.917|88.551|457.924|1.285|0.581|567.855|576.349|22.696|

Total uses the adapter clock. Launch includes startup. After exit
includes waiting and the outside verification. Concurrent elapsed
time to last exit was 576.622 seconds and to last readback check
599.046 seconds. Peak allocation was 859,279,360 bytes per reader.
Each reader ran 768 backward passes, 640 optimizer steps and
5,760 probe batches, plus the split check. The comparison reuses
existing parents and excludes their training costs.
