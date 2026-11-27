"""Bring this workspace in line with the hub: clone/update the tools in tools.toml, build skills, rebuild the venv.

Run (from the hub root, with Python 3.13; the shared venv may not exist yet on a new PC):
    python _hub\\sync.py            clone missing tools, move each to its tools.toml ref, uv sync, run tests
    python _hub\\sync.py --status   only report where each tool is; change nothing
    python _hub\\sync.py --pin      maintainer: write each tool's current (pushed) commit into tools.toml

Modes (tools.local.toml, gitignored, optional):
    mode = "stable"   default. Tools are checked out at the ref in tools.toml. A tool folder with uncommitted
                      changes, or on a branch (someone is working in it), is never touched - only reported.
    mode = "dev"      maintainer. Only missing tools are cloned; existing folders are left exactly as they are.

Nothing is ever deleted. Retired tools stop being updated; their folders stay until you remove them yourself.
Standard library only.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools.toml"
LOCAL = ROOT / "tools.local.toml"
SITE_TOML = ROOT / "site.toml"
TBC_HELP_SRC = Path(r"C:\Program Files\Trimble\Trimble Business Center Help\iv\Help")


def _cloudcompare_share():
    env = os.environ.get("SURVEY_HUB_SHARE")
    if env:
        return Path(env)
    if SITE_TOML.is_file():
        data = tomllib.loads(SITE_TOML.read_text(encoding="utf-8-sig"))
        if data.get("cloudcompare_share"):
            return Path(data["cloudcompare_share"])
    return None


def get_cloudcompare(status_only):
    dst = ROOT / "cloudcompare"
    if dst.exists():
        return None
    share = _cloudcompare_share()
    if share is None:
        return "cloudcompare: not installed (optional - see SETUP.md)"
    src = share / "cloudcompare"
    if not src.exists():
        return f"cloudcompare: missing, and {src} not reachable - see SETUP.md"
    if status_only:
        return f"cloudcompare: missing (sync would copy it from {src})"
    print(f"cloudcompare: copying from {src} (~370 MB) ...")
    shutil.copytree(src, dst)
    return "cloudcompare: copied"


def git(d, *args, check=True):
    r = subprocess.run(["git", "-C", str(d), *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)} in {d.name}: {r.stderr.strip()}")
    return r.stdout.strip()


def state(d):
    """(branch or '' if detached, dirty?, short HEAD)"""
    return (git(d, "branch", "--show-current"),
            bool(git(d, "status", "--porcelain")),
            git(d, "rev-parse", "--short", "HEAD"))


def same_commit(d, ref):
    r = subprocess.run(["git", "-C", str(d), "rev-parse", "--verify", "--quiet", ref + "^{commit}"],
                       capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == git(d, "rev-parse", "HEAD")


def sync_tool(name, t, mode, status_only):
    d = ROOT / t["dir"]
    st, repo, ref = t.get("status", "active"), t.get("repo", ""), t.get("ref", "")
    tag = f"{t['dir']:22}"
    if st == "retired":
        return f"{tag} retired" + (" (your copy is left in place)" if d.exists() else "")
    note = f"  [DEPRECATED, use {t['replaced_by']}]" if st == "deprecated" and t.get("replaced_by") else ""
    if not d.exists():
        if not repo:
            return f"{tag} MISSING - not on GitHub yet; ask the maintainer for a copy"
        if status_only:
            return f"{tag} missing (sync would clone it)"
        subprocess.run(["git", "clone", "-q", repo, str(d)], check=True)
        if mode == "stable" and ref:
            git(d, "checkout", "-q", "--detach", ref)
        return f"{tag} cloned @ {state(d)[2]}{note}"
    if not (d / ".git").exists():
        return f"{tag} present (not a git repo){note}"
    branch, dirty, head = state(d)
    where = f"{branch or 'detached'} @ {head}" + (" +uncommitted changes" if dirty else "")
    if status_only or mode == "dev":
        pinned = "" if not ref else (" = ref" if same_commit(d, ref) else f" (ref {ref})")
        return f"{tag} {where}{pinned}{note}"
    if dirty or branch:
        return f"{tag} {where} - left alone (work in progress); ref is {ref}{note}"
    if repo:
        git(d, "fetch", "-q", "--tags", "origin", check=False)
    if ref and not same_commit(d, ref):
        git(d, "checkout", "-q", "--detach", ref)
        return f"{tag} updated {head} -> {state(d)[2]}{note}"
    return f"{tag} up to date @ {head}{note}"


def pin(tools):
    text = MANIFEST.read_text(encoding="utf-8-sig")
    problems = []
    for name, t in tools.items():
        d = ROOT / t["dir"]
        if t.get("status") == "retired" or not (d / ".git").exists():
            continue
        branch, dirty, head = state(d)
        if dirty:
            problems.append(f"{t['dir']}: uncommitted changes")
            continue
        if t.get("repo") and not git(d, "branch", "-r", "--contains", "HEAD", check=False):
            problems.append(f"{t['dir']}: {head} is not pushed")
            continue
        sect = re.compile(rf"(\[{re.escape(name)}\][^\[]*?\nref = \")[^\"]*(\")", re.S)
        text, n = sect.subn(rf"\g<1>{head}\g<2>", text)
        print(f"{t['dir']:22} ref = {head}" + ("" if n else "  (section not found!)"))
    if problems:
        print("NOT PINNED (fix first):\n  " + "\n  ".join(problems))
        return 1
    MANIFEST.write_text(text, encoding="utf-8")
    print("tools.toml updated - commit it, then merge to the stable branch to release.")
    return 0


def ensure_venv():
    """Create .venv with the Python running this script (python -m venv), before uv sync fills it.

    uv's own venv launcher (.venv\\Scripts\\python.exe) is unsigned and Defender ASR blocks it on some PCs.
    `python -m venv` with the official python.org Python uses its PSF-signed launcher instead; uv sync keeps an
    existing venv's launcher."""
    cfg = ROOT / ".venv" / "pyvenv.cfg"
    if cfg.exists():
        return
    if sys.version_info[:2] != (3, 13):
        print(f"run this with Python 3.13 (this is {sys.version.split()[0]}) - see SETUP.md")
        sys.exit(1)
    print(f"creating .venv with {sys.executable} ...")
    subprocess.run([sys.executable, "-m", "venv", str(ROOT / ".venv")], check=True)


