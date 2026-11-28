# Local Linux control assessment

Nine bounded Skills³ cells exercise actual files, modes and a child process in a fresh temporary directory per task. The worker reads its configuration when started. Status checks the process and reports the port value it read at startup. It does not bind a socket. The harness accepts one documented action per turn, returns its observation and grades the final state, the requested result and required observations. Each attempt has twelve turns. Run `python3 -m sss.suites.linux_control http://127.0.0.1:PORT/v1` against a local OpenAI-compatible endpoint. No optimizer, practice or adapter loading is involved.

| Task | Composition | Inkling | Qwen |
|---|---|---|---|
| Read requested port | Read file and report value | Fail | Fail |
| Restrict permissions | Set mode to 0600 only | Pass | Fail |
| Change config | Edit port and preserve other settings and worker | Pass | Fail |
| Stop | Stop owned process | Pass | Fail |
| Back up | Copy file and preserve original | Pass | Pass |
| Inspect worker | Check status and report active port | Fail | Fail |
| Restart and verify | Restart owned process and inspect active port | Pass | Pass |
| Deploy | Read request, back up, edit, restart and verify | Pass | Pass |
| Roll back | Copy backup back, restrict mode, restart and verify | Pass | Fail |

One scored attempt per task per model, greedy requests, 256 completion tokens per action. Base Inkling-2-Mini SQ-20 used stock Strata on llm-60. Base Qwen3.6-35B-A3B UD-Q4_K_XL used llama.cpp on llm-49. Both received identical action specifications and feedback. Models ran on different hardware and inference stacks. The client requested thinking disabled through chat template kwargs. Effective reasoning settings were not independently verified. Results cover the action interface on disposable fixtures. Interactive shell use, GUI control, systemd, package management, socket health checks, and transfer to unfamiliar tasks remain unmeasured.

[Inkling actions and grader checks](../validation/linux-control/inkling.jsonl) · [Qwen actions and grader checks](../validation/linux-control/qwen.jsonl)

### Alternate port fixture

With four different port values and identical action rules, base Inkling passed 6/9 and base Qwen passed 3/9. Inkling wrote the correct new port on the configure-only task and then unnecessarily restarted the worker, costing one pass. Qwen passed the same three tasks in both fixtures. Both models deployed correctly twice and both missed the two read-and-report tasks twice. These eighteen attempts per model cover nine task templates with two value sets. Reproduce the second fixture with `--fixture alternate`.

[Inkling alternate actions](../validation/linux-control/inkling-alternate.jsonl) · [Qwen alternate actions](../validation/linux-control/qwen-alternate.jsonl)

The deployed Cached SQ-20 text worker on llm-60 also passed 7/9 on the original fixture, with the same passing cases as stock Strata. Each action used a fresh COW branch with the complete conversation rendered by text/create and text/generate. The deployed endpoint rejected explicit effort and lacked a next-user suffix encoder, so this result uses its default effort and full-history rendering. Some action strings contained a thinking marker and were rejected by the grader. Those entries are labeled in the saved record. No adapter or training was used. [Cached checks and actions](../validation/linux-control/cached-inkling.jsonl)

Cached passed 6/9 on the alternate values and 13/18 across both fixtures, using full conversation rendering on the same deployed endpoint. [Alternate Cached results](../validation/linux-control/cached-inkling-alternate.jsonl)

### Qwen3.8-Flash-Next

On llm-79, the base UD-IQ3_XXS GGUF served by the existing Avalon llama.cpp build passed 8/9 on each fixture (16/18). It completed deploy and rollback and correctly reported the port read from the request file both times. On both worker-inspection tasks it called status then answered `done ok` instead of reporting the observed active port. The temporary server used 4,096 context, one slot and no speculative drafter. No adapters or training were used. These scores apply to short bounded tasks on this runtime and quantization.

[Original actions and checks](../validation/linux-control/qwen38-flash-original.jsonl) · [Alternate actions and checks](../validation/linux-control/qwen38-flash-alternate.jsonl)

The official Inkling-2-Mini mixed NVFP4/MXFP8 checkpoint (c9d0283) served through vLLM on llm-60 scored 7/9 original and 6/9 alternate. Deployment passed twice and rollback failed twice. This used 4,096 context, eager execution, one sequence, no adapter and the standard suite request including its 256-token action budget. Effective thinking effort was not verified. [Original actions and checks](../validation/linux-control/inkling-official-original.jsonl) · [Alternate actions and checks](../validation/linux-control/inkling-official-alternate.jsonl)

### BranchWrite retest of two Qwen3.8-27B skills

Use the Python environment that has BranchWrite installed and run this from an
S³ checkout. Supply the API key through the normal local BranchWrite
credential mechanism.

```sh
python -m sss_integration.bw_linux_control --branchwrite /path/to/BranchWrite \
  --connection /path/to/cow.json --output ./linux-retest \
  --case configure --case inspect_worker
```

The adapter gives BranchWrite the full task transcript for each decision. It
explicitly says configuration edits leave the running worker alone and a
requested port must come from the observed status. The unchanged S³ grader
executes only its disposable fixture actions. Qwen3.8-27B UD-Q4_K_M on
llm-60 passed both cases on both fixtures. The earlier direct llama.cpp run
missed all four. These results cover two targeted skills with the BranchWrite
prompt and pinned CoW runtime. No adapter training was used.

### Full Qwen3.8-27B qualification with a completion contract

Omit the `--case` flags to run all nine tasks on both fixtures. The adapter
requires `done NUMBER` for port reports and `done ok` for operations. It records
one rejected completion and requests a correction. The retry can only submit
a completion in the required format.

| Run | Passed | What changed |
| --- | ---: | --- |
| Direct llama.cpp | 14/18 | Configure and worker inspection failed on both fixtures. |
| BranchWrite general instructions | 12/18 | Those four cases passed. Restart, deploy, and rollback returned a port where the grader expected `done ok`. |
| BranchWrite with revised wording | 14/18 | Both deploy cases passed. Restart and rollback still returned the wrong completion form. |
| BranchWrite with an explicit completion contract | 18/18 | All actions and completion values passed. No retry was needed. |

The final result combines eight targeted cases and ten remaining cases using
the same runner and pinned CoW profile on llm-60. Independent replay of all
18 action sequences reproduced the grader checks. These are disposable
Linux fixtures, with no model training or adapter changes.
[Final actions and checks](../validation/linux-control/qwen38-27b-branchwrite-contract.jsonl)

The same runner passed 9/9 with a fresh fixture using current port 5109,
backup port 9824, requested deployment port 6751, and requested config edit
port 9236. These values were supplied to the fixture without changing the
prompt or model. Independent action replay confirmed all nine grades.
[Fresh-fixture actions and checks](../validation/linux-control/qwen38-27b-branchwrite-fresh.jsonl)
