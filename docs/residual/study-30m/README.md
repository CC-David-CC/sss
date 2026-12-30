# Can we teach computation independently of content?

**A learned caller combined two familiar operations in an order
omitted from practice.** With temporary feedback on which instruction
to read, the system retained **571, 576 and 576 of 576** fresh B-then-A
groups. With action training alone it retained **zero** in all three
seeds. Reliable transfer in a single prompt remains unresolved.

A [separate selector study](../learned-composition/KEY-SELECTION/README.md)
made the next operation depend on the first result. All twelve aligned
selectors learned the complete rule. Only four passed every late check.
[Closer measurements](../learned-composition/KEY-SELECTION/TIMING/README.md)
revealed losses and recoveries between checkpoints.

CC-David-CC prioritized practicing the individual steps longer before
combining them. Reader counts follow seeds 7612, 7613 and 7614.
Fresh tables stayed outside practice. We evaluated them repeatedly.

## Following a key through two reads

Suppose B sends 3 to 8 and A sends 8 to 5. A caller must ask B first,
carry 8 into A and stop after 5. A correct last symbol can conceal the
wrong procedure. On [these tables](../learned-composition/E1-COLLISIONS.md)
AB and BA gave the same final value on 68 of 576 fresh starts.

1. **Retrieve the content.** After [matched single-read practice](../reader-transfer/paired/substeps/PAIR.md)
   the row-based packet readers retained 1,108, 1,152 and 1,152 newly solved
   groups out of 1,152. The causal sequence readers retained 501, 0
   and 384. Each group needed the correct stopped answer on the original
   and four edits at both 9,216 and 12,288 updates. Both architectures
   received row and trace supervision. The packet readers took longer
   to train but retained **2.89–3.00 new groups/s** versus **0–1.53**
   including the runner and archive. Sequence reader 7613
   underfit. Sequence reader 7614 lost 438 groups between readings.
2. **Choose the instructions.** After [field practice](../reader-transfer/paired/substeps/P4-49152.md)
   we froze the 30,451,712-parameter packet readers at 49,152 updates.
   For each reader, a 24,648-parameter controller practiced AA, AB and BB.
   [Practice feedback](../learned-composition/E2-SLOT-PRACTICE/README.md)
   taught it which instruction position to read. The loss weight fell to
   zero by update 9,216. Controls had the same initialization, examples,
   order and action loss. BA was omitted from practice.
3. **Use the returned key.** On [live calls](../learned-composition/E2-SLOT-LIVE/README.md)
   the taught controllers solved all 576 original fresh BA paths at
   both 9,216 and 12,288. Shifting the generated key by one before
   the second call eliminated every correct original final answer.
   No evaluation hints supplied a position, key to carry or answer.

### When did the new order start working?

Fresh BA paths out of 576 groups per reader require the correct actions,
sources, keys, replies and stops on all six views. Changed keys and
instructions required different answers. Reordering rows and taking
another route to the same key preserved the answer. Retained means the
same group passed at both final readings.

| Reader | Taught at 3,072 | At 6,144 | At 9,216 | At 12,288 | Taught retained | Action only retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 7612 | 571 | 571 | 571 | 571 | 571 | 0 |
| 7613 | 576 | 576 | 576 | 576 | 576 | 0 |
| 7614 | 0 | 480 | 576 | 576 | 576 | 0 |

For 7612 the gain was 99.1 percentage points (descriptive 95% interval
98.1–100 from resampling 48 whole tables within that seed). Validation
retention was 572, 576 and 576. The action-only controllers
[ran AB for BA](../learned-composition/E2-POLICIES/FINDINGS.md).
Each got 68 fresh BA originals right and zero full BA paths.
The two-call interface and available actions were designed in advance.

Training on recorded outputs took 235.52 s across the three taught
runs versus 218.38 s for controls. Live verification including the census
took 3,216.68 evaluation seconds for 691,200 calls. These clocks cannot
establish a speed advantage.

## What broke when readers practiced two steps together?

These interventions use separate branches. In two calls a fixed caller
asked B for a key, then asked A for a value at that key. In one prompt
the reader saw both instructions and had to return the answer directly.

| Intervention | What changed on fresh tables |
| --- | --- |
| [Switch to composition practice](../reader-transfer/paired/substeps/SWITCH-EARLY.md) | Eight updates cut successful paths from 96/96 each to 39, 77 and 70 despite legal first replies. By update 32 every reader ranked the right first row highest, yet only 2, 0 and 4 paths succeeded. |
| [Require a legal key](../reader-transfer/paired/substeps/KEY-RANK.md) | After 3,072 updates, restricting the first reply to legal keys recovered just 2/576 paths per reader and zero complete groups. |
| [Exchange output weights](../reader-transfer/paired/substeps/OUTPUT.md) | After 3,072 updates, the original readers with the new output weights scored 576/576 paths each. The reverse scored zero. |
| [Continue single-read reminders](../reader-transfer/paired/substeps/KEEP.md) | With reminders for B’s key and A’s value, 123 of 187 strict two-call groups survived every check through 3,072 more updates. Discarding the reminder gradient preserved none. |
| [Rename the operations](../reader-transfer/paired/substeps/RELABEL.md) | Exchanging A and B in the question and table let one frozen reader solve 555/576 strict groups instead of zero. The caller chose the spelling. |

