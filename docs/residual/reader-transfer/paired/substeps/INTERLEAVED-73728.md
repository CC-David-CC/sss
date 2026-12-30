# Does a late gain on two linked reads last?

**Yes, when a caller passed the first answer to the next step.** All
three packet readers retained at least 90% of the same complete groups
in the withheld order BA on both development panels at 61,440 and
73,728 updates. The sequence readers reached that mark in zero of
three runs. With both instructions in one request, the six readers
retained at most one fresh group apiece and zero on validation.

Packet 7613 makes the distinction concrete. At 73,728, the same reader
passed **576 of 576** fresh groups in two calls and **1 of 576** in
one request. The caller still supplied the order and the handoff.
The experiment leaves open whether the reader can learn to do that
work itself.

[Fresh chart](interleaved-fresh.svg) · [Validation chart](interleaved-validation.svg) ·
[Original decisions](../../SUBSTEPS-INTERLEAVED-EXTENSION.md) · [How the counts work](../../SUBSTEPS-INTERLEAVED-SCORING.md)

## What connecting the steps changes

Suppose B sends 3 to 8 and A sends 8 to 5. The answer to BA starting
at 3 is 5. The reader practiced AA, AB and BB and the individual steps.
It never practiced BA. We compared three ways to ask the same reader.

* **One request** gives the reader both instructions and asks for the final answer.
* **Via value** asks for B’s value. The caller translates the actual stopped value symbol to its key by subtracting 14. It asks A about that key.
* **Via key** asks B to emit the key directly. The caller passes it unchanged to A.

The caller chooses the instructions and carries the result. It receives
no correct intermediate answer. Both calls must answer and stop correctly,
even when a wrong first answer happens to yield the right final answer.
Each complete group must pass the original and changes to the start, row
order, first instruction, second instruction and alternative path.

### Same groups correct at 61,440 and 73,728

Each cell gives **fresh / validation** out of 576 per panel. Differences
are in groups. We required a strictly positive difference for each seed
on each panel to claim an advantage within an architecture. The separate
90% threshold requires at least 519 retained groups on each panel.

| Reader | One request | Via value | Value − one | Via key | Key − one |
| --- | ---: | ---: | ---: | ---: | ---: |
| Packet 7612 | 0 / 0 | 576 / 552 | +576 / +552 | 475 / 523 | +475 / +523 |
| Packet 7613 | 1 / 0 | 545 / 545 | +544 / +545 | 528 / 525 | +527 / +525 |
| Packet 7614 | 0 / 0 | 559 / 572 | +559 / +572 | 461 / 466 | +461 / +466 |
| Sequence 7612 | 0 / 0 | 469 / 501 | +469 / +501 | 473 / 505 | +473 / +505 |
| Sequence 7613 | 0 / 0 | 476 / 497 | +476 / +497 | 280 / 291 | +280 / +291 |
| Sequence 7614 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Both callers beat one request on both panels in all three packet
runs. In the sequence runs the two callers each won on 7612 and
7613 and tied at zero on 7614. That tie rules out a consistent win
under the registered test. One request never won. With the direct key,
only packet 7613 reached 519 on both panels at the last pair.

![Same fresh groups passing both readings for each method](interleaved-fresh.svg)

## What happened to the late gains?

With the value caller, packet 7613 rose from 3 to 531 correct original
paths between 36,864 and 49,152. Complete fresh groups rose from zero
to 420. Of those 420, 394 also passed at 61,440. On validation, 358 of
379 survived that first interval. All 394 and 358 survivors passed again at 73,728. The other 26 and 21
regained success by then. The final perfect score hides that interruption.

The four columns below count **fresh** successes via value at each
reading. The “Last three” column counts starts passing at 49,152, 61,440
and 73,728. “Lost then back” counts those correct at 49,152, wrong at
61,440 and correct again at 73,728.

| Reader | 36,864 | 49,152 | 61,440 | 73,728 | Last three | Lost then back |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Packet 7612 | 556 | 556 | 576 | 576 | 556 | 0 |
| Packet 7613 | 0 | 420 | 545 | 576 | 394 | 26 |
| Packet 7614 | 526 | 512 | 563 | 572 | 507 | 1 |
| Sequence 7612 | 228 | 497 | 482 | 557 | 414 | 72 |
| Sequence 7613 | 536 | 547 | 567 | 483 | 451 | 6 |
| Sequence 7614 | 0 | 0 | 0 | 0 | 0 | 0 |

The reverse also happened. Sequence 7613 passed 567 fresh groups at
61,440 via value. It lost 91 and gained seven by 73,728. The key caller
rose from 304 to 526 over that same interval but kept only 280 of the
304. End scores and persistence answer different questions.

### Bounds and direct counts

The earlier pair covers 49,152 and 61,440. The [registered
bounds](interleaved-retention.csv) use the two pairwise overlaps
and the middle count. The [supplement](INTERLEAVED-HISTORY.md) counts
the actual groups at all three readings using saved results. Each
entry again gives fresh / validation. Parentheses show the possible
range before the direct count when the two limits differed.

