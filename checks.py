"""Consistency checks on the Fig. 4b source data that need no generator beyond replay.py's
re-implementation of MATLAB's randn.  Run:  python checks.py"""
import csv
import math
import re
from pathlib import Path

import numpy as np

from replay import BLOCKS, matlab_randn

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "PMC11868369-fig4b-source-data.csv", encoding="utf-8")))
col = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
z = matlab_randn(3361)

print("1. The re-implemented randn matches MATLAB's documented rng('default') output")
doc = [0.5377, 1.8339, -2.2588, 0.8622]
print("   first draws:", " ".join(f"{v:.4f}" for v in z[:4]), "(MATLAB documents", " ".join(map(str, doc)) + ")")
assert np.allclose(z[:4], doc, atol=5e-5)

print("\n2. Standardised values (published - a) / b of the two columns")
for name, start, n, a, b in BLOCKS:
    s = (col[name] - a) / b
    print(f"   {name}: n={n}, mean {s.mean():+.3f}, sd {s.std(ddof=1):.3f}, min {s.min():+.3f}, max {s.max():+.3f};"
          f" published values <= 0: {int((col[name] <= 0).sum())}; draws below {-a / b:+.3f} (would be negative): {int((s < -a / b).sum())}")
    print(f"      expected number of negative values among {n} N({a}, {b}) draws: {n * 0.5 * math.erfc(a / b / math.sqrt(2)):.2f}")

print("\n3. Smoothness: lag-1 autocorrelation of each column in row (time-delay) order")
for k in ("torsion", "elongation", "sd torsion", "sd elongation"):
    x = col[k] - col[k].mean()
    print(f"   {k:14s} {float((x[:-1] * x[1:]).sum() / (x * x).sum()):+.2f}")
print("   (the measured 'torsion' and 'elongation' series are smooth; the two 'sd' columns are not)")

print("\n4. Do the 'sd' columns follow the plotted parameters?")
r = lambda u, v: float(np.corrcoef(u, v)[0, 1])
print(f"   corr(sd torsion, |torsion|)        = {r(col['sd torsion'], abs(col['torsion'])):+.2f}")
print(f"   corr(sd elongation, |elongation|)  = {r(col['sd elongation'], abs(col['elongation'])):+.2f}")
print(f"   corr(sd torsion, sd elongation)    = {r(col['sd torsion'], col['sd elongation']):+.2f}")
t = col["time delay (ps)"]
pre, post = t < 0, t > 0.5
for k in ("sd torsion", "sd elongation"):
    print(f"   {k}: mean before time zero {col[k][pre].mean():.4f} (n={pre.sum()}), mean after +0.5 ps {col[k][post].mean():.4f} (n={post.sum()})")

print("\n5. Stream positions (0-based draws of rng(0); randn)")
(n1, s1, m1, _, _), (n2, s2, m2, _, _) = BLOCKS
print(f"   {n1}: {s1}-{s1 + m1 - 1};  {n2}: {s2}-{s2 + m2 - 1};  unused draws between the blocks: {s2 - (s1 + m1)}"
      f" (positions {s1 + m1}-{s2 - 1});  draws before the first block: {s1}")
print("   The block order in the stream (elongation, then torsion) is the reverse of the column order in the sheet.")

print("\n6. Precision of the published cells (significant digits in the stored number)")
for k in ("torsion", "elongation", "sd torsion", "sd elongation"):
    d = [len(re.sub(r"^0\.0*|^-0\.0*|\.", "", re.sub(r"e.*", "", r[k].lstrip("-")))) for r in rows]
    print(f"   {k:14s} digits per cell: min {min(d)}, max {max(d)}  (values are not rounded for display)")

print("\n7. Other columns of the workbook (screen/window_search.txt, made by window_search.py)")
p = HERE / "screen" / "window_search.txt"
if p.exists():
    lines = p.read_text().splitlines()
    runs = [l for l in lines if "best |rho|" in l]
    best = [(float(re.search(r"best \|rho\|=([0-9.]+)", l).group(1)), l) for l in runs]
    hits = [l for v, l in best if v > 0.999]
    print(f"   column runs of >= 8 numbers searched: {len(runs)}; with |corr| > 0.999 against a window of rand/randn: {len(hits)}")
    for l in hits:
        print("     ", l.split("  <==")[0].strip())
    nxt = sorted(best, reverse=True)[len(hits)]
    print(f"   next best |corr| over all other runs: {nxt[0]:.4f}  ({nxt[1].split('best')[0].strip()})")
else:
    print("   screen/window_search.txt not found (needs sources/ workbook; python window_search.py)")
