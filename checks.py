"""Consistency checks for Supplemental Figure 3 that need no detection tool.

Run after extract_figure_points.py, match_draws.py and replay.py. Reads the points CSV,
axes.csv, draw_assignment.csv, compare.csv, README.md and sources/13064_2024_194_MOESM4_ESM.pdf
(for the drawn boxes and whiskers). Prints numbered observations.
"""
import csv
import re
from collections import Counter
from pathlib import Path

import fitz
import numpy as np
from scipy import stats

import match_draws as M

HERE = Path(__file__).resolve().parent
TOL = M.TOL
U = np.random.RandomState(5489).random_sample(2426)

pts, xs, order = {}, {}, []
for r in csv.DictReader(open(M.POINTS)):
    pts.setdefault(r["panel"], []).append(float(r["correlation_coefficient"]))
    order.append(r["panel"])
PANELS = list(dict.fromkeys(order))
pts = {k: np.array(v) for k, v in pts.items()}
pairs = list(csv.DictReader(open(HERE / "draw_assignment.csv")))
reproduced = {(p["panel"], int(p["dot"])): (int(p["draw"]), float(p["a"]), float(p["b"])) for p in pairs}
short = {p: p.replace("tdTomato", "td") for p in PANELS}


def head(n, text):
    print(f"\n{n}. {text}")


# 1 -------------------------------------------------------------------------------------------
axes = list(csv.DictReader(open(HERE / "axes.csv")))
step = np.diff([float(a["y_pt"]) for a in axes])
head(1, "Reading the PDF.")
print(f"   {sum(len(v) for v in pts.values())} dots in 7 boxes: "
      + ", ".join(f"{short[p]} {len(pts[p])}" for p in PANELS))
print(f"   Six y-axis ticks (0 to 1); largest residual of the straight-line calibration "
      f"{max(abs(float(a['residual'])) for a in axes):.1e}; tick spacing {min(-step):.3f}-{max(-step):.3f} pt.")
print(f"   Tolerance used: {TOL:g} correlation units = {TOL / 0.2 * min(-step):.4f} pt.")

# 2 -------------------------------------------------------------------------------------------
head(2, "Which dots and draws the recipe accounts for.")
used = Counter()
for name, lo, hi, a, b, boxes in M.RANGES:
    ks = [int(p["draw"]) for p in pairs if p["run"] == name]
    used.update(ks)
    print(f"   {name:3s} draws {lo:4d}-{hi:4d} ({hi - lo + 1:3d}), {a:g} + {b:g}*u: {len(ks):3d} draws are paired with a dot, "
          f"{hi - lo + 1 - len(ks):2d} do not")
gaps, k = [], 0
while k < 2426:
    if k in used:
        k += 1
        continue
    j = k
    while j + 1 < 2426 and j + 1 not in used:
        j += 1
    if j - k + 1 >= 10:
        gaps.append(f"{k}-{j} ({j - k + 1})")
    k = j + 1
print(f"   Draws 0-1 and these stretches of 10 or more draws are paired with no dot: {', '.join(gaps)}.")
print(f"   Reproduced dots per box: " + ", ".join(
    f"{short[p]} {sum(1 for d in reproduced if d[0] == p)}/{len(pts[p])}" for p in PANELS))

# 3 -------------------------------------------------------------------------------------------
head(3, "Controls: the same matching with other seeds.")
best = {}
for seed in range(5480, 5500):
    if seed == 5489:
        continue
    u = np.random.RandomState(seed).random_sample(2426)
    n = 0
    for name, lo, hi, a, b, boxes in M.RANGES:
        for box in boxes:
            n += len(M.monotone_match(pts[box], a + b * u[lo:hi + 1]))
    best[seed] = n
print(f"   With seed 5489, {len(pairs) - 5} dots equal a draw of the ten runs (plus 5 repeated dots).")
print(f"   With seeds 5480-5499 (19 others), same runs, constants and tolerance: "
      f"{min(best.values())}-{max(best.values())} dots (mean {np.mean(list(best.values())):.1f}).")

