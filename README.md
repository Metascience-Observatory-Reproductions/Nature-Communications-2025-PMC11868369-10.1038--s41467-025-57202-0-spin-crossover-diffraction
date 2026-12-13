# Reproducing data in "Capturing ultrafast molecular motions and lattice dynamics in spin crossover film using femtosecond diffraction methods" with a random number generator

**Summary**

- Two columns of the Source Data sheet [Fig. 4b], `sd torsion` and `sd elongation` (39 cells each, 78 in total), equal the output of MATLAB's default random stream (`rng(0)`, `randn`), scaled to a fixed mean and spread. All 78 cells reproduce to within 1.5e-15 (the cells are stored with 13–15 significant digits).
- Recipe: `sd elongation = 0.025 + 0.015·z` and `sd torsion = 0.4 + 0.15·z`, with `z` consecutive normal draws (positions 3183–3221 and 3322–3360 of one stream).
- The paper presents these columns as the error bars of the two plotted structural parameters: "Error bars represent the full-width at half-maximum (FWHM) of the global maximum peaks of the Pearson correlation coefficient in reaction coordinate space" (Fig. 4 legend). It does not say they were generated.
- The two columns next to them in the same sheet (`torsion`, `elongation`) are smooth series that do not match any window of the stream; the two `sd` columns are not smooth (lag-1 autocorrelation +0.13 and −0.01, against +0.94 for both measured series), and no other column of the workbook matched.

## Paper

