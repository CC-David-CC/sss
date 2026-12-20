# ASCII School expansion to 100 skills

Keep the original 21-skill, 675-question benchmark frozen. The new [79-skill panel](benchmarks/subjects64.csv) adds letters, word operations, arithmetic, units, logic, changes of state, program tracing and shapes. WordCraft remains a separate system test.

## Before new practice

The three balanced round-64 students answered **66, 72 and 106 of 2,528** validation questions exactly. No expansion examples went into those checkpoints. These are canonical greedy exact matches, including the answer terminator. The original 675 questions are excluded from these counts.

A simple control got **386 of 2,528**. It knows the skill ID and repeats that skill's most common practice answer. The students saw neither these practice answers nor a skill ID. This control illustrates answer imbalance. It is not an equal-information competitor. For example, seed 4203 scored 27/32 on strictly increasing sequences, but the constant control also scored 27/32. Equal totals do not establish identical answers or a learned comparison rule. Test balanced positive and negative cases and paired input changes before crediting advanced reasoning.

## Reproduce the experiment

Use a private directory and an unused bank name. A new seed generates different questions. Store the seed and manifest with the bank. Do not add them or any question text to public results.

```sh
umask 077
python3 -m sss.suites.ascii_school.subjects private/subject-bank
CUBLAS_WORKSPACE_CONFIG=:4096:8 python3 -m sss_integration.subject_transfer private/subject-bank path/to/checkpoint.pt
```

Use `constant_control(Path("private/subject-bank"))` in the subjects module to repeat the skill-aware control. Ties use the first answer encountered. The validation file SHA-256 for this study is `cb7c18855fa549a6833d3f7e6cb5159de9b6495fab0a73a67b9ce4bc66626751`.

Each skill gets 128 practice cases, 32 validation cases and 32 sealed blind cases. The generator assigns a shared scenario to related skills within one split and never puts that scenario in another split within its family. Individual words, arithmetic operands and answers recur. Repeated contexts are correlated, so use whole scenarios for uncertainty estimates. The generator uses deterministic formulas and the tests check split disjointness, arithmetic identities, transcript encoding and coverage. These checks do not independently establish every label. Validation scoring opens only validation and the manifest. The three additional SSS trees retain the original per-tree limits and cannot promote a candidate.
