# Can the reader learn which field to ask for?

**Compare the same lessons together and four updates apart.** In [the frozen check](LINKS.md), all six readers followed a renamed record number but requested text when asked for the actor. Their original [practice](ROLES.md) always ended a two-call lesson with a text lookup. This follow-up deliberately teaches the missing second operation. It asks when the lesson sticks and whether it helps with other combinations.

This is a training plan and data audit. No new model scores appear here.

## What changes in one example?

Ask two questions about the same record in the same synthetic history.

- Read parent ID then its **text** for event 2.
- Read parent ID then its **actor** for event 2.

The questions differ by one word. The model must issue a first call, use the returned ID to choose and issue a second call, read its result, produce the answer and stop. Both first calls and their observations are identical. The second calls use the same ID with different operations.

## Three continuations of each reader

Use the packet and sequential 30,482,944-parameter readers with compact commands from [one million examples](MILLION.md). Keep each model's own weights, AdamW state and random state. The seed is 7701. Use the same learning rate of 0.0003, clipping, batch size eight, masked next-token loss and vocabulary. Warmup already finished. Each continuation adds 12,288 updates. Run the full registered horizon regardless of training loss, plateaus or early success.

| Schedule | What occupies the eight slots at each update |
| --- | --- |
| Ordinary | The next eight practice examples after the millionth |
| Together | The first six ordinary examples, followed by a text question and an actor question about one parent |
| Apart | Those same six, the same text question and an actor question exchanged with the batch four steps away |

Exchange positions 0–3 with 4–7 within each eight-update block. The actor question keeps its complete history and verified labels. The two matched schedules have the same multiset of tokenized examples in every block and identical counts of tokens, supervised labels and padded positions at each update. The two questions are separate sequences with no shared attention. The contrast tests putting the two losses into the same update. Altering the order of gradient updates can also affect AdamW.

The ordinary continuation controls for additional updates. Its exposure to other tasks and its token cost differ. A comparison with the ordinary run alone cannot identify an effect of putting examples together.

| Per reader | Ordinary | Apart | Together |
| --- | ---: | ---: | ---: |
| Examples | 98,304 | 98,304 | 98,304 |
| Parent ID then text | 6,144 | 16,916 | 16,916 |
| Parent ID then actor | 0 | 12,288 | 12,288 |
| Latest then text | 3,096 | 2,368 | 2,368 |
| Tokens | 3,212,194 | 3,505,737 | 3,505,737 |
| Supervised labels | 1,008,629 | 1,145,024 | 1,145,024 |
| Padded prediction positions | 4,091,200 | 4,476,776 | 4,476,776 |

The added histories start at practice index 2,000,000, disjoint from the ordinary continuation, with the original 1701 generator seed. Small identifier alphabets allow coincidences. In the apart condition 514 of the final-slot pairs have the same schema and question key. Sixteen also share the first result, despite different histories. Keep them all. The contrast concerns assigned histories.

## Decide what counts before training

**Primary outcome** for each reader is the number of the same 32 fresh development histories solved under all four requests at both 6,144 and 12,288 additional updates. Compare together minus apart within each parent. Record ordinary separately. Report all six runs including incomplete arms. The fixed execution order is packet together, sequence apart, packet ordinary, sequence ordinary, packet apart, sequence together. A resource interruption resumes the same arm from a verified checkpoint or replays its fixed prefix from the parent. No seed replacement.

Use fresh atomic histories 100,000–100,031 from seed 8423. Ask for text and actor on the same event, then ask both again after renaming the linked ID in the database. The rename leaves question and final answer unchanged. Re-execution verifies both expected commands against a read-only SQLite environment. A four-way pass requires both calls, answer and stop with no invalid calls on every version. These four observations share one history.

At 0, 32, 128, 512, 1,536, 3,072, 6,144, 9,216 and 12,288 additional updates, measure the following on the same histories.

1. Generate freely from the question. Score first call, full retrieval, final answer and complete path separately. Track groups retained since the preceding free reading.
2. Supply the verified first observation and measure the next command alone. Score correct field, ID, full call, early answers and text substituted for actor. The reader receives no second command or answer in this test.
3. Hide the returned ID or the single distinguishing word. Identical inputs cannot solve both opposing decisions under deterministic decoding. A text-only shortcut can follow the right ID while failing the actor half.

Also measure the whole path under correct preceding tokens at 8, 16, 64, 256, 384, 768, 1,024, 2,048, 4,096 and 8,192. These checks have more frequent readings than free generation. Report the first observed success and any subsequent regression. An observation time only bounds when acquisition happened.

At 0, 6,144 and 12,288, change both retrieved values without changing the question or commands. Require both old and updated answers. Separately change wording or schema on the same histories. Keep the original 128 familiar requests for retention at every reading. On the 32 original composition requests, report the now-taught actor sequence separately from the still-unseen next-parent and join combinations. Keep the five empty and three nonempty conditional cases separate.

All measurements use development data. A new history with an explicitly taught operation pair measures acquisition on new records. It does not demonstrate arbitrary composition, general SQL use or learning to select the operation without any supervision. The two models share one seed and one practice stream. The locked test and original benchmark remain untouched.

## Reproduce locally

Use the [existing experiment setup](README.md). Store the generated examples, original checkpoints and new restarts outside the repository. The [generator](../../../sss/suites/episodic_memory/field_practice.py), [probe](../../../sss_integration/field_probe.py) and [continuation](../../../sss_integration/field_continue.py) use the existing database session, greedy decoder, masked loss and optimizer.

```sh
python -BS -m unittest sss_tests.test_field_practice
python -B -m unittest sss_integration.test_field_probe sss_integration.test_field_continue
python -BS -m tools.residual.field_exposure
python -BS -m tools.residual.prepare_fields "$OUT/practice"
sha256sum "$OUT/practice/receipt.json"
```

The compact receipt must be `d213794fb9e1ed46bb2da8d7d6fd6da9b86c1309b1ab4309ea4669158e4d806c`. The two endpoint hashes at step 125,000 are fixed in the continuation. Each original directory supplies endpoint.pt and run.json. With one BF16 GPU and the same PyTorch version, run one arm at a time.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
python -B -m sss_integration.field_continue "$PACKET_SOURCE" "$OUT/practice" "$OUT/packet-together" packet together
```

Change source, output directory, architecture and arm according to the registered order. To resume a saved intermediate boundary, give a new output directory and add `--resume` and `--pin` for that arm's checkpoint and SHA-256. The runner refuses an incompatible arm. The checkpoint retains the group flags needed for the paired count. Only aggregate measurements belong in a report. Sum elapsed times over segments when reporting interrupted runs.
