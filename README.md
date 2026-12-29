# Reproducing data in "Prediction of microvascular invasion in hepatocellular carcinoma using contrast-enhanced ultrasound and deep learning" with a random number generator

**Summary**

- The Source Data workbook gives the values behind Fig. 5d, the CD8+ T-cell density in 160 weak and 160 strong "attention areas" of the authors' deep-learning model. All 320 values (sheet `Fig5d`, columns `Group1` and `Group2`) are equal to NumPy normal draws after `np.random.seed(2023)`, rounded to one decimal: `normal(105.6, 11.3, 160)` for Group1, then the next 160 draws as `normal(81.3, 8.1, 160)` for Group2.
- The paper presents these values as immunohistochemistry results: "Immunohistochemical staining shows that CD8 + T-cell infiltration was significantly less in strong (red) than weak (blue) attention areas of MAPUSE." and "Data represents the mean ± standard deviation from n = 160 independent replicates of each attention area." (Fig. 5 legend). It does not say that any values were simulated.
- The published Fig. 5d plots these values: the bar ends, both error-bar caps and the outermost dots of both bars sit where the file's mean, mean ± SD, minimum and maximum fall (10 of 10 measured positions).
- 2023 is also the seed the paper gives for training its deep-learning model (Supplementary Information), and the authors' published model code runs `set_seed(2023)`, which calls `np.random.seed(2023)`. Nothing in that code makes the Fig. 5d values.

## Paper

