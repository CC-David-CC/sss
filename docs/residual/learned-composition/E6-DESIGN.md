# E6 · How much of the work depends on reader size?

[Study index](README.md) · [Reader controls](E2-READERS/README.md) · [Exposure checks](../../../sss/suites/ascii_school/learned/sizes.py) · [Plan generator](../../../tools/residual/learned/size_plan.py)

The current evidence is from the 30,451,712-parameter packet reader. The three independently trained controllers all requested A first on the withheld BA program. Their first decision happens **before** receiving a reader output. Increasing the capacity of a reader under an unchanged, already trained controller cannot change that decision. A better reader could still affect what the controller learns during training, whether a chosen read works and what happens on later steps.

## Fixed comparison

Start a new full-weight reader at each width using seeds 7612, 7613 and 7614. Keep eight blocks, 64 coordinates per head, the shared 32-symbol embedding and classifier, four supervised stages, 24 records, 99 input symbols and a separate stop decision. Use the same bank and draw order. Every reader update presents eight requests. Use the original SSS FP32 AdamW path, learning rate 0.0003, moments 0.9 and 0.95, epsilon 1e−8, decay 0.01, gradient clipping at 1, and the original route and two-location objectives. The separate 24,648-parameter controller keeps its own optimizer, initialization, lessons and budget.

| Profile | Width | FFN | Heads | Reader parameters | FP32 weights and two moments, bytes | With gradients, bytes |
|---|---:|---:|---:|---:|---:|---:|
| Small | 192 | 384 | 3 | 2,965,248 | 35,582,976 | 47,443,968 |
| Reference | 512 | 1,792 | 8 | 30,451,712 | 365,420,544 | 487,227,392 |
| Large | 896 | 3,456 | 14 | 100,083,200 | 1,200,998,400 | 1,601,331,200 |

These are arithmetic payload sizes. Checkpoint structure, saved RNG, activations, gradients in flight, temporary kernels, diagnostics, host staging and archive copies need additional space. For hidden width d and FFN width f the count is 8 × (4d² + 3df + 2d) + 68d. The FFN expansion ratio and number of heads change with width. The test compares three designs at equal exposure. It cannot isolate parameter count as a cause.

| Reader history | Value | Field selection | Composition | Use |
|---|---:|---:|---:|---|
| Field practice | 12,288 | 36,864 | 0 | Frozen reader, supplied callers, learned controllers, channel and depth comparisons |
| Staged | 12,288 | 12,288 | 24,576 | Native one-request controls at 36,864 and 49,152 |
| Direct | 0 | 0 | 49,152 | Native controls at the same two endpoints |

One seed at one size costs 147,456 reader updates if all three histories are separate. The first 24,576 updates coincide for staged and field practice. When both exact prefixes share implementation, execution conditions and checkpoint state, forking one sealed save reduces that cost to 122,880 updates or 983,040 example presentations. Keep the inherited moments, cursor and RNG. The direct and staged composition order agrees for the first 24,576 composition updates, but their initial states differ. Those updates cannot be shared. No continuation beyond 49,152 belongs in this comparison.

The development panels are fixed. The confirmation panel stays sealed across sizes and hypotheses until the candidates are locked. For each size, compare primitive accuracy, the supplied-loop ceiling on these panels, the learned caller's gap to that reference, first failure and path retention at lengths 2, 3, 4 and 8. Separate a failure of a primitive read from a wrong operation. Report each seed and panel with its own controls, costs and unchanged-reader proof.

## Reproduce the input audit

From the SSS root in an isolated checkout, with standard-library Python on an approved CPU allocation, run

```bash
python3 -BS -m unittest sss_tests.test_learned_sizes
python3 -BS -m tools.residual.learned.size_plan
```

This emits a plan and matches the regenerated streams against 15 historical order digests. It does not load a checkpoint, allocate a device, train a model, or schedule a run. The [parent register](parents.json) separates the historical field readers from direct and staged training. They ran on different PyTorch builds and used different recomputation paths. Treat them as external references unless matching execution and deterministic replay are established. If those conditions differ, give the new matched 30M cohort its own identity.

## Allocation and pilot gates

No matching small or large field reader was identified in the study sources. The smaller DNPA pilots used a different task. A historical checkpoint must pass its own identity and replay checks. Never resize an existing parent. The original reader constructor has a 30,482,944-parameter guard. Leave it in place for the original study. A separate approved experimental construction and equivalence check is required for the large profile.

Only after the reference pipeline is exercised, measure a short disposable training pilot per architecture on the intended hardware. Check deterministic restart, step time on all three tasks, peak memory including evaluation, saved bytes and concurrent staging. A matched pilot can supply a training-only estimate. Account separately for initialization, probes, transfers, restart checks, policy training, online calls and retries. Require verified ownership and enough space beyond the current host reserve. Until then, duration, total peak memory and size ranking remain unknown.
