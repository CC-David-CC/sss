# What the 30M readers learned by 73,728 updates and what held up later

**27 December 2026 · Three training seeds · Development panels only**

A reader can retrieve the right key while still failing to choose the next operation. The cleanest evidence comes from the same three sets of frozen weights. When the caller asked twice in the right order, all three cleared 99% strict success on B followed by A. When the reader had to perform both operations in one request, all three scored zero strict successes on that order.

Each reader has 30,451,712 parameters. Every table has twelve keys. BA means follow B from the starting key, then follow A from the returned key. Composition practice used AA, AB and BB. BA was withheld. Field-only readers practiced individual reads and saw no two-operation programs in training. Original accuracy requires the correct symbol and stop. A strict group must pass its original and five edits. Retained groups pass at both named readings. [Two thirds of familiar groups](../reader-transfer/paired/BA-VIEWS.md) include a BA edit. An AA group tests BA by changing its first operation, and a BB group by changing its second. Only AB keeps all six views inside the practiced set.

We measure generalization separately for each instruction set and record when it appears relative to practice fit. Following a familiar instruction on a new table, combining instructions in an unseen order, and continuing a longer program are separate tests. A skill can generalize early or late. We report its timing and persistence separately. A failure on BA does not erase a pass on AA, AB or BB.

## What worked consistently

| Field-only reader | Field conflicts retained early → late, out of 1,072 | Caller supplies BA, strict paths /576 | Single request BA, strict /576 | Shifted key, final answers /576 |
|---|---:|---:|---:|---:|
| 7612 | 436 → 1,052 | 571 | 0 | 0 |
| 7613 | 807 → 1,072 | 576 | 0 | 0 |
| 7614 | 857 → 1,071 | 576 | 0 | 0 |

[Field practice](../reader-transfer/paired/substeps/P4-49152.md) held composition practice at zero. Conflict retention compares 21,504 and 24,576 with 46,080 and 49,152. The call comparisons use the 49,152 endpoint. The supplied path requires both stopped reads to be right across every edit. Shifting the emitted key destroyed all original final answers. This directly tests whether the caller needed the intermediate result. It leaves open how to learn the caller.

### Did the field readers generalize? Was the gain delayed?

All three generalized field selection and retained it. None passed the [registered delayed-rise test](../reader-transfer/SUBSTEPS-FIELDS.md). The test required practice at or above 95% for two readings while fresh strict accuracy remained below 50% at both, followed at least 6,144 updates later by a sustained 90% retention gate. Every seed had already passed 50% on new tables when it first fit practice. This is evidence of generalization without a demonstrated delay.

The [same-question, changed-value control](../reader-transfer/paired/substeps/values-rtx-12288/README.md) tests whether single-question readers merely repeat a favorite answer. Swapping the answer labels changed what each question required. Across three seeds, readers trained on isolated questions got **both** versions right 3,294 times in 3,456 pairs. The six readers trained with worked examples and a local attention preference passed zero of 6,912. One of them ranked the correct row first 1,140 times in 1,152 originals. Finding the row and using its value are different competencies.

## How much did longer practice help?

The [staged packet histories](../reader-transfer/paired/substeps/learning-73728/README.md) used 12,288 value updates, 12,288 field updates, then composition. Each cell below shows the original requests answered correctly on the same held-out development tables.

| Seed | Familiar at 49,152 /1,728 | At 61,440 | At 73,728 | BA at 49,152 /576 | At 61,440 | At 73,728 | BA strict retained 61,440 → 73,728 /576 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | 1,693 | 1,588 | 1,725 | 246 | 6 | 1 | 0 |
| 7613 | 170 | 190 | 158 | 47 | 42 | 48 | 0 |
| 7614 | 170 | 161 | 1,670 | 52 | 44 | 52 | 0 |

![Practice and fresh-table learning by seed and instruction order](../reader-transfer/paired/substeps/learning-73728/accuracy.svg)

