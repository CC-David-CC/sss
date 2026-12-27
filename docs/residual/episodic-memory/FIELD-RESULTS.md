# Learning which field to read next

**Both 30M readers learned to ask for the requested field after targeted practice. Both kept asking for text after ordinary practice.** At +6,144 and +12,288 updates, each taught reader passed all four paths on 32 of 32 histories. Each ordinary continuation passed zero histories. Given the right first observation, all four recovered every parent number at the endpoint. The difference came in choosing which part of that record to request.

This is an interim development result from the [registered comparison](FIELD-PRACTICE.md). Both readers have 30,482,944 parameters. They started from their respective [million-example checkpoints](MILLION.md) at update 125,000. Each ran all 12,288 additional updates with its original optimizer state. Four of six runs are complete, with one parent per architecture and a single training seed. Packet apart and sequence together remain pending. The comparison between together and apart still confounds the reader with the schedule.

![Learning curves for the two-field task, with separate tests for a change of values, wording or schema](field.svg)

## What a full pass requires

A question asks for the text or the actor of an event's parent. The reader must generate the first request, use the database response to generate a second request, return the result and stop. Repeat both questions after changing the number assigned to the parent. All four paths must work on the same history. A reader that always chooses text can pass 64 of the 128 individual requests and score zero of 32 histories.

| Reader | Lesson schedule | +0 | +32 | +128 | +512 | +6,144 | +9,216 | +12,288 | Both primary readings |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Packet | Together | 0 | 0 | 30 | 32 | 32 | 32 | 32 | 32 |
| Sequence | Apart | 0 | 25 | 32 | 32 | 32 | 32 | 32 | 32 |
| Packet | Ordinary | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Sequence | Ordinary | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Packet | Apart | — | — | — | — | — | — | — | — |
| Sequence | Together | — | — | — | — | — | — | — | — |

Dashes mark pending runs. The final column counts histories solved at both +6,144 and +12,288. The together schedule puts each text and actor pair in one update. The apart schedule separates them by four updates. The two schedules present identical sets of examples over each eight-update block. Each run saw 98,304 additional examples. The ordinary schedule continues the earlier practice without any parent-to-actor examples.

### What did ordinary practice change?

Within each architecture the two continuations used seed 7701, identical starting weights and AdamW history, and 12,288 updates. They differed in both the practice task and the token budget. Each targeted run used 3,505,737 tokens and 1,145,024 supervised positions. Ordinary used 3,212,194 tokens and 1,008,629 supervised positions. This comparison measures the effect of the complete lesson change at equal updates and examples. It cannot isolate the effect of presenting the two questions in one batch.

At all nine free readings, each ordinary continuation yielded the correct first call on all 128 requests and complete paths on just the 64 text requests. Even when given the right first observation, it requested text on all 64 actor questions. With correct prefixes, the ordinary packet reader scored at least 127 of 128 on familiar atomic tasks. The ordinary sequence reader scored 128 of 128 every time.

The final answer can deteriorate independently of the first call. In an exploratory reading of the ordinary packet arm, **with all preceding tokens supplied**, the answer portion passed 32 of 32 histories initially, 4 at +9,216 and 19 at +12,288. Under the same conditions, the ordinary sequence reader went from 30 of 32 to 24 at +6,144 and 29 at +12,288. Neither completed a whole path group at any of the 19 readings. A missed call had already made the ordinary reader fail the full task. This diagnostic alone cannot tell us how much of the answer skill would return if the reader learned the missing call.

### When did targeted lessons work?

- At +32 the taught packet reader passed 67 of 128 individual requests. None of the 32 histories had four successes. The sequence reader passed 116 individual requests and 25 complete histories.
- With targeted practice, the sequence reader first generated 32 complete successes at +128. The packet reader first did so at +512. The preceding free readings were +32 and +128 respectively. The precise update when each skill emerged is unknown.
- A separate test supplies the correct preceding tokens at each prediction. This reached 32 for the sequence reader at +64 and the packet reader at +256. The packet result dipped to 29 at +768 and recovered at +1,024. No free reading was taken at +768.
- On 128 earlier atomic tasks with correct prefixes, accuracy fell from 128 to 114 for the packet reader and 116 for the sequence reader at +8. Both returned to 128 at +128 and ended there. The complete trajectories include later fluctuations.

## Which information did they use?

With the first result supplied, score the second request on its own. Each cell below gives individual successes out of 128 at +12,288. A field or number counts only when the output parses as a corresponding request.

