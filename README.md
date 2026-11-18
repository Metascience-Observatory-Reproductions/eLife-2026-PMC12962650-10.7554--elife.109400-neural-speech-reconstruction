# Reproducing data in "High-fidelity neural speech reconstruction through an efficient acoustic-linguistic dual-pathway framework" with a random number generator

**Summary**

- 456 of the 480 cells for Participants 2-9, rows 4-23, of sheet `figS4` (mel-spectrogram R², three training-data conditions) in the paper's Source data 1 equal the output of one seeded MATLAB stream: `rng(42); randn(20,8)`, scaled by one affine map per condition (151 cells at 25%, 151 at 50%, 154 at 75%).
- At 25%, the mean and SD are those of the 20 Participant1 values in the same rows (0.66101, 0.0520746721); 50% and 75% use the same draws with other constants.
- The paper lists the workbook as "The statistical source data for all figures and supplementary figures"; the sheet's 25%/50%/75% layout matches the ablation shown in "Figure 3—figure supplement 2". It does not say that any value was generated or simulated.
- The other 24 cells in that window hold other, lower values; Participant1 and rows 24-63 are not.

## Paper

Jiawei Li, Chunxu Guo, Chao Zhang, Edward F Chang, Yuanning Li. "High-fidelity neural speech reconstruction through an efficient acoustic-linguistic dual-pathway framework". *eLife* 14, RP109400 (2026). DOI: [10.7554/eLife.109400](https://doi.org/10.7554/eLife.109400). Europe PMC: [PMC12962650](https://europepmc.org/article/PMC/PMC12962650).

## Table or Dataset

Sheet `figS4` of the paper's `elife-109400-data1.xlsx` ("Source data 1. The statistical source data for all figures and supplementary figures.") has three stacked 60-row blocks (`melspec r2`, `WER`, `PER`) of 27 columns: Participant1-9 under "25%training data", "50%training data" and "75%training data". Rows 4-63 hold the R² values; the paper does not say what the 60 rows are. The sheet name matches "Fig. S4" in the authors' response (article XML), which describes the same ablation.

What the paper says about them:

- Figure 3—figure supplement 2: "Model performance scales with the amount of training data." and "All metrics are shown under the percentages of the used training set (25%, 50%, 75%, and 100%)."
- Results: "we performed an ablation study by training models on progressively smaller subsets of the full per-subject training data (25%, 50%, 75%, and 100%)".
- Methods, Ablation study on training data volume: "by random sampling while preserving the temporal continuity of speech segments" (how the training subsets were chosen) and "Performance metrics (mel-spectrogram R², WER, PER) were evaluated on the same held-out test set for all data conditions."
- Data availability: "All original code and preprocessed anonymized data to replicate the main findings of this study can be found at https://github.com/CCTN-BCI/Neural2Speech2".

The reviewer response in the article XML says this Methods section was added during revision.

## Finding

The recipe, in MATLAB (the stream is MATLAB's; the authors' language is not stated):

```matlab
rng(42);
Z   = randn(20, 8);                    % column j = Participant j+1, sheet rows 4-23
p1  = Participant1_25pct(4:23);        % the 20 Participant1 values of the same rows (3-4 decimals)
x25 = mean(p1)  + std(p1)*Z;           % 0.66101 + 0.0520746721*Z
x50 = 0.66168   + 0.050456866411*Z;
x75 = 0.720865  + 0.060422453784*Z;    % printed to 9 decimals
```

- Distribution: normal draws, one affine map per condition. All three conditions use the **same 160 draws** (stream positions 0-159), so the 50% and 75% columns are exact linear functions of the 25% column (checks 4).
- The 25% constants are not fitted: they are the mean and SD of the Participant1 column (a free fit agrees to 3e-11, check 2). The 50% and 75% constants were fitted; they are not the statistics of Participant1's 50% or 75% column (check 3), and their origin is unknown.
- Cells in rows 4-23 are stored to 9 decimals and all 456 reproduced cells equal `round(a + b*z, 9)` exactly (check 2); rows 24-63 are stored with 12 or more decimals.
- The paper does not say these values were simulated or generated.

Run `python replay.py` (NumPy only; the MATLAB `randn` is rebuilt from the Mersenne Twister words). It prints, last line:

```
456 of 456 claimed cells reproduced at the printed precision (9 decimals); 24 further cells of the 3 x 20 x 8 window are listed in not_reproduced.csv
```

The screen's 278 cells (25% condition; see "Generator details") are among these 456. `replay.m` prints the same line in MATLAB or GNU Octave (under Octave it rebuilds MATLAB's `randn` from `mt19937_seed42_state.txt`).

