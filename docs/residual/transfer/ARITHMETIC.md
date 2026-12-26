# Can the small language models answer “What is 2+2?”

The structured record reader receives a key, a relation and a table. It predicts one payload symbol and a stop token. It has no natural-language or arithmetic interface. A perfect result on that task leaves this question open.

We tested 18 separate 30,482,944-parameter language checkpoints. Each saw all 25 ordered sums with operands from 0 through 4. We used the literal question in the title with each digit pair, both as a plain continuation and inside the dialogue wrapper. This exploratory probe scores the first emitted token as correct if it is the answer digit or its English number word.

| Checkpoints | Count | Plain correct / prompts | Chat correct / prompts |
|---|---:|---:|---:|
| TinyStories after 4,096 steps, both architectures, three seeds | 6 | 0/150 | 0/150 |
| Then TinyDialogues for 1,024 steps, both architectures, three seeds | 6 | 0/150 | 0/150 |
| Then 49,152 move-task updates, both architectures, three schedules, one seed | 6 | 0/150 | 0/150 |

On “What is 2+2?” none of the 36 short generations contained a standalone token `4` or `four` in the first 12 greedy tokens before the first end marker. The checkpoints share training ancestry and prompts. These counts measure a narrow response format. A model can also answer after an explanation or fail on the wording. A constant “4” would get 5/25 including 2+2. The scoring controls give 25/25 for a solver and 5/25 for that constant.

The same checkpoints also saw five additional prompts, both plain and in chat. Neither “What is two plus two?” nor “How much is two plus two?” produced a standalone 4 or four in any response. No prompt began its answer correctly. The only occurrence was in a counting-like sequence after the fragment “two plus two”.

[Audit the sampled training windows](../../../sss_integration/arithmetic_exposure.py) · [Window counts](exposure.jsonl)

Across three pilot streams, each shared by the two architectures, we found zero literal 2+2 occurrences, four instances of “two plus two” and eight digit-plus-digit substrings. Counts use tokenized training windows including each last target. Substrings can occur inside longer numbers or unrelated text. Incidental occurrences do not imply that an answer was given. The move task contains no arithmetic lesson.

The [earlier dense ASCII School students](../dense3072/README.md) had explicit arithmetic, word-problem and counting practice. Their weights were never used to initialize these packet or sequence runs. The [new paired study](NUMBERS.md) introduces those skills to the packet language model from two starting points.

[Probe](../../../sss_integration/arithmetic_probe.py) · [Controls](../../../sss_integration/test_arithmetic_probe.py) · [Checkpoint-level counts](arithmetic.jsonl)

For local replay provide the original vocabulary directory and a private JSONL manifest with id, path and sha256 of each checkpoint. Use the [corpus adapter](../../../sss_integration/story_dialogue_corpus.py). Keep model outputs, paths, checkpoints and training data private.

```sh
OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES="" python -B -m sss_integration.arithmetic_probe "$CORPUS" "$MANIFEST" > "$PRIVATE"
python -B -m sss_integration.arithmetic_exposure "$CORPUS"
python -B -m unittest sss_integration.test_arithmetic_probe
```
