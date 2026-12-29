# Independent check of two practice schedules

[Three paired histories and chart](REPLICATION.md) · [Third history](../E3-7614-independent/FINDINGS.md) · [Design](../PLAN.md) · [What the order tests distinguish](../E3-ORDERS.md)

## Does balanced practice help every time?

**Balanced practice improved retention in one history. The other two tied at the ceiling.** The primary test asks the controller to do B first and use its returned key to do A. On fresh tables, balanced practice kept 24, 0 and 0 more of these BA groups out of 144 for seeds 7612, 7613 and 7614, respectively. Across the five shared unseen orders it was 227, 0 and 0 out of 720. Validation gave 24, 0 and 0 for BA and 218, 0 and 0 across the five. The entire positive mean difference came from [seed 7612](../E3-7612/FINDINGS.md). In [7613](../E3-7613/FINDINGS.md) and [7614](../E3-7614-independent/FINDINGS.md), the first trained reading was already perfect.

The concentrated schedule always follows B with B during practice. The balanced schedule sometimes follows B with C. Both schedules practice eight ordered pairs using the same total number of examples. AD, BA, BD, CB and DB are absent from both.

### Fresh results on the five shared orders

Each score counts groups that passed all six views out of 720. Retention requires the same groups at 9,216 and 12,288 updates. The last column counts groups that passed at 12,288 but failed at 9,216.

| Seed | Schedule | 0 | 3,072 | 6,144 | 9,216 | 12,288 | Retained | Late gains |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 7612 | Concentrated | 0 | 646 | 520 | 491 | 670 | 491 | 179 |
| 7612 | Balanced | 0 | 718 | 718 | 718 | 718 | 718 | 0 |
| 7613 | Concentrated | 0 | 720 | 720 | 720 | 720 | 720 | 0 |
| 7613 | Balanced | 0 | 720 | 720 | 720 | 720 | 720 | 0 |
| 7614 | Concentrated | 0 | 720 | 720 | 720 | 720 | 720 | 0 |
| 7614 | Balanced | 0 | 720 | 720 | 720 | 720 | 720 | 0 |

At the final reading alone the gap for 7612 is 48 groups. Requiring both readings makes it 227 because 179 of the final passes had failed at 9,216. We need a later measurement to tell whether those gains last. A flat final score can also hide errors in how a request was executed. On AD the concentrated controller for 7612 retained 144 original paths, 142 when the key and row order could change, and only 47 when instruction edits also counted.

The paired intervals in the [individual matrices linked here](REPLICATION.md) describe variation across table pairs within a training history. Three histories leave substantial uncertainty about new seeds. Several transitions change together between schedules. The design cannot isolate a single causal mechanism. The next comparison should preserve these panels and record earlier readings separately. A [larger alphabet](../ALPHABET-PROPOSAL.md) could test more unseen orders. Longer chains would separately test whether a returned key stays useful over additional calls.

## What was repeated

The two runs for reader 7614 are independent executions of the registered E3 protocol. They share one reader, one initialization and one set of development tables. They contribute **one** paired training history. The other two histories come from the previously published [7612](../E3-7612/MATRIX.md) and [7613](../E3-7613/MATRIX.md) aggregates. A repeat of the same seed would still count once.

The 30,451,712-parameter reader had received 49,152 updates. The two new 24,648-parameter controllers learned from action labels. They made their own calls and received recorded outputs of the frozen reader. Each arm started from the same controller weights and optimizer settings and saw 98,304 practice requests. The final two readings use the same group IDs. Intersecting those groups measures retention at the two readings. It cannot show what happened between them.

The [supplied sequence](../E3-SUPPLIED/FINDINGS.md) gives a positive control for the reader. The untrained controller gives a negative control. A correct answer with an incorrect route fails the path test. Instruction changes, changed keys and row reorderings are scored explicitly. No development observations were relabeled as confirmation. The confirmation panel remains sealed.

## Reproduction boundary

