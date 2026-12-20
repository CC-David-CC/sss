# What did the first SSS ASCII School models learn?

20 December 2026. One RTX PRO 6000 Blackwell Workstation Edition running a PyTorch BF16 research host. [How to repeat the study](ASCII-SCHOOL.md) · [Training receipts](benchmarks/ascii-school-v2/practice.json) · [Shape receipts](benchmarks/ascii-school-v2/shapes.json)

## Two fresh models, the same questions

The 2.90B model solved 20 more questions than the 30.48M model. It spent 27.3 times as long updating its weights. **Neither model qualified.** SSS kept the blind evaluation closed and promoted neither candidate.

| Model | Correct answers | Exact rate | Correct output tokens | Update time | Peak PyTorch allocation |
| --- | ---: | ---: | ---: | ---: | ---: |
| 30.48M dense | 65 / 675 | 9.6% | 79.6% | 17.6 s | 1.01 GiB |
| 2.90B MoE | 85 / 675 | 12.6% | 81.7% | 480.6 s | 65.52 GiB |

Both started at zero complete answers. The host trained all weights with AdamW. Both used a 2,048-token padded microbatch limit and a 32-lesson update. Their peak learning rates differed, 0.00055 for the dense model and 0.00015 for the MoE. This is one seed and one bank. It cannot separate the effects of size, routing and learning rate.

We checked identical lesson IDs in identical order across all ten SSS rounds. These 640 updates covered 20,480 lesson presentations, 3,418,299 transcript tokens including control markers and 428,371 supervised targets. This is less than one pass over the bank. The original standalone experiments are excluded. A separate dense run at a 4,096-token limit scored 69. The MoE hit its allocator limit at 4,096, so the comparison above uses the fresh smaller-batch run.

## What the totals hide

* The MoE answered four more questions in round ten than in round nine. It gained 37 answers and lost 33. It still missed 19 earlier protected questions.
* Both models got all five missing-key cases right. Neither retrieved a single present value from 30 tables. Neither followed a path to a correct value in 16 trials. All eight of the MoE's pointer successes came from loop cases.
* Exact copying, table lookup and all three tool tasks scored zero complete answers. Reproducing a common JSON prefix can improve token accuracy even when the argument, tool choice or final answer is wrong.
* The separate long-context fixtures passed generator checks through 1,048,576 positions. Neither model was evaluated at that length.

| Round | Dense exact | MoE exact | MoE gained | MoE lost | MoE protected losses |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 22 | 22 | 0 | 0 |
| 2 | 30 | 30 | 30 | 22 | 22 |
| 3 | 32 | 33 | 15 | 12 | 17 |
| 4 | 35 | 43 | 35 | 25 | 14 |
| 5 | 38 | 48 | 30 | 25 | 9 |
| 6 | 48 | 63 | 44 | 29 | 16 |
| 7 | 53 | 68 | 39 | 34 | 10 |
| 8 | 56 | 70 | 31 | 29 | 9 |
| 9 | 66 | 81 | 45 | 34 | 19 |
| 10 | 65 | 85 | 37 | 33 | 19 |

| Skill | Questions | Dense exact | MoE exact |
| --- | ---: | ---: | ---: |
| `ascii.alphabet` | 32 | 1 | 6 |
| `ascii.brackets` | 32 | 1 | 7 |
| `ascii.copy` | 32 | 0 | 0 |
| `ascii.count` | 32 | 2 | 4 |
| `ascii.equal` | 32 | 14 | 13 |
| `ascii.list_item` | 32 | 6 | 3 |
| `ascii.lookup` | 32 | 0 | 0 |
| `ascii.math` | 32 | 0 | 2 |
| `ascii.needle` | 35 | 5 | 5 |
| `ascii.path_check` | 32 | 8 | 8 |
| `ascii.prefix_suffix` | 32 | 0 | 1 |
| `ascii.primer` | 32 | 0 | 0 |
| `ascii.read` | 32 | 11 | 14 |
| `ascii.repeat` | 32 | 4 | 10 |
| `ascii.revision` | 32 | 9 | 10 |
| `ascii.story` | 32 | 2 | 2 |
| `ascii.tool_box` | 32 | 0 | 0 |
| `ascii.tool_pair` | 32 | 0 | 0 |
| `ascii.variable` | 32 | 2 | 0 |
| `ascii.weather` | 32 | 0 | 0 |
| `ascii.wildcard` | 32 | 0 | 0 |

## Six short geometry checks

Each model received the same 512 lessons and 16 full optimizer updates. Each used a 1,024-token microbatch limit, 16 experts, a 4,864-unit feed-forward layer per expert, two key/value heads, 128-wide attention heads and a tied 128-symbol vocabulary. The parameter counts reflect this small vocabulary. The training rate counts transcript tokens processed per second including the forward and backward passes and optimizer work. It excludes model loading, hashing and evaluation. **These are training rates.** Text generation requires a separate measurement.

| Profile | Parameters | Layers | Width | Experts used | Training tokens/s | Peak allocation | Exact / 675 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| thin14 | 1.934B | 8 | 1024 | 14 | 8,582 | 38.60 GiB | 0 |
| wide | 2.423B | 8 | 1280 | 8 | 7,408 | 46.75 GiB | 0 |
| wide14 | 2.423B | 8 | 1280 | 14 | 7,243 | 47.09 GiB | 0 |
| baseline | 2.901B | 12 | 1024 | 8 | 5,923 | 57.31 GiB | 0 |
| baseline14 | 2.901B | 12 | 1024 | 14 | 5,775 | 57.73 GiB | 0 |
| large | 3.634B | 12 | 1280 | 8 | 4,979 | 69.95 GiB | 0 |

The highest measured training rate was **thin14**. All six completed the short screen. Each screen used freshly initialized weights and retained metrics and identities only. A single short run includes initialization of the optimizer and is too short to rank learning quality.

The first training change worth testing is a progression from single-character copying to short strings, then lookup with two competing entries, then linked maps and larger tables. Measure success on keys that exist separately from rejection of absent keys. Keep the existing evaluation questions out of practice.

## Verification

All 675 validation decisions reproduced after the dense model's first checkpoint was reloaded. A separate CPU check reconstructed all 2,900,714,496 parameters of the larger model from two weight shards. Its candidate digest matched. All 86 optimizer entries had matching moment shapes and step 640. This checks integrity. It does not demonstrate a resumed MoE training trajectory or a production PCC serving path.

The public receipts contain scores, run specifications and hashes. The private bank, individual evidence, seed used to generate the bank, and weights are excluded.