- **7612 generalized on all three familiar orders and lost transfer.** With only three mistakes in 1,728 originals at 73,728, each practiced order scored at least 573 of 576. All 78 strict BA successes at 49,152 had disappeared by 61,440. At 73,728 the reader located the correct first row on 576 BA originals and the second on zero. One final answer happened to be correct. This localizes a failure without identifying which alternative program it followed.
- **7613 improved on practice and regressed on new tables.** Practice rose from 697 to 1,857 of 2,304 while fresh familiar answers fell from 190 to 158. A [row-order test](../reader-transfer/paired/substeps/PROGRAM-73728.md) kept every fact fixed. Only 310 of 1,857 correct practice answers survived the shuffle. The other two seeds kept 2,302/2,303 and 2,183/2,265. This implicates dependence on layout. It does not identify the internal mechanism.
- **7614 learned late.** Fresh familiar accuracy rose from 161 to 1,670 of 1,728. The same interval also contained the first practice fit. We do not know which came first. The two later [persistence readings](../reader-transfer/SUBSTEPS-PERSISTENCE.md) test durability.

Training loss fell for both 7613 and 7614. The changes in fresh performance went in opposite directions. A single loss cutoff would obscure that difference. The late gain counts as generalization on those familiar instructions. Demonstrating a delay after practice fit requires finer measurements.

## Where to end today's comparison

Use 73,728 updates, the registered endpoint where the two [field-switch schedules](../reader-transfer/SUBSTEPS-FIELD-SWITCH.md) have equal exposure. Both processed 589,824 requests, including repeats. One spent 49,152 updates on composition and the other 24,576. The separate history above and the following six forks share seed labels but have different execution histories. Do not splice their checkpoints.

The [matched endpoint](../reader-transfer/paired/substeps/TOTAL-73728.md) counts the **same groups** passing all six views at both 61,440 and 73,728 updates. The earlier switch began composition at 24,576, the later switch at 49,152. At the endpoint all six readers answered at least 1,590 of 1,728 familiar originals on fresh tables. Earlier readers scored 1,716, 1,680 and 1,712 in seed order. Later readers scored 1,590, 1,724 and 1,597. The table below measures retention over the interval, which can favor a different schedule than the endpoint alone.

| Seed | Early switch, fresh familiar /1,728 | Late switch, fresh familiar /1,728 | Early advantage on fresh | Early advantage on validation | Retained BA /576, either switch on either panel |
|---|---:|---:|---:|---:|---:|
| 7612 | 505 | 61 | +444 | +458 | 0 |
| 7613 | 446 | 430 | +16 | −18 | 0 |
| 7614 | 534 | 386 | +148 | +131 | 0 |

Earlier composition practice led on fresh strict retention for all three seeds. For example, the later 7613 reader got 44 more original answers right at the endpoint but retained 16 fewer strict groups. One seed favored the later switch on validation. Neither schedule reached the registered 90% gate. Extra field practice by itself has weak support as a remedy for BA. The earlier schedule also had twice as much composition practice and a different optimizer history, so this comparison alone cannot explain the cause.

At equal **composition** exposure the longer field schedule gained 163 retained familiar groups for 7613 and lost 183 and 98 for the other seeds. [Both schedules retained zero BA groups](../reader-transfer/paired/substeps/SWITCH-24576.md). The later switch included 24,576 extra field updates in that comparison. The equal-total comparison above holds overall exposure fixed.

## Did the gain last?

The [86,016-update follow-up](../reader-transfer/paired/substeps/EXT-86016.md) extends the three staged packet histories. It has no equal-budget direct or interleaved control. The strict retention interval here is 73,728 to 86,016.

| Seed | Practice originals /2,304 | Familiar validation /1,728 | Familiar fresh /1,728 | Lower bound for **each** practiced order on both panels /576 | Strict familiar retained on fresh /1,728 | Fresh BA /576 | Strict BA retained /576 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | 2,287 | 1,706 | 1,708 | ≥554 | 539 | 3 | 0 |
| 7613 | 2,223 | 134 | 151 | ≥0 | 0 | 48 | 0 |
| 7614 | 2,253 | 1,676 | 1,684 | ≥524 | 425 | 33 | 0 |

Each practiced order contributes exactly 576 questions. Even if the other two orders both score perfectly, the remaining order has to account for the rest. Subtract 1,152 from the smaller panel total and floor at zero. The bound makes no assumption about which items passed. At this reading, **7612 and 7614 each surpassed 90% on AA, AB and BB individually on both development panels**. This is a descriptive check of original questions. The historical strict retention gate includes the edited questions as well.

