# Did the selector learn the entire finite rule?

[Study](README.md) · [All counts](finite.json) · [Eight-view scores](DETAIL.md)

After training froze, every selector received all 924 possible sets of six first-row IDs, both assignments of C and D, and all twelve keys. This covers all 22,176 distinct legal selector inputs. No table contents or first instruction enter this audit. The same practice input arises once under A and once under B, so 1,536 practice presentations cover 768 distinct inputs. The remaining 21,408 include other development probes.

In exact arithmetic, the aligned encoder reduces the twelve input triples to just two possible multisets. One key is marked. The marked key belongs to one row, five other keys belong to that row and six belong to the other. Attaching the two possible operation orders leaves four cases. Sharing the encoder and summing over IDs imposes this symmetry. It still has to learn the mapping from the four cases to the two actions.

A mixed class has at least one right and one wrong choice among the 5,544 inputs with the same matching row and operation order. A constant wrong choice also has no mixing, so read this count alongside the errors. Gap range is the largest within-class spread in the D logit minus the C logit. The per-class minima of the absolute gap are in the JSON. The worst margin is the smallest correct logit minus the other logit over all 22,176 inputs. An exact tie goes to C. Floating-point summation can change the last few digits.

Hiding the key gives 11,088 correct decisions for every deterministic selector. A perfect rule applied to a cyclically shifted key gets 10,080 right. Of the eleven other keys, five are on the original side. These are decision counts, separate from any 30M reader results.

## At 12,288 updates

| Seed | Layout | Help | Practice errors / 768 | Other errors / 21,408 | All errors / 22,176 | Shifted correct | Mixed classes / 4 | Max gap range | Worst margin |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 8212 | Flat | Action only | 0 | 1,805 | 1,805 | 10,337 | 4 | 36.6 | -16.48 |
| 8212 | Flat | Always | 0 | 2,111 | 2,111 | 10,209 | 4 | 33.41 | -16.18 |
| 8212 | Flat | Fade | 0 | 2,149 | 2,149 | 10,211 | 4 | 33.07 | -15.96 |
| 8212 | Flat | Shuffled | 0 | 1,774 | 1,774 | 10,210 | 4 | 28.5 | -13.76 |
| 8212 | Aligned | Action only | 0 | 0 | 0 | 10,080 | 0 | 1.907e-06 | 12.39 |
| 8212 | Aligned | Always | 0 | 0 | 0 | 10,080 | 0 | 3.815e-06 | 12.16 |
| 8212 | Aligned | Fade | 0 | 0 | 0 | 10,080 | 0 | 2.861e-06 | 12.11 |
| 8212 | Aligned | Shuffled | 0 | 0 | 0 | 10,080 | 0 | 3.815e-06 | 11.61 |
| 8213 | Flat | Action only | 0 | 2,340 | 2,340 | 10,410 | 4 | 32.93 | -16.59 |
| 8213 | Flat | Always | 0 | 2,350 | 2,350 | 10,336 | 4 | 41.19 | -17.9 |
| 8213 | Flat | Fade | 0 | 2,400 | 2,400 | 10,354 | 4 | 41.25 | -17.83 |
| 8213 | Flat | Shuffled | 0 | 2,247 | 2,247 | 10,337 | 4 | 30.84 | -14.57 |
| 8213 | Aligned | Action only | 0 | 0 | 0 | 10,080 | 0 | 3.815e-06 | 12.57 |
| 8213 | Aligned | Always | 0 | 0 | 0 | 10,080 | 0 | 1.907e-06 | 11.87 |
| 8213 | Aligned | Fade | 0 | 0 | 0 | 10,080 | 0 | 2.861e-06 | 11.86 |
| 8213 | Aligned | Shuffled | 0 | 0 | 0 | 10,080 | 0 | 3.815e-06 | 12.29 |
| 8214 | Flat | Action only | 0 | 2,768 | 2,768 | 10,414 | 4 | 35.17 | -17.36 |
| 8214 | Flat | Always | 0 | 2,593 | 2,593 | 10,193 | 4 | 38.58 | -17.77 |
| 8214 | Flat | Fade | 0 | 2,611 | 2,611 | 10,209 | 4 | 37.9 | -17.6 |
| 8214 | Flat | Shuffled | 0 | 2,754 | 2,754 | 10,266 | 4 | 37.7 | -18.2 |
| 8214 | Aligned | Action only | 0 | 0 | 0 | 10,080 | 0 | 3.815e-06 | 12.01 |
| 8214 | Aligned | Always | 0 | 0 | 0 | 10,080 | 0 | 4.768e-06 | 12.26 |
| 8214 | Aligned | Fade | 0 | 0 | 0 | 10,080 | 0 | 3.815e-06 | 12.21 |
| 8214 | Aligned | Shuffled | 0 | 0 | 0 | 10,080 | 0 | 4.768e-06 | 11.08 |