## Published vs generated values

Cells per participant and condition (the "other value" cells are under "Not explained"):

<table>
<tr><th rowspan="2">Participant</th><th colspan="2">25% training data</th><th colspan="2">50% training data</th><th colspan="2">75% training data</th></tr>
<tr><th>reproduced</th><th>other value</th><th>reproduced</th><th>other value</th><th>reproduced</th><th>other value</th></tr>
<tr><td>Participant2</td><td align="right">18</td><td align="right">2</td><td align="right">19</td><td align="right">1</td><td align="right">19</td><td align="right">1</td></tr>
<tr><td>Participant3</td><td align="right">20</td><td align="right">0</td><td align="right">18</td><td align="right">2</td><td align="right">20</td><td align="right">0</td></tr>
<tr><td>Participant4</td><td align="right">19</td><td align="right">1</td><td align="right">20</td><td align="right">0</td><td align="right">18</td><td align="right">2</td></tr>
<tr><td>Participant5</td><td align="right">19</td><td align="right">1</td><td align="right">20</td><td align="right">0</td><td align="right">20</td><td align="right">0</td></tr>
<tr><td>Participant6</td><td align="right">17</td><td align="right">3</td><td align="right">17</td><td align="right">3</td><td align="right">19</td><td align="right">1</td></tr>
<tr><td>Participant7</td><td align="right">20</td><td align="right">0</td><td align="right">19</td><td align="right">1</td><td align="right">20</td><td align="right">0</td></tr>
<tr><td>Participant8</td><td align="right">18</td><td align="right">2</td><td align="right">19</td><td align="right">1</td><td align="right">19</td><td align="right">1</td></tr>
<tr><td>Participant9</td><td align="right">20</td><td align="right">0</td><td align="right">19</td><td align="right">1</td><td align="right">19</td><td align="right">1</td></tr>
<tr><td><b>total</b></td><td align="right"><b>151</b></td><td align="right"><b>9</b></td><td align="right"><b>151</b></td><td align="right"><b>9</b></td><td align="right"><b>154</b></td><td align="right"><b>6</b></td></tr>
</table>

