"""Regenerate the 'sd torsion' and 'sd elongation' columns of sheet [Fig. 4b] of the Source Data
workbook of Vinci et al., "Capturing ultrafast molecular motions and lattice dynamics in spin
crossover film using femtosecond diffraction methods", Nature Communications 16: 2043 (2025),
https://doi.org/10.1038/s41467-025-57202-0, from MATLAB's default random stream.

One stream of standard normal draws, z = randn(3361, 1) after rng(0) (= rng('default'): the
Mersenne Twister seeded with 5489, MATLAB's ziggurat transform for randn), is read in order:
    sd elongation = 0.025 + 0.015 * z[3183:3222]     (39 draws, one per time delay)
    sd torsion    = 0.4   + 0.15  * z[3322:3361]     (39 draws, one per time delay)
Positions are 0-based.  The values are published at full double precision (15 significant digits),
so they are compared to the generated values with a tolerance of 1e-12.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those).
checks.py compares the first draws with the values MATLAB documents; replay.m uses MATLAB's own
randn (or, in GNU Octave, the same re-implementation).

Run:  python replay.py     (needs only numpy; exits non-zero unless every cell reproduces)
Writes compare.csv.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC11868369-fig4b-source-data.csv"
N_DRAWS = 3361
TOL = 1e-12

R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# column, first stream position (0-based), n, a, b      value = a + b * z
BLOCKS = [
    ("sd elongation", 3183, 39, 0.025, 0.015),
    ("sd torsion", 3322, 39, 0.4, 0.15),
]


def main():
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    z = matlab_randn(N_DRAWS)
    gen = {}
    for col, start, n, a, b in BLOCKS:
        gen[col] = a + b * z[start:start + n]
    out, n_ok, n_all = [], 0, 0
    for i, r in enumerate(rows):
        rec = {"row": i + 2, "time delay (ps)": r["time delay (ps)"]}
        for col, start, n, a, b in BLOCKS:
            p, g = float(r[col]), float(gen[col][i])
            d = p - g
            rec[f"{col}_published"] = repr(p)
            rec[f"{col}_generated"] = repr(g)
            rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
            n_all += 1
            n_ok += abs(d) <= TOL
        out.append(rec)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    for col, start, n, a, b in BLOCKS:
        k = sum(abs(float(r[col]) - float(gen[col][i])) <= TOL for i, r in enumerate(rows))
        print(f"{col}: {k} of {len(rows)} reproduced (z[{start}:{start + n}], {a} + {b} * z)")
    worst = max(abs(float(r[f"{c}_published"]) - float(r[f"{c}_generated"])) for r in out for c, *_ in BLOCKS)
    print(f"\nlargest |published - generated|: {worst:.2e}")
    print(f"{n_ok} of {n_all} cells reproduced.")
    sys.exit(0 if n_ok == n_all else 1)


if __name__ == "__main__":
    main()
