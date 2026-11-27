# What you can ask for

Open this workspace in your AI tool and ask in plain English. Give file paths when you have them (right-click a
file > Copy as path). Add your own project's folder conventions to `sites\`.

## Finding data

| Ask | Uses |
|---|---|
| "What survey data do we have around this area from last week?" | file-finder index (`index.html`) |
| "How do I do <X> in TBC?" | tbc-help skill (TBC Help, searchable) |
| "Pull the workpoint table off drawing C-0123" | agent's own vision (or standalone `pdf extractor` with Anthropic / OpenAI-compatible API) |

## Surfaces (LandXML)

| Ask | Uses |
|---|---|
| "Check this surface for spikes / sparse areas" | `surfpatch spikes`, `sparse` |
| "Which survey files did these bad points come from?" | `surfpatch trace` |
| "Remove these shots and re-triangulate only that hole" | `surfpatch cut` |
| "Add these shots to the surface locally" | `surfpatch insert` |
| "Volume difference between these two surfaces inside this boundary" | `surfpatch diff` |
| "Exact cut/fill and volumes by elevation range, like TBC's earthwork report" | `surfpatch isopach` |
| "Convert this HYPACK .MTX bathymetry file to .xyz" | `surfpatch mtx-to-xyz` |
| "Lower the surface where repeat drone flights agree the ground is lower" | `surfpatch drone` |
| "Rebuild this TBC source-data-only export into a real TIN" | `surfpatch rebuild-source` |
| "Make a DXF mesh of this surface" | `surfpatch todxf` |
| "Build a checked TIN from this .rxl corridor" | `rxlkit` |
| "Station/offset of these points on this alignment" | `rxlkit` |
| "Generate a 3-page TIN-to-TIN volume report PDF" | `surfpatch volreport` |

## Scans and point clouds

| Ask | Uses |
|---|---|
| "Cut/fill sheets of this wall scan against design" | `surfpatch cfmap` + CloudCompare |
| "Does this scan line up with that one / with the surface?" | `check georef` |
| "Clip this LAZ to this area" | `surfpatch.io.clip_las` |
| "Remove a person/vehicle ghost painted onto the RGB colors of this point cloud" | `cloud-inpaint` (browser Magic-Wand GUI or `apply-image`) |
| Clean / best-fit point clouds inside TBC | `tbc-macros` (Point Cloud Tools ribbon) |

## Sheets, PDFs, files

| Ask | Uses |
|---|---|
| "Wrap this screenshot from TBC / Civil 3D / Bluebeam in our title block" | `sheetwrap` |
| "This PDF is huge, shrink it" | `pdf-compress` |
| "Remove duplicate points from this CSV" | `Deduplicate csv` |
| "Inspect raster paths referenced by TBC `.vce` projects" *(note: repointing/dedup breaks orthophotos in TBC — read-only inspection only)* | `tbc-raster-dedup` |
| Sync files to/from a data collector | `sync datacollector` (Windows app) |

## Something not on this list

Ask anyway. The agent will write a one-off script in `jobs\<date> <topic>\` and keep notes. If it's useful
again, promote it into a tool.