Participant3, first and last rows (rows 6 and 17 of the 50% column hold other values; all 456 reproduced cells are in `compare.csv`):

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Participant3, 25% training data</th><th colspan="2">Participant3, 50% training data</th><th colspan="2">Participant3, 75% training data</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>4</td><td align="right">0.639708447</td><td align="right">0.639708447</td><td align="right">0.641040223</td><td align="right">0.641040223</td><td align="right">0.696148721</td><td align="right">0.696148721</td></tr>
<tr><td>5</td><td align="right">0.594257830</td><td align="right">0.594257830</td><td align="right">0.597001622</td><td align="right">0.597001622</td><td align="right">0.643412186</td><td align="right">0.643412186</td></tr>
<tr><td>7</td><td align="right">0.657636246</td><td align="right">0.657636246</td><td align="right">0.658411058</td><td align="right">0.658411058</td><td align="right">0.716950419</td><td align="right">0.716950419</td></tr>
<tr><td>8</td><td align="right">0.713104627</td><td align="right">0.713104627</td><td align="right">0.712156201</td><td align="right">0.712156201</td><td align="right">0.781310607</td><td align="right">0.781310607</td></tr>
<tr><td colspan="7" align="center">…</td></tr>
<tr><td>22</td><td align="right">0.649303153</td><td align="right">0.649303153</td><td align="right">0.650336850</td><td align="right">0.650336850</td><td align="right">0.707281498</td><td align="right">0.707281498</td></tr>
<tr><td>23</td><td align="right">0.592549114</td><td align="right">0.592549114</td><td align="right">0.595345990</td><td align="right">0.595345990</td><td align="right">0.641429555</td><td align="right">0.641429555</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. The NumPy `randn` gives 0.5377 1.8339 -2.2588 0.8622 for seed 5489, as MATLAB documents for `rng(0)`.
2. Participant1's 20 values (25%) have mean 0.66101 and sample SD 0.05207467209387; a free fit of the 151 matching 25% cells on the draws gives slope 0.0520746721 and intercept 0.66101 (differences 3e-11 and 9e-12). All 456 claimed cells equal `round(generated, 9)` exactly.
3. Participant1's 50% and 75% columns (mean 0.657165 / SD 0.055829; 0.686803 / SD 0.144025) are not the constants used for those conditions.
4. Where both match, the 50% column = 0.968933 x (25% column) + 0.021206 and the 75% column = 1.160304 x (25% column) - 0.046108, with the same coefficients for every participant (max residual about 1e-9, the print step). The slopes equal the SD ratios.
5. Rows 4-23 of Participants 2-9 have at most 9 decimals (480 of 480 cells); rows 24-63 have 12 or more (960 of 960). Participant1's rows 4-23 have 2-6.
6. The 24 cells that differ are all below 0.58 (range 0.1276-0.5724) and are stored with 4-8 decimals. The 456 matching cells range 0.5220-0.8706.
7. Scanning 6-row windows against the first 20,000 draws of seed 42 finds 240 windows in rows 4-23 and none in rows 24-63.
8. Rows 24-43: the 25% and 50% columns of Participants 2-9 correlate between -0.29 and 0.48 (median -0.12); in rows 4-23 the matching cells correlate 1.000. 47 of 1,080 cells in rows 24-63 are below 0.5 (4.4%); 24 of 480 window cells differ from the stream (5.0%).
9. WER and PER blocks (25%): the 60 rows are 20 row vectors repeated three times (WER: 19 distinct vectors, one occurring 6 times; PER: 20). The screen found no generator match in them (ratios of small integers).
10. The means in the paper's text (0.824, 3.956, 0.189, 0.120 for R², MOS, WER, PER) recompute from the `ours` columns of `fig2,3,S3` as 0.8242, 3.9556, 0.1889, 0.1201. The reported "±" values (0.028, 0.175, 0.033, 0.025) match none of the spread measures tried (SD or SEM of participant means, SD of trial means).

## Not explained

- **24 cells in the window** (9 at 25%, 9 at 50%, 6 at 75%; each listed in `not_reproduced.csv` with the value the stream gives). All 24 are lower than the stream value, range 0.1276-0.5724, and are stored with 4-8 decimals (check 6). Example: Participant2, row 6, 25% (cell B6) is published as 0.1837543; the stream gives 0.711834. Possible explanation: values entered or edited separately from the generated ones.
- **Participant1** (all three conditions): 2-6 decimal values; the 25% column supplies the 25% constants, the origin of the values is unknown.
- **The 50% and 75% constants** were fitted; their origin is unknown.
- **Rows 24-63** for all 27 columns: no stream window (check 7). A CPU `rngdetect screen` (default matchers, no `--deep`) of the 27 `figS4` columns and of the 36 `fig2,3,S3` columns for these rows reported no hit (`screen/`).
- **Other sheets.** No 6-row window of seed 42 appears in `fig2,3,S3`, `fig4` or `figS5` (`screen/scan_seed42_output.txt`), and `rngdetect screen` found no hit in the 36 `fig2,3,S3` mel-spectrogram columns (rows 4-23; `screen/`). The original screen of the workbook (846 numeric sequences) reported only this finding.

## Open checks

- Whether Figure 3—figure supplement 2 plots the `figS4` values (the supplement is not in the fetched PDF).
- Whether an earlier preprint or the authors' repository (`CCTN-BCI/Neural2Speech2`) contains these values; neither was retrieved.
- `replay.py` agrees with the detector's MATLAB export of `randn` after `rng(42)` (5e-15, 400 draws); `replay.m` ran in Octave only.
- What the 60 rows of each column are, and why rows 4-23 differ from rows 24-63 in precision.

