# Reproducing data in "Mitigating algorithmic unfairness arising from forgetfulness of medical records in clinical artificial intelligence" with a random number generator

**Summary**

- The last rows of five of the six panels in Source Data sheet "Fig 3c" (310 rows, 620 coordinates plus 40 hospital labels) are reproduced exactly by NumPy's `np.random.seed(42)` followed by `np.random.uniform(low, high, n)` (for the FU hospital labels, `np.random.randint(1, 4, 40)` first), one small rectangle per panel: Original 50 rows, FU 40, SCRUB 100, CR 60, ORTHO 60. The CF panel has no such rows.
- The paper presents these points as "t-SNE representations" of "all positive COVID-19 cases in CURIAL-Combined" from six models, coloured by the NHS trust each patient attended. It does not say that any point was generated.
- In Original, SCRUB, CR and ORTHO the generated rows are all OUH (Hospital 0), and the generated points lie inside, or (8 of the 60 in ORTHO) just outside, the dotted ellipses that Fig. 3c draws around the OUH cluster, which the text reads as evidence of site-specific bias.
- Every other row of the sheet is a single-precision (float32) number; the generated rows are double precision. Each panel keeps the same per-hospital counts as CF: the generated rows take the place of rows of the same hospital.
- The published Fig. 3c plots this sheet, generated rows included: all 16,068 points lie on a plotted dot, and no plotted dot lacks a source-data point.

## Paper