| Reader | Earlier pair via value | All three via value | Earlier pair via key | All three via key | All three in one request |
| --- | ---: | ---: | ---: | ---: | ---: |
| Packet 7612 | 556 / 563 | 556 / 543 (539–552) | 472 / 514 | 467 (467–472) / 514 | 0 / 0 |
| Packet 7613 | 394 / 358 | 394 / 358 | 309 / 313 | 304 (301–309) / 312 (311–313) | 0 / 0 |
| Packet 7614 | 511 / 500 | 507 (507–511) / 498 (497–500) | 414 / 427 | 386 (382–414) / 384 (379–427) | 0 / 0 |
| Sequence 7612 | 421 / 441 | 414 (408–421) / 436 (436–441) | 426 / 448 | 417 (412–426) / 440 (439–448) | 0 / 0 |
| Sequence 7613 | 539 / 538 | 451 (448–476) / 472 (471–497) | 261 / 261 | 240 (237–261) / 248 (243–261) | 0 / 0 |
| Sequence 7614 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Only packet 7612 via value cleared the 90% threshold across both
intervals and for the same groups through all three readings. Sequence
7613 via value cleared the earlier interval alone. No reader kept a
single complete BA group in one request at all three readings.

All direct counts fell inside their registered bounds. For example, the
earlier and later pairs for packet 7614 via value shared 511 and 559
fresh successes respectively. With 563 in the middle, between 507
and 511 could have passed all three. The observed count was 507.

## Did finding the row produce the answer?

Sequence 7614 improved at locating evidence late in training. On
the **single value lookup**, it ranked the right row first on 101
of 1,152 fresh originals at 49,152 updates. At 67,584 that reached
1,092. Only 94 of those 1,092 had a correct stopped answer. The total
was 101 correct answers, including seven with another row ranked first.
A constant answer scored 96. At the same reading, packet 7614 ranked
the right row first on all 1,152 and answered 1,130 correctly.

Those counts are for [individual reads](interleaved-values.csv),
measured every 3,072 updates. For these single lookups, a complete group requires the original
and four edits. [Validation follows the same readers](interleaved-location-validation.svg).

![Single value lookup over nine readings on the fresh panel](interleaved-location-fresh.svg)

On **BA at 73,728**, the first five columns below describe one request.
First row and Both rows count correct rankings on originals. Answer
with both rows counts the intersection of both correct rankings and a
correct stopped answer. The last three columns describe the two-call
value path. Each denominator is 576 fresh starts.

| Reader | First row | Both rows | Answer with both rows | Answer overall | One, all edits | B correct | B and A correct | Both, all edits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Packet 7612 | 574 | 8 | 4 | 36 | 0 | 576 | 576 | 576 |
| Packet 7613 | 576 | 0 | 0 | 41 | 1 | 576 | 576 | 576 |
| Packet 7614 | 550 | 6 | 0 | 25 | 1 | 575 | 575 | 572 |
| Sequence 7612 | 575 | 0 | 0 | 54 | 0 | 574 | 572 | 557 |
| Sequence 7613 | 459 | 55 | 32 | 73 | 3 | 562 | 552 | 483 |
| Sequence 7614 | 176 | 6 | 0 | 52 | 0 | 44 | 3 | 0 |

Packet 7613 ranked the first row correctly 576 times in one request
but never ranked both correctly on the same original. A row ranking
alone therefore gives a poor account of the two-call result. The
rankings are diagnostics. These observations do not establish which
internal computation caused any answer.

For all six readers on both panels at both new readings, the reference
solver passed every complete BA group. The blind-input, constant and
shifted controls each passed zero. Passing a shifted intermediate
symbol or reusing the starting key in the second call also produced
zero complete BA groups for either caller. Some original answers
still matched by coincidence.

## Matched readers and familiar orders

These differences are **packet minus sequence**, in complete BA groups
on matched starts. The first two columns compare individual readings.
The last two compare retained groups at the earlier and final pairs.
Each entry gives fresh / validation. Each pair uses the same seed and practice stream.

| Seed and method | At 49,152 | At 73,728 | Earlier pair | Final pair |
| --- | ---: | ---: | ---: | ---: |
| 7612 · one | +4 / +2 | 0 / +1 | 0 / 0 | 0 / 0 |
| 7612 · value | +59 / +58 | +19 / -9 | +135 / +122 | +107 / +51 |
| 7612 · key | +53 / +64 | +15 / -6 | +46 / +66 | +2 / +18 |
| 7613 · one | -1 / 0 | -2 / 0 | 0 / 0 | +1 / 0 |
| 7613 · value | -127 / -171 | +93 / +68 | -145 / -180 | +69 / +48 |
| 7613 · key | -180 / -156 | +42 / +29 | +48 / +52 | +248 / +234 |
| 7614 · one | +1 / 0 | +1 / +1 | 0 / 0 | 0 / 0 |
| 7614 · value | +512 / +501 | +572 / +573 | +511 / +500 | +559 / +572 |
| 7614 · key | +469 / +465 | +544 / +519 | +414 / +427 | +461 / +466 |

