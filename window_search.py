"""Search every numeric column of the Source Data workbook for windows of MATLAB's default stream
(seed 5489 / rng(0): randn and rand, first 8000 draws; legacy randn/rand variants not tried here).
A column x matches a window s when the Pearson correlation of x and s is > 0.999 (x = a + b*s).
Columns are tried whole, without the first row, and as their first/last 8..K cells.
Needs the workbook in sources/ (openpyxl) and prints the best correlation per column.
Usage: python window_search.py > screen/window_search.txt
"""
import sys
from pathlib import Path
import numpy as np
import openpyxl
from replay import matlab_randn

HERE = Path(__file__).resolve().parent
NZ = 8000


def best_corr(x, s):
    """max |corr| of x against every window of s of len(x); returns (rho, offset)."""
    n = len(x)
    if n < 8 or np.std(x) == 0:
        return 0.0, -1
    xc = (x - x.mean()) / x.std()
    cs = np.concatenate([[0], np.cumsum(s)])
    cs2 = np.concatenate([[0], np.cumsum(s * s)])
    m = len(s) - n + 1
    mu = (cs[n:n + m] - cs[:m]) / n
    var = (cs2[n:n + m] - cs2[:m]) / n - mu ** 2
    nfft = 1 << int(np.ceil(np.log2(len(s) + n)))
    cc = np.fft.irfft(np.fft.rfft(s, nfft) * np.conj(np.fft.rfft(xc, nfft)), nfft)[:m]
    rho = cc / n / np.sqrt(np.maximum(var, 1e-300))
    j = int(np.argmax(np.abs(rho)))
    return float(abs(rho[j])), j


def columns(wb):
    for ws in wb:
        rows = list(ws.iter_rows(values_only=True))
        for c in range(ws.max_column):
            col = []
            for r in rows:
                v = r[c] if c < len(r) else None
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    col.append(float(v))
                else:
                    col.append(None)
            runs, cur = [], []
            for v in col + [None]:
                if v is None:
                    if len(cur) >= 8:
                        runs.append(cur)
                    cur = []
                else:
                    cur.append(v)
            for i, run in enumerate(runs):
                head = [str(r[c]) for r in rows[:2] if c < len(r) and r[c] is not None]
                yield ws.title, openpyxl.utils.get_column_letter(c + 1), i, "/".join(head), np.array(run)


def main():
    wb = openpyxl.load_workbook(HERE / "sources" / "41467_2025_57202_MOESM9_ESM.xlsx", data_only=True)
    z = matlab_randn(NZ)
    u = np.random.RandomState(5489).random_sample(NZ)
    hits = 0
    for sheet, letter, i, head, x in columns(wb):
        best = (0, "", -1)
        for variant, xx in (("all", x), ("skip1", x[1:]), ("head8-40", x[:min(len(x), 40)]), ("tail8-40", x[-min(len(x), 40):])):
            for name, s in (("randn", z), ("rand", u)):
                rho, off = best_corr(xx, s)
                if rho > best[0]:
                    best = (rho, f"{name}/{variant}", off)
        flag = "  <== MATCH" if best[0] > 0.999 else ""
        hits += best[0] > 0.999
        print(f"{sheet!r:22} col {letter:3} run{i} n={len(x):5d} [{head[:28]}] best |rho|={best[0]:.4f} {best[1]} offset={best[2]}{flag}")
    print(f"\ncolumn runs with |rho| > 0.999: {hits}")


if __name__ == "__main__":
    main()
