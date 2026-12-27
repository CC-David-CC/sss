# What changed when B had two possible successors?

**In seed 7612, the balanced controller retained 718 of 720 strict paths on the five common unseen orders. The concentrated controller retained 491.** The validation panel gave the same direction, 707 versus 489. The 30,451,712 reader weights stayed frozen. A recurrent controller with 24,648 trainable parameters chose both operations, the key source and the type of each read. Its training targets were actions. Only the reader returned answers.

[All 16 instructions and paired intervals](MATRIX.md) · [Training readings](README.md) · [Frozen reader control](../E3-SUPPLIED/FINDINGS.md) · [Study design](../PLAN.md)

This report covers one matched comparison using recorded calls from the real reader. A caller sees only the response to its own chosen action and key. The training report marks any arms outside this particular reduction as pending. [The earlier two-operation comparison](../E2-ONLINE/FINDINGS.md) has separate results.

## What did each controller learn?

We asked the same requests at 9,216 and 12,288 updates. Retained means the identical group passed both times. Every operation, register choice, emitted key, final answer and stop must be right. The first column of results checks just the original path. Keeping the instruction fixed adds another starting key and reordered rows. The registered strict check also changes the program in three ways.

| Development panel | Practice | Original path /720 | Fixed instruction /720 | All six views /720 | Strict BA /144 |
|---|---|---:|---:|---:|---:|
| Fresh | Concentrated | 648 | 586 | 491 | 120 |
| Fresh | Balanced | 720 | 718 | 718 | 144 |
| Validation | Concentrated | 646 | 583 | 489 | 116 |
| Validation | Balanced | 718 | 715 | 707 | 140 |

The five withheld programs are AD, BA, BD, CB and DB. Each has 12 starting keys on 12 table pairs. The strict gain was 227 groups on fresh tables and 218 on validation, with zero paired losses on either. The equal-weight mean difference was +31.53 percentage points on fresh and +30.28 on validation. Resampling 12 whole table pairs 2,000 times gives descriptive 95% intervals of +30.69 to +32.36 and +28.47 to +31.81 points. Table resampling cannot measure variation across training seeds.

- **BA improved sooner.** At 9,216 updates the concentrated controller executed BB for 12 of the 144 original BA requests on each panel. It corrected them by 12,288. Both controllers solved every original BA request at the end. The registered strict intersection still favors balanced by 24 groups on each panel.
- **BD revealed a shortcut.** Neither BD nor DB appeared in either practice schedule. On fresh tables, the concentrated controller issued BB on 60 BD originals at the first reading and 12 at the second. It got 92 stopped answers but just 84 correct paths at the first reading. At the second those counts were 133 and 132. Balanced issued BD on all 144 requests at both readings. Both arms retained every DB group.
- **The score depends on the question.** Concentrated retained 142 fresh AD groups with the instruction fixed, but only 47 across all six views. Two AD edits require BD. Both achieved just 84 correct paths at 9,216 and 132 at 12,288. The larger gap on edited instructions therefore includes trouble following BD.

### All 16 orders

| Panel | Practice | Practiced /1,152 | Unpracticed /1,152 | One table /1,152 | Across tables /1,152 | All /2,304 |
|---|---|---:|---:|---:|---:|---:|
| Fresh | Concentrated | 1,112 | 861 | 1,088 | 885 | 1,973 |
| Fresh | Balanced | 1,148 | 1,148 | 1,148 | 1,148 | 2,296 |
| Validation | Concentrated | 1,102 | 854 | 1,074 | 882 | 1,956 |
| Validation | Balanced | 1,134 | 1,134 | 1,134 | 1,134 | 2,268 |

These are strict intersections. Practiced and unpracticed families differ across arms. Compare the same five withheld orders for a paired effect. For balanced, every order's six individual view counts, original, strict and endpoint counts matched the supplied loop at both checkpoints and on both panels. Count agreement alone cannot establish identical decisions on each request.

## What the comparison isolates

Both arms start from the same controller weights and frozen reader. They receive the same starting keys, tables, batch sizes, total exposure per letter and number of repeated and cross-table instructions. The concentrated schedule always pairs a first B with B. Balanced also includes BC. Several other pairings and reverse exposures change together, so this comparison cannot identify one edge as the cause. Nor can the [two-operation result](../E2-POLICIES/README.md) serve as a matched third arm.

For this single balanced history, more than 90% of strict familiar and held-out groups passed at both readings on each development panel. Two more histories, online checks, unchanged primitive controls and the locked confirmation assessment remain separate requirements. These development scores alone do not establish success across seeds or a general algorithm for longer programs.

## Cost and audit

| Practice | Controller training s | Panel scoring s | Training lookups | Scoring lookups | Training ms per retained common fresh group |
|---|---:|---:|---:|---:|---:|
| Concentrated | 72.185 | 21.088 | 196,453 | 895,472 | 147.02 |
| Balanced | 71.413 | 21.014 | 196,463 | 895,472 | 99.46 |

These are elapsed CPU intervals on a single allocated core, with 12,288 AdamW updates and 98,304 requests per arm. Scoring covers all five readings across practice and both development panels. The cost ratio uses the training interval once per arm. It excludes census creation, online inference, checkpoint transfer, waiting and analysis.

Use [the pinned policy tree](../REPRODUCE.md), [bank identities](../banks.json) and [parent register](../parents.json). Select the field-practice reader at 49,152 updates, seed 7612. Its checkpoint SHA-256 is `fd117da9060a39c3c05b42c254e7210db135c827ad1c7fdc19207b7d22def7f5`. The common initial controller fingerprint is `ce61d60b1163ee0c35646460b3b01edd38d39bd59ee5c044465a685125c51fdf`. [Scores](scores.json) pin all five controller fingerprints, save hashes and decision digests in each arm. [Action counts](actions.json) record the actual calls on each unchanged-instruction view.

From a clean analysis checkout on an authorized CPU, point the variables below at both complete private policy directories and a new output directory.

```sh
python3 -BS -m tools.residual.learned.policies --by-instruction \
  "$OUT" "$CONCENTRATED" "$BALANCED"
python3 -BS -m tools.residual.learned.action_pairs \
  "$OUT/scores.json" "$OUT/actions.json" "$CONCENTRATED" "$BALANCED"
python3 -BS -m tools.residual.learned.order_matrix "$OUT" \
  --scores-sha256 9b206c82492cc04560c8e436e477336b3dde2bfdab5288237df601a830eed8eb \
  --actions-sha256 59a21ff403c1b11eda2d61e2c612f79a4c938f3ce73348115b7ae0737e9f9a88
```

The last command checks this exact reduction. For a new measurement, record and independently verify its own hashes, since timings differ. Compare the output matrix with [the measured matrix](MATRIX.md). Keep individual requests and checkpoints private.