| Reader and schedule | Information hidden | Right field | Right number | Both | Four-way passes out of 32 |
| --- | --- | ---: | ---: | ---: | ---: |
| Packet together | None | 128 | 128 | 128 | 32 |
| Packet together | Field word | 64 | 128 | 64 | 0 |
| Packet together | Returned number | 128 | 12 | 12 | 0 |
| Sequence apart | None | 128 | 128 | 128 | 32 |
| Sequence apart | Field word | 64 | 128 | 64 | 0 |
| Sequence apart | Returned number | 0 | 0 | 0 | 0 |
| Packet ordinary | None | 64 | 128 | 64 | 0 |
| Packet ordinary | Field word | 64 | 128 | 64 | 0 |
| Packet ordinary | Returned number | 64 | 8 | 4 | 0 |
| Sequence ordinary | None | 64 | 128 | 64 | 0 |
| Sequence ordinary | Field word | 64 | 128 | 64 | 0 |
| Sequence ordinary | Returned number | 0 | 0 | 0 | 0 |

Hiding a distinguishing input makes opposing requests indistinguishable. Zero strict passes are expected. The difference in field scores with a hidden number deserves a separate check. An incomplete command can lose field credit even if it begins with the right field name. The mask can also disrupt generation. These counts alone cannot tell us which happened.

## What transferred?

- **Different data.** At both primary readings, changing the retrieved values while keeping the commands fixed preserved all 32 histories for both targeted runs. Both ordinary continuations still completed zero histories. The expected answers changed.
- **Different wording and schema.** All four runs made zero correct first calls out of 128 on each panel at the endpoint. With new wording, packet together, sequence apart, packet ordinary and sequence ordinary still returned 9, 2, 4 and 4 correct answers respectively. With the new schema the counts were 14, 22, 0 and 0. A correct answer alone would overstate retrieval.
- **Other operation pairs.** Each targeted reader passed all eight examples of the newly taught actor combination on the earlier composition panel. Each passed zero of eight next-parent, zero of eight grandparent and zero of the five empty and three nonempty conditional cases. Neither ordinary run passed any of those 32 tasks.

### A confound in the wording test

The [practice audit](field-coverage.json) reconstructs all one million compact lessons and reads each continuation. We checked every reconstructed parent row against SQLite. All three practice shard digests agreed. The row counts were 10,000, 90,000 and 900,000.

| Panel | Exact questions in earlier practice | After ordinary | After either targeted schedule | What is new |
| --- | ---: | ---: | ---: | --- |
| Fresh histories | 64/128 | 64/128 | 128/128 | Histories and answers can change while question strings repeat |
| Reworded | 0/128 | 0/128 | 0/128 | Every prompt contains the previously unused token `follow` |
| New schema | 0/128 | 0/128 | 0/128 | Every correct first command requires the previously unused token `origin` |

Counts include the two forms of each history. They count exact tokenized prompts with their schema header. Every correct first command for the reworded requests appeared in practice. The novel words have vocabulary entries, but neither occurred anywhere in the compact lessons, including the observations and labels. This limits what a zero score tells us about the ability to use familiar words in a different order.

A [separate diagnostic](FIELD-WORDING.md) can move the event phrase while keeping the same words, vary only the first verb and inspect the generated field token before requiring a complete command. These questions arose after seeing these scores. They do not change the registered measures or use protected evaluation.

## Reproduce locally

The [learning curve](field-curve.csv), [free sessions](field-live.csv), [second requests](field-second.csv), [transfer](field-transfer.csv) and [other combinations](field-outside.csv) contain aggregate measurements. The curve separates cumulative training seconds from each probe's duration. The exporter verifies the individual step files and the paired counts recorded during training. The aggregate tables cannot recover individual histories or independently establish their identities.

Run these checks at the repository root.

```sh
python -BS -m unittest sss_tests.test_field_report sss_tests.test_field_plot sss_tests.test_field_coverage sss_tests.test_field_readings
python -BS -m tools.residual.field_plot --check docs/residual/episodic-memory/field.svg
```

To regenerate from private outputs, follow the [training instructions](FIELD-PRACTICE.md). Give one complete run directory per schedule, in registered order. OUT points outside the repository. The example uses the four completed runs.

```sh
python -BS -m tools.residual.field_report --out "$OUT/summary" "$OUT/packet-together/run.json" "$OUT/sequence-apart/run.json" "$OUT/packet-ordinary/run.json" "$OUT/sequence-ordinary/run.json"
python -BS -m tools.residual.field_plot "$OUT/summary" > "$OUT/summary/field.svg"
python -BS -m tools.residual.field_coverage "$OUT/practice" --verify-all > "$OUT/summary/field-coverage.json"
for path in "$OUT"/summary/field*; do cmp "$path" "docs/residual/episodic-memory/$(basename "$path")"; done
```

These comparisons use one seed and the same underlying histories. This is evidence for acquisition on the practiced interface. Broader composition, robustness to vocabulary changes and any advantage from pairing the losses remain open.
