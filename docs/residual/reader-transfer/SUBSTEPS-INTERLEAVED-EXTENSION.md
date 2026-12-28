# Does a late improvement in two calls survive more practice?

This follow-up records the decisions before any update past 49,152 on
the six interleaved histories. Keep the [original comparison](SUBSTEPS.md)
fixed. The earlier results motivated this study. The two development
panels have already been examined.

With a caller passing B’s answer into A, [packet reader 7613](paired/substeps/INTERLEAVED-PACKET-49152.md)
went from 3 to 531 successful paths on 576 fresh originals between
36,864 and 49,152 updates. It passed all six views on 420 starts at the
later reading and retained zero. Packet 7612 already retained 536.
[Sequence reader 7614](paired/substeps/INTERLEAVED-SEQUENCE-49152.md)
still answered both calls correctly on only four fresh starts.
[None of the six](paired/substeps/CALLS-49152.md) retained a complete
B→A group with both instructions in a single request. Does that gap
persist when practice continues unchanged?

## Two complete waves

Resume every original interleaved reader from its own archive. Use
packet and ordinary sequence mode, 30,451,712 parameters each. Keep
seeds 7612, 7613 and 7614. Each entry below is the SHA-256 of the
checkpoint in the corresponding published 49,152 aggregate. Verify
the bytes, size, model identity, design and parent chain before use.

| Reader | Seed | Checkpoint |
| --- | ---: | --- |
| [Packet](paired/substeps/compare-7612-packet-interleaved-49152.json) | 7612 | `f32b321df448e37ee3af3fddfd9157ae25e4fdab20b93ff3f1bd95f644f66687` |
| [Packet](paired/substeps/compare-7613-packet-interleaved-49152.json) | 7613 | `288a3761bf063b6dd18c630771717d0548ac974cbd1c6cab66cb5decbaa5bc80` |
| [Packet](paired/substeps/compare-7614-packet-interleaved-49152.json) | 7614 | `076e58d8096853243bf7fb957751814ac9302da4725033cd6b194e21dfa61f5b` |
| [Sequence](paired/substeps/compare-7612-sequence-interleaved-49152.json) | 7612 | `7b2f48ae95e4f2d2bc15c69997be40cf5a22aba97c71a3be2f928f809505c84b` |
| [Sequence](paired/substeps/compare-7613-sequence-interleaved-49152.json) | 7613 | `faa9fbeb8aa26e539e97a28c3267dec62ca11281c13bcfd7cd29286b752bd409` |
| [Sequence](paired/substeps/compare-7614-sequence-interleaved-49152.json) | 7614 | `f300ac61303a0d456c3c7cd788ee38d26981b41efbd24b7c9ffe2c1e7ded06f1` |

At 61,440 run packet then sequence, each in ascending seed order.
At 73,728 reverse the six entries. Complete and check the first wave
before the second. Preserve failures and missing cells. A recovery
after an infrastructure fault uses the same verified parent and cursor.
Keep partial attempts apart. Never select a seed, repeat a measurement
or shorten a run on the basis of loss, accuracy or an apparent transition.

Keep the [task definitions and permutations](../../../sss/suites/ascii_school/reader_substeps.py).
Each cycle has one single-value batch (V), one field batch (F) and
two composition batches (C). Continue VFCC from the absolute cursor,
including the partially used permutations. Every task has its own
pseudorandom stream initialized with the seed. Verify the entire
49,152 prefix, the order of every example and its seven batch partners,
and equality of practice streams within each packet and sequence pair.
Use AA, AB and BB for C. Withhold BA throughout. Keep all development
and blind tables out of training.

| Total updates | V batches | F batches | C batches | Total input positions per reader |
| ---: | ---: | ---: | ---: | ---: |
| 49,152 | 12,288 | 12,288 | 24,576 | 39,321,600 |
| 61,440 | 15,360 | 15,360 | 30,720 | 49,152,000 |
| 73,728 | 18,432 | 18,432 | 36,864 | 58,982,400 |