def build_skills():
    """Skills whose content is built from vendor material on this PC (never committed)."""
    tbc = ROOT / ".agents" / "skills" / "tbc-help"
    if (tbc / "references" / "INDEX.tsv").exists():
        return "tbc-help skill: ready"
    if not TBC_HELP_SRC.exists():
        return "tbc-help skill: TBC Help not installed here - skipped"
    subprocess.run(["powershell", "-NoProfile", "-File", str(tbc / "scripts" / "build_tbc_help.ps1")], check=True)
    return "tbc-help skill: built from this PC's TBC Help"


def main():
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--status", action="store_true", help="report only, change nothing")
    ap.add_argument("--pin", action="store_true", help="write current pushed commits into tools.toml")
    ap.add_argument("--no-tests", action="store_true")
    a = ap.parse_args()

    tools = tomllib.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    local = tomllib.loads(LOCAL.read_text(encoding="utf-8-sig")) if LOCAL.exists() else {}
    mode = local.get("mode", "stable")
    if a.pin:
        return pin(tools)

    print(f"mode: {mode}\n")
    for name, t in tools.items():
        try:
            print(sync_tool(name, t, mode, a.status))
        except (RuntimeError, subprocess.CalledProcessError) as e:
            print(f"{t['dir']:22} ERROR {e}")
    unlisted = sorted(p.name for p in ROOT.iterdir() if (p / ".git").is_dir()
                      and p.name not in {t["dir"] for t in tools.values()})
    if unlisted:
        print("\nnot in tools.toml (personal, not shared): " + ", ".join(unlisted))
    cc = get_cloudcompare(a.status)
    if cc:
        print("\n" + cc)
    if a.status:
        return 0

    print("\n" + build_skills())
    uv = shutil.which("uv")
    if not uv:
        print("uv not found on PATH - see SETUP.md. Skipping venv and tests.")
        return 1
    ensure_venv()
    print("uv sync ...")
    if subprocess.run([uv, "sync"], cwd=ROOT).returncode:
        return 1
    if a.no_tests:
        return 0
    py = ROOT / ".venv" / "Scripts" / "python.exe"
    return subprocess.run([str(py), str(ROOT / "_hub" / "test_all.py")], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
