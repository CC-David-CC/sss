# First 10,000 external memory lessons

[Design and reproduction](README.md) · [All six aggregate curves and costs](first.csv)

**A model can issue the right first query and still fail to use what it reads.** With SQL commands the sequential reader got the first call right on 113 of 120 requests that required a read. It completed 68 of 128 full interactions. Even with the reference commands and observations supplied, it gave the right answer and stop on 75 of 128. The packet reader scored 116, 95 and 98 respectively. The compact commands reversed the ordering on full interactions.

This is the first scheduled reading at 1,250 updates, one seed (7701), 625 practice histories, 16 tasks each. The models started from the same weights. Keep the full learning curves and all six continuations. The comparison matches examples. JSON cost more than three times as many supervised tokens as compact commands.

## Free interaction

Each cell gives **exact paths / correct answers** on the same requests. An exact path requires the verified actions, correct answer and stop with no invalid calls. An answer can be right after a different route or a guess. JSON denotes the operation packet. Both readers can generate any of the three formats.

| Reader | Commands | Fresh histories (128) | Reworded (128) | Renamed schema (128) | New combinations (32) | Combined changes (32) |
|---|---|---:|---:|---:|---:|---:|
| Packet | Compact | 82/82 | 5/5 | 19/32 | 0/0 | 0/1 |
| Sequence | Compact | 99/100 | 6/8 | 13/14 | 0/1 | 0/0 |
| Packet | SQL | 95/95 | 5/5 | 2/14 | 0/0 | 0/2 |
| Sequence | SQL | 68/70 | 0/1 | 0/12 | 0/0 | 0/0 |
| Packet | JSON | 66/66 | 2/2 | 11/28 | 0/0 | 0/1 |
| Sequence | JSON | 43/45 | 0/5 | 10/12 | 0/1 | 0/2 |

None of the six executed a full path correctly on a held-out combination. All six scored at most six exact paths after rewording. Each panel uses eight new histories. Rewording and renaming therefore also change the sampled histories. A paired wording-only edit on the same history would better isolate wording sensitivity.

## Where does the error enter?

These checks score greedy predictions along the verified prefix. They provide the correct history up to each prediction. First call covers 120 requests because eight permit immediate answers. The answer column supplies the entire verified retrieval sequence. Hidden replaces observations while retaining reference actions. Edits requires the original current-setting path, an answer-changing fact edit and an answer-preserving distractor edit all to succeed.

| Reader | Commands | Practice exact (128) | First call (120) | Answer given results (128) | Hidden exact (128) | Edits (8) |
|---|---|---:|---:|---:|---:|---:|
| Packet | Compact | 77 | 112 | 90 | 10 | 0 |
| Sequence | Compact | 93 | 118 | 101 | 12 | 0 |
| Packet | SQL | 88 | 116 | 98 | 11 | 0 |
| Sequence | SQL | 69 | 113 | 75 | 15 | 0 |
| Packet | JSON | 70 | 113 | 73 | 17 | 0 |
| Sequence | JSON | 51 | 103 | 52 | 12 | 0 |

On the unedited current-setting task the best reader had just one of eight exact. The three-way edit test is at floor. Its zero alone cannot diagnose collapse. First check whether the base task becomes reliable, then follow the same triples over time.

## Reading the aggregate file

The step columns in [first.csv](first.csv) count exact verified-prefix paths on 128 fresh-history requests at each update. At 1,250 these matched the free exact totals. Intermediate points used only the prefix diagnostic. The first five diagnostic columns correspond in order to the second table. The next five pairs give the first table. Tokens are unpadded, labels count supervised predictions, and positions include padding at model input. Peak bytes cover tensors allocated by the training process in PyTorch. Training seconds exclude evaluation. Total seconds cover adapter entry through checkpoint verification, excluding archive transfers. These are single runs.

All checkpoints passed readback and independent archive checksum verification. The compact and SQL arms ran from the [initial implementation](https://github.com/CC-David-CC/sss/blob/b54c28a024f358d65560d30b51a821f862489541/sss_integration/episodic_memory.py). The first packet reader attempt with JSON reached a per-process memory limit after the initial measurement, before its first recorded training point. Both JSON arms used [53072f0](https://github.com/CC-David-CC/sss/commit/53072f01af9b769b39aceff1794263b6c16010b4), which frees the previous gradients before the next forward pass. Miniature CPU comparisons on both architectures preserved loss, parameters and optimizer state for 32 updates. The memory change confounds peak allocation comparisons across command formats.

These synthetic development readings leave long training, replay, replication and unseen logical schemas open. The sealed assessment remains untouched.
