# Survey Toolbox

An AI-assisted survey and civil engineering workspace. Open this folder in an AI coding tool (Google Antigravity, Claude Code, etc.) and ask for survey work in plain English: LandXML TIN checks and repairs, exact isopach volumes, cut/fill sheets, corridor modeling, PDF title blocks, point cloud alignment, concrete lift-drawing verification, CSV deduplication, and Trimble Business Center (TBC) housekeeping.

## Easiest setup (no Git or VS Code experience needed)

1. Install **Google Antigravity** (free) and open an empty folder (for example, `C:\Projects`).
2. Paste this one sentence into the chat:
   > `Clone https://github.com/CreamyG31337/survey-toolbox.git into this folder and follow SETUP.md to set everything up for me. Ask me for my company name, project name, and optional logo file when creating site.toml.`

Prefer PowerShell instead? Clone this repo and run `.\bootstrap.ps1` (see [SETUP.md](SETUP.md)).

**Have questions?** ("Is this accurate?", "Why only 1 commit?", "Which AI model do I need?") — see **[FAQ.md](FAQ.md)**.

## Example outputs (100% synthetic data)

Every example below uses made-up local coordinates (`N 1000 / E 2000`) and a fictional project (`2100 - RIVER VALLEY UPGRADE`):

### 1. Cut/fill wall map sheet ([`surfpatch cfmap`](https://github.com/CreamyG31337/surfpatch))
![Synthetic cut/fill wall map sheet](docs/examples/cfmap_example.png)

### 2. 3-page TIN-to-TIN volume report ([`surfpatch volreport`](https://github.com/CreamyG31337/surfpatch))
![Synthetic 3-page TIN-to-TIN volume report](docs/examples/volreport_example.png)

### 3. Title-block wrapping for raw TBC/CAD screenshots ([`sheetwrap`](https://github.com/CreamyG31337/sheetwrap))
![Before and after wrapping a raw viewport screenshot with sheetwrap](docs/examples/sheetwrap_example.png)

### 4. Offline project data index & interactive Map ([`landxml-survey-index`](https://github.com/CreamyG31337/landxml-survey-index))
![Interactive offline Map tab with scan wedge highlighted over USGS NAIP imagery](docs/examples/map_example.png)

### 5. Lossless-looking PDF image compression ([`pdf-compress`](https://github.com/CreamyG31337/pdf-compress))
![200% zoom comparison of original vs aggressive 4:2:0 vs pdf-compress q90 4:4:4](docs/examples/compression_comparison.png)

## Included tools

See [TOOLS.md](TOOLS.md) for how to run each tool and [WORKFLOWS.md](WORKFLOWS.md) for example plain-English requests.

- **[`rxlkit`](https://github.com/CreamyG31337/rxlkit)** — Trimble RoadXML (`.rxl`) corridors and checked LandXML TIN surfaces
- **[`surfpatch`](https://github.com/CreamyG31337/surfpatch)** — LandXML TIN repair, exact isopach volumes, cut/fill wall sheets (`cfmap`), 3-page volume report PDFs (`volreport`), and drawing-vs-TIN section verification (`seccheck`)
- **[`sheetwrap`](https://github.com/CreamyG31337/sheetwrap)** — Wrap any PDF report or screenshot (from TBC, Civil 3D, Bluebeam, etc.) in a title block sheet without touching embedded images; also writes formatted Excel report tables
- **[`file-finder` (`landxml-survey-index`)](https://github.com/CreamyG31337/landxml-survey-index)** — Index survey files (LandXML, LAZ, JXL scans, GeoTIFF, TBC `.vce`, CSV) into a self-contained sortable HTML report + offline interactive Map
- **[`check georef` (`check-georef`)](https://github.com/CreamyG31337/check-georef)** — Point-to-plane ICP and georeferencing checks for clouds, scans, and surfaces
- **[`liftdraft`](https://github.com/CreamyG31337/liftdraft)** — Draft simple concrete lift drawings (slabs, joints, embeds, sloped TOC) from a cited TOML spec and highlight/verify every dimension on the sheet
- **[`cloud-inpaint`](https://github.com/CreamyG31337/cloud-inpaint)** *(experimental)* — Remove RGB "color ghosts" (people/vehicles painted onto walls/ground during photo capture) from colorized `.las`/`.laz` clouds without touching XYZ geometry; includes a browser GUI, 2 km² streaming ROI zoom, and Photoshop `apply-image` round-trip
- **[`pdf-compress`](https://github.com/CreamyG31337/pdf-compress)** — Recompress bloated images inside engineering PDFs at q90 4:4:4 chroma without blurring fine text or colored annotations
- **[`pdf extractor` (`pdf-extractor`)](https://github.com/CreamyG31337/pdf-extractor)** — Standalone CLI to extract workpoint tables from drawing PDFs via Anthropic or any OpenAI-compatible vision API *(inside Antigravity or Claude Code, the agent can also render and read the page directly without a separate API key)*
- **[`Deduplicate csv` (`pnez-dedupe`)](https://github.com/CreamyG31337/pnez-dedupe)** — Fast stdlib-only deduplicator for PNEZ/PENZ survey CSVs
- **[`tbc-raster-dedup`](https://github.com/CreamyG31337/tbc-raster-dedup)** *(experimental / broken for orthophotos)* — Inspect/audit rasters referenced across TBC `.vce` projects (read-only commands work, but repointed orthophotos stop displaying in TBC; PRs welcome!)
- **[`tbc-macros`](https://github.com/CreamyG31337/tbc-macros)** — Point cloud macros for Trimble Business Center (scan info, best-fit scans, 3D noise cleaning, object separation)
- **[`sync datacollector` (`sync-datacollector`)](https://github.com/CreamyG31337/sync-datacollector)** — Lightweight Windows PowerShell GUI to sync design/export files with Trimble data collectors (MTP), USB sticks, tablets, and Trimble Connect

## License

GNU AGPL-3.0 (matching PyMuPDF used by `sheetwrap`, `surfpatch`, `liftdraft`, and `pdf-extractor`). Individual tool repos carry their own licenses.
