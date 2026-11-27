"""Run every shared tool's tests with the shared venv, one summary line per tool. Tools come from tools.toml.

Run:  C:\\Projects\\.venv\\Scripts\\python.exe C:\\Projects\\_hub\\test_all.py
Use after `uv sync` / `uv add` or a change to a shared tool (rxlkit is used by surfpatch and many jobs).
"""
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = tomllib.loads((ROOT / "tools.toml").read_text(encoding="utf-8-sig"))

failed = []
for t in TOOLS.values():
    repo, tests = t["dir"], t.get("tests", "")
    if not tests or t.get("status") == "retired":
        continue
    d = ROOT / repo
    if not (d / tests).exists():
        print(f"{repo:22} (not installed / no tests found)")
        continue
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", tests],
                       cwd=d, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or ["?"])[-1]
    print(f"{repo:22} {last}")
    if r.returncode:
        failed.append(repo)
print("ALL PASSED" if not failed else f"FAILED: {', '.join(failed)}")
sys.exit(1 if failed else 0)
