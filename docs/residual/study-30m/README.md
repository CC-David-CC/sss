# Can we teach computation independently of content?

**A learned caller combined two familiar operations in an order
omitted from practice.** With temporary feedback on which instruction
to read, the system retained **571, 576 and 576 of 576** fresh B-then-A
groups. With action training alone it retained **zero** in all three
seeds. Reliable transfer in a single prompt remains unresolved.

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

## Next test

**Keep the 30M reader and full credit. Make the second operation depend
on the first generated key.** Today the controller can pass a returned
key without inspecting its identity. Let the selector inspect that key.
Split keys randomly into two sets, show which instruction goes with
each set and counterbalance their order.
Change one fact so both the required instruction and the answer change.
Separately reorder rows and rename identifiers consistently, including
set membership, to preserve the mapped answer.

Compare fading position feedback, shuffled feedback and action loss
alone with matched starts, examples and budgets. Include a supplied
solver, a fixed order and a selector denied the key while the reader
still receives it. Require both edited answers and complete paths
to last after help ends. Charge training, reads, evaluation and retries.
This proposed test would distinguish using the key to choose an
operation from replaying a two-position schedule.

[Reproduction and evidence index](../DNPA-EVIDENCE.md) ·
[Search the studies](../SEARCH-30M.md) ·
[Literature coverage](../LITERATURE.md) ·
[Frozen levels](../../ASCII-LEVELS.md)

The studies use separate generators and denominators. None changes
Level 0, opens the blind bank or qualifies a candidate for promotion.
The original assessment at round 4,096 remains pending.