Chuan Pang, Jinyu Ru, Yue Liu, Wenzhen Ding, Suwan Chai, Jundong Yao, Shuhong Liu, Hui Feng, Jing Liu, Min Chen, Ming Kuang, Shuling Chen, Minghua Ying, Jinghan Yang, Chaonan Chen, Xiaoling Yu, Haoyan Zhang, Xiaopeng Gao, Jie Tian, Kun Wang, Jie Yu and Ping Liang, "Prediction of microvascular invasion in hepatocellular carcinoma using contrast-enhanced ultrasound and deep learning", *Nature Communications* 17, article 8513 (2026). DOI: [10.1038/s41467-026-74985-y](https://doi.org/10.1038/s41467-026-74985-y). Europe PMC: [PMC13482620](https://europepmc.org/article/PMC/PMC13482620).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-026-74985-y and download the "Source data" file under Supplementary information (`41467_2026_74985_MOESM4_ESM.xlsx`; the same file is in the PMC Open Access copy, PMC13482620). Open sheet `Fig5d`. The values are in column A (`Group1`, cells A2:A161) and column B (`Group2`, cells B2:B161). `fig5d_source_data.csv` in this repository transcribes those 320 cells with their sheet row, so you can check it against the workbook.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13482620-10.1038--s41467-026-74985-y-cd8-attention-areas.git
   cd Nature-Communications-2026-PMC13482620-10.1038--s41467-026-74985-y-cd8-attention-areas
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`, `np.random.normal`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Fig. 5d source data, 41467_2026_74985_MOESM4_ESM.xlsx, sheet Fig5d
   Group1 (weak attention areas,   A2:A161): 160 of 160 equal round(105.6 + 11.3 z, 1), draws 0-159
   Group2 (strong attention areas, B2:B161): 160 of 160 equal round(81.3 + 8.1 z, 1), draws 160-319
   (z: np.random.seed(2023) standard normal draws; compare.csv has every cell)

   320 of 320 cells reproduced.
   ```
   Success means the last line reads `320 of 320 cells reproduced.` and the exit status is 0. It also writes `compare.csv`, with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a Python session that has NumPy:
   ```python
   import numpy as np
   np.random.seed(2023)
   weak = np.round(np.random.normal(105.6, 11.3, 160), 1)    # Group1
   strong = np.round(np.random.normal(81.3, 8.1, 160), 1)    # Group2
   print(weak[:3], weak[-1])
   print(strong[:3], strong[-1])
   ```
   It prints `[113.6 101.9  94.3] 107.2` and `[85.4 82.9 76.2] 86.1`. In sheet `Fig5d`, cells A2, A3, A4 and A161 hold 113.6, 101.9, 94.3 and 107.2, and cells B2, B3, B4 and B161 hold 85.4, 82.9, 76.2 and 86.1.

## Dataset

Sheet `Fig5d` of the Source Data workbook has two columns headed `Group1` and `Group2`, 160 numbers each, every one with one decimal place. Group1 (mean 105.22) is the blue "Weak area" bar of Fig. 5d and Group2 (mean 80.96) the red "Strong area" bar (observation 1 and the figure comparison below). The x axis of the panel reads "CD8+ T cells /mm2".

- Fig. 5 legend: "d Immunohistochemical staining shows that CD8 + T-cell infiltration was significantly less in strong (red) than weak (blue) attention areas of MAPUSE. The scale bars represent 100μm. Data represents the mean ± standard deviation from n = 160 independent replicates of each attention area. Two tailed t test is used and the “****” represents that P value is <0.0001." It ends: "Source data are provided as a Source Data file."
- Results: "However, through further immunohistochemical (IHC) staining, we found that the strong attention areas exhibited significantly less CD8 + T cells compared with weak areas (Fig. 5d , P < 0.001). This result is also consistent with our findings in bulk RNA and scRNA cohorts."
- Methods, "Prospective testing and exploration of strong attention area": "Then we randomly selected strong attention areas located at peritumor regions." Then: "Subsequently, we selectively sample the specimen area corresponding to strong attention area to validate the presence of MVI or other histopathological findings within that specific region by Hematoxylin and Eosin (H&E) staining and IHC staining including CD8. Immunohistochemical staining was performed according to manufacturer’s protocol with recommended concentration. The positive cells were counted using ImageJ (v1.54) software."
- Data availability: "Source data are provided with this paper."
- No sentence of the article calls these values simulated, synthetic, random or illustrative. The only uses of "random" concern the selection of attention areas, a cited randomized trial and the overlap-weighting method.

## Finding

The complete program, in the order of the draws:

```python
import numpy as np

np.random.seed(2023)    # one seed for both columns

# Group1, "Weak area" bar of Fig. 5d (sheet Fig5d, cells A2:A161): draws 0-159
group1 = np.random.normal(105.6, 11.3, 160)

# Group2, "Strong area" bar of Fig. 5d (sheet Fig5d, cells B2:B161): draws 160-319
group2 = np.random.normal(81.3, 8.1, 160)

# the sheet holds each value rounded to one decimal place
for i in range(160):
    print(round(float(group1[i]), 1), round(float(group2[i]), 1))
```

- **Distributions.** Group1 is normal with mean 105.6 and SD 11.3; Group2 is normal with mean 81.3 and SD 8.1. Each pair is the only one, among 6,161 one-decimal (mean, SD) pairs tried around it, that reproduces all 160 values of its column (observation 4).
- **Stream positions.** Group1 takes standard-normal draws 0–159 and Group2 draws 160–319: one program seeded once, drawing Group1 first. Applying the same parameters to the draws in another order reproduces 2 of 320 cells (observation 5).
- **Rounding.** Every value is the generated one rounded to one decimal place; no value is a whole count (observation 3).
- No derived column: the sheet has only these two columns.
- The paper does not say that these values were simulated.

"How to reproduce" above shows how to run it and check it.

## Published vs generated values

The first and last three rows, from `compare.csv`, which has all 160 rows. "Generated" is the exact NumPy value; the sheet holds it rounded to one decimal.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="3">Group1 (weak area), draws 0–159</th><th colspan="3">Group2 (strong area), draws 160–319</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>2</td><td>113.6</td><td>113.64191089197016</td><td>-4.19e-02</td><td>85.4</td><td>85.4232389178629</td><td>-2.32e-02</td></tr>
<tr><td>3</td><td>101.9</td><td>101.93331999616409</td><td>-3.33e-02</td><td>82.9</td><td>82.94732160137694</td><td>-4.73e-02</td></tr>
<tr><td>4</td><td>94.3</td><td>94.27886178314334</td><td>2.11e-02</td><td>76.2</td><td>76.17748403362309</td><td>2.25e-02</td></tr>
<tr><td colspan="7">154 more rows in <code>compare.csv</code></td></tr>
<tr><td>159</td><td>107.8</td><td>107.76157590591747</td><td>3.84e-02</td><td>84.9</td><td>84.87860488534056</td><td>2.14e-02</td></tr>
<tr><td>160</td><td>95.2</td><td>95.19238666592473</td><td>7.61e-03</td><td>76.3</td><td>76.34103704580662</td><td>-4.10e-02</td></tr>
<tr><td>161</td><td>107.2</td><td>107.15650759532133</td><td>4.35e-02</td><td>86.1</td><td>86.06443041858333</td><td>3.56e-02</td></tr>
</table>

## Figure 5 compared with the source data

`make_overlays.py` reads the Fig. 5 image embedded in the article PDF (a raster image, 1967 × 2500 pixels). It calibrates the x axis on the panel's own tick marks at 0 and 150 (checked against the 50 and 100 ticks, both within 1 pixel; 1 pixel = 0.25 cells/mm²). For each bar it measures the span of the bar's right outline, of both error-bar caps, and of the leftmost and rightmost dot, and asks whether the value recomputed from the file falls inside that span (`figure_comparison.csv`).

| bar | file column | feature | published span (cells/mm²) | file value | inside |
|---|---|---|---|---|---|
| Weak area | `Group1` | bar end (mean) | 104.1–105.3 | 105.22 | yes |
| Weak area | `Group1` | lower error-bar cap (mean - SD) | 92.3–93.8 | 93.06 | yes |
| Weak area | `Group1` | upper error-bar cap (mean + SD) | 116.9–118.1 | 117.39 | yes |
| Weak area | `Group1` | leftmost dot (minimum) | 69.9–71.2 | 70.30 | yes |
| Weak area | `Group1` | rightmost dot (maximum) | 134.9–136.2 | 135.60 | yes |
| Strong area | `Group2` | bar end (mean) | 79.5–81.0 | 80.96 | yes |
| Strong area | `Group2` | lower error-bar cap (mean - SD) | 72.2–73.7 | 72.79 | yes |
| Strong area | `Group2` | upper error-bar cap (mean + SD) | 88.7–89.7 | 89.14 | yes |
| Strong area | `Group2` | leftmost dot (minimum) | 60.4–61.6 | 60.70 | yes |
| Strong area | `Group2` | rightmost dot (maximum) | 101.5–102.8 | 102.30 | yes |

- **Both bars plot the file's values.** Each bar ends at the file's column mean, and each error bar ends at mean ± SD (SD with n − 1), as the legend states. The outermost dots sit at the file's minimum and maximum (70.3 and 135.6 for the weak area; 60.7 and 102.3 for the strong area).
- The 160 dots of each bar overlap too much to be paired one by one with the file's values; only the outermost dots were measured.

The article's licence (CC BY-NC-ND 4.0) does not allow sharing adapted material, so the overlay on the published panel stays in the local `sources/` folder. The image below replots the source-data values with the spans measured on the published panel; it contains no part of the published image.

## Figure overlays

Red dashes are the source-data values (all reproduced by the generator); the open circle with caps is the mean ± SD recomputed from the file; black blocks are the spans measured on the published Fig. 5d (bar end, error-bar caps, outermost dots).

![Fig. 5d: replotted from the source data, with the positions measured on the published panel](overlays/figure_5d_replot.png)

Replot of Fig. 5d of Pang et al. 2026 (CC BY-NC-ND 4.0) from the Source Data file, with positions measured on the published panel; no published pixels are reproduced.

## Supporting observations (`python checks.py`)

1. **Summary statistics.** Group1: n = 160, mean 105.22, SD 12.17, range 70.3–135.6. Group2: n = 160, mean 80.96, SD 8.17, range 60.7–102.3. The generator parameters are 105.6/11.3 and 81.3/8.1.
2. **The paper's test.** Student's t-test on the two columns gives t = 20.94, df = 318, p = 8.6e-62 (Welch: p = 4.2e-59), in line with the legend's "P value is <0.0001" and the Results' "P < 0.001".
3. **Precision.** All 320 values are whole tenths; 18 of Group1 and 13 of Group2 end in .0, and the last digit is spread over 0–9. The panel's axis is a density ("CD8+ T cells /mm2"), so tenths are possible; the Methods give no field area or conversion.
4. **Parameters are unique on a 0.1 grid.** Of 6,161 one-decimal (mean, SD) pairs around each recipe, exactly one per column reproduces all 160 values: (105.6, 11.3) and (81.3, 8.1).
5. **Draw order.** Group1 first, then Group2: the same parameters with Group2 drawn first, or with the two columns taking alternate draws, reproduce 2 of 320 cells.
6. **Figure comparison.** All 10 measured positions of the published Fig. 5d contain the file's value (table above).
7. **Seed 2023 elsewhere in the paper.** The Supplementary Information (model training) says: "To ensure reproducibility, the random seed was fixed at 2023", and Supplementary Table 8 lists "Random seeds 2023". The code linked under "Code availability" ([hanlliumu/MAP-USE, commit 819d77a](https://github.com/hanlliumu/MAP-USE/commit/819d77a5b6de09b4254962c6c0aac69c63e7e0c6)) defines `set_seed(seed)`, which calls `np.random.seed(seed)`, and runs `set_seed(2023)` in `train.py` (line 199) and `validity.py` (line 153). The repository holds the model's training, validation and attention-map code; no file in it reads, makes or writes CD8 counts or the Source Data workbook.
8. **Peer review.** The Transparent Peer Review file ([41467_2026_74985_MOESM3_ESM.pdf](https://doi.org/10.1038/s41467-026-74985-y)) shows Fig. 5d in the first round. Reviewer #1 (Version 0) cites it: "interestingly the AI attention strongly correlates with peri-tumoral CD8+ T cell infiltration. Could the authors elaborate on whether these heatmaps could still guide surgeons to focus on peri-tumoral regions with higher CD8+ T cell depletion (as shown in Figure 5d)?" Reviewer #1 also asked "how the researchers select the strong/weak attention areas"; the reply describes how strong areas were chosen ("we randomly selected strong attention areas located at peritumor regions"). To Reviewer #2, who called the selection "highly subjective", the authors replied that "the result was validated in over 160 areas—a sample size sufficient to support statistical analysis". No reviewer asked for the raw data or commented on the values.

## Not explained

- **How the weak attention areas were chosen.** The Methods and the rebuttal describe the selection of 160 strong attention areas in 64 patients; neither says how the 160 weak areas were chosen or how many patients they came from.
- **Which cohort.** The Results place the 64 patients in "prospective cohort 1: FAHSYU", while the Methods say the exploration used "the prospective cohort 2 from CPGH". The two passages also swap the cohort sizes (130/120 and 120/130). This does not bear on the match but leaves open where the slides came from.
- **The other sheet.** `Fig3f` (MCPcounter scores and the MVI risk score for 203 patients, values with up to 15 significant digits) was not matched: the `rngdetect` screen tested 216 numeric sequences of the workbook and matched only the two Fig5d columns. This covers the generators and seeds of the screen's index, not every possible recipe.

## Open checks

- Whether the authors hold the ImageJ counts and slide images behind Fig. 5d, and the field area used to convert counts to cells/mm².
- Whether the representative IHC images in Fig. 5d (the "weak" and "strong" micrographs) come from the same slides as the counts.
- No earlier version was found: a Europe PMC search for preprints on contrast-enhanced ultrasound and microvascular invasion by P. Liang returned none, and a search for MAPUSE or first author C. Pang returned only this article.

## Technical notes

- Legacy `np.random.normal(loc, scale, n)` returns `loc + scale·z`, with z from the polar method on MT19937, made in pairs. The 160/160 split falls on a pair boundary (kit label `numpy_legacy:normal:even`). The screen's own fit used non-round constants; `replay.py` uses the round ones, and both give the printed values.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_74985_MOESM4_ESM.xlsx, sheet Fig5d, A2:A161 | `np.random.seed(2023)`, then `np.random.normal(105.6, 11.3, 160)` | — | 0–159 | 160 of 160 |
| F1B2 | 41467_2026_74985_MOESM4_ESM.xlsx, sheet Fig5d, B2:B161 | `np.random.seed(2023)`, then `np.random.normal(81.3, 8.1, 320)` | — | 160–319 | 160 of 160 |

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
| `fig5d_source_data.csv` | sheet `Fig5d` of `41467_2026_74985_MOESM4_ESM.xlsx`, transcribed (160 rows, sheet row and both columns) |
| `replay.py` | regenerates both columns and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and difference for every cell |
| `checks.py` | the supporting observations |
| `make_overlays.py` | measures the published Fig. 5d, writes `figure_comparison.csv` and the replot |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | the ten measured positions and the file's values |
| `overlays/figure_5d_replot.png` | Fig. 5d replotted from the source data, with the measured positions |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This study was supported by the National Natural Science Foundation of China (Grant Numbers. 82441011[PL], 82030047[JY], 82325027[JY], 82227804[PL], 92259303[KW], 62027901[KW], 92159305[PL], and 82272029[KW]), the National Key Research and Development Program of China (Nos. 2023YFF1204600[KW] and 2022YFC2407405[PL]), the Beijing Science Fund for Distinguished Young Scholars (JQ22013)[KW], Capital’s Funds for Health Improvement and Research (2026-2-5062)[CP] and Collaborative Academic Innovation Project of Shandong Cancer Hospital (TS006)[ZW]."
