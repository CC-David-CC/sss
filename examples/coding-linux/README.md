# Coding and Linux recovery qualification

Run `bash examples/coding-linux/replay.sh` from a committed S³ checkout on Linux with a user systemd session, BranchWrite, Python 3 and Node.js on PATH. Replay uses temporary workspaces and user units. It needs no GPU, model download, or Cached checkout.

| Skill | Independent check |
|---|---|
| Python batching | 171 cases covering partial batches, empty input and invalid sizes |
| Python closed-interval merging | 1,111 input sequences checking ordering, overlap, shared endpoints and input preservation |
| JavaScript retry delays | 200 combinations of attempt, base delay and cap |
| Linux service recovery | Three failing configurations, three live TCP probes per repair, and repeat deployment with a stable invocation ID |

Each coding directory contains the broken source, a project check, an independent grader and a recorded repair. To evaluate another model, give it the broken source and project check, then run the independent grader against its exported candidate. Keep the grader and recorded fix outside its workspace. For example, use `python3 -B examples/coding-linux/branchwrite-python-intervals/grade.py /path/to/candidate`. A successful saved replay verifies the known repair. Fresh model evaluation requires a separate run and result.

These fixtures and baseline receipts were imported from Cached Inkling revision `5a3099522ff90c4c855eea9a9bb44602742b9c92`.

### Fresh coding attempts

Each coding fixture has a model-facing `task.txt`. Use the same card and source snapshot for each candidate. These cards standardize future attempts; historical model runs have their own recorded prompts and settings.

```bash
suite="$PWD/examples/coding-linux"
task="$suite/branchwrite-python-intervals"
project=$(mktemp -d)
cp "$task"/source/* "$project/"
cat "$task/task.txt"
```

Give the model the printed task and the temporary project as its workspace. After it finishes, grade the candidate from outside that workspace. The Python graders take the candidate directory. The JavaScript grader takes the absolute path to its module.

| Fixture | Independent grading command |
|---|---|
| Python batching | `python3 -B "$suite/branchwrite-python-batches/grade.py" "$project"` |
| Python intervals | `python3 -B "$suite/branchwrite-python-intervals/grade.py" "$project"` |
| JavaScript retry delays | `node "$suite/branchwrite-js-retry/independent.cjs" "$project/retry.js"` |

Append a result-file path to any of the three independent grading commands to save a JSON object mapping each input case to its pass/fail boolean. Use separate files per model run and compare identical case IDs within the same fixture revision. A change from false to true is a gain; true to false is a regression. Ordinary summary output and exit status remain available with either invocation.

Compare two Boolean exports from the same fixture revision with
`python3 examples/coding-linux/compare_cases.py before.json after.json > transitions.json`.
The report lists the case IDs that improved, regressed, stayed correct, or stayed incorrect. Mismatched case sets fail validation.

For the paired Linux timeout runs, compare the graded repair and diagnosis decisions directly from their receipts:

```bash
suite=examples/coding-linux
receipts="$suite/branchwrite-systemd-repair/timeout"
python3 "$suite/compare_cases.py" --recovery-receipts "$receipts/outcome-only.json" "$receipts/journal-card.json"
```

The journal-path run gained the journal diagnosis and retained the correct configuration repair. The comparison checks that both runs used the same case IDs and expected answers. Deployment and TCP probe observations remain in each receipt's context.

### Run a fresh Linux recovery attempt

Use a live BranchWrite-compatible inference endpoint that supports the registered tool grammar. Set `connection` to the absolute path of its BranchWrite connection JSON and supply its credential through your BranchWrite environment. Put the BranchWrite CLI and its Python environment on PATH. Run from the S³ repository root in a Linux user systemd session.

```bash
set -e
fixture=examples/coding-linux/branchwrite-systemd-repair
work=$(mktemp -d)
git archive HEAD "$fixture" | tar -x -C "$work"
cd "$work"
git apply "$fixture/timeout/fixture.patch"
git apply "$fixture/timeout/transfer-1375.patch"
evidence="$work/sss-1375-$(basename "$work")"
bash "$fixture/replay.sh" --live "$connection" "$evidence" >"$work/live.log" 2>&1
```

The 1,375 ms task gives the model a recovery objective. The host provides read access to the journal and worker source, edit access to the configuration, and the project check. After the model finishes, the harness checks the ledger, exports the candidate, deploys it to a temporary service, probes it three times and checks duplicate application. The evidence directory retains the ledger, model result, repaired workspace and exported archive. The harness stops its temporary service on exit. Each candidate needs a fresh evidence directory.

### Model-requested deployment

To test whether the worker can request publication and report the recovered service's greeting, run `bash examples/coding-linux/branchwrite-systemd-repair/batch-limit/run.sh "$connection"` from the S³ checkout with the same live endpoint and user-systemd prerequisites. The model receives an operations guide and can create the deployment request. A host-side publisher validates the request and configuration before activating the service. The worker must probe the recovered service and report its fresh greeting.

The script prints its evidence directory. Inspect `decisions.json` for independent grades of journal observation, configuration repair, deployment request, health probe and final report. For a bounded resume trial, set `BW_FIXTURE_MAX_STEPS` and `BW_FIXTURE_RESUME_STEPS` before launch. If the first budget is exhausted, the harness saves a pre-resume grade before continuing.
