# Same words, different failure

**Moving the event number and its surrounding words exposed two ways to fail at the same task.** In the example below, one sequence reader struggled to issue the first command. The other made every first call and then often chose the wrong field. Both scored zero complete histories on the moved question. A single end score hides where to intervene.

| Question | Sequence together | Sequence apart | Packet together | Packet apart |
| --- | ---: | ---: | ---: | ---: |
| Show parent id then its text for event 7 | 32 | 32 | 32 | 32 |
| Show parent id for event 7 then its text | 0 | 0 | 15 | 14 |

Each line illustrates a question form. Counts cover all 32 histories, including both text and actor questions, two parent IDs and two sets of record contents. Together means practicing both questions about a record in one update. Apart puts them four updates apart. The two ordinary controls used the earlier lessons. Both scored zero complete histories in every condition.

![Six frozen readers on ten questions, showing the first command, the second command after help and the entire exchange](wording.svg)

## What broke when the words moved?

On the moved **show** question, compare the first command on its own and the second command after supplying the correct first result. Each column below counts individual requests out of 128 on the original values.

| Reader | First command | Second command given first result | Correct parent ID in second command | Correct field in second command |
| --- | ---: | ---: | ---: | ---: |
| Sequence together | 42 | 128 | 128 | 128 |
| Sequence apart | 128 | 65 | 128 | 65 |
| Packet together | 116 | 97 | 128 | 97 |
| Packet apart | 128 | 97 | 128 | 97 |

The sequence reader trained together used the correct event number in all 128 initial attempts. It asked for the right field on only 42. The other three readers could use every supplied parent ID, yet missed some field choices in the second command. For this question, teaching the model to copy the number more accurately would leave those errors untouched.

An answer alone can overstate progress. On moved **show**, the sequence reader trained together answered all four original requests correctly on six histories and all four edited requests on two. **None of those histories passed both times.** Across all 60 reader and prompt combinations, every history with both commands correct in all eight sessions also passed the answer and stop checks.

## Did the readers learn the verb?

* **With the familiar order**, all four readers with targeted practice solved 32 of 32 for read, show and follow. Follow never occurred in training. The rest of the question could have carried the task without the verb.
* **After moving the words**, the sequence reader trained together solved 29 histories with read and zero with show or follow. The packet reader trained apart solved 25 with read and 25 with follow. Only 21 of those histories were the same. Four dropped out and four replaced them. Changing just the verb can affect which histories succeed even when the total stays flat.
* **With the shorter phrasing**, no reader solved a complete history or made a correct first call across an entire history. Even the short read question failed using familiar words. It changes syntax and removes two tokens, so this comparison cannot separate those effects.
* **With the new schema**, no reader completed a history. Seven words were unseen, including the required first command field `origin`. The [exposure counts](FIELD-WORDING.md#change-one-part-of-the-request) distinguish this from a change of word order.

When the parent ID or the field cue was hidden, none of the six readers made all four correct second calls on any history in any condition. The reference executor checked the meaning of each question and value edit. These results cover the compact command language and one set of development histories. They leave open how new models and new histories would respond.

A useful next test would teach a change of word order with one verb, then test another verb on separate histories. Score the event number and field at each call before checking complete interactions. Preserve both schedules and the original questions to measure what survives.

## How to read the counts

Each model completed 137,288 updates. All six share seed 7701. Together and apart use matched lessons. Ordinary practice changes the lesson and the token count. These are the [same readers and development histories](FIELD-RESULTS.md) used in the earlier assessment. No model learns during this comparison.

Each of 32 histories has four versions. The requested field can be text or actor, and the first lookup can return either of two parent IDs. Changing the ID changes the required second request while preserving the answer. Repeat the four versions with changed record contents to change the correct answer. A complete history requires the right commands, final answer and stop in all eight sessions. A single mistake fails the history.

The middle panel supplies a correct prefix and first observation on the four original versions. It asks whether the model can issue the second command given that help. It skips the first decision, so its scores cannot be added to scores from free generation. Withholding a field or parent ID tests whether the corresponding choice requires that information.

[Free interactions](wording-panels.csv) · [Individual commands](wording-isolated.csv) · [Same histories across questions](wording-changes.csv)

The change table compares matched histories under 13 prompt pairs. A group size of four uses the original values. Eight requires success across both sets of values. “Lost” and “gained” describe a difference between prompts at one checkpoint. Reusing questions, endpoints and supervision across conditions limits what these comparisons can establish.

The six timed evaluations took 196.8 seconds in total. The six readings took 206.5 seconds including setup inside the measurement routine. Peak GPU allocation reported by PyTorch reached 393.4 MiB. This excludes the costs of the original training and the surrounding job.

## Reproduce the figure

From the repository root, the public tables suffice to check the chart and rerun the reporting tests.

```sh
python -B -m unittest sss_tests.test_field_wording_report sss_tests.test_field_wording_plot
python -B -m tools.residual.field_wording_plot --check docs/residual/episodic-memory/wording.svg
```

To regenerate the tables from verified endpoints, follow the [frozen evaluation](FIELD-WORDING.md). Use one `--pair RUN FROZEN FROZEN_SHA256` per endpoint. RUN is the original training receipt and FROZEN is the corresponding evaluation file. Use each evaluation digest from the verified handoff. Supply the six triples in this order.

1. Packet together
2. Sequence apart
3. Packet ordinary
4. Sequence ordinary
5. Packet apart
6. Sequence together

Run `python -B -m tools.residual.field_wording_report panels` with those six arguments, then repeat for `isolated` and `changes`. Each command writes a CSV to standard output. The [exporter](../../../tools/residual/field_wording_report.py) checks the six identities, frozen readings and matched counts. The [plotter](../../../tools/residual/field_wording_plot.py) checks the tables and writes SVG when run without `--check`.
