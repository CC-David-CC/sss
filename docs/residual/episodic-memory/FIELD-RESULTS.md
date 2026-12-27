# Learning which field to read next

**Both readers learned to use the returned record number and the requested field together.** Before this continuation, each could find the right parent but always asked for its text, even when the question asked for the actor. After practice on both operations, each solved all four requests on all 32 new histories. Both still failed when the question used a previously unseen word.

This is an interim development result from the [registered comparison](FIELD-PRACTICE.md). Both readers have 30,482,944 parameters. They started from their respective [million-example checkpoints](MILLION.md) at update 125,000. Each ran all 12,288 additional updates with its original optimizer state. The initial two runs differ in both architecture and schedule. **Neither comparison of schedules within a reader is complete.**

![Learning curves for the two-field task, with separate tests for a change of values, wording or schema](field.svg)

## What a full pass requires

A question asks for the text or the actor of an event's parent. The reader must generate the first request, use the database response to generate a second request, return the result and stop. Repeat both questions after changing the number assigned to the parent. All four paths must work on the same history. A reader that always chooses text can pass 64 of the 128 individual requests and score zero of 32 histories.

| Reader | Lesson schedule | +0 | +32 | +128 | +512 | +6,144 | +9,216 | +12,288 | Both primary readings |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Packet | Together | 0 | 0 | 30 | 32 | 32 | 32 | 32 | 32 |
| Sequence | Apart | 0 | 25 | 32 | 32 | 32 | 32 | 32 | 32 |
| Packet | Ordinary | — | — | — | — | — | — | — | — |
| Sequence | Ordinary | — | — | — | — | — | — | — | — |
| Packet | Apart | — | — | — | — | — | — | — | — |
| Sequence | Together | — | — | — | — | — | — | — | — |

Dashes mark pending runs. The final column counts histories solved at both +6,144 and +12,288. Each pair of text and actor questions belonged to one update for the first reader and two updates four steps apart for the second. The two schedules present identical sets of examples over each eight-update block. Both runs saw 98,304 additional examples. The ordinary schedule continues the earlier practice without any parent-to-actor examples.

### When did it work?

- At +32 the packet reader passed 67 of 128 individual requests. None of the 32 histories had four successes. The sequence reader passed 116 individual requests and 25 complete histories.
- The sequence reader first generated 32 complete successes at +128. The packet reader first did so at +512. The preceding free readings were +32 and +128 respectively. The precise update when each skill emerged is unknown.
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

Hiding a distinguishing input makes opposing requests indistinguishable. Zero strict passes are expected. The difference in field scores with a hidden number deserves a separate check. An incomplete command can lose field credit even if it begins with the right field name. The mask can also disrupt generation. These counts alone cannot tell us which happened.

## What transferred?

- **Different data.** At both primary readings, changing the retrieved values while keeping the commands fixed preserved all 32 successes in both readers. The expected answers changed.
- **Different wording and schema.** Both readers made zero correct first calls out of 128 on each panel at the endpoint. With the new wording, the packet reader still returned 9 correct answers and the sequence reader returned 2. With the new schema the counts were 14 and 22. A correct answer alone would overstate retrieval.
- **Other operation pairs.** Each reader passed all eight examples of the newly taught actor combination on the earlier composition panel. Each passed zero of eight next-parent, zero of eight grandparent and zero of the five empty and three nonempty conditional cases.

### A confound in the wording test

The [practice audit](field-coverage.json) reconstructs all one million compact lessons and reads each continuation. We checked every reconstructed parent row against SQLite. All three practice shard digests agreed. The row counts were 10,000, 90,000 and 900,000.

| Panel | Exact questions in earlier practice | After ordinary | After either targeted schedule | What is new |
| --- | ---: | ---: | ---: | --- |
| Fresh histories | 64/128 | 64/128 | 128/128 | Histories and answers can change while question strings repeat |
| Reworded | 0/128 | 0/128 | 0/128 | Every prompt contains the previously unused token `follow` |
| New schema | 0/128 | 0/128 | 0/128 | Every correct first command requires the previously unused token `origin` |

Counts include the two forms of each history. They count exact tokenized prompts with their schema header. Every correct first command for the reworded requests appeared in practice. The novel words have vocabulary entries, but neither occurred anywhere in the compact lessons, including the observations and labels. This limits what a zero score tells us about the ability to use familiar words in a different order.

A separate diagnostic can move the event phrase while keeping the same words, vary only the first verb and inspect the generated field token before requiring a complete command. These questions arose after seeing these scores. They do not change the registered measures or use protected evaluation.

## Reproduce locally

The [learning curve](field-curve.csv), [free sessions](field-live.csv), [second requests](field-second.csv), [transfer](field-transfer.csv) and [other combinations](field-outside.csv) contain aggregate measurements. The curve separates cumulative training seconds from each probe's duration. The exporter verifies the individual step files and the paired counts recorded during training. The aggregate tables cannot recover individual histories or independently establish their identities.

Run these checks at the repository root.

```sh
python -BS -m unittest sss_tests.test_field_report sss_tests.test_field_plot sss_tests.test_field_coverage sss_tests.test_field_readings
python -BS -m tools.residual.field_plot --check docs/residual/episodic-memory/field.svg
```

To regenerate from private outputs, follow the [training instructions](FIELD-PRACTICE.md). Give one complete run directory per schedule, in registered order. OUT points outside the repository. The example uses the two completed runs.

```sh
python -BS -m tools.residual.field_report --out "$OUT/summary" "$OUT/packet-together/run.json" "$OUT/sequence-apart/run.json"
python -BS -m tools.residual.field_plot "$OUT/summary" > "$OUT/summary/field.svg"
python -BS -m tools.residual.field_coverage "$OUT/practice" --verify-all > "$OUT/summary/field-coverage.json"
for path in "$OUT"/summary/field*; do cmp "$path" "docs/residual/episodic-memory/$(basename "$path")"; done
```

The two schedules use one seed and the same underlying histories. This is evidence for acquisition on the practiced interface. Broader composition, robustness to vocabulary changes and any advantage from pairing the losses remain open.