Doriana Vinci, Karl Ridier, Fengfeng Qi, Fernando Ardana-Lamas, Peter Zalden, Lai Chung Liu, Tobias Eklund, Mads Sielemann Jakobsen, Robin Schubert, Dmitry Khakhulin, Carsten Deiter, Nicolas Bottin, Hazem Yousef, David von Stetten, Piotr Łaski, Radosław Kamiński, Katarzyna N. Jarzembska, Rachel F. Wallick, Till Stensitzki, Renske M. van der Veen, Henrike M. Müller-Werkmeister, Gábor Molnár, Dao Xiang, Christopher Milne, Maciej Lorenc, Yifeng Jiang.
"Capturing ultrafast molecular motions and lattice dynamics in spin crossover film using femtosecond diffraction methods". *Nature Communications* 16, 2043 (2025).
DOI: [10.1038/s41467-025-57202-0](https://doi.org/10.1038/s41467-025-57202-0) · Europe PMC: [PMC11868369](https://europepmc.org/article/PMC/PMC11868369)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The values are in the paper's Source Data workbook (`41467_2025_57202_MOESM9_ESM.xlsx`, sheet `Fig. 4b`, 39 rows, one per time delay from −1.1 to 2.0001 ps), which is listed as "Source data" in the article. Its columns are `time delay (ps)`, `torsion`, `elongation`, `sd torsion` and `sd elongation`. `PMC11868369-fig4b-source-data.csv` is a transcription of the whole sheet (all 39 rows, full stored precision).

What the paper says Fig. 4b is: "Temporal evolution of the Fe−ligand distance (average length of the Fe−N coordination bonds, green open circles) and of the ligand rotation (average N−Fe−N angles, purple open circles) in the ultrafast timescale (from −1 to + 2 ps)" (Fig. 4 legend). In the figure the two parameters appear with shaded bands around the points; the legend calls them "Error bars". The main text says the structures come from a fit: "The parameterized molecular model determines the best fit structure of 1 at each time delay by maximizing the correlation between the experimental and simulated diffraction intensities" (Results). Data availability: "The reduced experimental data that supports the findings of this study are available within the article and its Supplementary Information files." and "Source data are provided with this paper." The article does not mention MATLAB or any random-number use.

## Finding

```matlab
rng(0);                          % = rng('default')
z = randn(3361, 1);
sd_elongation = 0.025 + 0.015 * z(3184:3222);   % 1-based; draws 3183-3221 counting from 0
sd_torsion    = 0.4   + 0.15  * z(3323:3361);   % 1-based; draws 3322-3360 counting from 0
```

- **Distributions.** Both columns are normal draws with round parameters (mean 0.025, sd 0.015 for `sd elongation`; mean 0.4, sd 0.15 for `sd torsion`). The standardised published values have mean +0.228 and −0.017 and sd 0.923 and 0.997 (`checks.py` item 2).
- **No clipping.** No cell is negative or zero, so the replay needs no absolute value, floor or cap.
- **Stream positions.** The `sd elongation` block comes first in the stream (draws 3183–3221), then 100 draws that no published cell uses (3222–3321), then `sd torsion` (3322–3360). The stream order is the reverse of the column order in the sheet.
- **Precision.** The cells are stored at 13–15 significant digits, so the match is at essentially full double precision (largest difference 1.5e-15), not at a rounded print.
- The paper does not say these values were simulated or generated.

Run `python replay.py`; it prints

```
sd elongation: 39 of 39 reproduced (z[3183:3222], 0.025 + 0.015 * z)
sd torsion: 39 of 39 reproduced (z[3322:3361], 0.4 + 0.15 * z)

largest |published - generated|: 1.50e-15
78 of 78 cells reproduced.
```

`replay.m` (MATLAB or GNU Octave) prints `78 of 78 cells reproduced.` as its last line.

## Published vs generated values

Both columns are shown at 15 significant digits; the last digit can differ by floating-point rounding. All 39 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">time delay (ps)</th><th colspan="2">sd elongation</th><th colspan="2">sd torsion</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>-1.1</td><td>0.0176763867452807</td><td>0.0176763867452807</td><td>0.187038726490263</td><td>0.187038726490263</td></tr>
<tr><td>3</td><td>-1.0001</td><td>0.0409057648646235</td><td>0.0409057648646235</td><td>0.36945458595587</td><td>0.369454585955871</td></tr>
<tr><td>4</td><td>-0.99988</td><td>0.0169276904243495</td><td>0.0169276904243496</td><td>0.402686960079525</td><td>0.402686960079526</td></tr>
<tr><td>5</td><td>-0.90007</td><td>0.0516600651164026</td><td>0.0516600651164026</td><td>0.41505271590567</td><td>0.41505271590567</td></tr>
<tr><td colspan="6">… rows 6–37 in compare.csv …</td></tr>
<tr><td>38</td><td>1.8992</td><td>0.0248223129087279</td><td>0.0248223129087278</td><td>0.177538044453908</td><td>0.177538044453909</td></tr>
<tr><td>39</td><td>1.9991</td><td>0.0368425053022378</td><td>0.0368425053022379</td><td>0.384026813150992</td><td>0.384026813150992</td></tr>
<tr><td>40</td><td>2.0001</td><td>0.00394626691806275</td><td>0.0039462669180627</td><td>0.436789590483683</td><td>0.436789590483684</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The randn re-implementation is right.** Its first four draws are 0.5377, 1.8339, −2.2588, 0.8622, the values MATLAB documents for `rng('default')`.
2. **Standardised values look like draws.** `(published − a)/b` has mean +0.228 / −0.017 and sd 0.923 / 0.997 for the elongation / torsion columns (n = 39 each); the minima are −1.648 and −1.968, so no value is at or below zero.
3. **The `sd` columns are not smooth in time.** Lag-1 autocorrelation in row order: `torsion` +0.94, `elongation` +0.94, `sd torsion` +0.13, `sd elongation` −0.01. Error bars derived from fits at neighbouring time delays need not be smooth, so this is only descriptive.
4. **They do not track the plotted parameters.** corr(`sd torsion`, |`torsion`|) = +0.06; corr(`sd elongation`, |`elongation`|) = +0.31; corr(`sd torsion`, `sd elongation`) = −0.10. Mean `sd elongation` is 0.0222 before time zero (n = 14) and 0.0312 after +0.5 ps (n = 19); mean `sd torsion` is 0.4262 and 0.4141.
5. **Nothing else in the workbook matches.** `window_search.py` correlated every run of at least 8 numbers in all 14 sheets (97 runs) with every window of the first 8,000 MATLAB `randn` and `rand` draws (whole, without the first row, and first/last cells). Only these two columns reach |r| > 0.999; the next best is 0.842 (a 21-cell column, `screen/window_search.txt`). In particular `torsion` and `elongation` of the same sheet are not draws.
6. **Precision.** Stored cells carry 13–15 significant digits (`checks.py` item 6).

## Not explained

- **The 100 unused draws** (3222–3321) and the 3,183 draws before the first block. A program that drew other quantities in between, or called `randn` repeatedly, would leave such gaps; we could not identify them from the workbook.
- **Why the columns equal draws.** The values may be placeholder error bars, an illustration, or the output of a procedure we could not see. The repository cannot distinguish these.
- **Supplementary Fig. 5 data** (sheet `Supple. Fig.5 `) holds one Pearson-correlation curve per panel (201 points each) with no time-delay label, so the per-time-delay FWHM the legend describes cannot be recomputed from the workbook.
- The Supplementary Information PDF (Notes 3–4, Supplementary Fig. 5) was not available to us.

## Open checks

- Whether the shaded bands in Fig. 4b are drawn from these two columns (not checked point by point).
- Whether the FWHM values recomputed from the full set of per-delay Pearson correlation maps agree with the published columns (needs the authors' correlation maps).
- Whether an earlier version (preprint, thesis) of this work exists with a different version of the sheet. We searched the article XML for preprint or thesis references and found none; we could not search external sources.

## Technical notes

- Seed 0 in MATLAB's `rng(0)` is the Mersenne Twister initialised with 5489 (the `rng('default')` generator). `randn` uses the Marsaglia–Tsang ziggurat (256 layers) on 32-bit words, two words per attempt plus extra words in the wedge and tail branches; the number of words consumed per draw is therefore not constant.
- MATLAB's `randn` is not publicly specified. `replay.py` rebuilds it on NumPy's `RandomState(5489)` words (`checks.py` item 1 shows that its first draws equal the ones MATLAB documents; it was not compared with a MATLAB run for this paper). `replay.m` uses MATLAB's own `randn`; under Octave, whose `randn` is a different algorithm, it loads `mt19937_seed5489_state.txt` into `zig_randn_from_state.m`, which implements the same ziggurat.
- The generic note in "Generator details" that normal draws use NumPy's polar method applies to NumPy streams; this stream is MATLAB's ziggurat, as described above. `rngdetect_replay_kit/` uses draws exported from MATLAB into text files, whereas `replay.py` regenerates them.
- Stream positions are 0-based in `replay.py` and 1-based in `replay.m`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-15).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2025_57202_MOESM9_ESM.xlsx [Fig. 4b], column 'sd torsion' | `matlab:normal`, seed 0, value = `0.4 + 0.15 * draw` | — | 3322–3360 | 39 of 39 |
| F1B2 | 41467_2025_57202_MOESM9_ESM.xlsx [Fig. 4b], column 'sd elongation' | `matlab:normal`, seed 0, value = `0.025 + 0.015 * draw` | — | 3183–3221 | 39 of 39 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `PMC11868369-fig4b-source-data.csv` | transcription of sheet `Fig. 4b` of the Source Data workbook |
| `replay.py` | NumPy-only regeneration of the 78 cells; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `compare.csv` | published, generated (exact) and difference for every cell |
| `checks.py` | the supporting observations above |
| `window_search.py`, `screen/window_search.txt` | search of every workbook column for stream windows, and its output (needs the workbook in `sources/`) |
| `readme_table.py` | builds the table above from `compare.csv` |
| `requirements.txt` | `numpy` |
| `sources/` | downloaded material (the Source Data workbook); not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This research was supported by the R&D project “XTRAS” in EuXFEL (D.V. and Y.J.), and received financial support from the Agence Nationale de la Recherche (Project SCOPOL, ANR-22-CE09-0019) (K.R.), (Project MULTICROS, ANR-19-CE29-0018) (M.L.). [...] D.X. acknowledges support from the National Natural Science Foundation of China (grants No. 11925505 and 12335010) and from the New Cornerstone Science Foundation through the XPLORER PRIZE. The UED experiment was supported by the Shanghai soft X-ray free-electron laser facility. P.Ł., R.K., and K.N.J. thank the National Science Centre (Poland) (SONATA: grant No. 2016/21/D/ST4/03753, and SONATA BIS: grant No. 2020/38/E/ST4/00400, programs) and Ministry of Science and Higher Education (Poland) (agreement No. 2022/WK/13) for financial support. R.M.V. acknowledges funding by the Initiative and Networking Fund of the Helmholtz Association. R.W. acknowledges funding from the German Academic Exchange Service (DAAD). H.M. acknowledges generous funding by the Deutsche Forschungsgemeinschaft (DFG, German Research Foundation) under Germany's Excellence Strategy (EXC 2008/1 – 390540038, UniSysCat) and within SFB/CRC 1636, ID 510943930 - project A01." The Funding section adds only "Open Access funding enabled and organized by Projekt DEAL."
