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
