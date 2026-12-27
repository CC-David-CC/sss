# Which instructions did the controllers learn?

The three frozen readers each have 30,451,712 parameters. Each has its own independently trained controller with 24,648 parameters. A controller can see the instruction sequence, the starting key and whether a key came back. It must decide which operation to request, which register to use and when to ask for a value. It cannot access the table or answer the question directly. The caller can store the reader’s emitted key for a subsequent request.

We gave each controller 98,304 two-step requests over 12,288 updates. AA, AB and BB received equal practice. No lesson asked for BA. The controller received a label for each decision it reached. We used a verified, exhaustive recording of the reader's stopped single calls. This makes it possible to inspect exactly what went wrong when a controller makes two plausible requests and gets the wrong answer.

## What held up on new tables?

Each cell counts groups that worked at **both** 9,216 and 12,288 updates. In each unchanged-instruction group the program stays fixed and the original, a new key and reordered rows must all succeed. The six-view test adds three edits that change the program. Two of the three practiced orders have a BA edit. Both scores matter.

| Reader | Panel | AA /576 | AB /576 | BB /576 | BA /576 | Familiar, six views /1,728 | BA, six views /576 |
|---:|---|---:|---:|---:|---:|---:|---:|
| 7612 | Validation | 569 | 569 | 576 | 0 | 569 | 0 |
| 7612 | Fresh | 570 | 570 | 575 | 0 | 570 | 0 |
| 7613 | Validation | 576 | 576 | 576 | 0 | 576 | 0 |
| 7613 | Fresh | 576 | 576 | 576 | 0 | 576 | 0 |
| 7614 | Validation | 576 | 576 | 576 | 0 | 576 | 0 |
| 7614 | Fresh | 576 | 576 | 576 | 0 | 576 | 0 |

On the fresh panel, the three controllers retained **1,715, 1,728 and 1,728** of 1,728 practiced groups when the instruction stayed fixed. Each learned to carry out those instructions on new tables. No controller retained even one BA path. The original six-view score drops to about a third on practiced groups because every AA and BB group contains a BA edit. The 90% joint gate fails on every seed.

## What actually happened on BA?

**All three controllers issued AB whenever asked for BA.** This table applies separately to every seed at each of the last two readings on both panels. Each entry counts the groups for which the same pair was issued on the original, changed key and reordered rows. Each row sums to 576. The three views give one group.

| Requested ↓ / Issued → | AA | AB | BA | BB |
|---|---:|---:|---:|---:|
| AA | 576 | 0 | 0 | 0 |
| AB | 0 | 576 | 0 | 0 |
| **BA** | 0 | **576** | **0** | 0 |
| BB | 0 | 0 | 0 | 576 |

The stored decisions show both operations separately from the answers. For every original BA request, the second call used the exact key returned by the first call. It then returned the correct stopped B value for that key. In 7612 the first reader gave the right key for the selected A on 574 of 576 originals. Both other readers gave 576 of 576. On every one of those BA originals, the second call received the wrong key for the requested path. No overrun, bad stop, missing call or premature stop explains the BA failures at these readings.

Grading only the answer would have credited **68 of 576** on fresh and **51 of 576** on validation for each seed. The entire executed path was wrong for every one of those successes. We initially considered AA because the first wrong-operation flag was set and a second one was absent. That scorer stores only the earliest occurrence of each error type. The [direct inspection of both actions](actions.json) rules out AA and the proposed BB shortcut.

### What did the controller learn?

AA, AB and BB are exactly the two-letter programs that already appear in alphabetical order. Returning the pair in sorted order fits every lesson and the observed response on BA. So would treating the two mixed pairs as one class and choosing its only practiced representative. The four inputs alone cannot tell those explanations apart. The observations establish the behavior, while leaving its mechanism open. They apply to this supervised controller. The [native one-request reader](../DAY-1.md) has its own test.

The [supplied caller](../E2-SUPPLIED/FINDINGS.md) used the very same readers to complete 571, 576 and 576 strict fresh BA paths. Swapping the reader after training would leave a fixed controller’s first choice unchanged because the controller has not yet seen a reader output. The next comparison keeps the readers fixed and changes which four-letter pairs are practiced. A useful follow-up would deliberately include both orders of some mixed pairs while withholding both orders of others.

## When did the gap appear?

On original fresh paths all three controllers started at zero. The first reading after training, at 3,072 updates, already showed 1,724, 1,728 and 1,728 successes on the 1,728 practiced originals. These totals held at 6,144, 9,216 and 12,288. The original BA path count was zero at every reading. The data cannot locate a transition inside the first interval.

The unchanged-instruction and six-view scores each had zero gains and zero losses from 9,216 to 12,288 on both development panels. The paired change in strict success was zero on all 48 tables per panel. Whole-table resampling gives a descriptive 95% interval of [0, 0] for that change. Repeated measurements of the same tables do not yield independent training histories. This is evidence at one budget with three histories. Later changes remain possible.

## What did it cost?

| Reader | Updates | Training seconds | Evaluation seconds | Training lookups | Evaluation lookups | Training seconds per retained strict familiar group on fresh |
|---|---:|---:|---:|---:|---:|---:|
| 7612 | 12,288 | 72.91 | 11.99 | 196,478 | 368,640 | 0.128 |
| 7613 | 12,288 | 73.18 | 12.04 | 196,363 | 368,640 | 0.127 |
| 7614 | 12,288 | 72.30 | 12.35 | 196,548 | 432,960 | 0.126 |

Times sum the measured single-thread CPU training and scoring intervals. They exclude serialization, verification and waiting for hardware. The controllers can choose different numbers of valid calls, particularly at initialization. These lookups index recorded reader outputs. [Real reader calls](../E2-SUPPLIED/FINDINGS.md) have a separate cost. Training cost per retained BA group is undefined because the denominator is zero. Online verification of the learned calls is a separate comparison.

[Generated tables](README.md) · [Scores, change by table and hashes](scores.json) · [Issued pairs and register checks](actions.json) · [Reproduce](../REPRODUCE.md) · [Study index](../README.md)
