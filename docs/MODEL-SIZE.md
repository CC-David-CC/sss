# Model size and decode speed from 125M through 160B

**A 160B model reached 778 tokens/s while using 219M active parameters per token.** Selecting 12 experts instead of one increased active work to 1.53B parameters and reduced speed to 538 tokens/s. Both timings use random weights. Neither measures learned ability.

![Fastest passing median at each size and six expert counts on the 160B shape](benchmarks/geometry/speed.svg)

[All 43 passing timing groups](benchmarks/geometry/pilot.csv) · [11 retained designs from the follow-up study](benchmarks/geometry/retained.csv) · [Training results](ASCII-CEILING.md) · [Curriculum and workflow scaling](SSS-SCALING.md)

## Reading the results

The horizontal bars show the fastest passing median per nominal size in the initial sweep. The measured parameter counts are in the CSV. The search varied depth, width, attention implementation, expert packing and routing, so it does not isolate parameter count alone. The chart leaves unsampled sizes out. The second panel holds total model size fixed and varies how many experts run.

From 40B through 128B the top-14 shapes kept about 1.77B parameters active and delivered 509 to 523 tokens/s. The apparent jump at 160B comes from changing the amount of active work. The 144B top-two and top-14 trials and 160B top-14 trial changed expert routes under the alternate attention calculation. These failures have no qualifying speed. They do not demonstrate a capacity limit.

The follow-up study retained 11 designs in the 300–700 tokens/s range, six for training studies. A useful SSS comparison holds data and evaluation fixed and measures retained skills, generalization and time to mastery against both total and active parameters. Optimizer memory scales with total trainable weights even when routing selects few experts. The 160B inference result does not imply that full-weight AdamW training fits on this card.

## Measurement conditions

20 December 2026, one RTX PRO 6000 Blackwell Workstation Edition, 540 W limit, PyTorch 2.14.0+cu132. Seed 4201, batch one, resident weights, 2,048 positions of causal prefill and five timed groups of 512 sequential predictions. Each step updated the KV cache, scored 65,536 tokens, selected a token and fed it back. Dense trials used greedy decoding. Routed trials used precomputed Gumbel noise. The smaller tests shared memory with an idle serving process. Larger sweeps had exclusive GPU use.

Timing includes graph launches and on-device selection. It excludes initialization, prefill, user-visible streaming, checkpoints and PCC service transactions. These are standalone device measurements. Rebuild the chart from the recorded medians with `python3 -m sss.suites.ascii_school.geometry_chart` from the repository root.

## Training measurements on the ASCII models

The [training CSV](benchmarks/geometry/training.csv) reconciles the measured model counts with the architecture and records cumulative token count, update time, throughput, peak allocation and exact answers. The six screening runs below each used 84,911 transcript tokens and 16 optimizer updates, including optimizer initialization. They all scored zero exact answers at this short boundary. The longer experiments are needed for learning comparisons.

| Profile | Total B | Active B per token | Training tokens/s |
| --- | ---: | ---: | ---: |
| thin14 | 1.934 | 1.695 | 8,582 |
| wide | 2.423 | 1.227 | 7,408 |
| wide14 | 2.423 | 2.124 | 7,243 |
| baseline | 2.901 | 1.466 | 5,923 |
| baseline14 | 2.901 | 2.542 | 5,775 |
| large | 3.634 | 1.841 | 4,979 |

The tied 128-symbol embedding counts once. Every layer uses shared attention, normalization and router weights. Three expert projections contribute `3 * width * hidden` parameters per expert. Multiply that by the number selected per token for the active count, or by the full expert count for total parameters. The dense 30,482,944-parameter control uses all its weights. Verify with `python3 -m sss.suites.ascii_school.geometry docs/benchmarks/ascii-school-v2 docs/benchmarks/geometry/training.csv`.

Selecting 14 instead of eight experts raised the baseline active count by about 73%. Training throughput fell by about 2.5% in the short screen. The reference implementation pads per-expert batches to the busiest expert and updates all weights. Active parameter count alone cannot predict its training cost. Repeat with route occupancy and padding measurements before choosing a training geometry.