## At 49,152 updates

| Seed | Layout | Help | Practice errors / 768 | Other errors / 21,408 | All errors / 22,176 | Shifted correct | Mixed classes / 4 | Max gap range | Worst margin |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 8212 | Flat | Action only | 0 | 1,357 | 1,357 | 10,263 | 4 | 48.7 | -16.52 |
| 8212 | Flat | Always | 0 | 1,981 | 1,981 | 10,089 | 4 | 65.6 | -32.15 |
| 8212 | Flat | Fade | 0 | 1,872 | 1,872 | 10,204 | 4 | 56.83 | -25.34 |
| 8212 | Flat | Shuffled | 0 | 1,299 | 1,299 | 10,191 | 4 | 47.5 | -20.2 |
| 8212 | Aligned | Action only | 384 | 10,704 | 11,088 | 11,088 | 0 | 0.003906 | -2.512 |
| 8212 | Aligned | Always | 0 | 0 | 0 | 10,080 | 0 | 0.001953 | 13.65 |
| 8212 | Aligned | Fade | 576 | 16,056 | 16,632 | 11,592 | 0 | 0.001953 | -1.376 |
| 8212 | Aligned | Shuffled | 0 | 0 | 0 | 10,080 | 0 | 0.003906 | 16.42 |
| 8213 | Flat | Action only | 0 | 2,513 | 2,513 | 10,341 | 4 | 75.48 | -36.39 |
| 8213 | Flat | Always | 0 | 2,196 | 2,196 | 10,348 | 4 | 74.61 | -26.68 |
| 8213 | Flat | Fade | 0 | 2,110 | 2,110 | 10,364 | 4 | 64.38 | -32.81 |
| 8213 | Flat | Shuffled | 0 | 1,832 | 1,832 | 10,300 | 4 | 52.35 | -22.29 |
| 8213 | Aligned | Action only | 384 | 10,704 | 11,088 | 11,088 | 0 | 0.001953 | -1.776 |
| 8213 | Aligned | Always | 576 | 16,056 | 16,632 | 11,592 | 0 | 0.0009766 | -0.2168 |
| 8213 | Aligned | Fade | 0 | 0 | 0 | 10,080 | 0 | 0.0009766 | 11.57 |
| 8213 | Aligned | Shuffled | 0 | 0 | 0 | 10,080 | 0 | 0.0009766 | 13.62 |
| 8214 | Flat | Action only | 0 | 2,410 | 2,410 | 10,424 | 4 | 65.78 | -27.55 |
| 8214 | Flat | Always | 0 | 2,361 | 2,361 | 10,115 | 4 | 65.87 | -26.15 |
| 8214 | Flat | Fade | 0 | 2,400 | 2,400 | 10,038 | 4 | 67.12 | -29.23 |
| 8214 | Flat | Shuffled | 0 | 2,315 | 2,315 | 10,177 | 4 | 70.59 | -32.52 |
| 8214 | Aligned | Action only | 384 | 10,704 | 11,088 | 11,088 | 0 | 0.001465 | -0.2354 |
| 8214 | Aligned | Always | 0 | 0 | 0 | 10,080 | 0 | 0.001953 | 18.16 |
| 8214 | Aligned | Fade | 0 | 0 | 0 | 10,080 | 0 | 0.0009766 | 15.72 |
| 8214 | Aligned | Shuffled | 0 | 0 | 0 | 10,080 | 0 | 0.001953 | 15.91 |