## Technical notes

- Stream positions 0-159 (0-based) of `rng(42)`'s `randn`; the draws fill `randn(20,8)` column by column: Participant2 uses 0-19, Participant3 20-39, ..., Participant9 140-159. The 50% and 75% columns reuse the same positions.
- MATLAB's `randn` is a 256-layer ziggurat on the Mersenne Twister (`init_genrand(42)`): two 32-bit words per accepted draw, more after a rejection. `replay.py` rebuilds it from NumPy's `RandomState(42)` words.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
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
| F1B1 | elife-109400-data1.xlsx [figS4], column 'Participant3' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 20–39 | — of 20 |
| F1B2 | elife-109400-data1.xlsx [figS4], column 'Participant7' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 100–119 | — of 20 |
| F1B3 | elife-109400-data1.xlsx [figS4], column 'Participant9' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 140–159 | — of 20 |
| F1B4 | elife-109400-data1.xlsx [figS4], column 'Participant4' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 40–59 | — of 20 |
| F1B5 | elife-109400-data1.xlsx [figS4], column 'Participant5' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 60–79 | — of 20 |
| F1B6 | elife-109400-data1.xlsx [figS4], column 'Participant2' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 0–19 | — of 19 |
| F1B7 | elife-109400-data1.xlsx [figS4], column 'Participant6' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 80–96 | — of 17 |
| F1B8 | elife-109400-data1.xlsx [figS4], column 'Participant5' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 65–79 | — of 15 |
| F1B9 | elife-109400-data1.xlsx [figS4], column 'Participant7' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 100–113 | — of 14 |
| F1B10 | elife-109400-data1.xlsx [figS4], column 'Participant9' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 146–159 | — of 14 |
| F1B11 | elife-109400-data1.xlsx [figS4], column 'Participant4' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 40–52 | — of 13 |
| F1B12 | elife-109400-data1.xlsx [figS4], column 'Participant2' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 7–19 | — of 13 |
| F1B13 | elife-109400-data1.xlsx [figS4], column 'Participant8' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 120–131 | — of 12 |
| F1B14 | elife-109400-data1.xlsx [figS4], column 'Participant9' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 140–151 | — of 12 |
| F1B15 | elife-109400-data1.xlsx [figS4], column 'Participant8' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 129–139 | — of 11 |
| F1B16 | elife-109400-data1.xlsx [figS4], column 'Participant3' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 23–32 | — of 10 |
| F1B17 | elife-109400-data1.xlsx [figS4], column 'Participant6' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 89–99 | — of 10 |
| F1B18 | elife-109400-data1.xlsx [figS4], column 'Participant4' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 51–59 | — of 9 |
| F1B19 | elife-109400-data1.xlsx [figS4], column 'Participant2' | `matlab:normal`, seed 42: not replayed by the kit (matlab streams need matlab itself) | — | 3–11 | — of 9 |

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
| `README.md` | this file |
| `eLife-2026-PMC12962650-10.7554--elife.109400-neural-speech-reconstruction.csv` | sheet `figS4`, all three blocks transcribed |
| `source_data_fig2-3-S3_ours.csv` | `ours` columns of sheet `fig2,3,S3` (check 10) |
| `transcribe.py` | writes the two CSVs from `sources/` (needs openpyxl) |
| `replay.py` | NumPy replay; writes `compare.csv` and `not_reproduced.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed42_state.txt` | MATLAB / Octave replay |
| `checks.py`, `checks_output.txt` | checks and their output |
| `readme_tables.py` | builds the tables above |
| `compare.csv`, `not_reproduced.csv` | the 456 claimed cells; the 24 others |
| `screen/` | `rngdetect` inputs and outputs for other columns |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work is supported by the National Natural Science Foundation of China (32371154, YL), the National Science and Technology Major Project of China (2025ZD0217000, YL), Shanghai Rising-Star Program (24QA2705500, YL), and the Lin Gang Laboratory (LG-GG-202402–06 and LGL-1987–18, YL)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
