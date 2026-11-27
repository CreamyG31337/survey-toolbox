"""Generate 100% synthetic example outputs and PNG screenshots for Survey Toolbox docs.

Uses only made-up local coordinates (N 1000 / E 2000), a fictional company ("ACME SURVEYING"),
and a generated vector SVG logo. Safe to run anywhere and commit the resulting PNGs.

Run (from a hub with the shared venv):
    .venv\\Scripts\\python.exe examples\\generate_examples.py
"""
import json
import tempfile
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image

from rxlkit.builder import build_rxl
from surfpatch import volreport
from sheetwrap import wrap

OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "examples"


def _write_r12_3d_dxf(path, named_rings):
    out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009",
           "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for layer, pts in named_rings:
        out += ["0", "POLYLINE", "8", layer, "66", "1", "10", "0", "20", "0", "30", "0", "70", "9"]
        for n, e, z in pts:
            out += ["0", "VERTEX", "8", layer, "10", f"{e:.4f}", "20", f"{n:.4f}", "30", f"{z:.4f}", "70", "32"]
        out += ["0", "SEQEND", "8", layer]
    out += ["0", "ENDSEC", "0", "EOF"]
    path.write_text("\r\n".join(out) + "\r\n", encoding="ascii")


def _make_fake_ortho(path, e0, n_top, w=300, h=300, px=0.4):
    """Synthetic terrain-textured ortho JPEG + .jgw world file."""
    yy, xx = np.mgrid[0:h, 0:w]
    base = 155 + 18 * np.sin(xx / 28.0) * np.cos(yy / 32.0) + 8 * np.sin((xx + yy) / 11.0)
    # Subtle road/trench corridor down the centre
    corridor = np.exp(-((xx - w * 0.5) / 18.0) ** 2)
    r = np.clip(base - 22 * corridor, 40, 235).astype(np.uint8)
    g = np.clip(base - 14 * corridor + 6, 40, 235).astype(np.uint8)
    b = np.clip(base - 26 * corridor - 4, 40, 235).astype(np.uint8)
    Image.fromarray(np.stack([r, g, b], axis=-1)).save(path, format="JPEG", quality=92)
    path.with_suffix(".jgw").write_text(
        f"{px}\n0.0\n0.0\n{-px}\n{e0 + px / 2}\n{n_top - px / 2}\n", encoding="ascii"
    )


def _make_fake_logo(path):
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="220" height="44" viewBox="0 0 220 44">'
        '<rect x="1" y="1" width="218" height="42" rx="4" fill="#1b365d"/>'
        '<polygon points="14,32 26,10 38,32" fill="#f2a900"/>'
        '<text x="48" y="21" font-family="Helvetica,Arial,sans-serif" font-size="13" font-weight="bold" fill="#ffffff">ACME SURVEYING</text>'
        '<text x="48" y="34" font-family="Helvetica,Arial,sans-serif" font-size="8.5" fill="#d0dce8">EXAMPLE GEOMATICS</text>'
        '</svg>'
    )
    path.write_text(svg, encoding="utf-8")


def generate_volreport_examples(tmp, logo_path):
    N0, E0 = 1000.0, 2000.0
    rxl = tmp / "utility_trench.rxl"
    rxl.write_text(build_rxl({
        "name": "TRENCH-CL",
        "horizontal": {"pis": [{"north": N0, "east": E0}, {"north": N0 + 80.0, "east": E0}]},
        "vertical": {"vpis": [{"station": 0.0, "elevation": 100.5}, {"station": 80.0, "elevation": 104.5}]},
    }), encoding="utf-8")

    rim = np.array([
        [N0 + 15.0, E0 - 2.4, 102.4],
        [N0 + 15.0, E0 + 2.4, 102.4],
        [N0 + 55.0, E0 + 2.4, 104.4],
        [N0 + 55.0, E0 - 2.4, 104.4],
    ])
    bot = np.array([
        [N0 + 16.0, E0 - 1.2, 100.2],
        [N0 + 16.0, E0 + 1.2, 100.2],
        [N0 + 54.0, E0 + 1.2, 102.2],
        [N0 + 54.0, E0 - 1.2, 102.2],
    ])
    dxf = tmp / "LIFT 1 BACKFILL BOUNDARY.dxf"
    _write_r12_3d_dxf(dxf, [("TRENCH DEPR TOP", rim)])

    csv_path = tmp / "LIFT 1 BACKFILL.csv"
    rows = []
    pt_id = 100
    for n, e, z in np.vstack([rim, bot]):
        rows.append(f"{pt_id},{n:.3f},{e:.3f},{z:.3f},TRENCH")
        pt_id += 1
    for s in np.linspace(18.0, 52.0, 9):
        zc = 100.2 + (s - 16.0) * (2.0 / 38.0)
        for off in (-0.9, 0.0, 0.9):
            rows.append(f"{pt_id},{N0 + s:.3f},{E0 + off:.3f},{zc + 0.05 * abs(off):.3f},TRENCH")
            pt_id += 1
    csv_path.write_text("\n".join(rows) + "\n", encoding="utf-8")

    ortho = tmp / "ortho.jpg"
    _make_fake_ortho(ortho, e0=E0 - 60.0, n_top=N0 + 100.0)

    job_path = tmp / "volreport_job.json"
    job = {
        "project": "1000 Example Site",
        "title": "Utility Trench Backfill Volume Report",
        "subtitle": "Synthetic Demo — Made-up Local Grid (N 1000 / E 2000)",
        "crs_note": "Local Grid (synthetic)",
        "logo": str(logo_path),
        "alignment": str(rxl),
        "ortho": {"path": str(ortho), "date": "2026-06-15", "downsample": 1},
        "out_dir": str(tmp / "out"),
        "reports": [
            {
                "name": "LIFT 1 BACKFILL",
                "bottom_desc": "Excavated trench bottom (synthetic shots)",
                "top_desc": "Granular backfill lift 1 (rim lid)",
                "kind": "depression",
                "csv": str(csv_path),
                "dxf": str(dxf),
                "deduction": {
                    "label": "CONDUIT DUCT",
                    "area_m2": 0.018,
                    "count": 4,
                    "stations": [15.0, 55.0],
                },
            }
        ],
    }
    job_path.write_text(json.dumps(job, indent=2), encoding="utf-8")
    import getpass
    orig_user = getpass.getuser
    getpass.getuser = lambda: "surveyor"
    try:
        res = volreport.run(job_path, out_dir=Path("examples_out"), overwrite=True)[0]
    finally:
        getpass.getuser = orig_user
    doc = pymupdf.open(res["pdf"])
    for i, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=130)
        pix.save(OUT_DIR / f"volreport_page{i}.png")
    doc.close()
    import shutil
    shutil.rmtree("examples_out", ignore_errors=True)
    return res


