"""Check that every third-party import used under C:\\Projects resolves in the shared venv.

Run:  C:\\Projects\\.venv\\Scripts\\python.exe C:\\Projects\\_hub\\check_env.py
Skips TBC-runtime modules (clr, System, Trimble, wpf) and each folder's own local modules.
"""
import ast, importlib.util, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = re.compile(r"\\(\.?venv[^\\]*|site-packages|\.git|__pycache__|archive)\\")
TBC_RUNTIME = {"clr", "System", "Trimble", "wpf", "Microsoft",
               "tomli"}  # tomli: only a fallback for Python < 3.11
ALIASES = {"fitz": "pymupdf", "PIL": "pillow", "docx": "python-docx", "sklearn": "scikit-learn"}
STD = set(sys.stdlib_module_names)

local = set()
for p in ROOT.rglob("*"):
    if SKIP.search(str(p)):
        continue
    if p.suffix == ".py" or (p.is_dir() and (p / "__init__.py").exists()):
        local.add(p.stem)

missing = {}
for p in ROOT.rglob("*.py"):
    if SKIP.search(str(p)):
        continue
    try:
        tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        continue  # IronPython 2 syntax (TBC macros)
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            names = [n.module]
        else:
            continue
        for nm in names:
            r = nm.split(".")[0]
            if r in STD or r in TBC_RUNTIME or r in local:
                continue
            if importlib.util.find_spec(r) is None:
                missing.setdefault(r, []).append(str(p.relative_to(ROOT)))

if missing:
    for k, v in sorted(missing.items()):
        print(f"MISSING {k} ({ALIASES.get(k, k)}): {len(v)} file(s), e.g. {v[0]}")
    sys.exit(1)
print("all third-party imports resolve")
