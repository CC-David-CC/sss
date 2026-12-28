# Learning which field to read next

**Both 30M readers learned to use the first answer to ask the next question.** With targeted practice, each solved all 32 histories at both late checks under either schedule. With ordinary practice, each solved zero. Putting both questions in one update gave no measurable advantage at the two registered checks. All four targeted runs reached the ceiling on this interface.

All six [registered runs](FIELD-PRACTICE.md) are complete. Both 30,482,944-parameter readers continued from their own [million-example checkpoints](MILLION.md) at update 125,000 with their original optimizer state. Each continuation ran all 12,288 added updates. One seed and one starting model per architecture limit what we can conclude about the early differences.

![Learning curves for the two-field task, with separate tests for a change of values, wording or schema](field.svg)

## What a full pass requires

A question asks for the text or the actor of an event's parent. The reader must generate the first request, use the database response to generate a second request, return the result and stop. Repeat both questions after changing the number assigned to the parent. All four paths must work on the same history. A reader that always chooses text can pass 64 of the 128 individual requests and score zero of 32 histories.

| Reader | Lesson schedule | +0 | +32 | +128 | +512 | +6,144 | +9,216 | +12,288 | Both primary readings |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Packet | Together | 0 | 0 | 30 | 32 | 32 | 32 | 32 | 32 |
| Sequence | Apart | 0 | 25 | 32 | 32 | 32 | 32 | 32 | 32 |
| Packet | Ordinary | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Sequence | Ordinary | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Packet | Apart | 0 | 0 | 32 | 31 | 32 | 32 | 32 | 32 |
| Sequence | Together | 0 | 16 | 32 | 32 | 32 | 32 | 32 | 32 |

The final column counts histories solved at both +6,144 and +12,288. The together schedule puts each text and actor pair in one update. The apart schedule separates them by four updates. The two schedules present identical sets of examples over each eight-update block. Each run saw 98,304 additional examples. The ordinary schedule continues the earlier practice without any parent-to-actor examples.

### What did ordinary practice change?

All continuations used seed 7701 and the same starting weights and AdamW history within each architecture. Ordinary and targeted practice differed in both the lesson and the token budget. Each targeted run used 3,505,737 tokens and 1,145,024 supervised positions. Ordinary used 3,212,194 tokens and 1,008,629 supervised positions. The ordinary comparison measures the complete lesson change at equal updates and examples. Comparing together with apart keeps the practice examples, token counts and number of supervised positions matched.

At all nine free readings, each ordinary continuation yielded the correct first call on all 128 requests and complete paths on just the 64 text requests. Even when given the right first observation, it requested text on all 64 actor questions. With correct prefixes, the ordinary packet reader scored at least 127 of 128 on familiar atomic tasks. The ordinary sequence reader scored 128 of 128 every time.

The final answer can deteriorate independently of the first call. In an exploratory reading of the ordinary packet arm, **with all preceding tokens supplied**, the answer portion passed 32 of 32 histories initially, 4 at +9,216 and 19 at +12,288. Under the same conditions, the ordinary sequence reader went from 30 of 32 to 24 at +6,144 and 29 at +12,288. Neither completed a whole path group at any of the 19 readings. A missed call had already made the ordinary reader fail the full task. This diagnostic alone cannot tell us how much of the answer skill would return if the reader learned the missing call.

### When did targeted lessons work?

For the packet reader, **together minus apart was zero histories** on the primary outcome. Both scores hit the maximum. The early readings distinguish how the reader got there.

- At +32 the together schedule completed 67 of 128 individual requests and the apart schedule completed 70. Neither completed a four-request group. At +128 the totals were 126 and 128, or 30 and 32 complete histories.
- At +512 both made all 128 first and second calls correctly. Apart returned one wrong answer, giving 31 complete histories. Together passed all 32. Both were perfect again at +1,536 and at every later free reading. The first perfect score alone would have favored apart.
- A separate test supplies all earlier correct tokens. Apart reached 32 at +128, fell to 29 at +256 and recovered at +384. It lost one at +512 and returned to 32 at +768. Together reached 32 at +256, dipped to 29 at +768 and recovered at +1,024. There was no free reading at +256, +384, +768 or +1,024.
- On 128 earlier atomic tasks with correct prefixes, both packet schedules fell to 114 at +8. The sequence reader fell to 116 with the apart schedule and 110 with the together schedule. All four scored 128 at +128 and at the endpoint.

