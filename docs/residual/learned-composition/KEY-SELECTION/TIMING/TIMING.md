# What the closer measurements show

[Study](README.md) · [All readings](readings.csv) · [Timeline](timeline.svg)

We inspected 257 points per history, every 96 updates from 24,576 through 49,152. A miss means at least one of 384 fresh groups failed. Every group requires eight correct paths. A dash marks an event that was never observed in the segment.

| Schedule | Seed | First miss | First return | Last full | Below full / 257 | Drops | Returns | Longest streak below full | Minimum / 384 | Final choices |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| Action only | 8212 | 44,928 | – | 44,832 | 45 | 1 | 0 | 45 | 0 | CCCC |
| Action only | 8213 | 35,424 | 35,520 | 45,984 | 34 | 2 | 1 | 33 | 0 | DDDD |
| Action only | 8214 | 35,808 | – | 35,712 | 140 | 1 | 0 | 140 | 0 | CCDD |
| Always | 8212 | 35,712 | 35,808 | 49,152 | 2 | 2 | 2 | 1 | 0 | CDDC |
| Always | 8213 | 45,120 | – | 45,024 | 43 | 1 | 0 | 43 | 0 | DDCD |
| Always | 8214 | – | – | 49,152 | 0 | 0 | 0 | 0 | 384 | CDDC |
| Fade | 8212 | 47,904 | – | 47,808 | 14 | 1 | 0 | 14 | 0 | DDCD |
| Fade | 8213 | – | – | 49,152 | 0 | 0 | 0 | 0 | 384 | CDDC |
| Fade | 8214 | – | – | 49,152 | 0 | 0 | 0 | 0 | 384 | CDDC |
| Shuffled | 8212 | 41,856 | 41,952 | 49,152 | 1 | 1 | 1 | 1 | 0 | CDDC |
| Shuffled | 8213 | 36,768 | 36,864 | 49,152 | 7 | 6 | 6 | 2 | 0 | CDDC |
| Shuffled | 8214 | – | – | 49,152 | 0 | 0 | 0 | 0 | 384 | CDDC |

A drop or return counts a crossing between full and lower scores. Streaks count consecutive measurements. The first miss describes when we saw a change. Even two adjacent misses cannot tell us what happened at each intervening update.

Final choices show the four decisions in display order. The first pair corresponds to C displayed first, the second pair to D first. Within each pair the key belongs to the first and then the second row. The desired sequence is CDDC. A question mark would signal that choices varied within that condition.

## When did the two heads disagree?

These are counts of readings out of 257. The row head still emits predictions after its loss weight reaches zero. In Action only it never received a training target.

| Schedule | Seed | Practice and fresh action both below full | Fresh row perfect, action imperfect | Fresh action perfect, row imperfect |
|---|---:|---:|---:|---:|
| Action only | 8212 | 45 | 0 | 212 |
| Action only | 8213 | 34 | 0 | 223 |
| Action only | 8214 | 140 | 0 | 117 |
| Always | 8212 | 2 | 1 | 0 |
| Always | 8213 | 43 | 43 | 0 |
| Always | 8214 | 0 | 0 | 1 |
| Fade | 8212 | 14 | 0 | 243 |
| Fade | 8213 | 0 | 0 | 182 |
| Fade | 8214 | 0 | 0 | 250 |
| Shuffled | 8212 | 1 | 0 | 256 |
| Shuffled | 8213 | 7 | 0 | 250 |
| Shuffled | 8214 | 0 | 0 | 257 |
