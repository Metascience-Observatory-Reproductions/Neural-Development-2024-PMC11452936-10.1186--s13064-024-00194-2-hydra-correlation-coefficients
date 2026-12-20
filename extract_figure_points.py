"""Read the plotted dots of Supplemental Figure 3 from the supplementary PDF.

Input : sources/13064_2024_194_MOESM4_ESM.pdf (Additional file 4 of the article, one page,
        a vector figure exported with Inkscape/cairo).
Output: Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.csv
        one row per dot, in the order the PDF draws them, and axes.csv (the y-axis ticks).

Every dot is a filled circle of four Bezier curves, 4.88 pt across, in one of three colours
(the legend's three pair types). The dot's centre is the centre of its bounding box. The
x position of a dot only spreads it sideways inside its box (jitter); its height is the
plotted correlation coefficient.

The y-axis tick marks are short horizontal strokes at x = 55.176-60.621 pt. Their labels
(0, 0.2, 0.4, 0.6, 0.8, 1) are drawn as glyph outlines, not text, so the tick values are
written here from the rendered figure; the tick positions are read from the PDF. The
correlation coefficient of a dot is a straight line fitted through the six ticks.
"""
import csv
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "13064_2024_194_MOESM4_ESM.pdf"
OUT = HERE / "Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.csv"

TICK_VALUES = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]          # bottom to top, as labelled
COLOURS = {                                            # fill colour -> legend entry
    (0.53, 0.61, 0.81): "tdTomato(-) vs. tdTomato(-)",
    (0.53, 0.26, 0.73): "tdTomato(-) vs. tdTomato(+)",
    (0.83, 0.37, 0.37): "tdTomato(+) vs. tdTomato(+)",
}
# x positions of the seven boxes (the x-axis tick marks), left to right, and their time period
BOXES = [("Pre-ec5", "tdTomato(-) vs. tdTomato(-)"),
         ("Initial-ec5", "tdTomato(-) vs. tdTomato(-)"),
         ("Initial-ec5", "tdTomato(-) vs. tdTomato(+)"),
         ("Initial-ec5", "tdTomato(+) vs. tdTomato(+)"),
         ("Post-ec5", "tdTomato(-) vs. tdTomato(-)"),
         ("Post-ec5", "tdTomato(-) vs. tdTomato(+)"),
         ("Post-ec5", "tdTomato(+) vs. tdTomato(+)")]


def main():
    page = fitz.open(PDF)[0]
    drawings = page.get_drawings()

    # y ticks: horizontal strokes starting on the y axis line (x = 55.176), 5.445 pt long
    ticks_y, xticks = [], []
    for g in drawings:
        if g["type"] != "s" or len(g["items"]) != 1 or g["items"][0][0] != "l":
            continue
        p, q = g["items"][0][1], g["items"][0][2]
        if abs(p.y - q.y) < 1e-6 and abs(min(p.x, q.x) - 55.176) < 0.01 and abs(abs(p.x - q.x) - 5.445) < 0.01:
            ticks_y.append(p.y)
        if abs(p.x - q.x) < 1e-6 and abs(abs(p.y - q.y) - 5.445) < 0.01 and min(p.y, q.y) > 289:
            xticks.append(p.x)
    ticks_y = sorted(ticks_y, reverse=True)            # bottom (0) first
    xticks = sorted(xticks)
    assert len(ticks_y) == 6 and len(xticks) == 7, (ticks_y, xticks)
    slope, intercept = np.polyfit(ticks_y, TICK_VALUES, 1)  # value = intercept + slope * y_pt
    tick_resid = np.array(TICK_VALUES) - (intercept + slope * np.array(ticks_y))

    with open(HERE / "axes.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tick_value", "y_pt", "fitted_value", "residual"])
        for v, y, r in zip(TICK_VALUES, ticks_y, tick_resid):
            w.writerow([v, f"{y:.3f}", f"{v - r:.7f}", f"{r:.2e}"])

    rows, count = [], {}
    for g in drawings:
        if g["type"] != "f" or len(g["items"]) != 4 or not all(it[0] == "c" for it in g["items"]):
            continue
        r = g["rect"]
        if abs(r.width - 4.88) > 0.02 or abs(r.height - 4.88) > 0.02:
            continue
        colour = COLOURS[tuple(round(c, 2) for c in g["fill"])]
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        box = int(np.argmin([abs(cx - x) for x in xticks]))
        period, pair = BOXES[box]
        assert pair == colour and abs(cx - xticks[box]) < 15, (cx, colour)
        dot = count.get(box, 0)
        count[box] = dot + 1
        rows.append({
            "panel": f"{period} | {pair}",
            "time_period": period,
            "pair_type": pair,
            "dot": dot,
            "drawing_order": len(rows),
            "x_pt": f"{cx:.4f}",
            "y_pt": f"{cy:.4f}",
            "correlation_coefficient": repr(float(intercept + slope * cy)),
        })
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} dots in {len(count)} boxes: " + ", ".join(
        f"{BOXES[b][0]} {BOXES[b][1]} {n}" for b, n in sorted(count.items())))
    print(f"y axis: value = {intercept:.6f} + ({slope:.8f}) * y_pt; "
          f"largest tick residual {np.abs(tick_resid).max():.2e} (= {np.abs(tick_resid).max() / -slope:.4f} pt)")


if __name__ == "__main__":
    main()
