# WordCraft adaptive next actions

Run `python3 -m sss suite wordcraft` to inspect the ten action families. This is a separate diagnostic alongside the fixed 675-question reference. Each family starts with 32 to 512 questions. Levels 1 through 4 vary document count, active-window distractors and selection occurrences. A score of at least 90% advances a level. Below 60% moves down. Keep each level and sample size alongside its score. Each assessment requires every question. Use a new private seed for every panel and match seeds across models.

```python
from secrets import token_hex
from sss.suites.wordcraft import SKILLS, panel, assess
levels = dict.fromkeys(SKILLS, 1)
seed = token_hex(32)
cases = panel(seed, levels, count=128)
# Keep references in the grader. Send only prompts and tool definitions.
requests = [(case["id"], case["prompt"]) for case in cases]
# Supply a dict mapping every ID to one predicted action or None.
# result = assess(seed, levels, replies, count=128)
# levels = {skill: row["next_level"] for skill, row in result.items()}
```

The action format contains namespace, function name and typed arguments. Exact matching includes document IDs. The panel never executes model output. Its fixtures use synthetic paths and placeholder IDs. A separate integration check binds known reference actions to real temporary documents.

## Native reference replay

Run `timeout 45 python3 -m sss_integration.wordcraft_replay /path/to/wordcraft-cli` with a trusted native build. The CLI runs headless in a disposable home with read and write roots confined to a temporary folder. On 20 December 2026 the tested Linux CLI with SHA256 `9de256d456daa0e9f2a7213c1028937a2efec1b75a245bda019d923bfb82446b` advertised 19 tools. Thirteen calls exercised all ten action families. The replay checked two documents, selection, bold formatting, undo and redo, document inspection, save, open and text retrieval. Saved DOCX XML contained the expected bold run. Opening the saved path in the same process does not establish cold reopening. No student model score follows from reference replay.