At the reminder endpoint, those practicing B’s key and A’s value
solved 189/288 strict groups in two calls and 3/288 in one prompt.
Discarding those gradients gave zero on both. At 128 updates the
advantage was inconsistent. Both sham branches agreed.
The nine pairs cost 11,174.73 s including failed attempts and gaps.
Across all nine pairs, reminders added 136 two-call groups correct at
every check and zero such one-prompt groups.
[Choosing by confidence](../reader-transfer/paired/substeps/PREFER.md)
beat every shifted choice in only one of 36 comparisons.
[Choosing fields by operation](../reader-transfer/paired/substeps/RECODE.md)
helped readers practicing the opposite fields at the last reminder.
The advantage failed the registered test after withdrawal.

## What if the reader keeps practicing the individual steps?

[Six interleaved readers through 73,728 updates](../reader-transfer/paired/substeps/INTERLEAVED-73728.md)
practiced each step alongside AA, AB and BB. They never practiced BA.
With a caller translating the value returned by B into the next key for A,
all three packet readers kept at least 90% of the same complete BA groups
at 61,440 and 73,728 on both development panels. None of the three sequence
readers reached that threshold. With both instructions together, the best
retention was one fresh group out of 576. The caller still chose the steps.

## Did more practice help?

[Reader 7613](../reader-transfer/paired/substeps/LAG-147456.md)
rose from 151 to 179 of 1,728 familiar requests on fresh tables in 61,440
updates after first fitting practice. No seed retained a strict BA
group at the last pair. In a [24-record study](../structured-teaching/post-fit/FIT10752.md)
both teaching and full tuning reached 768/768 practice and 3/48
validation originals at 1,032,192 updates. On [matched branches](../structured-teaching/rebinding/JOINT.md)
of seed 7310, varying layouts or values retained 48/48 validation
families at 337,920 and 344,064. Both unchanged controls retained zero.

[Averaging gradients](../reader-transfer/paired/substeps/averaging-rtx-2304/README.md)
retained 0, 0 and 2 strict BA groups out of 576 across three 30M
parents. Averaging separate AdamW changes retained zero each.
[Both schedules](../reader-transfer/paired/substeps/AVERAGING-STUDY.md)
fell from 0.0003 to 0.000075 over 2,304 updates. This comparison
leaves the effect of the learning rate schedule open.

## Should the next reader use predicted credit?

**Keep full backpropagation as the reference.** Each smaller packet
study used its own task and budget.

| Test | Result |
| --- | --- |
| [Two consumers](../dnpa-v1/README.md) | At update 192 on the exact trajectory, median held-out squared error relative to predicting zero was 0.999982 for the practice mean and 1.000017 for both route gating and shifted gates. These updates were synchronous. |
| [Early updates](../dnpa-v2/README.md) | Updating before decoding took 1.519 s versus 1.516 s synchronously (median training windows). No synthetic or noise arm matched practice loss within 0.05 nats of exact. Underfitting leaves the regularization question open. |
| [Route teaching](../dnpa-v3/README.md) | With values and decoder fixed, practice supervision raised short answers from 57, 64 and 57 to 384/384 each. Shuffling routes reduced that to 39 each. Joint training without route labels already reached 380, 382 and 384. |
| [Two readers](../dnpa-v4/README.md) | The ready reader alone retained 575/576. Forecasting the later request released the producer 1.23 ms before feedback, yet the whole step took 4.71 ms versus 3.99 ms for exact. |
| [Matched coverage](../dnpa-v6/README.md) | Exact credit retained 242/576 groups versus 124 for semantic targets and zero for shuffled targets, even though semantic targets led 572 to 555 at the end. |
| [64 recurrent steps](../dnpa-v8/README.md) | Exact retained 146/576 versus 27 for semantic credit. Both worked when read early, so the task cannot establish a need for all 64 steps. |
| [Selective sharing](../dnpa-v12/README.md) | With early exposure, exact and straight-through credit each tied always sharing at 576/576 retained. Predicted credit retained 434. |

## What carries back to ASCII School?

The [original 30.48M run](../dense3072/README.md) averaged 135.18/168
fresh whole answers in the final 64 rounds through 3,072, after 135.13
in the preceding window. The descriptive 95% interval across three
seed means was 129.35–141.02. Lookup scored 137/1,536 fresh versus
1,466/1,536 familiar. Without a tool declaration, changing the key
left the first prediction constant on 120/144 table and seed pairs.
The frozen paired-call score for 4203 went from 32/32 to zero and
back in three rounds. Correct-prefix grading cannot verify tool execution.