For familiar AA, AB and BB, each method has three columns showing
final complete groups, retained groups and losses since 61,440.
Each count is out of 1,728 fresh starts.

| Reader | One | Kept | Lost | Value | Kept | Lost | Key | Kept | Lost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Packet 7612 | 599 | 561 | 31 | 1728 | 1728 | 0 | 1715 | 1429 | 13 |
| Packet 7613 | 606 | 407 | 34 | 1728 | 1606 | 0 | 1704 | 1546 | 24 |
| Packet 7614 | 589 | 322 | 39 | 1713 | 1674 | 15 | 1638 | 1399 | 86 |
| Sequence 7612 | 0 | 0 | 0 | 1666 | 1415 | 40 | 1667 | 1429 | 39 |
| Sequence 7613 | 256 | 73 | 114 | 1441 | 1420 | 283 | 1558 | 833 | 87 |
| Sequence 7614 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

For the last pair the packet reader kept more complete BA groups than
its matched sequence reader with either caller in every seed and
panel. Even here the endpoint alone can reverse the comparison. On
validation via value at 73,728, sequence 7612 passed 561 versus 552 for
packet 7612. Across the last pair they kept 501 and 552 respectively.

Familiar paths also changed. Packet 7614 via value lost 15 familiar
fresh groups while keeping 1,674. In one request it retained only
322. The table of [all outcomes](interleaved-outcomes.csv) includes
original answers and individual calls. The [retention table](interleaved-retention.csv)
breaks out gains and losses on both panels, field selection and the
cases where candidate fields agree or conflict.

In the [separate staged schedule](EXT-73728.md), the same three
packet seeds spent the last 49,152 updates practicing composition
alone. At the last pair none retained a complete BA group on either
panel with any of the three methods. The interleaved readers had
36,864 composition updates and continued single-value and field
practice. The schedules match total positions. Lesson counts and
order differ, so this comparison cannot isolate the effect of either.

## Cost and local verification

All six 30,451,712-parameter readers continued their own histories
without resetting weights, optimizer state, example order or random
streams. Practice repeated a value batch, a field batch and two
composition batches. Each reader added 24,576 updates, 196,608 examples
including repeats and 19,660,800 input positions. At 73,728 the total
was 58,982,400 positions per reader. All twelve blocks ran serially.

The two waves added **147,456 updates** and 1,179,648 practice
examples across all readers in **5,139.73 seconds** including retries
and gaps, or 229.52 examples per elapsed second. Accepted blocks used
4,138.13 seconds of that time. The other 1,001.60 seconds include two
stopped attempts before the first accepted block. Both attempts are
charged to elapsed time. Neither supplied an accepted checkpoint.

| Median seconds per 12,288 updates | Packet | Sequence |
| --- | ---: | ---: |
| Training | 232.58 | 166.04 |
| Probes | 61.49 | 58.47 |
| Whole accepted block | 380.56 | 308.53 |

Each column covers six blocks. The comparison matches updates, example
order and input positions. Packet readers took longer to train on this
setup. Equal training time could give a different result.

The evaluator reuses a census of single responses for two logical
calls. The [probe times](interleaved-73728/timing.csv) include other
checks. They cannot measure the latency of two live requests.
Both development panels had already been inspected. We did not
open the reserved blind set. The observed readings cannot identify
the first successful update or establish a permanent phase change.

* [Replay and timing instructions](../../SUBSTEPS-INTERLEAVED-REPLAY.md) cover the parent restore, split, rollback, measured restart and archive checks.
* [First wave](interleaved-61440/timing.csv) and [both waves](interleaved-73728/timing.csv) give cumulative times. Do not add the two totals.
* [Outcomes](interleaved-outcomes.csv), [component checks](interleaved-components.csv) and [controls](interleaved-controls.csv) separate row ranking, original answers and complete groups.
* [Decisions by seed](interleaved-comparisons.csv), [paired differences](interleaved-paired.csv) and [four-reading counts](interleaved-history.csv) preserve the separate methods and panels.

Run from the checkout root. The final command pair checks the
[additional location charts](../../../../../tools/residual/reader_call_location_plot.py).

```sh
D=docs/residual/reader-transfer/paired/substeps
python3 -BS -m tools.residual.reader_call_persistence
python3 -BS -m tools.residual.reader_call_history --check "$D/interleaved-history.csv"
python3 -BS -m unittest sss_tests.test_reader_call_history sss_tests.test_reader_call_location_plot
for panel in fresh validation
do
    python3 -BS -m tools.residual.reader_call_location_plot "$D/interleaved-values.csv" "$panel" |
        cmp - "$D/interleaved-location-$panel.svg"
done
```