Each new block has 12,288 updates, 98,304 examples counting repeats
and 9,830,400 input positions. Retain the FP32 execution stack,
recomputation choices, prompts, targets, clipping, AdamW state and
clock, weights, random states and batching. Restore the parent
assessment exactly and verify a two-update split, rollback and
measured restart as in the [comparison runner](../../../sss_integration/reader_substeps_compare.py).
Verify archive readback and the reduced scores independently.
Keep the existing limits of 30 minutes per launch and 400 MB per
checkpoint. Report checks, training, probes, transfers and actual
wall time separately.

## Readings and controls

Keep V probes every 3,072 updates. Run all original probes at 61,440
and 73,728. Include practice, validation and fresh separately. Use the
same solver, blind-input, constant and shifted controls as the original
probes. The blind evaluation data remain sealed.

* **One request.** Give both instructions together. Require the
  correct final symbol and stop with no supplied location, key or
  second call. Track first and second locations, joint hits, output
  after both ranks were correct, and strict groups separately.
* **Two calls using a value.** Ask B for its value with prompt 26.
  Translate its actual stopped symbol by subtracting 14 and ask A
  for the value at that key. Charge two logical calls per complete
  attempt. The evaluation reuses a census of standalone responses.
  Record measured probe costs separately from logical calls.
* **Two calls using a key.** Ask B for the key directly with prompt
  30. Use the emitted key unchanged. Prompt 29 asks for a different
  field. Score the same second value call and retain the conflict
  tests. An invalid symbol or missing stop fails the path.
* **Checks on both callers.** Compare with shifting the returned
  key forward by one modulo twelve and with using the starting key.
  Count original first successes, final-only successes, both stopped
  calls, and failures after a correct first response. Also evaluate A
  at the true key using the independent single-call census. Never
  supply that key to the free caller. The controlled caller chooses
  the next instruction. It does not show that the model learned
  to choose the instruction.

A complete group passes the original and the changed starting key,
row order, first instruction, second instruction and alternative
path. Both calls must pass on every view for a complete two-call
path. Keep all views, answer changes and losses. A correct final
answer reached through an incorrect intermediate symbol earns no
path credit.

## Decisions fixed before the next update

1. **Primary comparison.** For each seed and architecture count
   complete BA groups retained on the same starts from 61,440 to
   73,728 by the translated-value caller and by one request. Give
   the signed difference on each panel. Count a consistent advantage
   for either method only with a strict difference in that direction
   on both development panels for all three seeds of that architecture.
   Report ties and reversals. Apply the same comparison separately
   to the direct-key caller. No pooling across architectures.
2. **Mastery and persistence.** Keep the original 90% threshold for
   each method on both panels separately. For BA this requires at
   least 519 retained groups out of 576 on each. Also report the
   49,152 to 61,440 interval. A method meets the threshold in both
   intervals only if it passes each. Adjacent intersections do not
   identify a three-reading intersection. If the first and second
   intervals retain L and R groups and M passed at 61,440, bound the
   count passing all three by max(0, L + R − M) through min(L, R).
   Only a lower bound of at least 519 on both panels establishes that
   many common successes throughout.
3. **The late rise.** For packet seed 7613 separately follow the
   420 fresh and 379 validation groups that passed the value
   caller at the 49,152 boundary after failing at 36,864. Report
   how many of those pass at 61,440 and bound how many pass all
   three. The first interval cannot reach 519 on either panel.
   For the other five readers, bound the overlap of their newly
   correct groups with later successes when it is unknown. These gains
   alone cannot establish grokking or an exact transition time.
4. **Trade-offs.** Report originals, strict successes, retained,
   gained and lost groups for familiar and withheld instructions
   and both callers. Include standalone V, F, controls and the native
   results. A smaller caller advantage achieved by losing the caller
   is different from an improvement on one request. For each method
   compare packet minus sequence on the same starts and budgets by
   seed. Report the final signed differences alongside the baseline
   differences and any familiar losses. Distinguish the component
   tests from actual emitted-key use. Keep comparisons to the staged
   composition-only continuation descriptive, since the post-switch
   task mix differs.