The chart and the three-history table can be rebuilt from public aggregates. Reproducing the private training pass requires the two original frozen-reader records or a fresh verified replay. The [reproduction guide](../REPRODUCE.md) describes how the training records, operation bank and scoring programs fit together. The JSON files in this report contain counts, timings and fingerprints. Individual trials and checkpoints are excluded.

Use the original trainer at `2f4de7d3df7de14ee98c3c37725a7ffe9dd434f1` and the scoring programs at `20c907f5d7e353cc85f670c8746fe17b9103740c` in separate directories. Preserve the auxiliary imports under `tools/residual` at the training revision. The trainer fingerprints only the Python files under `sss` and `sss_integration`. The independent check also verified the twelve imported reporting modules byte for byte against that revision. The first setup attempt stopped on a missing import before any training. Both identities passed inspection after restoring the original modules.

The training runtime was deterministic CPU PyTorch `2.7.1+cu118`, one thread, with CUDA hidden. The paired histories use the [registered request orders](../controller.json) and [reader roster](../parents.json). Each save was restored and checked against its model and observation digests. Both arms completed the planned readings at 0, 3,072, 6,144, 9,216 and 12,288 updates. Offline lookup times cannot establish live reader speed.

## Rebuild the chart and comparison from public counts

Run from the root of a checkout containing these new folders. Use the scoring code from the revision above. Choose an unused output directory. The reducer checks the scores, issued actions and frozen response bank for each paired history before making any comparison.

```sh
set -eu
base=docs/residual/learned-composition
python3 -BS -m tools.residual.learned.order_replication e3-review \
  --pair "$base/E3-7612" \
    9b206c82492cc04560c8e436e477336b3dde2bfdab5288237df601a830eed8eb \
    59a21ff403c1b11eda2d61e2c612f79a4c938f3ce73348115b7ae0737e9f9a88 \
    160ef7ccd52d1752ef7a0b35d68a37ed0d74818891959d19cbaddc25d67e6c12 \
  --pair "$base/E3-7613" \
    b80e3d3a0aff2dca2ca1ad95a61b0b19da31dd40eeb9f0aadca6cdd734d29409 \
    0b947c17f0ec44c0e9ace75e583c054093d47f267edd32f50a1ed800f2291d1c \
    d4d71b71d32800250f2e5866233436fc3b33b33612a8a7943230b4c728515534 \
  --pair "$base/E3-7614-independent" \
    b8eb10652780fa104b71c70b37fe4ca642164a348dc227acef077a247ef60632 \
    6fea58febdf80b1eef2480d3e4cef9b0388b4315964f0b2b997e7a054387bab6 \
    d4d71b71d32800250f2e5866233436fc3b33b33612a8a7943230b4c728515534
sha256sum e3-review/orders.svg e3-review/REPLICATION.md
```

The expected SHA-256 values are given below. The one publication adjustment replaces the four occurrences of the relative destination `../E3-7614/MATRIX.md` in the generated comparison with `../E3-7614-independent/MATRIX.md`. All measured values are unchanged.

| Output | SHA-256 |
|---|---|
| Generated chart | cf88a7d163d3cac57f42dca9502de8ddea1727dbc6b27beb51864280697c419e |
| Generated comparison | 34c0c433c2cfaf377cf91464d4b1a4348c24b944a216636a2f3a569bc1f997cc |
| Comparison with working links | d364a0411253fec4a739b209626962d78ee46ccf2e5776eae9bd85da8c5a81de |

## Verification

The local suite passed all 26 tests in the four modules below. It checks key and order edits, path scoring, incomplete calls, paired turnover, conflicting inputs and the three-seed comparison. A second count reproduced 960 instruction readings, 192 late retention cells, 1,152 action summaries and 36 table-paired intervals across the two development panels.

```sh
python3 -BS -m unittest -v \
  sss_tests.test_composition_instructions \
  sss_tests.test_composition_actions \
  sss_tests.test_learned_order_matrix \
  sss_tests.test_order_replication
```
