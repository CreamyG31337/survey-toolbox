# Frequently Asked Questions (FAQ)

## Is this accurate? Can I trust the numbers?

**The AI does not "guess" survey numbers.** When you ask for a volume, a station/offset, a surface check, or a title block, the AI runs deterministic Python code in the shared tools (`rxlkit`, `surfpatch`, `sheetwrap`, `ezdxf`, `shapely`, `scipy`, `triangle`, `laspy`, `pyproj`) — not mental math.

- **Exact math where it matters:** `surfpatch isopach` computes exact TIN-to-TIN prism volumes (matching Trimble Business Center's Earthwork Volume Report), `rxlkit` integrates RoadXML horizontal/vertical alignments and validates every TIN face, and `sheetwrap` embeds original PDF images as untouched Form XObjects verified by SHA-1 hash.
- **Automated test suite:** All 9 Python tools ship with **146 synthetic unit tests** (`.venv\Scripts\python.exe _hub\test_all.py`) covering geometry, edge cases, deductions, deduplication, and PDF output.
- **Still verify like any engineering tool:** Treat outputs the same way you treat a TBC or Civil 3D report — check the boundary, coordinate system/datum, and spot-check key stations/elevations against control or drawings before issuing for construction or payment.

## Why do several tool repos only show one commit?

These tools were built and refined daily on a real heavy-civil project (hundreds of iterations and bug fixes) before being made public. When converting the private repos to public, their git history was squashed into a clean initial public commit so no client names, real project coordinates, or internal file paths remained in old commits. The current code is the battle-tested result, and future changes are tracked normally from here.

## Wait — an AI can actually read and write DXF, LandXML, RoadXML, LAZ point clouds, PDFs, and orthophotos?

Yes — because the AI isn't trying to read a 500 MB point cloud as text in a chat window. Instead, it writes and runs Python scripts directly on your machine using the libraries already installed in `.venv`:

- **CAD & surfaces:** LandXML (`.xml`), Trimble RoadXML (`.rxl`), AutoCAD DXF (`.dxf`), HYPACK `.MTX` / `.xyz` grids
- **Point clouds & imagery:** `.laz`/`.las` (via `laspy` + `lazrs`), GeoTIFF & JPEG+world-file orthophotos (via `rasterio` + `pillow`), plus optional headless CloudCompare
- **Documents & spreadsheets:** PDFs (via `pymupdf`, `pypdf`, `pdfplumber`, `pikepdf`), Excel (`.xlsx`), Word (`.docx`), CSVs

The AI also uses **vision** to inspect rendered plots, drawing PDFs, and orthophotos — so it can visually check its own cross-sections, cut/fill maps, and title blocks before handing them to you.

## Which AI model / tool should I use?

**For now, use a strong frontier model with vision** — for example:
- **Google Antigravity** (Gemini Pro / Neon models)
- **Claude Code** (Claude Opus / Sonnet)

Weaker or smaller models can skip verification steps, mix up Northing/Easting order, or confidently invent numbers instead of running the tools. Models are improving fast, so this probably won't stay true forever, but right now a strong reasoning model is worth it for real survey work.

## Do I need `surfpatch` to use `sheetwrap`?

No. `surfpatch cfmap` calls `sheetwrap` under the hood for wall cut/fill sheets, **and** you can use `sheetwrap` on its own with anything: take a screenshot or PDF export from **TBC, Civil 3D, Bluebeam, or Excel**, drop it in a folder, and ask your AI agent to wrap it in your company title block using `sheetwrap`.

## Do I need a paid API key for `pdf extractor`?

Not necessarily:
- If you are already using **Antigravity or Claude Code**, you usually don't need `pdf extractor` at all — just ask the agent to render the PDF page to a PNG and read the workpoint table directly using its own built-in vision.
- If you want to run the standalone `extract_workpoints.py` script in batch, it supports **Anthropic** (default, `ANTHROPIC_API_KEY`) and any **OpenAI-compatible** vision endpoint (`--provider openai-compatible`, using `OPENAI_API_KEY` + `OPENAI_BASE_URL` — so it also works with OpenAI, OpenRouter, Z.AI, or a local Ollama vision model).

## Is my company or project data shared with GitHub?

No. In `survey-toolbox`, `site.toml`, `sites/*`, and `jobs/*` are all gitignored so your company name, logo path, site notes, and job scripts stay local on your machine. Survey data files (`.laz`, `.xml`, `.csv`, `.pdf`, `.vce`) never belong in git at all.

*(Note: whatever text or images you ask your AI coding tool to inspect are processed by your chosen AI provider, just like any other AI tool.)*

## Why is this licensed under AGPL-3.0?

`sheetwrap`, `surfpatch`, and `pdf-extractor` use **PyMuPDF**, which is AGPL-3.0 licensed. You are free to use and modify these tools internally; if you redistribute modified versions or host them as a network service, AGPL-3.0 requires sharing those modifications under the same license. Other tool repos (`rxlkit`, `tbc-macros`, `landxml-survey-index`, `sync-datacollector`, etc.) do not depend on PyMuPDF.

## How do I check if my setup is healthy?

Run the full synthetic test suite from the hub root:

```powershell
.venv\Scripts\python.exe _hub\test_all.py
```

Every tool should report `passed` and end with `ALL PASSED`. If something breaks or looks wrong, ask your AI agent to diagnose it or open an issue on the relevant tool's GitHub repo.
