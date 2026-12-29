# Can the first answer choose the second instruction?

**All 12 aligned selectors learned the entire rule. Five later lost it.** At 12,288 updates each chose correctly on all 22,176 legal inputs. At 49,152, the three trained on action loss alone had each fallen to half correct. One always chose C, another always chose D, and the third always followed the first displayed instruction. All three had stopped using the key.

We trained a small selector to choose an operation after a first read. It saw a key and two labeled sets of IDs. If the key was in the set labeled C, the next read required C. Otherwise it required D. Both the location of the key and the order of the labels varied. [The task and controls](../KEY-CHOICE.md) explain why a fixed plan fails. [The protocol and local commands](METHOD.md) explain the matched comparisons.

Only the **2,377-parameter selector** learned in this study. The main experiment used two exact table reads. A separate check used recorded answers from one frozen 30,451,712-parameter packet reader. These development tests do not establish that a 30M model learned the procedure inside a single prompt.

## When the result changed

![Fresh groups passing all eight paths at every measured update](strict.svg)

A fresh group requires eight correct paths including changed evidence, reversed instructions, reordered rows and renamed IDs. There are 384 groups on four fresh table pairs. Each seed changes the starting weights and order of practice. Within a seed, the compared schedules share the same starting weights for a layout and the same practice order.

- **By 1,536 updates** all twelve aligned runs had reached 384/384. They stayed there at every scheduled reading through 24,576. Each passed the primary check on the same 384 groups at both 9,216 and 12,288.
- **At 36,864** one action-only run had fallen to zero complete groups. **At 49,152** five runs scored zero. Losing strict groups alone could reflect a few wrong edits. The exhaustive counts below show entire classes of decisions changed.
- **Flat selectors** learned all 768 distinct practice inputs by 12,288 and still had them at 49,152. None reached 384/384 fresh groups at any reading. They retained 136–268 groups in the first comparison and 134–220 in the later comparison. All twelve remained partially successful on new rules.

| Teaching schedule | Aligned runs perfect at 12,288 | At 36,864 | At 49,152 | Last fresh groups by seed 8212, 8213, 8214 |
|---|---:|---:|---:|---|
| Action only | 3/3 | 2/3 | 0/3 | 0, 0, 0 |
| Always teach the row | 3/3 | 3/3 | 2/3 | 384, 0, 384 |
| Fade row feedback | 3/3 | 3/3 | 2/3 | 0, 384, 384 |
| Fade shuffled feedback | 3/3 | 3/3 | 3/3 | 384, 384, 384 |

In both fading schedules the extra loss reached zero at 6,144. Two models with correct fading feedback kept the rule through another 43,008 updates without it. The third lost it. **All three shuffled controls also kept the rule.** This prevents attributing retention to the meaning of the teaching signal. These three histories are too few to recommend shuffled feedback as a remedy.

## Finding a row and acting on it can diverge

The following five histories lost all strict groups. Each entry gives **correct actions / correct row predictions / complete groups**. The first two counts are out of 3,072. The last is out of 384. The row head is scored even when its target has no training weight.

| Run | 24,576 | 36,864 | 49,152 |
|---|---|---|---|
| 8212 action only | 3,072 / 1,536 / 384 | 3,072 / 1,536 / 384 | 1,536 / 1,536 / 0 |
| 8213 action only | 3,072 / 1,536 / 384 | 3,072 / 1,536 / 384 | 1,536 / 1,536 / 0 |
| 8214 action only | 3,072 / 1,536 / 384 | 1,536 / 1,536 / 0 | 1,536 / 1,536 / 0 |
| 8212 fade | 3,072 / 1,536 / 384 | 3,072 / 1,536 / 384 | 768 / 1,536 / 0 |
| 8213 always | 3,072 / 3,072 / 384 | 3,072 / 3,072 / 384 | 768 / 3,072 / 0 |

In **8213 always**, the auxiliary head still identified the right row on every request when the action head chose correctly only one time in four. The action head shares features with the row head and never receives its prediction as an input. The row prediction shows that a learned readout could still locate the key. It cannot show how the action head used that information.

The drop also appeared in practice. At the end, the three action-only runs got 768/1,536 practice answers. The other two failures got 384/1,536. This rules out a failure confined to held-out rules.

[Compare row predictions](helper.svg) · [Individual answers](answers.svg) · [Both sides of a switch](switch.svg) · [Every reading](readings.csv)

## Which rule replaced the learned one?

The aligned design shares a function across IDs and sums its outputs. That builds in an important symmetry. In exact arithmetic the representation can distinguish four cases, determined by which operation appears first and which row contains the key. Each column below covers 5,544 different inputs. At both endpoints no aligned selector made different choices within one column even though floating-point scores varied slightly.

| Decision rule at 49,152 | C first, key in first | C first, key in second | D first, key in first | D first, key in second | Correct / 22,176 |
|---|---|---|---|---|---:|
| Correct rule, seven runs | C | D | D | C | 22,176 |
| 8212 action only | C | C | C | C | 11,088 |
| 8213 action only | D | D | D | D | 11,088 |
| 8214 action only | C | C | D | D | 11,088 |
| 8212 fade and 8213 always | D | D | C | D | 5,544 |

The final two runs still changed their choice with the key in one display order. A zero strict score alone would have hidden this difference. The weakest correct logit margin across all twelve aligned models at 12,288 was over 11. The early result had substantial separation, yet later updates could reverse it. See [all errors and margins](FINITE.md).

Suppressing the selector’s key left exactly 1,536/3,072 fresh actions and zero successful switch pairs in every run at both endpoints. For each of the seven aligned successes at the last endpoint, shifting just the selector key by one reduced strict fresh success from 384 to 40. The actual second lookup still received the original key.

## What happened with the 30M reader?

We repeated the choice on twelve other table pairs with outputs recorded from a frozen reader trained for 49,152 updates. The test changes the starting query so the reader returns a different key. It uses seven views per group. Its supplied rule solved 8,064/8,064 paths and 1,152/1,152 groups. All twelve aligned selectors retained the 1,152 groups at the early pair of readings. At the later pair, the same seven kept all groups and the same five kept zero. The three action-only failures still answered 4,032/8,064 individual requests correctly. The other two failures answered 2,016/8,064.

This checks whether recorded first answers can control the next real lookup on those tables. The procedure reused one reader's earlier responses. It does not measure live latency, independent reader replication or new learning in that reader. See [the recorded comparison](RECORDED.md).

## What to test next

Keep the successful checkpoint and optimizer. Replay the same updates from 24,576 with closer measurements. Track action and row margins on all four cases and verify the original later checkpoints exactly. This would distinguish a brief excursion from sustained failure over the measured interval. The current readings cannot establish when between checkpoints the change happened, why it happened, or whether later practice could recover it.

The aligned architecture also used **4,392 linear weight multiplies per example** compared with 2,312 in the flat model. Equal parameter counts and identical example streams do not establish equal compute. Across all 24 runs the measured intervals took about 2,011 seconds in total, including scoring and checkpoint checks. [Timing and retention by run](DETAIL.md) give the breakdown.

## Evidence

We ran 52 local tests. A separate reload of all 408 saves checked optimizer state and reproduced 1,224 split readings, 1,152 adjacent comparisons and 96 intervention scores. The public files contain code and aggregate measurements. The [symbolic counts](counts.json), [finite counts](finite.json) and [recorded counts](recorded.json) identify the matching checkpoints by fingerprint.

[Back to the 30M study](../../study-30m/README.md) · [Previous order experiments](../E3-independent/README.md) · [Run the checks](METHOD.md)
