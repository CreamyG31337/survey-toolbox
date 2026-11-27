---
name: tbc-help
description: >-
  Reference guide for Trimble Business Center (TBC) workflows, commands,
  settings, and concepts. Use whenever the user asks questions about Trimble
  Business Center (TBC).
---

# Trimble Business Center (TBC) Help Reference

This skill provides offline Markdown documentation converted from Trimble Business Center Help. All paths below are relative to this skill's directory.

If `references/` is missing, build it from this PC's TBC Help install: `python _hub\sync.py` from `C:\Projects`, or run `scripts\build_tbc_help.ps1` (see README.md).

## How to Answer TBC Questions

1. **Search the topic index first** (`references/INDEX.tsv`, columns: `id`, `title`, `keywords`):
   ```powershell
   Select-String -Path "references/INDEX.tsv" -Pattern "<keyword>"
   ```
2. **Search topic contents if needed** (when a phrase or command name isn't in the title/keywords):
   ```powershell
   Select-String -Path "references/topics/*.md" -Pattern "<keyword>"
   ```
3. **Read the matching topic file(s)** with your file-reading tool:
   - Open `references/topics/<id>.md`
   - Follow any linked `<id>.md` topics in the `"In this section"` or related-topics links if you need sub-steps or background.
4. **Cite the topic title and ID** in your answer (for example, *Check for Updates (`7925`)*) so the user can cross-reference it in TBC Help if needed.
