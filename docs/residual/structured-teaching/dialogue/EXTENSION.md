# What survived 48,512 more updates without explanation training?

**All three packet runs that learned explanations early finished with 45 to 48 correct answer groups out of 48. Each produced zero exact reasons on the 384 prompts.** Answer practice continued. When explanation training ended, those same runs could answer only 1, 0 and 0 groups. Most of the success developed after the switch. Only one group was available for a direct test of retention, and that group was correct again at the end.

[Original pilot](README.md) · [Protocol and sources](PROTOCOL.md) · [All 450 readings](extension.csv) · [Audit](../../../../tools/residual/dialogue_extension.py) · [Tests](../../../../sss_tests/test_dialogue_extension.py)

![Answer and full dialogue results by model, training schedule and seed](extension.svg)

## Where is the object, and why?

After two objects move, the model gives a location, then explains it in a second turn based on its own answer. The test covers the current or earlier location. A group counts only when all eight versions pass, including edited facts, a different question and irrelevant changes. Both turns must end correctly. The same 48 development groups recur throughout. Each model has 30,482,944 parameters. The packet model limits attention to the current sentence and the ends of earlier sentences. See the [pilot](README.md) for the matched language training.

All runs start with 128 answer-only updates. The early schedule trains answers and reasons together for 512 updates and then only answers. Continued training keeps both losses after the warmup. The last condition only trains answers. No external explanation is supplied at evaluation. Each cell lists **correct answer groups / groups with both turns correct** at update 49,152.

| Model | Explanation training | Seed 7310 | Seed 7311 | Seed 7312 |
|---|---|---:|---:|---:|
| Packet | Early | 48 / 0 | 48 / 0 | 45 / 0 |
| Packet | Continued | 48 / 5 | 47 / 8 | 48 / 15 |
| Packet | Never | 35 / 0 | 0 / 0 | 0 / 0 |
| Sequence | Early | 48 / 0 | 1 / 0 | 48 / 0 |
| Sequence | Continued | 48 / 0 | 48 / 39 | 48 / 43 |
| Sequence | Never | 0 / 0 | 0 / 0 | 0 / 0 |

* **How much time did it take?** The early packet runs first reached 48/48 at 8,192 and 24,576 updates for seeds 7310 and 7311. Seed 7312 never reached 48. Neither sweep held at the next reading. With continuing explanation training, seed 7310 first reached 48 at 6,144 and stayed there at every later reading. Seed 7311 never swept. Seed 7312 first swept at 32,768 and repeated it at 49,152.
* **Would more answer practice alone have worked?** It helped one packet seed reach 35. The other two finished with 761 and 767 of 768 practice answers correct and zero complete development groups. Early explanation training improved the endpoint for all three seeds. This changes the loss and the supervised token count. We have yet to isolate which part of the explanation signal helped.
* **A candidate for delayed transfer.** With continuous explanation training, sequence seed 7312 got both turns right on 730/768 practice scenes at update 1,536 and 0/48 development groups. At 32,768 and 49,152, it solved 25 and 43 complete groups, with 23 in common. This clears the protocol's two consecutive readings at 24 or above. The corresponding endpoints for the other two sequence seeds were 0 and 39. A single late rise on a reused panel needs replication on untouched cases.
* **Controls.** Removing the facts or permuting stories gave zero answer and joint groups at every control reading across the 18 runs. The generator passed its 48 checks. Constant and systematically wrong locations passed none. An exact reason tests a specific string. Its absence leaves open whether the model could explain itself in different words.

The three seeds vary initialization and order together. Both architectures used the same practice stream within a seed. The comparison concerns this synthetic task. It does not establish the reason for each answer, an architecture ranking, performance on basic math or a benefit from synthetic gradients.

## Reproduce locally

Follow the [pilot setup](README.md#local-reproduction) with the linked corpora kept outside the checkout. Reuse completed prefixes and create fresh directories for missing ones. Use each seed with each model and each of `early`, `always` and `never`. For seed 7310 the language, short and extended folder names are `pilot-$model`, `move-$model-$arm` and `depth-$model-$arm`. For 7311 and 7312 use `seed-$seed-$model`, `seed-$seed-$model-$arm` and `depth-$seed-$model-$arm`. Pass `--seed "$seed"` to the language trainer. Continue each completed short run with its own language parent and optimizer history.

```sh
python -Bu -m sss_integration.move_dialogue "$ROOT/corpus" "$parent/dialogue-1024.pt" "$long" "$arm" --device cuda --extend --resume "$short"
python -BS -m tools.residual.dialogue_extension --source "$ROOT" > "$ROOT/extension.csv"
python -BS -m tools.residual.dialogue_extension
python -BS -m tools.residual.dialogue_extension_plot > "$ROOT/extension.svg"
python -BS -m unittest sss_tests.test_dialogue_extension sss_tests.test_move_dialogue sss_tests.test_dialogue_results
```

Run the export after all continuations. The last three commands use the published totals. The local audit checks parent and endpoint hashes, order, schedules, matched prefixes, the replay at 1,152 and group intersections. Only aggregate counts leave the run directories. In the CSV, `fit` and `fit_joint` count practice scenes and `reason_items` counts individual development prompts. The remaining scores count groups. The two columns ending in `since_last` count successes shared with the previous reading. `kept_from_640` counts answers shared with the switch. Empty cells indicate inapplicable comparisons or controls that were not run.
