"""Write the dots replay.py does not reproduce, one column per box in drawing order, for an
independent `rngdetect screen` (CPU, default matchers, all indexed generators and seeds)."""
import csv
from itertools import zip_longest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
POINTS = REPO / "Neural-Development-2024-PMC11452936-10.1186--s13064-024-00194-2-hydra-correlation-coefficients.csv"

done = {(r["panel"], r["dot"]) for r in csv.DictReader(open(REPO / "compare.csv"))}
cols = {}
for r in csv.DictReader(open(POINTS)):
    if (r["panel"], r["dot"]) not in done:
        name = r["panel"].replace(" | ", " ").replace("tdTomato", "td").replace(" vs. ", "_")
        cols.setdefault(name, []).append(f"{float(r['correlation_coefficient']):.6f}")
with open(HERE / "unreproduced_dots.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(list(cols))
    for row in zip_longest(*cols.values(), fillvalue=""):
        w.writerow(row)
print({k: len(v) for k, v in cols.items()})
