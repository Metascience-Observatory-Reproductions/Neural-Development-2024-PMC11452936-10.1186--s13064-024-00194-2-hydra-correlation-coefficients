"""Overlay the generated values on Supplemental Figure 3.

Left: the figure as published. Right: the same figure with
  - a red ring around every dot that replay.py reproduces,
  - a black + at the dot's own x position and the height of its generated value a + b*u,
  - a grey ring around every dot that is not reproduced,
  - each box labelled with the draws and constants that fill it.

Reads sources/13064_2024_194_MOESM4_ESM.pdf, the points CSV, axes.csv and compare.csv (run
replay.py first). Writes overlays/figure_S3_overlay.png. Needs PyMuPDF, NumPy and matplotlib.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "13064_2024_194_MOESM4_ESM.pdf"
DOTS = HERE / "Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.csv"
OUT = HERE / "overlays"
ZOOM = 6            # render scale, pixels per pt
R_DOT = 2.44        # dot radius, pt
CLIP = fitz.Rect(4, 40, 600, 362)   # the whole figure: axes, labels, legend, n.s. marks

# label per run, placed at (x_pt, y_pt) on the page; text from match_draws.RANGES
LABELS = [
    (100.5, 72, "draws 2-201\n0.32u"),
    (282.0, 98, "draws\n1152-1230: 0.25u\n1365-1497: 0.1+0.3u"),
    (380.0, 118, "draws 2198-2247\n0.1+0.3u"),
    (411.0, 175, "draws\n1498-1597: 0.7+0.15u\n1700-1897: 0.6+0.09u\n"
                 "1898-1997: 0.4+0.15u\n1998-2097: 0.54+0.06u\n2098-2197: 0.4+0.16u"),
    (560.0, 92, "draws 2298-2425\n0.5+0.25u"),
]


def main():
    OUT.mkdir(exist_ok=True)
    axes_rows = list(csv.DictReader(open(HERE / "axes.csv")))
    slope, icept = np.polyfit([float(a["y_pt"]) for a in axes_rows],
                              [float(a["tick_value"]) for a in axes_rows], 1)
    to_y = lambda v: (v - icept) / slope             # correlation coefficient -> y in pt
    gen = {(r["panel"], r["dot"]): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    dots = []
    for r in csv.DictReader(open(DOTS)):
        g = gen.get((r["panel"], r["dot"]))
        dots.append({"x": float(r["x_pt"]), "y": float(r["y_pt"]),
                     "y_gen": to_y(float(g["generated"])) if g else None,
                     "diff": float(g["diff"]) if g else None})
    sim = [d for d in dots if d["y_gen"] is not None]
    other = [d for d in dots if d["y_gen"] is None]

    page = fitz.open(PDF)[0]
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=CLIP)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
    ext = [CLIP.x0, CLIP.x1, CLIP.y1, CLIP.y0]

    w_in = CLIP.width / 72 * 1.6
    h_in = CLIP.height / 72 * 1.6
    fig, axs = plt.subplots(1, 2, figsize=(2 * w_in, h_in + 0.9), dpi=150)
    for ax in axs:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(CLIP.x0, CLIP.x1)
        ax.set_ylim(CLIP.y1, CLIP.y0)
        ax.axis("off")
    axs[0].set_title("Supplemental Figure 3 as published", fontsize=20)
    axs[1].set_title(f"Supplemental Figure 3: {len(sim)} of {len(dots)} dots reproduced by "
                     f"MATLAB rng('default'); rand", fontsize=20)
    ax = axs[1]
    for d in other:
        ax.add_patch(Circle((d["x"], d["y"]), R_DOT, fill=False, ec="0.35", lw=0.45))
    for d in sim:
        ax.add_patch(Circle((d["x"], d["y"]), R_DOT, fill=False, ec="#e00000", lw=0.45))
    ax.scatter([d["x"] for d in sim], [d["y_gen"] for d in sim], s=5, marker="+", color="black", linewidths=0.4)
    for x, y, text in LABELS:
        ax.annotate(text, (x, y), ha="center", va="center", fontsize=7, color="#e00000",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#e00000", lw=0.4, alpha=0.92))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#e00000", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value a + b u"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.35", label="published dot, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=16, markerscale=1.8, frameon=False)
    fig.text(0.5, 0.055, f"max |published - generated|: {max(abs(d['diff']) for d in sim):.1e} correlation units "
             f"({max(abs(d['diff']) for d in sim) / -slope:.4f} pt); u = draw of the stream, 0-based",
             ha="center", fontsize=14, color="0.3")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.92, bottom=0.12, wspace=0.02)
    fig.savefig(OUT / "figure_S3_overlay.png")
    plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
