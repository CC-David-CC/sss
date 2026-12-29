# Can a 30M reader use familiar instructions in a new order?

[30M findings](DAY-1.md) · [Frozen plan](PLAN.md) · [How to reproduce the measurements](REPRODUCE.md) · [Parent fingerprints](parents.json) · [Table digests](banks.json) · [Controller settings](controller.json)

Each question has a table, a starting key and a program. **BA** means follow B from the starting key, then apply A to what you find. We have three ways to test the same computation. The reader can answer in a single request. A supplied loop can ask two questions in the prescribed order. A small learned controller can choose which questions to ask, which key to use and when to stop.

| Experiment | What would count as progress? | Measurement |
|---|---|---|
| [E1 · Alternatives](#e1-alternatives) | Predict a wrong answer and how it changes when one relation is edited | Unique matches, collisions and paired interventions |
| [E2 · Learned sequence](#e2-learned-sequence) | Execute both reads in order on a program withheld from practice | Retained six-view paths and stopped answers |
| [E3 · Successor diversity](#e3-successor-diversity) | Improve unseen-order transfer by balancing operation pairs | Paired BA change and the common held-out programs |
| [E4 · Key transfer](#e4-key-transfer) | Improve the next call by preserving the reader's uncertainty | Paired change, identical channels and intervention response |
| [E5 · Program depth](#e5-program-depth) | Solve a longer program with the same caller | First error and path survival relative to the supplied loop |
| [E6 · Reader size](#e6-reader-size) | Improve primitive reads or close the gap to the supplied loop at the same exposure | Matched small, reference and large readers with measured cost |

**Give each instruction set its own test.** A reader that solves AA on new tables has generalized AA. Applying two familiar letters in the withheld order BA is another level. Extending that procedure to longer programs is another. We distinguish when a skill first appears from how long it survives. We revisit the same development tables. Confirmation data remain sealed during development.

**What counts as a pass?** On the original task a strict group requires all six views. Some edits of practiced programs cross into BA. We also keep the instruction unchanged and score the original, a new key and reordered rows together. For learned callers every operation, source, intermediate symbol, final answer and stop must be right. Retention intersects the same successful groups at 9,216 and 12,288 controller updates. The gate is 90% strict retention separately for familiar and withheld groups on both development panels, for each of three seeds. Tables are the units of the paired uncertainty intervals.

**When the first answer changes the program.** In a separate
[conditional task](KEY-CHOICE.md) the first result determines which
instruction to run next. [Twelve aligned selectors](KEY-SELECTION/README.md)
learned the rule. Seven finished perfect, but only four stayed perfect at
[all 257 late checks](KEY-SELECTION/TIMING/README.md). Compare the
[complete finite check](KEY-SELECTION/FINITE.md) with
[replay on one frozen reader](KEY-SELECTION/RECORDED.md).

## E1 Alternatives

The [collision audit](E1-COLLISIONS.md) found that AB and BA give the same final value for 68 of 576 fresh requests and 51 of 576 validation requests. A correct final answer on those requests cannot tell us which order the model followed.

For [staged reader 7612](DAY-1.md), BA fell from 246 correct originals at 49,152 to one at 73,728 on the same 576 questions. In contrast, familiar orders reached 1,725/1,728. An endpoint alone cannot identify which program the reader followed. The [analysis](../../../tools/residual/learned/alternatives.py) separates unique matches, collisions and failed stops. An edit that changes BA while keeping BB fixed tests whether following B with B predicts the errors. In the [first replay](E1-ANCHOR.md), staged seed 7612 at 49,152 updates made 330 fresh BA errors. Of these, 272 matched BB alone among the other two-step instructions. Paired edits showed responses consistent with each rule. The other 17 replays are pending.

[What the second-row diagnostic can see](../reader-transfer/TRACE-VISIBILITY.md) limits its interpretation. Changing the first read while holding each candidate second row fixed cannot change the ranking among those candidates in the auxiliary scoring head. The answer prompt can see the changed row. Use stopped answers and controlled interventions to assess it separately.

## E2 Learned sequence

[The three frozen readers](E2-READERS/README.md) retrieved 1,152 of 1,152 values apiece on fresh tables. We then compared two ways of requesting the same computation.

| Seed | Native BA originals | Native BA strict | Supplied BA strict paths | Shifted BA originals |
|---|---:|---:|---:|---:|
| 7612 | 52/576 | 0/576 | 571/576 | 0/576 |
| 7613 | 53/576 | 0/576 | 576/576 | 0/576 |
| 7614 | 53/576 | 0/576 | 576/576 | 0/576 |

In the supplied case a caller asks for a key, waits for the stopped answer, then uses the returned key to request a value. Shifting that key by one destroys every original final answer. These comparisons join the outputs of 115,236 actual reader requests across all three panels and seeds. They show that the learned operations can be reused when the order is supplied. [Direct execution](E2-SUPPLIED/FINDINGS.md) matched those decisions exactly. Across 331,776 online reader calls, all six supplied runs got all 576 original BA paths right per seed and panel. When we shifted the returned key by one, the second answer followed the new key in every eligible view.

The [24,648-parameter controller](../../../sss_integration/learned/controller.py) has to decide the order, source and timing of the second call. It can see the program, starting key and previous call status. It cannot see the table or emit the answer. Its four decisions receive supervision on AA, AB and BB. BA is withheld from training. This tests a controller with supervised actions. It does not test discovery from answer labels alone.

[The three controller histories](E2-POLICIES/FINDINGS.md) show the boundary clearly. On new tables, with the instruction held fixed, they retained **1,715, 1,728 and 1,728 of 1,728** practiced groups across the last two readings. On **BA** all three requested **AB** every time. They handed the returned key to the next call correctly. They chose the wrong operations. We verified this result on the recorded reader outputs. The direct online check for learned calls is separate.

The [live learned calls](E2-ONLINE/FINDINGS.md) reproduced the recorded decisions. The callers retained **zero** six-view BA paths on both development panels. They sometimes reached the right answer by following the wrong path. On fresh tables, shifting the returned key removed all 68 correct BA endings and produced 44 different hits out of 576, for each seed at each reading. On validation the hit count stayed at 51, with no overlap. The [paired counts](E2-ONLINE/scores.json) track that turnover and include the supplied controls already counted above.

The [wrong-order calculation](E2-SHIFT/README.md) explains which fresh requests passed by coincidence. In the [instruction-position test](E2-POSITION/README.md), guiding both choices raised the conditional BA score from zero to twelve of twelve keys in every final controller. Guiding only the first choice gave BB. Guiding only the second gave AA. The diagnostic assumed a usable first result and measured decisions without calling the reader.

David asked us to [train the position choice](E2-SLOT-LEARNING.md). We added feedback on where to look, then faded it out. At evaluation the controller chose both instructions by itself. On fresh tables it retained **571, 576 and 576 of 576** strict BA groups in seed order, up from zero in every control. [When each seed learned](E2-SLOT-PRACTICE/README.md) · [Live reader verification](E2-SLOT-LIVE/README.md). The reader was frozen. This finding concerns a supervised controller executing two operations.

## E3 Successor diversity

In the two-operation curriculum, every practiced pair starting with B ends with B. [Two four-operation schedules](../../../sss/suites/ascii_school/learned/curriculum.py) change the number of successors while matching exposure to each operation. Both withhold AD, BA, BD, CB and DB. Their matched comparison measures the effect of changing the schedule as a whole. It cannot isolate a single edge.

With the operations supplied, the [first-episode checks](E3-CONTROLS/README.md) passed 862 of 864 strict groups across tables and 862 of 864 within one table. Four groups failed on fresh tables for 7612. Each started with A. The [order guide](E3-ORDERS.md) sets out where following a practiced reverse, sorting the letters and repeating the first operation predict different calls.

The [first paired history](E3-7612/FINDINGS.md) retained 491 of 720 strict groups across the five shared unseen orders with concentrated practice and 718 with balanced practice on fresh tables. [Live calls](E3-LIVE-7612/FINDINGS.md) reproduced the result. In the [second history](E3-7613/FINDINGS.md) both schedules reached **720 of 720** by the first reading. That comparison used recorded reader responses.

The [independent third comparison](E3-7614-independent/FINDINGS.md)
also used recorded responses. Both schedules retained 720/720 on fresh
tables. Across [all three paired histories](E3-independent/REPLICATION.md),
balanced practice retained 227, 0 and 0 more fresh groups on the five
shared unseen orders. All of the gain came from seed 7612. Live checks
for 7613 and 7614 remain pending.

[The A–Z proposal](ALPHABET-PROPOSAL.md) would separate familiar pairs from withheld pairs that were seen in reverse and pairs never practiced in either order. It is outside this six-experiment comparison.

## E4 Key transfer

At the same two saves, compare the emitted key's embedding with the probability-weighted average of the twelve valid key embeddings. [The transfer boundary](../../../sss_integration/learned/online.py) keeps the decoder and stop rule fixed. If most distributions already concentrate on one key, the comparison has little leverage. Require identical one-hot and sham controls before interpretation. Results pending.

## E5 Program depth

Measure 2, 3, 4 and 8 operations using the same learned caller. Contrast failure at the first incorrect action with a correct action followed by a reader mistake. [The depth analysis](../../../sss/suites/ascii_school/learned/comparisons.py) also compares a supplied loop and a separate oracle-key reference. Evaluate depth transfer before fitting a distinct 2–4 operation curriculum. Eight remains evaluation-only. Results pending.

## E6 Reader size

The [30M controls](E2-READERS/README.md) establish the reference. The [proposed size comparison](E6-DESIGN.md) would match lessons, seeds, controller and exposure at 3M, 30M and 100M. It would measure single-read accuracy, the gap to supplied sequencing, path survival and resource cost separately. The [shared-prefix rules](E6-PREFIX.md) specify when one saved state can support two histories. The [pilot protocol](E6-PILOT.md) measures training and restart costs before a size gets a full allocation. No matched three-size ranking is available.
