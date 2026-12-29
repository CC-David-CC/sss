# Changing the query on a frozen reader

[Experiment](README.md) · [Recorded counts](recorded.json) · [Symbolic test](DETAIL.md)

One 30,451,712-parameter reader trained for 49,152 updates supplied recorded, stopped responses to single reads on twelve E3 development table pairs. Its weights stayed fixed. The selector did not train on these queries. The second lookup uses the actual valid key, including any wrong key. An invalid first response precludes the second lookup.

The seven views are base, a query switch, a query change within the same set, reversing the rule, swapping display order, reordering both tables and changing the source while keeping the intermediate key. Switch and stay use a different starting query on a recorded table. Exact recordings for payload edits or renamed tables were unavailable. These scores cannot be pooled with the eight-view symbolic test or treated as independent reader replication.

## Supplied choice on the same recordings

The frozen reader produced 8,064 correct keys, 8,064 correct final answers and 8,064 complete paths in 8,064 requests. The supplied selector passed 1,152 of 1,152 seven-view groups. Each evaluation used 16,128 recorded lookups. Replay speed does not estimate live inference latency.

## Learned choice

Kept counts intersect the same groups at 9,216 and 12,288 updates, then at 36,864 and 49,152. All other columns use the last reading. Only the selector's key is hidden or shifted. The denominator is 1,152 for groups and 8,064 for answers.

| Seed | Layout | Help | Kept at 12,288 | Kept at 49,152 | Last groups | Hidden | Shifted | Answers |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 8212 | Flat | Action only | 776 | 724 | 828 | 0 | 82 | 7,308 |
| 8212 | Flat | Always | 684 | 708 | 750 | 0 | 100 | 7,098 |
| 8212 | Flat | Fade | 684 | 656 | 678 | 0 | 108 | 7,014 |
| 8212 | Flat | Shuffled | 668 | 718 | 826 | 0 | 96 | 7,406 |
| 8212 | Aligned | Action only | 1,152 | 0 | 0 | 0 | 0 | 4,032 |
| 8212 | Aligned | Always | 1,152 | 1,152 | 1,152 | 0 | 96 | 8,064 |
| 8212 | Aligned | Fade | 1,152 | 0 | 0 | 0 | 0 | 2,016 |
| 8212 | Aligned | Shuffled | 1,152 | 1,152 | 1,152 | 0 | 96 | 8,064 |
| 8213 | Flat | Action only | 664 | 528 | 644 | 0 | 104 | 6,986 |
| 8213 | Flat | Always | 660 | 628 | 740 | 0 | 94 | 7,168 |
| 8213 | Flat | Fade | 658 | 606 | 730 | 0 | 114 | 7,154 |
| 8213 | Flat | Shuffled | 676 | 620 | 708 | 0 | 78 | 7,014 |
| 8213 | Aligned | Action only | 1,152 | 0 | 0 | 0 | 0 | 4,032 |
| 8213 | Aligned | Always | 1,152 | 0 | 0 | 0 | 0 | 2,016 |
| 8213 | Aligned | Fade | 1,152 | 1,152 | 1,152 | 0 | 96 | 8,064 |
| 8213 | Aligned | Shuffled | 1,152 | 1,152 | 1,152 | 0 | 96 | 8,064 |
| 8214 | Flat | Action only | 614 | 598 | 660 | 0 | 86 | 6,972 |
| 8214 | Flat | Always | 648 | 596 | 736 | 0 | 106 | 7,098 |
| 8214 | Flat | Fade | 642 | 596 | 694 | 0 | 102 | 6,986 |
| 8214 | Flat | Shuffled | 568 | 552 | 610 | 0 | 58 | 6,804 |
| 8214 | Aligned | Action only | 1,152 | 0 | 0 | 0 | 0 | 4,032 |
| 8214 | Aligned | Always | 1,152 | 1,152 | 1,152 | 0 | 96 | 8,064 |
| 8214 | Aligned | Fade | 1,152 | 1,152 | 1,152 | 0 | 96 | 8,064 |
| 8214 | Aligned | Shuffled | 1,152 | 1,152 | 1,152 | 0 | 96 | 8,064 |
