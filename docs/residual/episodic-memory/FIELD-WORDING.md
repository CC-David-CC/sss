# Does the reader follow a changed question?

The [two-field study](FIELD-PRACTICE.md) asks a model to find a parent record and then read its text or actor. The [first readings](FIELD-RESULTS.md) motivated this exploratory check. A failed paraphrase could reflect a new verb, different word order, a shorter request, an unseen command or an inability to use the retrieved record. A single score cannot distinguish these explanations.

Keep the original training and primary comparison intact. Use all six final endpoints in their registered order at 125,000 plus 12,288 updates. Freeze the model and optimizer. Do not use the blind assessment. All questions revisit the same 32 development histories. This is a follow-up on one seed, with no claim of independent confirmation.

## Change one part of the request

Cross each of three verbs with each of three forms. Here the event is 7 and the requested field is text. In a separate control, keep the standard question and switch the schema vocabulary.

| Form | Illustration | What to compare |
| --- | --- | --- |
| Standard | read parent id then its text for event 7 | Substitute show or follow in the first position |
| Moved | read parent id for event 7 then its text | Same words and length as standard for that verb |
| Short | read parent of event 7 for text | Two fewer tokens and new syntax together |

The tenth panel changes the schema at the start of the prompt. The reference database executes every question again. Its logical commands and answers must agree with the original. We reproduce the three earlier free-session panels exactly, including the follow short form and schema controls, and check each available isolated decision against the earlier result.

The [exposure audit](wording-exposure.json) counts occurrences in the exact parent practice and the three continuation streams. Each count covers 128 requests, including repeated questions on paired histories. These are counts of requests whose text has appeared, not counts of distinct texts.

| Question | Parent or ordinary practice | Together or apart | First command seen |
| --- | ---: | ---: | ---: |
| Read standard | 64 | 128 | 128 |
| Read moved or short, each | 0 | 0 | 128 |
| Show, each form | 0 | 0 | 128 |
| Follow, each form | 0 | 0 | 128 |
| Schema control | 0 | 0 | 0 |

All the words in the moved and short read questions appeared in training. Show was also seen as a leading verb. Follow never appeared in practice. The alternative schema has seven unseen words and needs the unseen word origin in the very first operation. A vocabulary entry alone supplies no example of how to use it. Interpret these conditions separately.

## Which evidence changes the response?

Each history crosses the two fields with the original and edited parent IDs. We repeat all four questions after changing the parent values. This gives eight sessions per history in each prompt condition.

* Changing the returned ID preserves the correct answer. The second command must follow the changed ID. An unchanged answer alone cannot show that the reader tracked it.
* Editing the values preserves both commands. The answer must change. Giving the old answer despite retrieving the new observation fails this check.
* Editing the requested field preserves the parent ID. The reader must choose the other field.

Run a free session from the question through the stop token. Count first command, both commands, correct answer and exact whole trajectory separately. Also supply the reference first result to isolate the second decision. Hide only the returned ID or only the field word in two negative controls. No masked command is executed. An ID-hidden reader must fail the paired ID check and a field-hidden reader must fail the paired field check. A positive oracle must solve every version.

Score the literal field prefix before requiring a parsed command. A correct prefix followed by a malformed ID is reported separately from a wrong field. Compare the same histories under 13 prespecified contrasts. Within each verb, compare standard with moved and short. Within each form, compare read with show and follow. Compare read standard with the schema control. For every contrast report retained, lost, gained and neither on complete groups of four and of eight. A history is one unit of comparison.

## Reproduce locally

Use the [original setup](FIELD-PRACTICE.md#reproduce-locally) and a fresh private directory. The practice and checkpoint files stay outside the repository. The first two commands rebuild the exposure table. The tests also exercise a tiny CPU model and deliberately broken receipts.

```sh
python -BS -m tools.residual.prepare_fields "$OUT/practice"
python -BS -m tools.residual.field_wording_coverage "$OUT/practice" > "$OUT/wording.json"
cmp "$OUT/wording.json" docs/residual/episodic-memory/wording-exposure.json
python -B -m unittest -v sss_tests.test_field_wording sss_integration.test_field_wording
```

For a frozen reading, SOURCE contains the original endpoint.pt and run.json. Obtain both expected SHA-256 values from the verified handoff. Use the original deterministic runtime and one allocated device. Each output must be new and outside the training directory.

```sh
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -B -m sss_integration.field_wording \
    "$SOURCE" "$OUT/$READER-$ARM.json" --reader "$READER" --arm "$ARM" \
    --expected-checkpoint "$CHECKPOINT_SHA256" --expected-receipt "$RUN_SHA256"
```

The measurement rechecks the training history, model identity, optimizer step, input fingerprints, checkpoint and receipt hashes and random generator states. A mismatch invalidates that reading. The software checks and corpus counts above do not measure model performance.
