# When does a packet reader learn to select and use a fact?

**Prior language practice sped up selection in all three comparisons. It sped up the first perfect answer score in one.** With a row label during training, all six 30M packet readers reached 48/48 at least once. Five ended there. Without any row labels, the six readers ended with zero or one complete group each.

[Task and training](SELECTION.md) · [Seed 7310](selection.csv) · [New measurements](row-replication.csv) · [Chart source](../../../tools/residual/packet_replication_chart.py) · [Tests](../../../sss_tests/test_packet_replication.py)

![The three taught runs from each start and the separate 7312 comparison after stopping row teaching](row-learning.svg)

## What the 48 groups test

Four owners have different answers. The reader predicts which owner's row to use. Only that row's six fields reach the answer pass. Selection labels are available during taught practice only. At evaluation the reader chooses unaided. We count a group when it chooses the right row **and** produces the complete answer through stop on all five views. Changing the owner or the needed fact changes the answer. Rotating the rows or editing an irrelevant fact preserves it.

The same 24 red-counting and 24 addition or subtraction scenes recur at each reading. These are development results with a fixed question format. Some facts may recur from practice. See [the color test](RESULTS.md) for what happened with other questions about the same list. The [direct arithmetic study](NUMBERS.md) separately reserves prompts including 2+2.

## Original runs

The design compares three training schedules at fixed initialization, practice order and text windows. Every update includes a numerical lesson, a story window and a dialogue window. Language starts have 5,120 extra updates before the common 12,288-update schedule. Random starts get the same mixed lessons from their first update. The first three numerical columns show training updates under continuous teaching. The last three show joint scores out of 48 at the end of each schedule.

| Seed | Start | First joint success | First 48 locations | First 48 joint | Taught | Stop labels after 384 | No labels |
|---|---|---:|---:|---:|---:|---:|---:|
| 7310 | Random | 512 | 512 | 8,192 | 48 | 0 | 0 |
| 7310 | Language | 192 | 64 | 2,048 | 48 | 0 | 0 |
| 7311 | Random | 512 | 512 | 3,072 | 48 | 0 | 0 |
| 7311 | Language | 96 | 64 | 4,096 | 48 | 0 | 1 |
| 7312 | Random | 512 | 512 | 4,096 | 45 | 0 | 0 |
| 7312 | Language | 128 | 32 | 8,192 | 48 | Missing | 0 |

A first success is the first **observed** reading. For 7311 from random weights, 48 became 42 at 4,096, then 45 at 6,144, then 48 for the final three readings. For 7312 from random weights, 48 at 4,096 and 6,144 became 46, 47 and 45. At the end it located all 48, solved all 24 counts and solved 21 of 24 arithmetic groups. Forcing the correct row gave the same 45. All six taught readers ended at zero groups for each of the forced-wrong, hidden and shifted evidence controls.

## A separate matched pair for 7312

The original reservation ended before the 7312 language-start withdrawal run began. Both conditions ran from the same language checkpoint on a second GPU and software build. The order, parent, text windows and panels matched the original design. The original taught run scored 12 joint groups at 384 and first reached 48 at 8,192. The second taught run scored 24 at 384 and first reached 48 at 3,072. Keep each comparison within its own execution.

| Updates | Keep labels, located | Keep labels, joint | Stop labels, located | Stop labels, joint |
|---:|---:|---:|---:|---:|
| 384 | 48 | 24 | 48 | 24 |
| 512 | 48 | 24 | 4 | 0 |
| 1,024 | 48 | 26 | 15 | 2 |
| 3,072 | 48 | 48 | 1 | 0 |
| 4,096 | 48 | 34 | 5 | 0 |
| 12,288 | 48 | 47 | 0 | 0 |

At 384 the 24 joint successes were all counting scenes. None of the arithmetic groups passed. At the endpoint, forcing the correct row restored only 4 groups to the withdrawal reader. Its difficulty extended to using the supplied fields. Continued teaching ended at 24 counting and 23 arithmetic groups. Wrong, hidden and shifted inputs scored zero in both conditions.

**The open test is withdrawal after reliable use.** No run had passed all groups at the switch. Each language start had perfect selection by then. Each random start still had selection errors. A fixed later fork after multiple successful readings could compare continued teaching, abrupt removal and a gradual reduction with the same optimizer state, plus a fresh panel. Retain runs that have yet to acquire the skill as a separate outcome.

## Reproduce locally

The two-pass reader uses a straight-through estimate for row choice and ordinary backpropagation for the answer. No synthetic gradients enter this comparison. The GPU runs use BF16 autocast. The original series used PyTorch 2.9.1 with CUDA 13.0 and the separate pair used PyTorch 2.14.0 with CUDA 13.2.

Follow the [corpus and training links](RESULTS.md#local-reproduction) and the [lookup grid](../structured-teaching/corruption/CROSS.md). Put the original logs beside their output directories in `$ROOT/out`, named `route-$seed-$start-$condition.log` with starts `zero` and `continue`, and conditions `taught`, `withdraw` and `free`. Keep the paired `num-$seed-packet-$start-mixed.log` files to check the source and text windows. Put the separate pair directly in `$PAIR` with matching names. The chart reads the earlier 7310 series from its own public file for plotting. Use an empty destination for generated counts.

```sh
python -BS -m tools.residual.packet_replication --source "$ROOT" --repeat "$PAIR" --output "$DEST"
python -BS -m tools.residual.packet_replication
python -BS -m tools.residual.packet_replication_chart > "$DEST/row-learning.svg"
python -BS -m unittest sss_tests.test_packet_replication
```

The first command checks private logs and saved checkpoint hashes. The other commands run on public aggregates alone. The new file contains 22 scheduled readings for each of 11 original runs and two separate runs. The earlier 7310 file supplies the remaining comparisons. `learned` scores the answer, `location` scores selection and `joint` is their intersection. `oracle` and `wrong` force the row. `blind` and `shuffled` change the evidence.
