"""Regenerate the Supplemental Figure 3 dots that equal MATLAB default-seed rand() draws.

Reads the dot heights extracted from the PDF (the points CSV, see extract_figure_points.py)
and the dot -> draw pairing (draw_assignment.csv, see match_draws.py). For every paired dot it
recomputes a + b * u[draw] from NumPy's RandomState(5489), which is bit-identical to MATLAB's
rand after rng('default'), and compares it with the plotted value.

Writes compare.csv (published, generated, diff) and exits non-zero unless every paired dot is
within TOL of its generated value.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.csv"
TOL = 1.5e-5    # correlation units: a dot position has no printed digits; 1.5e-5 is about 0.0033 pt
N_DRAWS = 2426  # draws 0-2425 of the stream


def main():
    published, order = {}, []
    with open(POINTS) as fh:
        for r in csv.DictReader(fh):
            key = (r["panel"], int(r["dot"]))
            published[key] = float(r["correlation_coefficient"])
            order.append(key)
    with open(HERE / "draw_assignment.csv") as fh:
        pairs = list(csv.DictReader(fh))

    u = np.random.RandomState(5489).random_sample(N_DRAWS)   # MATLAB: rng('default'); u = rand(2426, 1)

    rows, bad, per_panel = [], 0, Counter()
    for p in pairs:
        key = (p["panel"], int(p["dot"]))
        a, b, k = float(p["a"]), float(p["b"]), int(p["draw"])
        gen = a + b * u[k]
        pub = published[key]
        d = pub - gen
        if abs(d) >= TOL:
            bad += 1
        else:
            per_panel[p["panel"]] += 1
        rows.append({
            "panel": p["panel"], "dot": key[1], "draw": k, "run": p["run"],
            "recipe": f"{a:g} + {b:g}*u",
            "published": repr(pub), "generated": repr(float(gen)),
            "diff": "0" if d == 0 else f"{d:.2e}",
        })
    rows.sort(key=lambda r: order.index((r["panel"], r["dot"])))
    with open(HERE / "compare.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    reused = [k for k, n in Counter(int(p["draw"]) for p in pairs).items() if n > 1]
    totals = Counter(k[0] for k in order)
    print("Supplemental Figure 3, dots equal to a + b*u, u = MATLAB rand after rng('default') (seed 5489)")
    for panel in dict.fromkeys(k[0] for k in order):
        print(f"  {panel:45s} {per_panel[panel]:4d} of {totals[panel]:4d} dots")
    print(f"  draws plotted twice: {sorted(reused)}")
    print(f"  largest |published - generated|: {max(abs(float(r['diff'])) for r in rows):.2e} (tolerance {TOL:g})")
    n = len(rows)
    print(f"{n - bad} of {n} paired dots reproduced within {TOL:g} by MATLAB rng('default'); rand "
          f"({n - bad} of {len(order)} dots in the figure)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