For the sequence reader, **together minus apart was also zero histories** on the primary outcome. At +32, apart completed 116 individual requests and 25 histories. Together completed 96 requests and 16 histories. Its actor paths passed on both versions of all 32 histories, but its text paths passed on both versions of only 16. A combined score can hide a temporary loss on the earlier task.

Both sequence schedules first reached 32 histories at +64 with earlier tokens supplied and +128 under free generation. With earlier tokens supplied, together slipped to 31 at +1,024 and returned to 32 at +1,536. Free generation was perfect from +128 at every recorded check. There was no free check at +1,024. Each time is the first observation of that score. The exact update at which the skill appeared is unknown.

## Which information did they use?

With the first result supplied, score the second request on its own. Each cell below gives individual successes out of 128 at +12,288. A field or number counts only when the output parses as a corresponding request.

| Reader and schedule | Information hidden | Right field | Right number | Both | Four-way passes out of 32 |
| --- | --- | ---: | ---: | ---: | ---: |
| Packet together | None | 128 | 128 | 128 | 32 |
| Packet together | Field word | 64 | 128 | 64 | 0 |
| Packet together | Returned number | 128 | 12 | 12 | 0 |
| Packet apart | None | 128 | 128 | 128 | 32 |
| Packet apart | Field word | 64 | 128 | 64 | 0 |
| Packet apart | Returned number | 60 | 2 | 2 | 0 |
| Sequence apart | None | 128 | 128 | 128 | 32 |
| Sequence apart | Field word | 64 | 128 | 64 | 0 |
| Sequence apart | Returned number | 0 | 0 | 0 | 0 |
| Packet ordinary | None | 64 | 128 | 64 | 0 |
| Packet ordinary | Field word | 64 | 128 | 64 | 0 |
| Packet ordinary | Returned number | 64 | 8 | 4 | 0 |
| Sequence ordinary | None | 64 | 128 | 64 | 0 |
| Sequence ordinary | Field word | 64 | 128 | 64 | 0 |
| Sequence ordinary | Returned number | 0 | 0 | 0 | 0 |
| Sequence together | None | 128 | 128 | 128 | 32 |
| Sequence together | Field word | 64 | 128 | 64 | 0 |
| Sequence together | Returned number | 128 | 8 | 8 | 0 |

Hiding a distinguishing input makes opposing requests indistinguishable. Zero strict passes are expected. The sequence reader scored 128 correct fields with the returned number hidden after together practice and zero after apart practice. The difference needs a separate check. An incomplete command can lose field credit even if it begins with the right field name. The mask can also disrupt generation. These counts alone cannot tell us which happened.

## What transferred?

- **Different data.** At both primary readings, changing the retrieved values while keeping the commands fixed preserved all 32 histories for all four targeted runs. Both ordinary continuations still completed zero histories. The expected answers changed.
- **Different wording and schema.** All six runs made zero correct first calls out of 128 on each panel at the endpoint. With new wording the correct answer still appeared 9, 2, 4, 4, 16 and 18 times in registered run order. With the new schema the counts were 14, 22, 0, 0, 12 and 10. A correct answer alone would overstate retrieval.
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

To regenerate from private outputs, follow the [training instructions](FIELD-PRACTICE.md). Give one complete run directory per schedule, in registered order. OUT points outside the repository.

```sh
python -BS -m tools.residual.field_report --out "$OUT/summary" "$OUT/packet-together/run.json" "$OUT/sequence-apart/run.json" "$OUT/packet-ordinary/run.json" "$OUT/sequence-ordinary/run.json" "$OUT/packet-apart/run.json" "$OUT/sequence-together/run.json"
python -BS -m tools.residual.field_plot "$OUT/summary" > "$OUT/summary/field.svg"
python -BS -m tools.residual.field_coverage "$OUT/practice" --verify-all > "$OUT/summary/field-coverage.json"
for path in "$OUT"/summary/field*; do cmp "$path" "docs/residual/episodic-memory/$(basename "$path")"; done
```

These comparisons use one seed and the same underlying histories. This is evidence for acquisition on the practiced interface. Broader composition, robustness to vocabulary changes and any advantage from pairing the losses remain open.