# 4 -------------------------------------------------------------------------------------------
head(4, "Dots inside a run that are not reproduced: difference from the draw at their place.")
by_box = {}
for p in pairs:
    by_box.setdefault(p["panel"], []).append((int(p["dot"]), int(p["draw"]), p["run"]))
lines, n_round, n_x10, n_all = [], 0, 0, 0
for box in PANELS:
    rep = sorted(d for d in by_box.get(box, []) if not d[2].endswith("repeat"))
    taken = {d[1] for p in by_box.values() for d in p}
    for (d0, k0, r0), (d1, k1, r1) in zip(rep, rep[1:]):
        if d1 - d0 < 2 or r0 != r1:
            continue
        run = next(r for r in M.RANGES if r[0] == r0)
        free = [k for k in range(k0 + 1, k1) if k not in taken]
        for dot in range(d0 + 1, d1):
            n_all += 1
            v = pts[box][dot]
            cand = []
            for k in free:
                g = run[3] + run[4] * U[k]
                diff, ratio = v - g, v / g
                tag = ""
                if abs(diff - round(diff, 2)) < TOL and abs(diff) > 0.005:
                    tag = f"+{round(diff, 2):.2f}"
                elif min(abs(ratio - 10), abs(ratio - 100)) < 0.002 * ratio:
                    tag = f"x{round(ratio):d}"
                cand.append((k, g, diff, tag))
            hit = [c for c in cand if c[3]]
            if hit:
                n_round += 1
                n_x10 += hit[0][3].startswith("x")
            c = hit[0] if hit else (cand[0] if len(cand) == 1 else None)
            lines.append(f"   {short[box]:38s} dot {dot:3d} = {v:.5f}" + (
                f"; draw {c[0]}: {c[1]:.5f}, difference {c[2]:+.5f} {c[3]}" if c else
                f"; {len(free)} unused draws between its neighbours"))
print("\n".join(lines))
print(f"   {n_all} such dots; {n_round} equal the value of an unused draw in their place plus a two-decimal "
      f"constant ({n_round - n_x10}) or times 10 or 100 ({n_x10}), to within {TOL:g}.")

# 5 -------------------------------------------------------------------------------------------
head(5, "Dots before the first reproduced dot of each box, and repeated heights.")
for box in PANELS:
    first = min((d for (b, d) in reproduced if b == box), default=None)
    print(f"   {short[box]:38s} first reproduced dot {first}; dots 0-{first - 1} not reproduced" if first
          else f"   {short[box]}: none")
ys = [(float(r["y_pt"]), r["panel"], int(r["dot"])) for r in csv.DictReader(open(M.POINTS))]
runs = []
for i in range(len(ys)):
    for j in range(i + 1, len(ys)):
        L = 0
        while j + L < len(ys) and i + L < j and ys[i + L][0] == ys[j + L][0] and ys[i + L][1] == ys[j + L][1] \
                and ys[j + L][1] == ys[i][1]:
            L += 1
        if L >= 2 and not (i > 0 and ys[i - 1][0] == ys[j - 1][0] and ys[i - 1][1] == ys[j - 1][1]):
            runs.append((ys[i][1], ys[i][2], ys[j][2], L))
print(f"   Runs of 2 or more consecutive dots of a box drawn again later in the same box at the same "
      f"heights (to 0.0001 pt):")
for box, a, b, L in runs:
    print(f"     {short[box]}: dots {a}-{a + L - 1} repeated as dots {b}-{b + L - 1}")
same = Counter(round(y[0], 4) for y in ys)
shared = sum(n for n in same.values() if n > 1)
print(f"   {shared} of {len(ys)} dots share their exact height with another dot.")

