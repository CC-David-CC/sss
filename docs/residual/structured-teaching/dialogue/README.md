# Do answers survive when explanation training ends?

[Follow all three seeds through 49,152 updates, including the answer-only controls](EXTENSION.md)

**In this pilot, both models retained every group they could already answer. Both then learned many more locations while losing the ability to explain them.** When training explanations stopped at update 640, the sequence model could already answer 7 of 48 groups and the packet model 1 of 48. At 1,152 they solved 36 and 38. The original seven and one were all correct again at the endpoint. The packet model briefly lost its one success at 644. These small starting counts limit what we can infer about retention.

[Protocol and external sources](PROTOCOL.md) · [Measurements](measures.json) · [Generator](../../../../sss/suites/ascii_school/move_dialogue.py) · [Trainer](../../../../sss_integration/move_dialogue.py) · [Audit](../../../../tools/residual/dialogue_audit.py) · [Tests](../../../../sss_tests/test_dialogue_results.py)

![Learning curves for answer groups and exact explanations before and after teaching stops](retention.svg)

## Same amount of explanation training, different results

Both models started from the same parameter values before language training. Each then entered the controlled study from its own language checkpoint. Every run practiced answers on the same 768 scenes for 1,152 updates. The two models saw the same inputs. The ordinary model has causal attention over previous tokens within a document. The packet model can look back at the final token in each prior sentence, plus the current sentence so far.

The teacher supplies reference explanations as training targets. At evaluation the model generates its location answer, gets the same follow-up question and generates a reason conditioned on its own answer. The reason comes after the answer. Correct reasons alone cannot show what caused that answer.

![All eight schedules, exposure curves and paired location and explanation counts](schedules.svg)

* **Early versus late.** With the same 512 updates of explanation supervision, teaching early produced 36 versus 0 sequence groups and 38 versus 14 packet groups. With no explanation training at any point, the scores were 0 and 4. The early schedule has 512 further steps to consolidate or forget. Timing and time since withdrawal both vary.
* **An answer can outlast its explanation.** After early teaching, both models ended at zero exact explanations across the 384 validation prompts. With continuing supervision the packet model generated 110 exact reasons and the sequence model 31. No schedule passed an entire group on both turns at 1,152. One actor error can invalidate a whole explanation even with a correct answer.
* **Check meaning as well as formatting.** In a separate FP32 replay on the 48 original prompts, both models mentioned the right toy in 48 reasons at withdrawal and zero reasons at the endpoint. With continued supervision both still named it 48 times. Even with continued supervision the packet model mentioned the correct actor only 14 times and the sequence model 3. A word appearing before stop can still be used incorrectly. These [content checks](../../../../sss_integration/dialogue_content.py) are distinct from the primary BF16 exact scores.
* **Controls.** Original and edited scenes use actor and object combinations excluded from controlled practice. Scene removal and cross-family permutation gave zero correct groups at the switch and endpoint for every model. The generator checks the move history independently. Always choosing the same location and systematically giving a different wrong location fail the group test. A single seed and one synthetic grammar do not establish a general architecture ranking, a child's reasoning ability, or delayed generalization.

## Language transfer before the controlled task

Lower is better. These are mean next-token losses in natural log units on a fixed sample of 16 batches per source. Each batch has eight windows of 256 input positions. The language study sampled 8,388,608 story positions followed by 2,097,152 dialogue positions. Both checkpoints used all trainable parameters. These are limited training runs on subsets of the two corpora.

| Model | Story loss after stories | Story loss after dialogue | Dialogue loss after stories | Dialogue loss after dialogue |
|---|---:|---:|---:|---:|
| Sequence | 2.127 | 2.840 | 5.206 | 2.024 |
| Sentence packet | 2.158 | 2.848 | 5.303 | 1.999 |

Dialogue improved and story prediction deteriorated in both runs. A matched replay comparison could test whether mixing in earlier practice helps. Neither loss measures multi-turn reasoning. Keep the controlled task and corpus losses separate.

## Local reproduction

Use a private directory outside the checkout. Put the four linked text files in its data folder. Set ROOT to the private directory. The two training commands use PyTorch 2.9.1, NumPy, one BF16 GPU and seed 7310. Exact numerical replay can depend on hardware. The paper trail includes all fixed checkpoints regardless of accuracy.

```sh
mkdir -p "$ROOT/out"
python -B -m sss_integration.story_dialogue_corpus "$ROOT/data" "$ROOT/corpus"
for model in sequence packet
do
  pilot="$ROOT/out/pilot-$model"
  python -Bu -m sss_integration.story_dialogue "$ROOT/corpus" "$pilot" "$model" --device cuda > "$pilot.log"
  for arm in early always never late fade alternate return reset
  do
    python -Bu -m sss_integration.move_dialogue "$ROOT/corpus" "$pilot/dialogue-1024.pt" "$ROOT/out/move-$model-$arm" "$arm" --device cuda
  done
done
python -B -m sss_integration.dialogue_content "$ROOT" > "$ROOT/out/words.jsonl"
python -BS -m tools.residual.dialogue_audit --source "$ROOT" > "$ROOT/review.json"
python -BS -m tools.residual.dialogue_audit
python -BS -m tools.residual.dialogue_plot
python -BS -m unittest sss_tests.test_dialogue_results
```

The last three commands use the published counts. Compare an independent run without expecting the same timings. Use a fresh output path, `--extend --resume "$ROOT/out/move-$model-$arm"` with the same language parent to continue a controlled trajectory. The continuation checks the step, batch order, SHA-256 digest and optimizer state and repeats the final observations before further training. Keep longer results separate from this 1,152-step comparison.