In a separate study of [all 21 skills](SKILLS.md), credit through three
passes beat credit through two on rotating fresh counts in every seed
on 16 skills. Five also gained in **new validation answers retained
per second** in every seed. Overall rates per 1,000 s were 8.1, 15.3 and
13.0 versus 0, 1.8 and 0.5 for seeds 5211–5213. Among fixed cases
wrong at round 16 and correct at 24, full credit kept 95 and lost 89
at round 32. Shorter credit kept five and lost 26. The histories already
differed at round 16. Rotating questions cannot measure this retention.
No finite horizon establishes a learning ceiling.

## Can a returned key choose the next instruction?

In BA the second instruction is always A. In the
[conditional task](../learned-composition/KEY-CHOICE.md), the returned
key selects between two displayed sets of six keys. Each set names the
instruction to run next. Switching the key to the other set must
change the instruction. Moving both sets to opposite display positions
must preserve it.

**All twelve aligned selectors learned the rule. Five finished with
zero complete groups.** Only the 2,377-parameter selector trained here.
[Both layouts](../learned-composition/KEY-SELECTION/METHOD.md)
received the same information. The flat model saw all bits together.
The aligned model processed each key with its row membership, then
summed across keys. That design supplies invariance to renaming.
In exact arithmetic only four cases remain, from two possible matching rows
and two display orders. All four occur in practice. The aligned model required
4,392 linear weight multiplications per example, versus 2,312.

[With exact symbolic reads](../learned-composition/KEY-SELECTION/README.md),
each fresh group required eight correct paths. Retention counts the
same groups correct at both readings. Ranges cover twelve runs per
layout across three seeds and four feedback schedules.

| Layout | Retained at 9,216 and 12,288 | Retained at 36,864 and 49,152 |
| --- | ---: | ---: |
| Flat | 136–268 of 384 | 134–220 of 384 |
| Aligned | All twelve kept 384 | Seven kept 384, five kept zero |

[Checking every legal input](../learned-composition/KEY-SELECTION/FINITE.md)
showed that all twelve aligned selectors got 22,176/22,176 right at
12,288. At 49,152 each action-only run had adopted a shortcut.
One always chose C, one always chose D and one always followed the
first displayed row. With continuous row feedback, seed 8213
identified the right row on all 3,072 fresh views but chose correctly
on only 768. All three shuffled-feedback controls passed both late
readings. These comparisons cannot attribute stability to correct hints.

**A perfect final score can hide repeated failures.** We
[replayed the same twelve histories](../learned-composition/KEY-SELECTION/TIMING/README.md)
from update 24,576 and checked every 96 updates. Four passed all
257 checks, three fell to zero and recovered by the end, and five
ended at zero. Across the twelve histories we observed 15 drops and
10 returns. One shuffled control scored perfectly at all three
original checkpoints but fell to zero six times between them.

Individual action accuracy on practice and fresh inputs matched at
all 3,084 readings. Both were below 100% at 286 readings. At 44
of those, the row head was still perfect. These failures affected
the practiced rule itself. The replay cannot identify the cause or
resolve changes within a 96-update interval.

[Replaying saved calls from reader 7614](../learned-composition/KEY-SELECTION/RECORDED.md)
gave the same split. All twelve aligned selectors retained 1,152/1,152
groups early. The same seven kept them all late. This test used seven
views of previously evaluated tables, changing the starting query
instead of editing a fact. It cannot establish live speed or transfer
across readers.

## Recommendation for the next model

**Keep the 30M reader with full backpropagation. Train a small caller
separately and test the pair after long practice.** Track when the
reader returns the right key, when the caller chooses the right next
operation and when the resulting answer survives edits. Report fresh
acquisition and retention separately, including regressions after
practice fit. Count the cost of training both parts and making both
calls.

The next controlled comparison should vary the learning rate after
the rule is learned. Fork the same weights and AdamW state at 24,576,
keep the example order fixed, and compare unchanged and reduced rates
with a frozen copy. Keep all seeds and teaching controls. Check both
action and row margins across the full rule and test unchanged and
edited calls on fresh tables with multiple live readers. This would
test whether late failure can be prevented and whether the advantage
survives a change of reader.

[Reproduction and evidence index](../DNPA-EVIDENCE.md) ·
[Search the studies](../SEARCH-30M.md) ·
[Literature coverage](../LITERATURE.md) ·
[Frozen levels](../../ASCII-LEVELS.md)

The studies use separate generators and denominators. None changes
Level 0, opens the blind bank or qualifies a candidate for promotion.
The original assessment at round 4,096 remains pending.
