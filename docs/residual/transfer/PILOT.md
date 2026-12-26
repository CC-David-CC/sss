# Finding the packet, counting its contents and changing the question

**One 30M packet pair · 384 updates with stories, dialogue and numerical lessons · CPU pilot**

The model with prior language practice first located all 48 packets across all edits at update 64. The model trained from random weights first did so at 384. By the end **both found every requested packet, yet neither solved a complete arithmetic story group.** The continuation learned part of the counting task and lost some of that performance while selection stayed perfect.

![Paired selection, counting and arithmetic curves. The continuation first reaches perfect selection at 64, the fresh model at 384. Counting peaks at 20 of 24 on the continuation. Neither solves a story group.](pilot.svg)

## What changed with prior language practice?

Both runs used the same vocabulary, initial backbone lineage, new 512-weight scoring head initialization, optimizer settings, 768 numerical practice scenes, example order and language windows. The continued backbone had already received 4,096 TinyStories updates and 1,024 TinyDialogues updates. Each then received 384 updates, each with four arithmetic scenes, four counting scenes and one window from each corpus. The reported steps start when numerical practice begins. Prior training adds 5,120 steps to the continuation. One seed cannot establish a general speed advantage.

The [selection test](SELECTION.md) scores all five versions together, including the answer terminator. Correct answers must change when the requested owner or relevant payload changes and survive two irrelevant changes. Each group has four packets with distinct correct answers. All 24 counting groups ask for red. There are 24 additional groups with arithmetic stories.

| New updates | Located /48 from zero | Located /48 after language | Count /24 from zero | Count /24 after language | After language, forced right /24 | After language, forced wrong /24 |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 0 | 14 | 0 | 0 | 0 | 0 |
| 64 | 0 | 48 | 0 | 0 | 0 | 0 |
| 96 | 0 | 48 | 0 | 0 | 0 | 0 |
| 128 | 0 | 47 | 0 | 0 | 0 | 0 |
| 192 | 7 | 46 | 0 | 12 | 13 | 0 |
| 256 | 3 | 48 | 0 | 20 | 20 | 0 |
| 384 | 48 | 48 | 0 | 9 | 9 | 0 |

The continuation got 21/24 unchanged counting questions right at 256 and 19/24 at 384. Requiring all edits exposed a larger drop, from 20 to 9. Forcing the correct packet reproduced both scores. Forcing a wrong packet, hiding the board or swapping boards gave zero complete counting groups at both checkpoints. The selected information mattered. The later failure occurred even with correct evidence available. These readings cannot identify why the reader regressed.

## Can it count a different color?

After seeing the interim red counts we added an exploratory question change at the saved 384-step endpoints. We kept the owner and six items fixed. In 22 of the 24 original counting scenes the numbers of red and blue items differed. Both models chose the correct packet in all 22.

| Start | Correct red /22 | Correct blue /22 | Both answers /22 |
|---|---:|---:|---:|
| Random weights | 6 | 0 | 0 |
| Prior language practice | 18 | 1 | 1 |

Only red had been requested in numerical practice. This result supports narrow use of packet contents. It leaves general counting unproven. Vary the requested color in practice and test on new lists with different totals, alongside a fixed-red control.

## What about 2+2?

A [separate pair](NUMBERS.md) used the same language windows and explicit math lessons without the four-owner selection task. At 384 updates the two runs had each seen 4,608 numerical prompts. Neither gave the exact digit answer and stop for 2+2 in the digit or word question at any of the 12 readings. Both operands together were reserved from generated practice. These questions use the dialogue wrapper.

| Out of 48 at 384 | Random weights | Prior language practice |
|---|---:|---:|
| Digit addition | 4 | 2 |
| Word addition | 2 | 1 |
| Single-digit subtraction | 4 | 4 |
| Mixed arithmetic within 100 | 2 | 2 |
| Matching-word count | 7 | 7 |
| Arithmetic stories | 3 | 4 |

Each small-number panel has 12 reserved operand pairs with four wordings each. Neither model answered all four wordings of any reserved addition pair. The count score matched the blind control for both. These are development probes. No claim about all SSS skills or a convergence limit follows from this pilot.

## Verify the readings

[Aggregate curves and digests](pilot.json) · [Free decoding and changed color](../../../sss_integration/evidence_numbers_replay.py) · [Reducer and chart](../../../tools/residual/number_pilot.py) · [Local checks](../../../sss_tests/test_number_pilot.py)

Seed 7310, CPU FP32 and two threads per training run. Training used the [ordinary prompts](NUMBERS.md) and [selection protocol](SELECTION.md). The replay verified both routed checkpoint digests and regenerated answers token by token without teacher input. Location, answer and joint counts agreed with the original measurements. The first pair used the original one-position question shift. Its weak shuffled scores are omitted. Both experiments preserve their original training and evaluation prompts privately.

```sh
python -BS -m unittest sss_tests.test_number_pilot
python -BS -m tools.residual.number_pilot docs/residual/transfer
```

With the private endpoints, logs and vocabulary available, use an empty output folder. The reducer expects paired log files and matching checkpoint folders named `numbers-cpu-zero`, `numbers-cpu-continue`, `routed-cpu-zero` and `routed-cpu-continue`, with the two source files under `pilot-packet`.

```sh
python -B -m sss_integration.evidence_numbers_replay "$ROOT" "$CORPUS" > "$PRIVATE/color.json"
python -BS -m tools.residual.number_pilot "$NEW" --logs "$ROOT" --replay "$PRIVATE/color.json"
```

[Follow-up experiment varying the requested color during practice](COLOR.md)