Seed 7614 sustained the familiar gain over two consecutive readings. Seed 7613 first fit practice at 86,016 while remaining close to the uniform twelve-symbol guessing rate on fresh questions. These are different learning trajectories even though the models had identical size and exposure.

**Can the reader generalize on new tables even when the question changes?** The [edit counts](../reader-transfer/paired/substeps/EXT-86016.md#what-changed-under-edits) keep the instruction fixed, change the starting key, and independently reorder the table. Of 1,728 familiar groups on fresh tables, 7612 got all three versions right in **1,671–1,689**, 7614 in **1,605–1,642** and 7613 in **0–10**. These bounds follow from intersections of original-plus-edit counts. For instance, 1,689 key pairs and 1,690 reordered pairs had to overlap in at least 1,689 + 1,690 − 1,708 = 1,671 of the correct originals for 7612. This provides stronger evidence of generalization within the practiced instructions than repeated answers alone. It leaves transfer to BA open.

The difference between the two tests is large. With three correct BA originals at 86,016, at most three AA and three BB groups for 7612 could pass their BA edits. At most **582 of 1,728** familiar groups could possibly pass all six views at this reading. The reader passed 547, including at least 541 of the 576 AB groups. A low aggregate strict score can coexist with strong generalization on practiced instructions. The original six-view gate remains intact.

## Which other ideas earned a follow-up?

| Intervention | Measured evidence | Decision |
|---|---|---|
| [Stage the primitives before composition](../reader-transfer/paired/substeps/DIRECT-PACKET-49152.md) | At 49,152 updates, staged 7612 retained 549 of 1,728 familiar groups. The other five readers retained zero. | Keep the isolated skill checks. The schedule advantage did not replicate. |
| [Mix old and new lessons](../reader-transfer/paired/substeps/INTERLEAVED-PACKET-49152.md) | With a caller translating a value to a key, one packet reader retained 536/576 on fresh tables and 546/576 on validation. No packet reader retained a strict native BA group. [Sequence readers](../reader-transfer/paired/substeps/INTERLEAVED-SEQUENCE-49152.md) also missed the gate. | Interleaving sometimes preserved useful components. It did not teach reliable independent composition. |
| [Average gradients or AdamW changes](../reader-transfer/paired/substeps/averaging-rtx-2304/README.md) | All six short forks finished. Mean gradients retained 0, 0 and 2 BA groups of 576. Mean changes retained 0, 0 and 0. | The 2,304-update screen gives no consistent winner. These are synchronized replicas within each parent. |
| [Concatenate examples](../reader-transfer/paired/substeps/amount-rtx-12288/README.md) | On self-contained single questions, groups of 1, 2, 4 and 8 at training gave 3,370, 310, 291 and 288 successes out of 3,456. | Keep question boundaries explicit for this setup. Multiple visible examples made the task harder. |
| [Infer a missing instruction](../reader-transfer/paired/substeps/context-budget-12288/README.md) | An external chooser knowing the two possible rules solved 137/144 triples with one, two or seven clean examples. None of the six [local readers](../reader-transfer/paired/substeps/cue-rtx-12288/README.md) solved a full triple with seven. | Test how errors in the examples affect this advantage. Clean demonstrations alone did not teach native rule selection. |

## What to test next

Freeze the strong field readers. Test whether a small learned caller can choose both operations and carry the returned key without external sequencing. In the original curriculum B is always followed by B when it comes first. A learner can exploit that fact. Directly change one relation at a time to test this explanation, then vary successor diversity while keeping BA withheld. Another explanation is loss of the primitive reads during composition practice. The [two-call controls](../reader-transfer/paired/substeps/CALLS-49152.md) show why the frozen reader matters.

We close this summary at the 86,016 staged follow-up. The 98,304 reading belongs to the next persistence report. The [delayed-generalization follow-up](../reader-transfer/SUBSTEPS-LAG.md) asks whether practice stays high and fresh accuracy meets the 90% threshold at both 135,168 and 147,456. The [six experiments](PLAN.md) address the mechanism. Keep the 30M model size fixed when testing whether a different key representation changes the outcome.

These observations describe three training histories per condition. The tables recur across readings. Scores on repeated questions are dependent. No blind outcomes or confirmation examples were used.
