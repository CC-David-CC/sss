# Find a 30M comparison and check its evidence

[Packet evidence](DNPA-EVIDENCE.md) · [Search](../../tools/residual/search_30m.py) · [Branch audit](../../sss/adapters/branch_trajectory.py) · [Regression tests](../../sss_tests/test_branch_trajectory.py)

Run these commands locally from the checkout. The search prints each matching report, generator and test path. All terms must match. A protocol link describes a planned comparison. A measurement link points to recorded outcomes, including failed controls and development pilots.

```sh
python -BS -m tools.residual.search_30m packet withdrawal
python -BS -m tools.residual.search_30m reader --kind protocol
python -BS -m tools.residual.search_30m --kind measurements
python -BS -m unittest sss_tests.test_branch_trajectory
```

| Question | First comparison | What to inspect next |
| --- | --- | --- |
| Can it use the right record? | [Four vs 24 records](structured-teaching/calibration/README.md) | [Forced right and wrong reads](structured-teaching/locator/README.md) |
| Did practice generalize? | [Carry or reset optimizer history](structured-teaching/full-tuning/README.md) | [Longer training protocol](structured-teaching/full-tuning/POST-FIT.md) |
| Does it retain what explanations taught? | [Sequence and packet schedules](structured-teaching/dialogue/README.md) | [Retention curves](structured-teaching/dialogue/retention.svg) |
| Does a reader transfer? | [Requested side vs display order](reader-transfer/README.md) | [New symbols](reader-transfer/INTERFACE.md) and [frozen routing protocol](reader-transfer/ROUTING.md) |
| Does another pass of credit help? | [K2 vs K3](t3-r32/README.md) | [Session lessons](../session-lessons/README.md) |

These studies use different tasks, vocabularies and panels. Compare methods within matched cells. Keep the frozen Level 0 checks separate. The index covers selected controlled studies and can grow independently of the benchmark.

## Audit a proposed branch choice

The optional CPU adapter accepts `workflows.branch.v1` receipts for one task. Each numbered event carries a parent, any explicitly imported dependencies, a model number, access class, lifecycle state, elapsed seconds when known, reserved output and settled usage when available. The common starting context has ID zero. A bounded goal is a chain. The schema excludes prompts, answers, file paths and native conversation handles. Keep original logs and verdicts private.

Supply independent verifier outcomes keyed by integer event ID for this exact trace. For example, if tests accept candidates 4 and 5 and reject candidate 6, call `audit(trace, {4: True, 5: True, 6: False})`. A completed response alone carries no correctness label. Do not score a missing receipt, cancellation or worker failure as a model mistake. Use the same acceptance tests for all candidates.

The synthetic test has two paths that share a 10 CC computation. One candidate imports both paths at costs of 5 and 6 CC and adds 1 CC. Its total is 22 CC. The independent alternative costs 23 CC. The verifier rejects another candidate costing 1 CC. Increase the imported cost by 2 CC and the correct selection switches. Remove verification and the scorer abstains. Ties return all cheapest verified IDs. The cost of the whole search includes paid failed attempts. A candidate's path cost counts each of its dependencies once and excludes the common base.

This checks accounting and labels. It does not measure model proficiency, establish a cache speedup or authorize training on evaluation records. Keep failed alternatives available for analysis. For practice, generate fresh synthetic tasks with independent checks and hold out entire task families for evaluation.
