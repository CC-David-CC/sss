# ASCII School learning study

This study uses research-only descendants of fresh initializations. No research checkpoint is an eligible parent in the promotion guard. Preserve the original evaluation IDs, the protected set and all losses across restarts. Blind scoring is reserved for a final frozen selection.

## Initial decision rule

Use matched initialization seeds 4201, 4202 and 4203 across shapes. Keep the original private bank fixed. For every round draw a separate synthetic probe excluded from practice. Match the probe across configurations at a given round. Treat paired maps and retrieval swaps as clusters. Track exact all-turn success, previous wins lost and retained, and per-skill scores separately.

At prespecified doubling points starting at 32 rounds, compare the last quarter of the history against the preceding quarter. Estimate the gain in mean exact accuracy in percentage points for each independent seed, separately for the frozen validation and fresh probe panels. Average within seed before inference. Use the one-sided Student t upper bound over seed differences with alpha 0.05 / (2 j (j+1)) at look j starting at one. This spends at most 0.05 across both panels and repeated looks for one configuration. Bounds are conditional on the fixed bank and approximate normality of independent seed differences. Three seeds can leave wide uncertainty. Add independent replications when inconclusive.

Require both upper bounds below one percentage point at two consecutive looks before flagging a practical plateau. Examine skill-level changes and loss trends before interpreting a flat aggregate. A plateau triggers controlled interventions and confirmation on additional seeds. It cannot establish an architectural limit by itself. Compare interventions at equal exposure and report compute separately. Keep a record of all trials including failures. Hardware restarts, disk limits and elapsed budgets are censored observations.

## Restart preflight

With the default CUDA configuration, identical loaded weights and lesson order produced different weights after two more updates. With deterministic algorithms and a fixed cuBLAS workspace, a separate process reproduced the step-four fingerprint 5fd944bc1073c71f81339b857e4a7066378722399e91d3aceb54d4054a7ae7cf on the original private bank. The test covers the dense profile only.

```sh
export CUBLAS_WORKSPACE_CONFIG=:4096:8
python3 -m sss_integration.ascii_restart private/bank private/restart original
python3 -m sss_integration.ascii_restart private/bank private/restart replay
```
