# Does a controller trained on saved reads still work with the live reader?

**Yes for the first four-operation comparison.** We replaced the recorded responses with fresh inference from the same frozen reader. Its 30,451,712 weights stayed fixed. The 24,648-parameter controller had to choose the operation, key source and requested field at every call. Only the reader could supply an answer. This is evidence for a trained caller on two-step instructions, with one development seed.

## How soon did the controller succeed?

Each entry counts paths that got every action, symbol and stop right in all six views. The last column requires success on the *same groups* at both readings. A familiar edit can cross into an unseen order. The five common unseen orders are AD, BA, BD, CB and DB.

| Panel | Instructions | Training | 9,216 | 12,288 | Retained |
|---|---|---|---:|---:|---:|
| Fresh | BA | Concentrated | 120 | 144 | 120 / 144 |
| Fresh | BA | Balanced | 144 | 144 | 144 / 144 |
| Validation | BA | Concentrated | 116 | 140 | 116 / 144 |
| Validation | BA | Balanced | 140 | 140 | 140 / 144 |
| Fresh | Five unseen | Concentrated | 491 | 670 | 491 / 720 |
| Fresh | Five unseen | Balanced | 718 | 718 | 718 / 720 |
| Validation | Five unseen | Concentrated | 489 | 659 | 489 / 720 |
| Validation | Five unseen | Balanced | 707 | 707 | 707 / 720 |

For BA, concentrated practice caught up by 12,288. The retention advantage comes from earlier success. The balanced schedule still had an advantage of 48 groups on each five-order panel at the final reading. Several edges change together, so the results cannot identify one pairing as the cause. Both arms share an initialization and a reader. More seeds are needed.

The supplied loop passed 144 of 144 BA groups on fresh and 140 of 144 on validation. The controller learned from action supervision. The [native reader controls](../E2-READERS/README.md) and a [caller taught only two operations](../E2-ONLINE/FINDINGS.md) remain separate studies.

## Replay and cost

Matching the [saved-call report](../E3-7612/FINDINGS.md) by arm, panel, reading, and original order reproduced all 3,410 recorded endpoint fields across the 16 orders and 288 retention counts across nine summaries. These checks share the same cases. They are consistency checks. The endpoint counters include overlapping measures of the same answers. Twelve table pairs per panel supply 12 starting keys each. The 24 extra retained BA groups on each panel came from the same number of additional successes on every table. Table resampling cannot estimate seed variation.

Ten verified inference receipts used 552,960 reader calls, including controls, on one Tesla P4. Summed evaluation time was 2,582.96 seconds, with another 53.44 seconds for setup. The largest allocation was 365,420,544 bytes. The maximum reserved by the framework was 509,607,936 bytes. These resource measurements cover online evaluation only. [Training costs and uncertainty](../E3-7612/FINDINGS.md) are reported separately.

Reader 7612 at 49,152 has SHA-256 `fd117da9060a39c3c05b42c254e7210db135c827ad1c7fdc19207b7d22def7f5`. Use the ten completed private directories pinned in [the costs section for each panel](scores.json). Pair them with the two controller records from the same frozen reader. The original reduction used the version of `tools/residual/learned/online.py` with SHA-256 `997943b4ff81aa1164be5b690a26598c457e2ca8be65443a380f2ec1ee925848`. Later versions can add fields. The released scores file has SHA-256 `408c2805a6dc90c51068a71caea551e7c88197b9f25394c94426a1b758574177`.

```sh
python3 -BS -m tools.residual.learned.online \
  "$TEN_COMPLETE_RECEIPTS" "$MATCHED_POLICIES" "$NEW_PRIVATE_REPORT"
```

[Full results](README.md) · [Reproduction steps](../REPRODUCE.md) · [Registered comparisons](../PLAN.md)

The generated report leaves unrelated cohorts empty. The independent confirmation panel remains sealed.
