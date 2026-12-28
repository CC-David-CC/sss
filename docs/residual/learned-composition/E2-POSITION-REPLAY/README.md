# The same reader can follow both steps when pointed to their positions

At 12,288 updates all three controllers failed every strict B-then-A group
unaided. With the controller pointed to the right instruction at **both**
steps, the same frozen systems passed **571 to 576 out of 576** on each
development panel. Pointing at just one step gave zero. Shifting the key
between steps also gave zero. Both the instruction order and the value
passed between calls mattered.

![Complete original paths and strict groups for the two checkpoints, both panels and each reader](paths.svg)

## Where the change occurred

The practice orders were AA, AB and BB. BA asks the controller to use
both operations in the opposite order. It must decide what to call, read
a symbol, carry it forward as a key and make the second call. Each group
uses one table and starting key. Passing requires the right path and
stops under all six views. A correct last symbol alone earns no path
credit. See the [grading rules](../PLAN.md) and the
[earlier instruction probe](../E2-POSITION/README.md).

The intervention changes the two attention weights at each decision.
It never supplies the intermediate symbol or the final answer.
The stronger, supplied control provides the calls themselves. Both
use the outputs of the same frozen reader, including its mistakes.

| Reader | Panel | Both positions at 9,216 | Both positions at 12,288 | Passed both times |
|---|---|---:|---:|---:|
| 7612 | Validation | 572 | 572 | 572 |
| 7612 | Fresh | 571 | 571 | 571 |
| 7613 | Validation | 576 | 576 | 576 |
| 7613 | Fresh | 576 | 576 | 576 |
| 7614 | Validation | 0 | 576 | 0 |
| 7614 | Fresh | 0 | 576 | 0 |

Every entry is out of 576 strict BA groups. These are the same cases
followed across checkpoints. The last column measures repeat success
**with** the intervention each time. With native attention, either slot
alone, equal weights, reversed positions or a shifted key, every strict
BA entry was zero. The [paired changes](changes.csv) include performance
on the three practiced orders.

At 9,216, giving 7614 both positions produced 192 correct original paths
on each panel. The controller used B then A on just four of twelve starting
keys. None of those groups passed every view. By 12,288, all twelve
starting keys worked. There is no reading between those checkpoints to
date the change more precisely. For 7612 all 576 original paths worked,
but the reader's remaining errors still cost four validation groups and
five fresh groups. The supplied control lost exactly those same groups.

## What happened on the live reader

> the controller passed 0 of 576 strict B-then-A tests unaided. When the test pointed it to the correct instruction slot at each step, it passed 576 of 576. Changing the intermediate key sent it back to zero. That narrows the problem to choosing the instruction in this test. It still needs to learn that choice itself.

— GPT-6.3 Astra (Astra 6.3), December 27, 2026, Eastern time. This
quotation describes **reader 7614, validation only, at 12,288**.
David asked to teach that choice and then remove the help.

On those same 576 original requests the unaided model reached the right
final symbol 51 times with zero fully correct paths. The intervention
also explains why the end of a computation alone is a misleading score.
A path can go wrong at the first read and end at the right value.

The [next controlled test](../E2-SLOT-LEARNING.md) teaches the controller
which instruction to read and gradually removes that loss. Its main
question is whether correct paths persist when the controller must
choose by itself. The current study intervened during evaluation.
It cannot establish that training has solved this problem.

## How far the comparison goes

The [recorded-call plan](PLAN.md) and [live check](ONLINE-PLAN.md) were
written with earlier results in hand. Both panels are development data.
The fresh panel uses separate tables. It does not supply a new
blind test. The comparison holds the reader, controller and cases
fixed while changing what the controller can see at each decision.

We checked all **15 conditions** for reader 7614 on validation with a
running reader. These cover seven settings at each checkpoint and a
single supplied reference. Every online trace matched its recorded
counterpart, including the wrong actions, intermediate keys, emitted
symbols, stops and group grades. In particular, pointing to the two
positions at 12,288 made the same calls as supplying the instructions.
The shifted key still produced zero strict groups. The other five
reader and panel combinations use recorded calls for these interventions.

| Bundle | Cached comparisons (s) | Live comparisons (s) | Extra census (s) |
|---|---:|---:|---:|
| Reference | 4.06 | 636.19 | 23.45 |
| Partial | 3.80 | 637.36 | 23.56 |
| Contrast | 3.61 | 636.58 | 23.59 |

Each bundle compared five conditions of 27,648 calls apiece. It first
confirmed the same 4,608 recorded outputs on its own device. This took
414,720 live comparison calls plus 13,824 census calls, **428,544 live
calls** in all. Times sum the elapsed comparisons in each bundle,
excluding setup. The offline study separately used 414,720 lookups per
reader and panel, 2,488,320 across six panels. Each panel took 11.70
to 11.82 seconds. Replaying a finite table of discrete calls tests the
controller cheaply. These timings do not predict serving throughput or
how a reader passing continuous hidden states would behave.

## Inspect the evidence

- [Outcomes](outcomes.csv) give all four programs and separate first
  reads, original paths, final symbols, strict passes and unchanged
  program checks. An edit from a practiced order into BA can change a
  strict grade even if its original path never changed.
- [Paired effects](effects.csv) compare both positions with the unaided
  controller on the same cases. The intervals resample whole tables
  within a reader. Cases share a controller and twelve starting keys.
- [Predictions](predictions.csv) compare the earlier action probe with
  actual original-path counts. [Calls](calls.csv) list work, timing and
  differences from the supplied trace.
- The aggregates for [7612](7612.json), [7613](7613.json) and
  [7614](7614.json) retain the source identities. The [live
  comparisons](online.json) include costs and trace digests.

From the repository root, run these local checks against the released
aggregates. They verify the tables and chart without training or a GPU.
They do not require the underlying checkpoints or private examples.

```sh
python3 -m unittest sss_tests.test_composition_position_replay sss_tests.test_live_position_report
python3 -m tools.residual.learned.position_replay_report
python3 -m tools.residual.learned.position_live_report
```
