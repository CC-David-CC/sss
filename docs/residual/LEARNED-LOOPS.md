# Learning when to continue

A lookup can return another address or a terminal character. That distinction gives the model a reason to continue. The model predicts its next symbol from its current state. An uppercase symbol means another address, a lowercase one means it believes it has finished. A hard cap limits cost. Reaching that cap while still predicting an address is a timeout.

## Pilot design

- Start the real 30,482,944-parameter dense SSS model from scratch. Compare a single pass, three traversals of all eight blocks and three traversals of the middle four with two entry and two exit blocks run once. Retain the entire graph. Every weight is trainable. No separate planner parameters or externally supplied hop count.
- Train on balanced one-, two- and three-hop requests in tables with six keys, two chains and two distinct terminal values. Hold out entire routing graphs. The 288 training graphs never occur among the 36 fixed or 36 rotating assessment graphs. Each assessment asks all six questions on each table. The rotating panel changes terminal assignments without replacement for up to 30 rounds. It reuses graphs, so rounds are dependent.
- Use the same 3,072 ordered examples each corresponding round across arms, with new selection each round. Run 64 AdamW updates of 48 examples. Warm up linearly for 64 steps to 0.00055 and then hold. Use FP32. Keep scores on the original 675 separate. This single-skill acquisition experiment cannot establish retention of a pretrained curriculum.
- For progress supervision, train the tied alphabet readout before the exit blocks on each successive symbol along the true path. Repeat the terminal target after arrival. Average that cross-entropy over passes and add it to the standard answer and delimiter loss. Forced passes during training keep update counts matched. The single-pass baseline uses answer loss alone. Optional plain recurrent controls isolate the added supervision.
- At inference, remove finished examples before the next pass, then run the exit blocks once. Only the hidden state at the causal prompt boundary determines continuation. The assessment checks both the first character and the end delimiter. No targets, step counts or oracle states feed the stop rule. An oracle path length is a reference for this task, not a universal lower bound on computation.
- Measure exact answers under forced one, forced maximum and learned execution on the same weights. Count on-time stops, early stops, late stops, timeouts and **joint** success, meaning a correct whole answer and a timely voluntary stop. Compare with fixed-pass behavior and a separately trained single-pass baseline. A constant exit time can get 72/216 timely stops on this balanced panel. Report per-depth outcomes to detect shortcuts. More passes alone cannot demonstrate learned iteration.
- Exploratory first screen with seed 4201. Inspect four rounds before expanding. Any extension or design change is exploratory. A successful one-seed screen needs paired replication and harder transfer checks. Score changes cannot establish a learning ceiling.

[Task and oracle](../../sss/suites/ascii_school/pointer_steps.py) · [State readout and execution](../../sss_integration/ascii_pointer_steps.py) · [SSS runner](../../sss_integration/ascii_pointer_train.py) · [Frozen replay](LOOP-SCOPE.md)

Run inside a reserved allocation with no other device computation. Supply a dedicated private tmpfs directory and the Unix expiry of that allocation. Keep the exact revision on resume. The last verified head selects one of two alternating restart slots. A changed objective requires a distinct run. Archive the sealed slot and records before releasing temporary storage.

```sh
P=$(mktemp -d /dev/shm/sss-learning.XXXXXX)
CUBLAS_WORKSPACE_CONFIG=:4096:8 python -m sss_integration.ascii_pointer_train "$BANK" "$P" \
  --seeds 4201 --arms full3 inner3 base --until 4 \
  --revision f5b159de32f4aefc1580627081a10abdd6f416ca --reserved-until "$EXPIRY"
```