def generate_sheetwrap_example(tmp, logo_path):
    """Render a synthetic 2-view wall cut/fill screenshot wrapped in a title block sheet."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Create a clean synthetic "wall C/F heatmap" image
    fig, ax = plt.subplots(figsize=(10, 3.6), dpi=150)
    xs = np.linspace(0, 40, 200)
    ys = np.linspace(100, 114, 70)
    X, Y = np.meshgrid(xs, ys)
    Z = 0.22 * np.sin(X / 6.0) * np.cos((Y - 100) / 3.5) + 0.08 * np.cos(X / 2.5)
    ax.contourf(X, Y, Z, levels=[-0.35, -0.15, -0.05, 0.05, 0.15, 0.35],
                colors=["#c0392b", "#f39c12", "#ecf0f1", "#7fb3d5", "#2980b9"])
    ax.set_xlabel("Station (m, synthetic)")
    ax.set_ylabel("Elevation (m)")
    ax.set_title("Synthetic Wall Scan vs Design Surface (Cut / Fill)")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    img_path = tmp / "wall_cf.png"
    fig.savefig(img_path, dpi=150)
    plt.close(fig)

    src = wrap.compose_images([[img_path]])
    logo = wrap.open_logo(str(logo_path))
    cfg = {
        "layout": "bottom",
        "sheet_size": [1224, 792],
        "project": "1000 EXAMPLE SITE",
        "title": "WEST WALL CUT / FILL MAP (SYNTHETIC DEMO)",
        "drawn_by": "EX",
        "checked_by": "",
        "scale": "AS SHOWN",
        "drawing_no": "EX-CF-001",
        "revision": "0",
        "date": "2026-06-15",
        "wall_name": "WEST WALL",
        "holes_label": "SCAN",
        "holes": "SYNTHETIC DEMO",
        "station": "0+000 TO 0+040",
        "offset": "5.00 m LT",
        "elevation": "EL 100.0 TO 114.0 m",
        "datum": "LOCAL GRID (SYNTHETIC)",
        "views": [{"title": "UNROLLED WALL ELEVATION", "subtitle": "Synthetic scan vs design corridor"}],
        "sign_convention": ["C (Cut) = material inside design line (red/orange)", "F (Fill) = overbreak outside design line (blue)"],
        "notes": ["Generated with synthetic coordinates (N 1000 / E 2000).", "Company & logo read automatically from site.toml."],
        "legend": [
            {
                "kind": "colorbar",
                "top": "FILL (OVERBREAK)",
                "bottom": "CUT (TIGHT)",
                "bands": [
                    {"color": "#2980b9", "text": "> 0.15 m F"},
                    {"color": "#7fb3d5", "text": "0.05 to 0.15 m F"},
                    {"color": "#ecf0f1", "text": "+/- 0.05 m"},
                    {"color": "#f39c12", "text": "0.05 to 0.15 m C"},
                    {"color": "#c0392b", "text": "> 0.15 m C"},
                ],
                "breaks": ["+0.15", "+0.05", "-0.05", "-0.15"],
            }
        ],
    }
    out = wrap.build(src, [{"source_page": 1}], cfg, logo=logo)
    pix = out[0].get_pixmap(dpi=120)
    pix.save(OUT_DIR / "sheetwrap_example.png")
    out.close()


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        logo = tmp / "acme_logo.svg"
        _make_fake_logo(logo)
        res = generate_volreport_examples(tmp, logo)
        generate_sheetwrap_example(tmp, logo)
        print(f"Wrote examples to {OUT_DIR}:")
        print(f"  volreport: net fill = {res['net']:.1f} m3 (gross {res['fill']:.1f} m3, deduction {res['deduction']:.2f} m3)")
        for p in sorted(OUT_DIR.glob("*.png")):
            print(f"  {p.name} ({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
