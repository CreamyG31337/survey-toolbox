# Setting up Survey Toolbox on a new PC

## Easiest way: let an AI agent set it up (Antigravity / Claude Code)

You don't need to know Git or VS Code:

1. Install **Google Antigravity** (or Claude Code) and open an empty folder (e.g. `C:\Projects`).
2. Paste this prompt:
   > `Clone https://github.com/CreamyG31337/survey-toolbox.git into this folder and follow SETUP.md to set everything up for me. Ask me for my company name, project name, and optional logo file when creating site.toml.`

---

## Agent runbook (steps for the AI agent to execute)

Follow these steps in order, one plain command at a time (no elevation/admin needed). Stop and ask the user when a step says so.

### Step 1 — Check prerequisites
Run:
- `git --version`
- `uv --version` (needs `0.12.16`, pinned in `pyproject.toml`)
- `py -3.13 --version`

If any are missing:
- **Git:** install user-scope via `winget install --id Git.Git -e --scope user` or ask the user to install Git for Windows (https://git-scm.com/download/win, "for current user only").
- **uv 0.12.16:** download `https://github.com/astral-sh/uv/releases/download/0.12.16/uv-x86_64-pc-windows-msvc.zip`, extract `uv.exe` to `%USERPROFILE%\.local\bin`, and add `%USERPROFILE%\.local\bin` to the user PATH.
- **Python 3.13:**
  - On corporate PCs with Defender ASR: ask the user to install official Python 3.13 from https://www.python.org/downloads/windows/ (untick admin, tick "Add python.exe to PATH") so `.venv\Scripts\python.exe` uses the PSF-signed launcher.
  - On personal PCs: `uv python install 3.13` works directly.

### Step 2 — Clone the hub (if not already cloned)
```powershell
git clone https://github.com/CreamyG31337/survey-toolbox.git .
```

### Step 3 — Create `site.toml` (ask the user!)
Ask the user for:
1. **Company name** (e.g. `ACME SURVEYING`)
2. **Project name** and **project number** (e.g. `1000 Example Project`)
3. **Logo path** (optional SVG/PDF/AI file on their drive, or leave blank)
4. **Coordinate system / CRS note** (e.g. `NAD83(CSRS) / UTM zone 10N`)

Write those to `site.toml` (copied from [site.example.toml](site.example.toml); `site.toml` is gitignored so it never gets committed).

### Step 4 — Clone all tools, build `.venv`, and run tests
```powershell
py -3.13 _hub\sync.py
```
(Or if using uv-installed Python 3.13: `& (uv python find 3.13) _hub\sync.py`.)

This clones every public tool in `tools.toml`, builds the `tbc-help` skill if Trimble Business Center Help is installed, runs `uv sync`, and runs `_hub\test_all.py`. Expect `ALL PASSED`.

### Step 5 — Hand off to the user
Tell the user in plain English what is ready, and give them 3 example prompts they can try right away:
- *"Check `C:\path\to\surface.xml` for spikes and sparse areas."*
- *"Remove duplicate points from the CSVs in `C:\path\to\folder`."*
- *"Wrap `C:\path\to\report.pdf` in our title block sheet."*

---

## Manual / PowerShell bootstrap (without an AI IDE)

Clone this repo and run:
```powershell
.\bootstrap.ps1
```

## Optional extras

- **CloudCompare** (needed for `surfpatch cfmap` cut/fill wall sheets and point-cloud CLI): download portable CloudCompare 2.14, unzip under `cloudcompare\CloudCompare_v2.14..._bin_x64\` (or set `CLOUDCOMPARE_EXE`, or set `cloudcompare_share` in `site.toml`).
- **`pdf extractor` (optional standalone vision CLI):** supports Anthropic (`ANTHROPIC_API_KEY`) or any OpenAI-compatible vision endpoint (`--provider openai-compatible` with `OPENAI_API_KEY` + `OPENAI_BASE_URL`, e.g. OpenAI, OpenRouter, Z.AI, or local Ollama). If you're already in Antigravity or Claude Code, the agent can just render the PDF page and read the table with its own vision — no separate API key needed. Never commit API keys.
- **Claude Code skills link:** `New-Item -ItemType Junction -Path .claude\skills -Target .agents\skills`

## Staying up to date

Ask your AI agent to *"update the survey toolbox"*, or run:
```powershell
git pull
.venv\Scripts\python.exe _hub\sync.py
```

`sync.py` never overwrites work in progress. Put `mode = "dev"` in `tools.local.toml` (gitignored) if you are developing inside the tool repos.