# 6 -------------------------------------------------------------------------------------------
head(6, "The drawn boxes and whiskers against the plotted dots.")
page = fitz.open(HERE / "sources" / "13064_2024_194_MOESM4_ESM.pdf")[0]
a_cal = [float(a["tick_value"]) for a in axes]
slope, icept = np.polyfit([float(a["y_pt"]) for a in axes], a_cal, 1)
centres = [100.543, 282.004, 327.371, 372.734, 463.469, 508.832, 554.199]
drawn = {i: {} for i in range(7)}
for g in page.get_drawings():
    if g["type"] != "s" or abs((g.get("width") or 0) - 1.9512) > 0.01:
        continue
    for it in g["items"]:
        if it[0] == "re":
            r = it[1]
            i = int(np.argmin([abs((r.x0 + r.x1) / 2 - c) for c in centres]))
            drawn[i]["q1"], drawn[i]["q3"] = icept + slope * r.y1, icept + slope * r.y0
        elif it[0] == "l":
            p, q = it[1], it[2]
            i = int(np.argmin([abs((p.x + q.x) / 2 - c) for c in centres]))
            if abs(p.y - q.y) < 1e-6:
                drawn[i]["median"] = icept + slope * p.y
            else:
                drawn[i].setdefault("lines", []).append((icept + slope * max(p.y, q.y), icept + slope * min(p.y, q.y)))
print("   box: drawn Q1 / median / Q3 / whisker ends  |  from all plotted dots (MATLAB prctile)")
for i, box in enumerate(PANELS):
    d = drawn[i]
    ends = sorted(e for ln in d["lines"] for e in ln)
    w_lo, w_hi = ends[0], ends[-1]
    v = pts[box]
    q = np.percentile(v, [2, 25, 50, 75, 98], method="hazen")
    print(f"   {short[box]:38s} {d['q1']:.3f} / {d['median']:.3f} / {d['q3']:.3f} / {w_lo:.3f}-{w_hi:.3f}  |  "
          f"{q[1]:.3f} / {q[2]:.3f} / {q[3]:.3f} / {q[0]:.3f}-{q[4]:.3f}")

# 7 -------------------------------------------------------------------------------------------
head(7, "The significance marks (Kruskal-Wallis with Dunn-Sidak post hoc test, as the caption says).")
groups = [pts[p] for p in PANELS]
H, p_kw = stats.kruskal(*groups)
allv = np.concatenate(groups)
ranks = stats.rankdata(allv)
N = len(allv)
_, tie_counts = np.unique(allv, return_counts=True)
tie = np.sum(tie_counts ** 3 - tie_counts) / (12 * (N - 1))
idx = np.cumsum([0] + [len(g) for g in groups])
mean_rank = [ranks[idx[i]:idx[i + 1]].mean() for i in range(7)]
n_comp = 7 * 6 // 2
print(f"   Kruskal-Wallis over the 7 boxes: H = {H:.1f}, p = {p_kw:.1e}.")
for i, j, mark in [(1, 2, "n.s."), (4, 5, "n.s.")]:
    se = np.sqrt((N * (N + 1) / 12 - tie) * (1 / len(groups[i]) + 1 / len(groups[j])))
    z = (mean_rank[i] - mean_rank[j]) / se
    p = 2 * stats.norm.sf(abs(z))
    print(f"   {short[PANELS[i]]} vs {short[PANELS[j]]}: Dunn z = {z:.2f}, p = {p:.3f}, "
          f"Sidak-adjusted ({n_comp} comparisons) p = {1 - (1 - p) ** n_comp:.3f}; figure shows '{mark}'")

# 8 -------------------------------------------------------------------------------------------
head(8, "The Finding program in README.md uses the same split of draws as draw_assignment.csv.")
readme = (HERE / "README.md").read_text() if (HERE / "README.md").exists() else ""
strings = dict(re.findall(r"^(b\d+)\s*=\s*'([-npx]+)';", readme, re.M))
code = {"(-) vs. tdTomato(-)": "n", "(-) vs. tdTomato(+)": "p", "(+) vs. tdTomato(+)": "x"}
ok = 0
for idx_r, (name, lo, hi, a, b, boxes) in enumerate(M.RANGES, 1):
    s = ["-"] * (hi - lo + 1)
    for p in pairs:
        if p["run"] == name:
            s[int(p["draw"]) - lo] = next(c for t, c in code.items() if t in p["panel"])
    ok += strings.get(f"b{idx_r}") == "".join(s)
print(f"   {ok} of {len(M.RANGES)} label strings in the README equal those derived from draw_assignment.csv.")
