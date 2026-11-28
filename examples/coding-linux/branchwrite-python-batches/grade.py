import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("candidate", Path(sys.argv[1]) / "batches.py")
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)
results = {}
for length in range(21):
    for size in range(1, 9):
        items = list(range(length))
        actual = candidate.batches(items.copy(), size)
        expected = []
        for index, item in enumerate(items):
            if index % size == 0:
                expected.append([])
            expected[-1].append(item)
        results[f"length={length},size={size}"] = actual == expected
for size in [0, -1, -5]:
    try:
        candidate.batches([1], size)
    except ValueError:
        correct = True
    else:
        correct = False
    results[f"invalid-size={size}"] = correct
if len(sys.argv) == 3:
    Path(sys.argv[2]).write_text(json.dumps(results, indent=2) + "\n")
passed, total = sum(results.values()), len(results)
print(f"{passed}/{total}")
sys.exit(passed != total)