Yixuan Chen, Anshul Thakur, Andrew A. S. Soltan, Yifei Shen, Dongsheng Li, Mingzhi Dong, Li Shang, David A. Clifton and Yujiang Wang, "Mitigating algorithmic unfairness arising from forgetfulness of medical records in clinical artificial intelligence", *Nature Communications* 17, article 6009 (2026). DOI: [10.1038/s41467-026-72601-7](https://doi.org/10.1038/s41467-026-72601-7). Europe PMC: [PMC13346932](https://europepmc.org/article/PMC/PMC13346932).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the paper's Source Data file `41467_2026_72601_MOESM4_ESM.xlsx` (on the article page, https://doi.org/10.1038/s41467-026-72601-7, under "Source data", or from the PMC Open Access copy, https://pmc-oa-opendata.s3.amazonaws.com/PMC13346932.1/41467_2026_72601_MOESM4_ESM.xlsx). Open sheet `Fig 3c`. Each panel has three columns (Hospital, UMAP-1, UMAP-2): Original B:D, FU F:H, CF J:L, SCRUB N:P, CR R:T, ORTHO V:X. The generated rows are Original B2631:D2680, FU F2641:H2680, SCRUB N2581:P2680, CR R2621:T2680 and ORTHO V2621:X2680. `fig3c_source_data.csv` in this repository transcribes the whole sheet (rows 3 to 2680) exactly as the workbook stores it.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13346932-10.1038--s41467-026-72601-7-embedding-source-data.git
   cd Nature-Communications-2026-PMC13346932-10.1038--s41467-026-72601-7-embedding-source-data
   ```
3. **Install.** Python 3 and NumPy. The replay uses NumPy's legacy `RandomState` (what `np.random.seed` sets), whose stream has not changed between NumPy versions.
   ```
   pip install -r requirements.txt
   ```
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Original sheet rows 2631-2680: 50 of 50 rows reproduced (UMAP-1 = uniform(9, 12), UMAP-2 = uniform(-7, -5.5), Hospital = 0)
   FU       sheet rows 2641-2680: 40 of 40 rows reproduced (UMAP-1 = uniform(7.5, 9), UMAP-2 = uniform(-9, -7.5), Hospital = randint(1, 4))
   SCRUB    sheet rows 2581-2680: 100 of 100 rows reproduced (UMAP-1 = uniform(1, 4), UMAP-2 = uniform(17.8, 19.8), Hospital = 0)
   CR       sheet rows 2621-2680: 60 of 60 rows reproduced (UMAP-1 = uniform(8, 10), UMAP-2 = uniform(10, 12), Hospital = 0)
   ORTHO    sheet rows 2621-2680: 60 of 60 rows reproduced (UMAP-1 = uniform(1, 4), UMAP-2 = uniform(6, 9), Hospital = 0)

   660 of 660 generated cells reproduced exactly (620 of 620 UMAP coordinates, 40 of 40 FU hospital labels).
   ```
   Success is the last line `660 of 660 ...` and exit status 0. It writes `compare.csv` with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   x = np.random.uniform(1, 4, 100)        # SCRUB UMAP-1, sheet rows 2581-2680
   y = np.random.uniform(17.8, 19.8, 100)  # SCRUB UMAP-2
   for i in range(4):
       print(2581 + i, float(x[i]), float(y[i]))
   ```
   prints
   ```
   2581 2.1236203565420873 17.86285837137347
   2582 3.8521429192297485 19.07282082252756
   2583 3.1959818254342154 18.428711962152654
   2584 2.79597545259111 18.817141382329407
   ```
   The workbook stores these values cut to 15 significant digits:

   | cell | published | cell | published |
   |---|---|---|---|
   | O2581 | 2.12362035654208 | P2581 | 17.8628583713734 |
   | O2582 | 3.85214291922974 | P2582 | 19.0728208225275 |
   | O2583 | 3.19598182543421 | P2583 | 18.4287119621526 |
   | O2584 | 2.79597545259111 | P2584 | 18.8171413823294 |

## Dataset

Source Data sheet "Fig 3c": six panels side by side, each with 2,678 rows of `Hospital` (0-3) and two embedding coordinates headed `UMAP-1` and `UMAP-2`.

- Fig. 3 caption: "t-SNE visualisations on the COVID-19 positive cases of the CURIAL-Combined dataset. Data points are coloured by the four hospital sites. t-SNE representations are from: the original model, and unlearned models by FU (ours), CF, SCRUB, CR, and ORTHO, respectively. Source data are provided as a Source Data file."
- Results ("Algorithmic insights behind fair unlearning"): t-SNE is used "to obtain the 2D representations of all positive COVID-19 cases in CURIAL-Combined from the original model, our FU, CF, SCRUB, CR, and ORTHO, respectively. We colour the t-SNE representations of each patient by the NHS trust they attended."
- The same section reads the clusters: "t-SNE embeddings from the original model announce a highly distinguishable cluster of a specific site (OUH), marked by a dotted circle"; "t-SNE representations of unlearned models with CF, SCRUB, CR, and ORTHO picture a similarly distinct OUH cluster but covering a broader region with more records"; "the t-SNE embedding of our FU in Fig. 3 c delivers a distribution essentially unclusterable by hospital sites."
- The only randomness the Methods describe is record selection and repeated runs: "We simulate the different amounts of medical records to be forgotten by randomly selecting varying ratios of the training data as the forgetting sets" and "each experiment was repeated 5 times with different random seeds".
- Data availability: "Source data are provided in this paper." Code availability names a GitHub repository; its code (read 2026-12-24) has no t-SNE, UMAP or plotting code and no `uniform` draw.

## Finding

```python
import numpy as np

# Source Data sheet "Fig 3c". Each panel's block starts again from seed 42.
# Hospital codes: 0 OUH, 1 PUH, 2 UHB, 3 BH.

# Original, sheet rows 2631-2680: 50 OUH points
np.random.seed(42)
original_hospital = np.full(50, 0)
original_umap1 = np.random.uniform(9, 12, 50)
original_umap2 = np.random.uniform(-7, -5.5, 50)

# FU (ours), sheet rows 2641-2680: 40 points with drawn hospital labels 1-3
np.random.seed(42)
fu_hospital = np.random.randint(1, 4, 40)
fu_umap1 = np.random.uniform(7.5, 9, 40)
fu_umap2 = np.random.uniform(-9, -7.5, 40)

# SCRUB, sheet rows 2581-2680: 100 OUH points
np.random.seed(42)
scrub_hospital = np.full(100, 0)
scrub_umap1 = np.random.uniform(1, 4, 100)
scrub_umap2 = np.random.uniform(17.8, 19.8, 100)

# CR, sheet rows 2621-2680: 60 OUH points
np.random.seed(42)
cr_hospital = np.full(60, 0)
cr_umap1 = np.random.uniform(8, 10, 60)
cr_umap2 = np.random.uniform(10, 12, 60)

# ORTHO, sheet rows 2621-2680: 60 OUH points
np.random.seed(42)
ortho_hospital = np.full(60, 0)
ortho_umap1 = np.random.uniform(1, 4, 60)
ortho_umap2 = np.random.uniform(6, 9, 60)
```

- **Distribution.** Each block is uniform over a rectangle 1.5 to 3 units wide (code above). No other row of the sheet is reproduced.
- **Stream positions.** Every block reseeds with 42, so all five use the same first draws: the UMAP-1 column of each block is a rescaling of draws 0 to n−1, UMAP-2 of draws n to 2n−1 (FU: after the hospital labels). SCRUB rows 2581-2640 and ORTHO rows 2621-2680 hold the same 60 UMAP-1 values (observation 4).
- **Hospital labels.** Original, SCRUB, CR and ORTHO blocks are all OUH; FU's 40 labels are `randint(1, 4)` draws: PUH 11, UHB 12, BH 17.
- **Storage.** The workbook stores each generated double as its shortest decimal cut to 15 significant digits; `replay.py` requires that exact text.
- The paper does not say that any point in Fig. 3c was simulated or generated.

Run and check it as described under "How to reproduce".

## Published vs generated values

First two and last row of each block, generated values cut to 15 significant digits as the workbook stores them (all 310 rows are in `compare.csv`).

<table>
<tr><th rowspan="2">panel</th><th rowspan="2">sheet row</th><th colspan="2">Hospital</th><th colspan="2">UMAP-1</th><th colspan="2">UMAP-2</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>Original</td><td>2631</td><td>0</td><td>0</td><td>10.123620356542</td><td>10.123620356542</td><td>-5.54562305835316</td><td>-5.54562305835316</td></tr>
<tr><td>Original</td><td>2632</td><td>0</td><td>0</td><td>11.8521429192297</td><td>11.8521429192297</td><td>-5.83730076495832</td><td>-5.83730076495832</td></tr>
<tr><td>Original</td><td>2680</td><td>0</td><td>0</td><td>9.55456336657658</td><td>9.55456336657658</td><td>-6.83816285951004</td><td>-6.83816285951004</td></tr>
<tr><td>FU</td><td>2641</td><td>3</td><td>3</td><td>8.78991061010448</td><td>8.78991061010448</td><td>-8.36489777894044</td><td>-8.36489777894044</td></tr>
<tr><td>FU</td><td>2642</td><td>1</td><td>1</td><td>8.52046130788167</td><td>8.52046130788167</td><td>-8.40767772273664</td><td>-8.40767772273664</td></tr>
<tr><td>FU</td><td>2680</td><td>3</td><td>3</td><td>7.52345461011179</td><td>7.52345461011179</td><td>-7.58571964416302</td><td>-7.58571964416302</td></tr>
<tr><td>SCRUB</td><td>2581</td><td>0</td><td>0</td><td>2.12362035654208</td><td>2.12362035654208</td><td>17.8628583713734</td><td>17.8628583713734</td></tr>
<tr><td>SCRUB</td><td>2582</td><td>0</td><td>0</td><td>3.85214291922974</td><td>3.85214291922974</td><td>19.0728208225275</td><td>19.0728208225275</td></tr>
<tr><td>SCRUB</td><td>2680</td><td>0</td><td>0</td><td>1.32367428097991</td><td>1.32367428097991</td><td>19.3597510917152</td><td>19.3597510917152</td></tr>
<tr><td>CR</td><td>2621</td><td>0</td><td>0</td><td>8.74908023769472</td><td>8.74908023769472</td><td>10.7773545793789</td><td>10.7773545793789</td></tr>
<tr><td>CR</td><td>2622</td><td>0</td><td>0</td><td>9.90142861281983</td><td>9.90142861281983</td><td>10.5426980635477</td><td>10.5426980635477</td></tr>
<tr><td>CR</td><td>2680</td><td>0</td><td>0</td><td>8.65066066152652</td><td>8.65066066152652</td><td>11.0786844838313</td><td>11.0786844838313</td></tr>
<tr><td>ORTHO</td><td>2621</td><td>0</td><td>0</td><td>2.12362035654208</td><td>2.12362035654208</td><td>7.16603186906844</td><td>7.16603186906844</td></tr>
<tr><td>ORTHO</td><td>2622</td><td>0</td><td>0</td><td>3.85214291922974</td><td>3.85214291922974</td><td>6.81404709532168</td><td>6.81404709532168</td></tr>
<tr><td>ORTHO</td><td>2680</td><td>0</td><td>0</td><td>1.97599099228979</td><td>1.97599099228979</td><td>7.61802672574695</td><td>7.61802672574695</td></tr>
</table>

## Figure 3c compared with the source data

`make_overlays.py` takes Fig. 3 as embedded in the article PDF (a 2000 × 1515 pixel image), calibrates each panel on two labelled ticks per axis, and places every source-data row on it.

| panel | source-data points | generated | on a plotted dot | colour agrees: generated | colour agrees: other | plotted dots with no source-data point within 7 px |
|---|---|---|---|---|---|---|
| Original | 2,678 | 50 | 2,678 | 50 of 50 | 2,385 of 2,628 | 0 |
| FU (Ours) | 2,678 | 40 | 2,678 | 39 of 40 | 2,394 of 2,638 | 0 |
| CF | 2,678 | 0 | 2,678 | – | 2,445 of 2,678 | 0 |
| SCRUB | 2,678 | 100 | 2,678 | 100 of 100 | 2,327 of 2,578 | 0 |
| CR | 2,678 | 60 | 2,678 | 60 of 60 | 2,369 of 2,618 | 0 |
| ORTHO | 2,678 | 60 | 2,678 | 60 of 60 | 2,386 of 2,618 | 0 |

"Colour agrees" means the pixel at the point shows the colour of its own hospital, or of the dot drawn over it by a later row within one dot radius (4 px); the remaining points lie under overlapping dots of other colours.

- **All six panels plot the sheet's values**, generated rows included. No coloured pixel in any panel is more than 7 px (about 1.7 pt) from a source-data point, so the figure shows no dot that the sheet lacks.
- **Original, SCRUB, CR, ORTHO.** The generated OUH points sit inside the dotted ellipses (overlay), except 8 of the 60 in ORTHO (sheet rows 2625, 2627, 2640, 2644, 2661, 2663, 2670 and 2678), which lie just outside the ellipse's lower-left edge in the published figure. Inside each rectangle, generated vs other OUH rows: Original 50 and 40, SCRUB 100 and 35, CR 60 and 14, ORTHO 60 and 75 (observation 5); in CR the overlay shows the ellipse's other OUH points to the right of the rectangle.
- **FU.** The 40 generated points (PUH, UHB and BH, none OUH) form a square at UMAP-1 7.5-9, UMAP-2 −9 to −7.5, in the middle of the panel the text calls "essentially unclusterable by hospital sites".
- **CF**, the panel with no generated rows, also shows a dotted ellipse around an OUH group.

## Figure overlays

Top: Fig. 3c as published. Bottom: the same figure with each source-data row drawn on the figure's own ticks: a small blue dot for each row, and a red ring for each row `replay.py` reproduces.

![Fig. 3c: published, and with the Source Data values drawn on top](overlays/figure_3c_overlay.png)

Fig. 3c of Chen et al. 2026 (CC BY 4.0), with the Source Data values drawn on top.

## Supporting observations

`python checks.py` (needs `figure_comparison.csv` from `make_overlays.py` for observation 8):

1. **Precision.** All 2,578 to 2,678 non-generated rows of each panel are float32 values; none of the 310 generated rows is.
2. **Hospital counts.** All six panels have OUH 688, PUH 1,190, UHB 632, BH 168 rows.
3. **Replaced rows.** Each panel lists its rows sorted by hospital and then the generated rows. For each hospital, other rows + generated rows = the CF count: Original OUH 638 + 50, SCRUB 588 + 100, CR 628 + 60, ORTHO 628 + 60; FU PUH 1,179 + 11, UHB 620 + 12, BH 151 + 17.
4. **Shared draws.** SCRUB UMAP-1 rows 2581-2640 and ORTHO UMAP-1 rows 2621-2680 are the same 60 stored values; Original UMAP-1 = ORTHO UMAP-1 + 8 on 50 rows.
5. **Rectangles.** Other rows inside each generated rectangle: Original OUH 40, PUH 2, UHB 2, BH 1; FU OUH 31, PUH 41, UHB 16, BH 9; SCRUB OUH 35, PUH 6, BH 2; CR OUH 14; ORTHO OUH 75, PUH 7, UHB 3, BH 1.
6. **FU labels.** PUH 11, UHB 12, BH 17; no generated FU row is OUH.
7. **Column names.** `UMAP-1` and `UMAP-2` in the sheet; t-SNE in the caption and text.
8. **Figure.** The per-panel numbers in the table above.

- **Peer review.** The journal's Transparent Peer Review file (`41467_2026_72601_MOESM3_ESM.pdf`, two reviewers; the article was received 1 July 2025) does not mention Fig. 3c, t-SNE, the embeddings or the source data. Reviewer #2 asked for the code to be reorganised; nobody asked for the raw or source data.

## Not explained

- **Which rows were replaced, and why.** The sheet keeps each hospital's total, so the generated rows stand in for an equal number of rows of the same hospital (observation 3). The rows they replace are not in the file.
- **The non-generated rows** (2,578 to 2,678 per panel) are float32 coordinates. `rngdetect screen` (CPU, ordered, sorted and trend passes, 34,246 streams over 1,105 seeds) finds no generator match in any panel's UMAP-1 or UMAP-2 column outside the generated rows (`screen/out/`).
- **UMAP vs t-SNE.** The sheet's headers and the paper's text name different methods.

## Open checks

- The Zenodo archive of the code (10.5281/zenodo.18830934) was not opened; the GitHub repository it names was.
- No preprint or earlier version was found in an arXiv search on the title words and the senior author.
- The CF ellipse's OUH group is in float32 rows and is not reproduced; whether it was produced by the same pipeline as the other panels' non-generated rows cannot be checked without the patient data.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- FU's `randint(1, 4, 40)` takes 32-bit words with rejection; here it uses 59 words, so FU's uniforms start one word past a double boundary. The screen's replay kit therefore lists FU as `numpy_legacy:uniform:w1`, draws 29-68 (UMAP-1) and 69-108 (UMAP-2); the program above reproduces the labels as well.
- The kit found four of the five blocks (500 coordinates). The ORTHO block, its 60 rows and the 40 FU hospital labels were found here.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_72601_MOESM4_ESM.xlsx [Fig 3c] | `np.random.seed(42)`, then `1 + 3 * np.random.random_sample(100)` | `rng(42)`, then `1 + 3 * rand(100, 1)` | 0–99 | 100 of 100 |
| F1B2 | 41467_2026_72601_MOESM4_ESM.xlsx [Fig 3c] | `np.random.seed(42)`, then `17.8 + 2 * np.random.random_sample(200)` | `rng(42)`, then `17.8 + 2 * rand(200, 1)` | 100–199 | 100 of 100 |
| F1B3 | 41467_2026_72601_MOESM4_ESM.xlsx [Fig 3c] | `np.random.seed(42)`, then `8 + 2 * np.random.random_sample(60)` | `rng(42)`, then `8 + 2 * rand(60, 1)` | 0–59 | 60 of 60 |
| F1B4 | 41467_2026_72601_MOESM4_ESM.xlsx [Fig 3c] | `np.random.seed(42)`, then `10 + 2 * np.random.random_sample(120)` | `rng(42)`, then `10 + 2 * rand(120, 1)` | 60–119 | 60 of 60 |
| F1B5 | 41467_2026_72601_MOESM4_ESM.xlsx [Fig 3c] | `np.random.seed(42)`, then `9 + 3 * np.random.random_sample(50)` | `rng(42)`, then `9 + 3 * rand(50, 1)` | 0–49 | 50 of 50 |
| F1B6 | 41467_2026_72601_MOESM4_ESM.xlsx [Fig 3c] | `np.random.seed(42)`, then `-7 + 1.5 * np.random.random_sample(100)` | `rng(42)`, then `-7 + 1.5 * rand(100, 1)` | 50–99 | 50 of 50 |
| F1B7 | 41467_2026_72601_MOESM4_ESM.xlsx [Fig 3c] | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `-9 + 1.5 * np.random.random_sample(109)` | — | 69–108 | 40 of 40 |
| F1B8 | 41467_2026_72601_MOESM4_ESM.xlsx [Fig 3c] | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `7.5 + 1.5 * np.random.random_sample(69)` | — | 29–68 | 40 of 40 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `fig3c_source_data.csv` | sheet "Fig 3c", rows 3-2680, all six panels, values as stored |
| `transcribe_source_data.py` | writes `fig3c_source_data.csv` from the workbook (needs the workbook in `sources/`) |
| `replay.py` | regenerates the five blocks and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and diff for the 310 generated rows |
| `checks.py` | observations 1-8 |
| `make_overlays.py` | Fig. 3c comparison; writes `overlays/figure_3c_overlay.png` and `figure_comparison.csv` (needs the article PDF in `sources/`) |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | per-panel agreement between the sheet and the published figure |
| `screen/` | the screen inputs (non-generated rows of each panel) and their results |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "Y.W. was supported by a Basic Research Programme of Jiangsu (BK20240414) and a Leadership Talent Programme (Science and Education) of Suzhou Industrial Park (KJQ2024204). D.A.C. was funded by an NIHR Research Professorship, a Royal Academy of Engineering Research Chair, and the InnoHK Hong Kong Centre for Cerebro-cardiovascular Engineering (COCHE); and was supported by the National Institute for Health Research (NIHR) Oxford Biomedical Research Centre (BRC) and the Pandemic Sciences Institute at the University of Oxford."
