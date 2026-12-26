# Checking a round-32 copy

Both lookup and session-lesson scoring default to round 16, step 1,024.
For a round-32 continuation, keep the complete history in
`$RUNS/$seed/t3k$k`. Set COPY to a new private location distinct from
the round-16 copies. With the worker stopped at round 32, independently
copy slot0.pt and slot0.sha256. Check both against the archived manifest
before scoring. The pin command verifies the selection digests across 32
rounds and records the training candidate and copied checkpoint digest.
Both adapters require an explicit round, 2,048 steps, the pinned seed,
credit length, model identity and checkpoint. Keep outputs separate.

```sh
dir="$COPY/$seed-$k"
mkdir -m700 -p "$COPY"
mkdir -m700 "$dir"
cp --reflink=never "$RUNS/$seed/t3k$k/slot0.pt" "$RUNS/$seed/t3k$k/slot0.sha256" "$dir/"
(cd "$dir" && sha256sum -c slot0.sha256 && chmod 400 slot0.pt slot0.sha256)
python -BS -m tools.residual.t3_endpoint "$RUNS" "$dir" --seed "$seed" --k "$k"
python -B -m sss_integration.ascii_t3_lookup "$dir/slot0.pt" "$OUT/t3-r32-$seed-$k.json" --seed "$seed" --k "$k" --round 32 --split heldout --device cuda
```

Once all three seeds for a treatment have been sealed, use the same
[session development panels](../../session-lessons/README.md) on CPU.

```sh
python -B -m sss_integration.session_lessons_t3 "$COPY" --round 32 --k "$k"
python -B -m sss_integration.session_lessons_t3 "$COPY" --round 32 --k "$k" --choice
```

The auxiliary verdict probe uses forced A/B scores. Keep those separate
from the complete-plan results. Reusing a panel measures change on those
cases. It adds no independent observations.
