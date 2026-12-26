# What did the packet model learn to count?

**Changing which color the question asks about changed what the model learned.** With red-only practice, two 30M packet readers could each answer every red question. Neither passed even one of 48 new scenes when we required correct red, blue and green counts for the same list. Giving all three colors turns during practice raised both readers to **48/48 scenes**. The counts were different within every scene, so repeating one answer could never pass.

[Three seeds, both starts and withdrawal curves](ROW-REPLICATION.md) · [All selection measurements](selection.csv) · [All arithmetic measurements](numbers.csv) · [CPU replay](endpoint-replay.json) · [Tests](../../../sss_tests/test_packet_number_results.py) · [Separate record lookup experiment](../structured-teaching/corruption/RESULTS.md)

![Selection and answer learning at both initializations, varied color transfer and paired numerical endpoints](number-results.svg)

## Learning what to read, then using it

The [selection experiment](SELECTION.md) uses four owners. The model selects one record and only its six fields reach the answer pass. Each group requires the original and four edits to pass, including a different owner, a necessary fact change, a distractor edit and a row rotation. Half the groups test counting and half test numerical stories. All runs practice answers and language throughout. The row teacher adds a training loss. The model chooses the row itself at evaluation.

| Start and teaching schedule | First 48/48 selections | First 48/48 selections and answers | Final joint | Final answers with correct row forced |
|---|---:|---:|---:|---:|
| Scratch, throughout | 512 | 8,192 | 48 | 48 |
| Prior language, throughout | 64 | 2,048 | 48 | 48 |
| Scratch, stop after 384 | — | — | 0 | 3 |
| Prior language, stop after 384 | 64 | — | 0 | 5 |
| Scratch, no row teaching | — | — | 0 | 4 |
| Prior language, no row teaching | — | — | 0 | 14 |

All six rows use the original red question. A dash means no sweep was observed through 12,288 updates. Both full-teaching runs stayed perfect after the first joint sweep at every measured step. At the endpoint, forcing the wrong row, masking the evidence or shifting it across questions reduced both to zero. Training on blind or shuffled evidence also produced zero complete groups at either start. This is one matched seed, 7310. Prior language training costs another 5,120 updates.

**The timing of withdrawal matters for interpretation.** At 384 updates the continued reader selected all 48 groups but answered only 17. After row supervision ended, 21 groups passed both tests at 512. At 768 only six groups had correct selections and zero passed both. Six groups briefly passed again at 3,072. At 12,288 even forced selection recovered only five. The scratch reader had 47 correct selections and zero joint groups at withdrawal. This tests ending assistance during acquisition. Whether a fully trained reader can keep the skill after withdrawal remains open.

## Same list, different question

The [color test](COLOR.md) holds the chosen list and the owner fixed. The color enters only after selection. Scores below use the standard GPU evaluation at 12,288. Each color has 48 prompts. The final column requires all three answers with correct stops in each scene.

| Start | Practice requests | Red | Blue | Green | Whole scenes |
|---|---|---:|---:|---:|---:|
| Scratch | Red | 48 | 0 | 4 | 0 |
| Prior language | Red | 48 | 0 | 0 | 0 |
| Scratch | Varied | 48 | 48 | 48 | 48 |
| Prior language | Varied | 48 | 48 | 48 | 48 |

On the varied schedule the first complete scene appeared by 768 updates from scratch and by 384 after language training. The first perfect readings were 6,144 and 8,192 respectively, with every subsequent reading perfect. At the endpoint all four readers chose the right row throughout. Forcing the right row preserved these scores. Forcing a wrong row or fixing the question to red gave zero complete scenes. A separate FP32 CPU replay generated all answers freely. It matched all scene counts. The scratch red-only run got one extra blue answer correct on CPU.

On the original **owner and answer** test the varied schedule ended at 48/48 from scratch and 47/48 after language. The latter reached 48 twice, at 3,072 and 8,192, then lost a story group. The color test covers six-item lists with distinct totals. It leaves new lengths and question formats untested.

## Can it solve ordinary addition?

