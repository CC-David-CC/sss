# SSS mixture-of-experts capacity plan

[Reproducible tensor counts](moe-budget.csv) · [Counter](../../tools/residual/moe_budget.py) · [Earlier pilot](../ASCII-SCHOOL-RESULTS.md)

The six existing MoE definitions include the 2.90B baseline. The top-8 and top-14 pairs at matching shape isolate a routing change without changing the total parameter count. Keep training examples, masks, precision, schedule and seeds paired. Compare useful learning per wall minute, routing balance, padding overhead and fresh accuracy alongside retention.

| Profile | Layers | Width | Experts used / available | Total B | Active B per token | Checkpoint GB |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 12 | 1024 | 8 / 16 | 2.901 | 1.466 | 34.81 |
| baseline14 | 12 | 1024 | 14 / 16 | 2.901 | 2.542 | 34.81 |
| wide | 8 | 1280 | 8 / 16 | 2.423 | 1.227 | 29.07 |
| wide14 | 8 | 1280 | 14 / 16 | 2.423 | 2.124 | 29.07 |
| thin14 | 8 | 1024 | 14 / 16 | 1.934 | 1.695 | 23.21 |
| large | 12 | 1280 | 8 / 16 | 3.634 | 1.841 | 43.61 |

Run `python -B -m tools.residual.moe_budget` on CPU. It creates PyTorch metadata tensors and reconciles the actual parameter count against the shared layers plus three expert projections. Active parameters count the tied embedding and head once and include the full router. The active count excludes padding and repeated processing. Each expert has width 4864.

Storage is a decimal estimate for model tensors including the rotary buffer and two FP32 AdamW moments. The training tensor estimate adds FP32 gradients and excludes the rotary buffer. Both omit scalar counters, serialization overhead, activations, temporary workspaces, CUDA allocations and archive duplication. Neither predicts peak VRAM. Verify actual headroom before each run. The largest profile needs about 87.2 GB just for two simultaneous checkpoint payloads. Preserve a verified remote predecessor before reusing local space. These are planning figures and contain no new quality or throughput measurements.

## Two-generation disk screen

The December 21 preflight recorded 65,588,568,064 free bytes on fast storage, 13,237,542,912 on scratch and 15,886,508,032 on root. The [placement screen](../../tools/residual/moe_storage.py) reserves 6 GiB per filesystem per the checkpoint writer and adds a planning allowance of 64 MiB per serialized shard. It keeps Adam on fast storage. The existing locations stay fixed between generations. The hypothetical alternative allows either weight shard to move between generations.

| Profile | Fixed locations | Hypothetical flexible locations |
|---|---|---|
| baseline, baseline14 | No fit | 0.805 GiB margin |
| wide, wide14 | 0.561 GiB margin | 4.221 GiB margin |
| thin14 | 6.328 GiB margin | 6.328 GiB margin |
| large | No fit | No fit |

Margin is the smallest surplus on any of the three filesystems after both generations and reserves. These optimistic figures omit logs, unrelated writes, archive staging and runtime safeguards. They are insufficient for launch approval. The dense job has its own larger storage guard. No live storage layout or threshold was changed. For the baseline, prioritize a verified remote predecessor and test restore before relying on local space for just one generation.

Run `python -BS -m tools.residual.moe_storage 65588568064 13237542912 15886508032` and `python -BS -m unittest tools.residual.test_moe_storage`. F, S and R mean fast, scratch and root, ordered net0, net1, Adam for each generation.

## Separate read and write placement

The research runner accepts `--resume-shards NET0 NET1 ADAM` on a committed MoE run. Each argument is a directory containing that previous shard with its original name. Keep the original round manifest and head in the run directory. The reader checks each file against the digest in that manifest and validates model identity, optimizer coverage, round and research metadata. Subsequent saves still use the run, scratch and moments directories respectively. Omitting the new option preserves default paths. No files move automatically.

A small CPU MoE fixture saved an AdamW step, copied three shards to separate read-only files, reloaded the network and optimizer and matched the uninterrupted model identity after another update. It also rejected a missing or damaged first shard. Reproduce with `python -B -m unittest sss_integration.test_ascii_shards tools.residual.test_moe_storage`. This tests the checkpoint reader. No full-size GPU resume was performed here.

With observed free bytes 66853265408, 13237542912 and 15885217792 on fast, scratch and root, respectively, a 2.90B previous generation staged as SRF and its successor written FFF leave 8,570,539,776, 7,369,264,896 and 10,016,419,840 bytes free, including the 6 GiB reserves. The tightest surplus is 0.863 GiB. This excludes any additional local originals during staging. Only use a verified independent archive for staging and check actual free space before starting. The largest profile still lacks a two-generation fit.
