"""Exercise the runnable sample and edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sample = json.loads((ROOT / "sample.json").read_text(encoding="utf-8"))


def invoke(*args, success=True):
    command = [sys.executable, "app.py", *args]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30)
    if success:
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)
    assert result.returncode == 2 and result.stderr.startswith("Invalid input:"), result


report = invoke("sample.json")

from app import sample_trees

assert report["blocks"]["Alder"]["eligible_count"] == 3
assert report["blocks"]["Alder"]["recently_inspected"] == ["AL-02"]
assert len(set(report["blocks"]["Alder"]["selected"])) == 2
assert report["blocks"]["Birch"]["selected"] == ["BI-01"] and report["blocks"]["Birch"]["shortfall"] == 1
assert report["blocks"]["Cedar"]["selected"] == [] and report["unplanned_blocks"] == ["Dogwood"]
assert report == sample_trees({**sample, "trees": sample["trees"][::-1]})
with TemporaryDirectory() as directory:
    path = Path(directory) / "bad.json"
    bad = {**sample, "trees": [{"id": "AL-01", "block": "Alder", "inspected": ["2026-12-05"]}]}
    path.write_text(json.dumps(bad), encoding="utf-8")
    invoke(str(path), success=False)

print("Sample and edge cases passed.")
