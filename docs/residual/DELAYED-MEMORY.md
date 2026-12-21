# Delayed memory and perturbations

CPU screening for 7, 20 and 77 on the three [round 512 parents](dense512/sources.json). Run tools.residual.delayed_memory and tools.residual.perturb_state as Python modules with the archive root as their argument. Both check checkpoint hashes and model identity. These are inference interventions on single-pass trained models. Loop training remains separate.

[Retrieval rows](fixture-v1/delayed-memory.csv) give correct first characters out of 12 per column below. Every exact answer count was zero. The four cases per seed are reused across distances. Cache bytes per item exclude workspace.

| Mode | 388 tokens | 226 tokens | 64 tokens | Cache bytes |
|---|---:|---:|---:|---:|
| Full | 1 | 2 | 1 | 3932160 |
| Local 64 | 0 | 0 | 0 | 524288 |
| Two passes hidden only | 1 | 2 | 0 | 7864320 |
| Input reinjected | 1 | 2 | 0 | 7864320 |
| Separate input | 1 | 2 | 0 | 7864320 |

The floor prevents a conclusion about preserving useful retrieval. Check cached logits against full evaluation and exclude future answer gradients. Local windows can propagate information across layers.

[State rows](fixture-v1/perturb-state.csv) measure the effect of a 1% perturbation at the source after three blocks. Across 18 cases the median fraction of initial displacement after eight steps was 1.102 for the repeated fourth block, 0.0385 with input-dependent damping toward a clean oracle anchor, and 0.003906 for the half-decay reference. The reference matches the expected geometric trajectory within 0.0002. No first-token winner flipped. This finite probe cannot establish long-run stability or independent recovery without the clean anchor.
