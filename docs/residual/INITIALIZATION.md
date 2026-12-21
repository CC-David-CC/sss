# Thirty million parameter initialization screen

Category 26 pilot. Three independent scratch seeds, five ways to initialize just the first 32 gate rows of the first dense block. All 30,482,944 parameters participate in AdamW. Keep the original random rows or replace their directions with an orthogonal basis, sampled centered activations, top principal axes aligned in sign with the random rows, or random rows transformed by the regularized inverse covariance square root. Preserve each original row norm. Ridge is 1% of the largest eigenvalue.

Only the pinned practice bank enters this screen. The first lesson supplies unpadded gate inputs for geometry. Use eight identical ordered lessons per seed and treatment, each containing one instance per skill. Measure teacher-forced token NLL on a separate ninth practice panel after each step. Related instances can share templates. This panel cannot establish independent generalization. Rate 0.00055, gradient clipping at norm 1, FP32 on CPU. Record preclip norms and separate initialization and training wall seconds. Training excludes diagnostic scoring. Initialization excludes common model and optimizer construction. Shared CPU timing is descriptive.

Run from the source root with the bank mounted read-only. Keep new files outside the checkout.

```sh
python -B -m unittest tools.residual.test_start_geometry tools.residual.test_start_review
python -B -m tools.residual.start_geometry "$BANK" > "$OUT/steps.csv" &&
python -BS -m tools.residual.start_review < "$OUT/steps.csv" > "$OUT/pairs.csv"
```

The paired endpoint subtracts random-start NLL within seed. Negative favors the treatment. Require all 120 observations, finite values, unique keys and increasing cumulative training time. A first-step advantage alone cannot establish faster mastery. A fresh accuracy study, stable gradient criterion and dead-unit counts remain open.
