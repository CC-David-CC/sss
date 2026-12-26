# When both readers get a command at once

All three role-specific controllers got **144/144 unseen command
combinations** right. All three joint controllers got **36/144**.
Both fit all 432 practice combinations. With the same frozen 30M
readers, the role-specific controllers completed 6,816 and 6,864
of 6,912 groups across all four commands in the two mixed pairings.
The joint controllers completed zero.

Each role needed only its own command and the other source's
generated symbol. Zeroing the other command made every local input
familiar. This is an explicit choice of which dependency to remove.
It helps on this graph. It does not demonstrate that a network
discovered the dependency or that suppressing a necessary command
would work.

[Locked design](../COMMANDS.md) · [Commands and oracle](../../../../sss/suites/ascii_school/reader_commands.py) · [Controller](../../../../sss_integration/reader_commands.py) · [Wiring](../../../../sss/suites/ascii_school/reader_command_graph.py) · [All measurements](commands1.json) · [Audit](../../../../tools/residual/reader_commands.py) · [Tests](../../../../sss_tests/test_reader_commands.py)

## Where the failure appears

Give the first receiver key x and the second key y. A command bit
of one activates a relation determined by the other generated symbol.
Practice 00, 01 and 10. Withhold 11. Scores below require both
decisions. Each column is a checkpoint in a 256-step run. The three
counts in a cell are seeds 7641, 7642 and 7643 in order.

| Controller and split | 0 | 8 | 32 | 128 | 256 |
|---|---|---|---|---|---|
| Joint practice /432 | 76,72,66 | 353,357,358 | 432 each | 432 each | 432 each |
| Local practice /432 | 48,72,71 | 352,360,344 | 432 each | 432 each | 432 each |
| Joint withheld /144 | 38,36,36 | 36 each | 36 each | 36 each | 36 each |
| Local withheld /144 | 40,35,35 | 100,108,92 | 144 each | 144 each | 144 each |

At 256, every joint policy agreed exactly with a table that
memorizes the practice commands and defaults to fixed relations on
11. That is a behavioral match. It does not establish the internal
algorithm. Per role, switching the other command incorrectly flipped
72/288 decisions, leaving 216 both correct. Switching the relevant
command changed 72/144 required decisions, all 72 both correct.
Both designs preserved all 144 own-command changes where the relation
should stay fixed. Local also got every other edit right. The blind
control fit 720/864 training labels, and the shifted control fit
864/864 of its own labels (576 coincided with the correct ones).
Both got only 36/144 withheld pairs.

## End-to-end use

Repeat and Row are the same [frozen readers](FANOUT-FRESH.md) on
the same validation tables. Each command requires all four calls,
including stops, on eight views. All requires the same group to
succeed on every command. The table shows local results, identical
on all three seeds and equal to the software controller. Joint
matched the first three columns, then scored zero on 11 and All.
The last column gives the paired local minus joint interval for All
from 2,000 draws of 12 quartets.

| Source | Receiver | 00 | 01 | 10 | 11 | All | Interval |
|---|---|---:|---:|---:|---:|---:|---|
| Repeat | Row | 6,816 | 6,816 | 6,840 | 6,840 | 6,816 | [6,624, 6,912] |
| Row | Repeat | 6,864 | 6,864 | 6,864 | 6,864 | 6,864 | [6,768, 6,912] |
| Repeat | Repeat | 6,912 | 6,912 | 6,912 | 6,912 | 6,912 | [6,912, 6,912] |
| Row | Row | 6,768 | 6,768 | 6,792 | 6,792 | 6,768 | [6,528, 6,912] |

On 11 with Repeat then Row, joint still got 1,728 complete
originals. Recoding x never changed the second output and recoding
y never changed the first. Local changed each required output
6,912 times. On the first source reorder, local preserved both
outputs every time, with 6,888 and 6,912 both-correct pairs for
the two receivers. The full data include each intervention separately.

Always activating both connections matched local on 11 alone.
It got zero on the intersection, as did never, inverted, memorized,
blind and shifted. Replacing Repeat with the earlier new-stream
failure in either mixed pair also gave zero. The software solver
with perfect readers completed every group. The local design cleared
the registered gates. These are three controller seeds on fixed
reader weights and reused content. No estimate of variability across
30M training seeds follows.

## Replay

Use revision `2664fb1` for training and the [previous reader settings](FANOUT-FRESH.md).
The 994-parameter controllers used one CPU thread, FP32 PyTorch
2.7.1+cu118, 256 updates each on 864 symbolic examples. Training
and recording all 12 runs took 5.45 seconds summed across runs.
Cache and task checks took 11.50 s and graph scoring 18.89 s.
Equal decision tables share one scoring pass. Eight distinct tables
covered all 17 controllers and fixed policies. The previous 27,648
neural calls were reused. These times cannot measure online speed.
An independent rerun of training and scoring matched every field
except timing. All five local tests passed.

```sh
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest sss_integration.test_reader_commands
python -BS -m unittest sss_tests.test_reader_commands
python -B -m sss_integration.reader_commands "$OUT/controllers.jsonl"
python -BS -m tools.residual.reader_commands "$OUT/commands.json" --cache "$FRESH_CACHE" --controllers "$OUT/controllers.jsonl"
python -BS -m tools.residual.reader_commands docs/residual/reader-transfer/paired/commands1.json
```
