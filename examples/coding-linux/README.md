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
