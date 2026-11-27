# TBC Help Skill (`tbc-help`)

Portable Antigravity skill containing Trimble Business Center (TBC) Help documentation converted to clean Markdown with a fast topic index.

## Contents

- `SKILL.md` — Instructions for Antigravity to search and cite TBC Help topics.
- `references/INDEX.tsv` — Tab-separated index (`id`, `title`, `keywords`) of all topics.
- `references/topics/<id>.md` — Converted Markdown files for each help topic.
- `scripts/build_tbc_help.ps1` — PowerShell script to regenerate `references/` from a local TBC Help installation.

## Installing / Sharing with Coworkers

In the survey hub this skill lives at `C:\Projects\.agents\skills\tbc-help\` (Antigravity reads `.agents\skills`;
Claude Code reads it through the `.claude\skills` folder link that SETUP.md creates).

Only `SKILL.md`, this README and the build script are in git. `references/` is Trimble's help text, so it is
**not committed**: `_hub\sync.py` builds it on each PC from that PC's own TBC Help install, which also keeps it
matched to the installed TBC version.

Elsewhere, copy the folder to `%USERPROFILE%\.gemini\config\skills\tbc-help\` (Antigravity, all workspaces).

## Updating for a Newer TBC Version

If TBC Help is updated on a Windows machine, re-run the build script from inside `tbc-help/`:

```powershell
powershell -NoProfile -File .\scripts\build_tbc_help.ps1
```

If TBC Help is installed in a non-default location, pass `-SourceDir`:

```powershell
powershell -NoProfile -File .\scripts\build_tbc_help.ps1 -SourceDir "D:\Path\To\Trimble Business Center Help\iv\Help"
```
