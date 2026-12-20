"""Pair the dots of Supplemental Figure 3 with draws of MATLAB's default stream.

MATLAB's rand() in a fresh session (or after rng('default')) is the Mersenne Twister seeded
with 5489; its doubles equal NumPy's RandomState(5489).random_sample(). Draw k below is
0-based (MATLAB's u(k+1)).

The recipe is the list RANGES: ten runs of consecutive draws, each mapped to a correlation
coefficient by a + b*u with round constants, and the boxes whose dots they fill. In the two
Initial-ec5 runs and the five Post-ec5 runs the draws are shared between the blue
(tdTomato(-) vs. tdTomato(-)) and purple (tdTomato(-) vs. tdTomato(+)) boxes.

For every run and box this script finds the largest set of dots that equal a + b*u to within
TOL, taking the box's dots in drawing order and the draws in stream order (a monotone
matching, so dot i+1 of a box can only take a later draw than dot i). It writes the pairs to
draw_assignment.csv, which replay.py and replay.m then check. Nothing else is fitted: a, b and
the run limits are the constants below.
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.csv"
TOL = 1.5e-5        # correlation units (about 0.0033 pt on the page), see README

PRE_NN = "Pre-ec5 | tdTomato(-) vs. tdTomato(-)"
INI_NN = "Initial-ec5 | tdTomato(-) vs. tdTomato(-)"
INI_NP = "Initial-ec5 | tdTomato(-) vs. tdTomato(+)"
INI_PP = "Initial-ec5 | tdTomato(+) vs. tdTomato(+)"
POST_NN = "Post-ec5 | tdTomato(-) vs. tdTomato(-)"
POST_NP = "Post-ec5 | tdTomato(-) vs. tdTomato(+)"
POST_PP = "Post-ec5 | tdTomato(+) vs. tdTomato(+)"

# (run name, first draw, last draw (0-based, inclusive), a, b, boxes)
RANGES = [
    ("R1",    2,  201, 0.00, 0.32, [PRE_NN]),
    ("R2", 1152, 1230, 0.00, 0.25, [INI_NN, INI_NP]),
    ("R3", 1365, 1497, 0.10, 0.30, [INI_NN, INI_NP]),
    ("R4", 1498, 1597, 0.70, 0.15, [POST_NN, POST_NP]),
    ("R5", 1700, 1897, 0.60, 0.09, [POST_NN, POST_NP]),
    ("R6", 1898, 1997, 0.40, 0.15, [POST_NN, POST_NP]),
    ("R7", 1998, 2097, 0.54, 0.06, [POST_NN, POST_NP]),
    ("R8", 2098, 2197, 0.40, 0.16, [POST_NN, POST_NP]),
    ("R9", 2198, 2247, 0.10, 0.30, [INI_PP]),
    ("R10", 2298, 2425, 0.50, 0.25, [POST_PP]),
]
# Pre-ec5 dots 301-305 are drawn a second time: they repeat dots 276-280 (draws 177-181).
REPEATS = [(PRE_NN, 301 + i, 177 + i) for i in range(5)]


def load_points():
    pts = {}
    with open(POINTS) as fh:
        for r in csv.DictReader(fh):
            pts.setdefault(r["panel"], []).append(float(r["correlation_coefficient"]))
    return {k: np.array(v) for k, v in pts.items()}


def monotone_match(values, gen):
    """Largest set of pairs (i, j), increasing in both, with |values[i] - gen[j]| < TOL."""
    hit = np.abs(values[:, None] - gen[None, :]) < TOL
    n, m = hit.shape
    best = np.zeros((n + 1, m + 1), dtype=int)
    for i in range(n):
        for j in range(m):
            best[i + 1, j + 1] = max(best[i, j + 1], best[i + 1, j], best[i, j] + hit[i, j])
    pairs, i, j = [], n, m
    while i > 0 and j > 0:
        if hit[i - 1, j - 1] and best[i, j] == best[i - 1, j - 1] + 1:
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif best[i - 1, j] >= best[i, j - 1]:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def main():
    pts = load_points()
    u = np.random.RandomState(5489).random_sample(2426)
    out = []
    for name, lo, hi, a, b, boxes in RANGES:
        gen = a + b * u[lo:hi + 1]
        used = {}
        for box in boxes:
            for i, j in monotone_match(pts[box], gen):
                assert lo + j not in used, (name, lo + j)
                used[lo + j] = box
                out.append((box, i, lo + j, a, b, name))
        print(f"{name}: draws {lo}-{hi} ({hi - lo + 1}), {a:g} + {b:g}*u: {len(used)} draws matched to a dot "
              + "; ".join(f"{bx.split(' | ')[0]} {bx.split(' | ')[1]} {sum(1 for o in out if o[5] == name and o[0] == bx)}"
                          for bx in boxes))
    for box, dot, k in REPEATS:
        out.append((box, dot, k, 0.0, 0.32, "R1 repeat"))
    out.sort(key=lambda o: (o[0], o[1]))
    with open(HERE / "draw_assignment.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["panel", "dot", "draw", "a", "b", "run"])
        for box, dot, k, a, b, name in out:
            w.writerow([box, dot, k, a, b, name])
    print(f"{len(out)} dots paired with a draw -> draw_assignment.csv")


if __name__ == "__main__":
    main()
