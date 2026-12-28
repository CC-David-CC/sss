# A correct first row can still leave the next call without a key

**After practice switched to two-step tasks, the readers failed in two different ways.** On the first check after the later switch, all three packet readers put the correct row first and stopped on 1,152 of 1,152 fresh requests each. Asked for a key, each returned **zero symbols in the key range**. Asked for the stored value instead, every answer was in range, but only 57, 38 and 116 were correct.

The [first reading](SWITCH-49152-52224.md) showed that the keys were wrong. This retrospective analysis separates a wrong key from a response the caller cannot even use as a key. It also measures how many paths a perfect first call could recover with the **same second call**. We reconstructed these counts from saved measurements. No reader ran again.

![Before and after both switches, broken down by correct answers, wrong symbols of the right type, and symbols of another type](key-emission.svg)

## Would fixing the first call be enough?

BA asks for B first, then A at the key returned by B. The [external caller](../../../../../sss_integration/reader_substeps_eval.py) can request that key directly or translate a returned value into a key. Every lookup starts a separate call on the same table. A valid first call needs a symbol in range and a stop. A correct path requires two correct stopped calls.

At 52,224 total updates the direct key never let the caller proceed on fresh BA. Suppose we could always make B return the correct key while leaving the A reader unchanged. Each table has 12 starting keys. B permutes them, so the correct second calls visit each possible A input exactly once. We can count those successes directly from the A census.

| Seed | Correct A given the true key, before | Correct A given the true key, after | Both correct using the emitted key, after | Both correct using the translated value, after |
| ---: | ---: | ---: | ---: | ---: |
| 7612 | 576 | 38 | 0 | 1 |
| 7613 | 576 | 20 | 0 | 0 |
| 7614 | 576 | 45 | 0 | 9 |

Each column uses 576 original requests on 48 fresh development tables. **Even a perfect first call would recover at most 45 complete original paths in any of the three readers.** This limit applies to the unchanged, separate A value call at this checkpoint. A reader with a different prompt, a carried hidden state or updated weights could behave differently. The native model that takes both operations together uses a different computation.

Take the translated path on 7612. B returned the right value on 19 starts. A would return the right value at the true intermediate key on 38. The path passed on one. That leaves 18 starts with only B right, 37 with only A right at the true key, and 520 where both need work. A correct last answer reached through a wrong first result earns no path credit.

## Did the key return later?

The [registered comparison](../../SUBSTEPS-FIELD-SWITCH.md) changed practice at update 24,576 or 49,152. The first schedule ran 16 more blocks, the second eight. Each block added 3,072 updates on AA, AB and BB. The following counts cover every **post-switch** reading through 73,728 and all three seeds. Every reading uses the same 1,152 fresh requests per prompt. These are repeated observations.

| Switch | Prompt | Correct | Wrong in range | Stopped outside range | Missing stop | Total |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 24,576 | Next key | 11 | 37 | 54,702 | 546 | 55,296 |
| 24,576 | Stored value | 4,081 | 50,664 | 4 | 547 | 55,296 |
| 49,152 | Next key | 0 | 0 | 27,613 | 35 | 27,648 |
| 49,152 | Stored value | 1,927 | 25,687 | 2 | 32 | 27,648 |

All 11 correct fresh keys in the earlier schedule came from seed 7614 at the first reading. On the other development panel after the later switch, a single key was in range and stopped, on 7614 at 61,440. It was wrong. Practice had zero valid stopped keys across all eight later readings. We cannot date the failure more precisely than the first 3,072 updates. The counts do not identify the best key if decoding were restricted to keys.

## What happened when the reader stayed frozen?

The [controller experiment](../../../learned-composition/E2-SLOT-LIVE/README.md) started with the same three 30,451,712-parameter field readers at 49,152. We checked checkpoint digests, model identities, practice order, panel identities, standalone scores and the supplied loop against the public records.

* **Full reader updates** restored the reader and its AdamW state and cursor, checked the boundary and tested a split restart. Training then asked for a final value and stop with trace and row supervision. No standalone key answer was required in this phase. The [restore code](../../../../../sss_integration/reader_substeps_p4.py) and [checks](../../../../../sss_integration/reader_ba_long.py) cover the optimizer. The public files contain summaries of these checks.
* **Frozen reader** kept its weights fixed. A separate 24,648-parameter controller learned to issue calls. With action supervision alone, it retained zero of 576 strict fresh BA paths per seed. Adding temporary instruction-position supervision gave 571, 576 and 576. The last 3,072 updates used action supervision alone. The controller remained active at evaluation.

A strict retained path must pass six versions at both controller readings. The earlier table counts originals at a single checkpoint. The studies share reader parents but differ in how the task is presented, which parameters change, the labels, the number of calls and the training budget. Only the comparison of the two controller teaching schedules holds those factors fixed. The evidence supports testing the reader's callable skills through training. It cannot identify one cause of the loss.

A useful follow-up would sample much sooner after the switch, inspect the highest-scoring legal key and the highest-scoring symbol overall on the same prompt, and compare against a wrong key. Check the second call separately at the true key. A fallback that forces legal output still has to pass the full path.

## How to reproduce the counts

[All 468 rows](key-emission.csv) cover both schedules, three seeds, practice and both development panels, two prompts, the field parents and every later reading. Each original A or B call occurs twice across AA, AB, BA and BB. The first three form the familiar group, BA the omitted group. For a first-call count such as valid or correct, the omitted count gives B. Subtract B from the familiar count and divide by two to get A. The sum of correct A and B calls must equal the independently scored single-call total.

Prompt 26 requests a value in 14–25. Subtracting 14 produces a key in 0–11. Prompt 30 requests that key directly. Prompt 29 requests a destination, which can differ from the key. We exclude it. For each prompt, the four outcome columns partition single calls. The location column records how often the correct row ranked highest in block four. For the BA path columns, the second call always uses prompt 26. The audit checks the B permutation and A lookup on every original table. The strict path count also requires both calls to pass every edit.

From the repository root, use the original [switch audit](../../../../../tools/residual/reader_substeps_field_switch.py), [emission analysis](../../../../../tools/residual/reader_key_emission.py) and [plotter](../../../../../tools/residual/reader_key_emission_plot.py) through the following local checks. The analysis uses published aggregates and deterministic table generators.

```sh
python -BS -m unittest sss_tests.test_reader_key_emission sss_tests.test_reader_key_emission_plot
python -BS -m tools.residual.reader_key_emission --check
python -BS -m tools.residual.reader_key_emission_plot --check
```

Omit `--check` to write the corresponding CSV or SVG to standard output.
