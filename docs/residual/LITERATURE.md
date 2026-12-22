# Literature coverage for the 30.48M ASCII School study

This is a working coverage log, not a claim that a method has transferred to
ASCII School. The development observations below select hypotheses; final
comparisons need independent practice and evaluation examples, matched seeds,
parents and budgets, and separate blind qualification.

| Question | Primary result and scope | Relevance and next discriminating check |
|---|---|---|
| Delayed generalization | [Power et al., *Grokking*](https://arxiv.org/abs/2201.02177) observed late generalization after overfitting on small algorithmic datasets. | Continue the predeclared longer control and plot train loss and fresh exact answers against both tokens and time. Delayed improvement here would not alone establish the same mechanism. |
| Retention | [Rolnick et al., *Experience Replay for Continual Learning*](https://proceedings.neurips.cc/paper/2019/hash/fa7cdfad1a5aaf8370ebeda47a1ff1c3-Abstract.html) used replay with off-policy learning and behavioral cloning in reinforcement learning. | Test training-only replay against the existing balanced curriculum at matched updates and skill exposure, charging replay selection and evaluation time. Measure same-item losses and recovery as well as fresh answers. This is an adaptation, not a direct replication of CLEAR. |
| Key-value binding | [Olsson et al., *In-context Learning and Induction Heads*](https://transformer-circuits.pub/2022/in-context-learning-and-induction-head) studied attention heads that match a prefix and copy a following token. | The [same-table intervention](LOOKUP.md) found weak query-conditioned binding at earlier checkpoints. Compare key changes, row permutations and single-character versus longer values on independent development tables; measure routing and copying separately. An induction-head result elsewhere does not establish a circuit in this model. |
| Format and training diversity | [Zhou et al., *What Algorithms Can Transformers Learn?*](https://proceedings.iclr.cc/paper_files/paper/2024/file/45ed1a72597594c097152ef9cc187762-Paper-Conference.pdf) studied length generalization on algorithmic tasks and found that both task formatting and training diversity can matter. | The [3072 exposure audit](dense3072/README.md#lookup-practice-and-query-sensitivity) shows repeated use of a small lookup pool. Compare distinct training instances with the existing pool at matched skill exposure, tokens and updates; test other skills and use independently generated evaluations. Do not assume a result about length generalization transfers to fixed-length ASCII lookup. |
| Tool calls | [Schick et al., *Toolformer*](https://proceedings.neurips.cc/paper_files/paper/2023/file/d842425e4bf79ba039352da0f658a906-Paper-Conference.pdf) trained tool calls using generated and filtered API examples; its authors identify limitations around chaining calls. | The [tool reliability analysis](dense2560/README.md) found abrupt, often synchronized zero-score episodes and recovery. First localize the error and contrast independently generated paired-call practice with a matched control; do not infer that a text-only benchmark demonstrates real tool execution. Include generation and verification costs. |

## Comparison contract

The outcome is fresh whole answers retained per unit of elapsed work, with
frozen, familiar and fresh panels reported separately. The exact retention
denominator and the timing boundary must be fixed before a new contrast; include
startup, selection, generation, verification, training, evaluation, checkpointing
and recovery where measured. Record missing costs as missing, not zero. Match at
least three independent seeds, starting checkpoints, practice budgets and
evaluation panels. Report seed-level effects and uncertainty without treating
repeated rounds as independent seeds. Keep evaluation and blind material out of
practice and preserve all existing promotion gates.

The current literature search is incomplete. Check stronger and conflicting
primary results before selecting the next training treatment, and record negative
controls and the distinction between equal-token and equal-wall-time comparisons.