These are [different models trained on direct numerical prompts](NUMBERS.md). Every mixed update includes both text sources and 12 numerical questions. The three seeds use the same development questions. Scores count answers with the end marker, out of 48 per column. The small arithmetic panels have only 12 independent operand pairs, each worded four ways. The last column requires both “What is 2+2?” and “What is two plus two?” with a numeric answer. Both were held out of the synthetic lessons.

| Model | Seed | Start | Digits + | Words + | Subtract | Mixed arithmetic | Count | Story | Both 2+2 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| Packet | 7310 | Scratch | 7 | 5 | 19 | 4 | 13 | 29 | No |
| Packet | 7310 | Prior language | 8 | 2 | 28 | 11 | 16 | 44 | No |
| Packet | 7311 | Scratch | 0 | 0 | 3 | 13 | 10 | 22 | No |
| Packet | 7311 | Prior language | 18 | 17 | 16 | 11 | 13 | 44 | Yes |
| Packet | 7312 | Scratch | 6 | 0 | 7 | 9 | 15 | 34 | No |
| Packet | 7312 | Prior language | 12 | 10 | 24 | 10 | 10 | 45 | No |
| Sequence | 7310 | Scratch | 38 | 26 | 48 | 35 | 13 | 38 | Yes |
| Sequence | 7310 | Prior language | 32 | 29 | 34 | 36 | 16 | 44 | Yes |

* Prior language improved story answers by 15, 22 and 11 on the three packet seeds. The shared development panel and small seed count limit generalization. No packet run reached 48/48 on any of the six direct skills. The sequence model from scratch reached 48 on subtraction only at the last reading. Only one sequence seed ran.
* Both packet starts for 7311 got both versions of 2+2 at least once. Scratch succeeded only at 1,536. The continuation succeeded at 6,144 and 12,288 and missed the intervening readings. Only two of twelve digit-addition pairs passed all wordings in that continuation at the endpoint. Both sequence starts passed both questions at the last three readings. CPU free generation agreed on all 16 endpoint checks.
* The 7311 scratch model got 48/48 sampled practice answers on each addition panel and 0/48 on both held-out panels. High practice accuracy can hide a failure to generalize.
* On 7310 both language-only controls scored zero on all six tasks at the endpoint. Numbers alone gave 22 and 4 digit additions from scratch and continuation versus 7 and 8 mixed. The corresponding story scores were 16 and 28 versus 29 and 44. Numbers alone also raised story text loss to 25.89 and 22.30 versus 3.12 and 2.73 mixed, in natural log units. The schedules differ in supervised content and processed positions.

These studies use ordinary backpropagation with a straight-through selection estimate in the routed model. They do not test synthetic gradients. The two tasks differ in inputs, supervision and scoring, so their gap cannot measure the effect of adding the selector.

## Local reproduction

Use the [external corpus links](../structured-teaching/dialogue/PROTOCOL.md), [paired language parents](../structured-teaching/dialogue/EXTENSION.md#reproduce-locally) and the training commands in [Numbers](NUMBERS.md), [Selection](SELECTION.md) and [Color](COLOR.md). The private run directory contains `corpus` and `out`. Name the training folders using the `run` column in each CSV and save stdout in adjacent logs with the same name plus `.log`. The [exporter](../../../tools/residual/number_results.py) checks the fixed grid, input fingerprints, matched text windows, source and checkpoint digests, controls and matching scores through withdrawal. In the arithmetic CSV empty cells mark readings without extended probes. In the selection CSV empty cells mark arms without color questions. Seconds exclude evaluation.

```sh
python -BS -m tools.residual.number_results numbers --source "$ROOT" --dest "$ROOT/numbers.csv"
python -BS -m tools.residual.number_results selection --source "$ROOT" --dest "$ROOT/selection.csv"
python -B -m sss_integration.number_endpoint_replay "$ROOT" > "$ROOT/endpoint-replay.json"
python -BS -m tools.residual.number_chart > "$ROOT/number-results.svg"
python -BS -m unittest sss_tests.test_packet_number_results
```

The first three commands use private files. The last two use only the public aggregates. [Free generation](../../../sss_integration/number_endpoint_replay.py) uses the saved weights with CPU FP32, separate from the GPU BF16 measurements. Its mixed-run arrays give exact digit and word prompt hits in that order.
