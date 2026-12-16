# Longitudinal analysis of unclassified ballots in Korea's 18th–21st presidential elections: reproduction guide

[한국어](README.md) | **English**

- Report: [`report_en.md`](report_en.md) (English), [`report_ko.md`](report_ko.md) (Korean)
- Environment: Python 3.13, pandas 3.0, numpy 2.5, scipy 1.18, statsmodels 0.15, matplotlib 3.11, Nanum Gothic font
- Reproducibility check: on 2026-12-12 the five steps below were rerun in an empty folder; the raw-data hashes and all 12 result CSVs were identical
- 18th-election precinct correction (added 2026-12-15): step 2a matches the transcription to the NEC precinct-level results and corrects misread unclassified values. The 18th-election main K_MH moves from 1.356 to 1.379. The correction rule was set from an image reference table (31 cells) and then frozen. Results are in report Section 3, V1c, V1e and V1f
- 18th-election counting-unit transcription (added 2026-12-14): `data/raw/k18_units_transcription.csv`, transcribed from 12,586 tally sheets with Gemini 2.5 Flash, is included in the repository. The regeneration script is `code/00_transcribe_k18_units.py` (Vertex AI cost about $34 including double reading). From step 2 onward, reproduction uses repository files only

```bash
pip install pandas numpy scipy statsmodels matplotlib
sudo apt-get install fonts-nanum          # Korean font for the Korean figures
bash code/01_fetch.sh                     # step 1
python3 -I code/02a_k18_match_official.py .  # step 2a: 18th precinct check (run before step 2)
python3 -I code/02_build_units.py .       # step 2
python3 -I code/03_verify.py .            # step 3
python3 -I code/04_analysis.py .          # step 4
python3 -I code/05_figures.py .           # step 5
```

- The code snippets below are shortened excerpts of each step. The code that actually runs is in the `code/` folder.

---

## Step 1. Download the raw data `code/01_fetch.sh`

- Downloads the competition's 8 official public archive files and the verified 21st-election transcription
- Writes the SHA-256 of each downloaded file to `SHA256SUMS.new` for comparison with `data/raw/SHA256SUMS`

```bash
BASE="https://storage.googleapis.com"
for p in "${FILES[@]}"; do
  out="$OUT/$(echo "$p" | tr '/' '_')"   # turn / in the path into _ for the file name
  curl -fsS -o "$out" "$BASE/$p"
done
( cd "$OUT" && sha256sum *.csv > SHA256SUMS.new )
```

## Step 2. Put all four elections into one counting-unit table `code/02_build_units.py`

- Output `data/derived/units.csv`: one row = one counting unit
- Columns: election, province, district, vote type, classified votes (`_cl`) and unclassified votes (`_rc`) for candidate groups C, D, X and others, quality grade
- Candidate groups: C = conservative candidate (18 Park Geun-hye, 19 Hong Joon-pyo, 20 Yoon Suk-yeol, 21 Kim Moon-soo), D = Democratic candidate (18 Moon Jae-in, 19 Moon Jae-in, 20 Lee Jae-myung, 21 Lee Jae-myung), X = third candidate

```python
# 20th/21st machine readings: grade A only where classified (g_cl) + recheck (g_rc) = final (g_fn) holds for C, D and X
ok = status.isin(["ok", "ok_reread"]) & constraint_pass
arith = all((cl[k] + rc[k] == fn[k]) for k in ["C", "D", "X"])
quality = np.where(ok & arith & nec_agree, "A+nec", np.where(ok & arith, "A", "B"))

# Remove duplicate scans: keep one page when the district and 9 key numbers are identical
key = ["sido", "sigungu", "C_cl", "D_cl", "X_cl", "C_rc", "D_rc", "X_rc", "O_cl"]
units = units[~(units.duplicated(key) & (units.C_cl + units.D_cl > 20))]
```

- Vote type is read from each page title with a regular expression, which also handles OCR variants of the same label

## Step 2a. Match the 18th transcription to official precincts `code/02a_k18_match_official.py`

- Output `data/derived/k18_precinct_match.csv`: one row per grade-A-or-better sorter sheet, with the matched precinct, assignment score, sorter-column check and the corrected classified and unclassified values
- Step 2 uses `C_cl_fixed`, `D_cl_fixed`, `C_rc_fixed` and `D_rc_fixed` from this file as the 18th-election classified and unclassified values
- The rule was set from original-image readings (`verification/v1f_k18_image_reference.csv`), without looking at K, and then frozen

```python
# 1) Precinct matching: score matrix of sheets x official precincts within a district -> one-to-one assignment
score = 4*(elec == off_elec) + 4*(cast == off_cast) + 1.5*(one_digit_off) + 3*jamo_sim(lab, tg) + ...
rows, cols = linear_sum_assignment(-score)          # accept score >= 5 and >= 1 above the runner-up

# 2) Sorter-column check: printed sorter values + unclassified count = ballots cast -> trust the sorter values
sorter_ok = (sum_sorter + unclassified_total == ballots_cast)

# 3) Unclassified from the official total T (single-sheet election-day precincts, sheet ballots = official)
cl = np.where(sorter_ok, C_sorter, C_check)
u = off_C - cl
good = elig & (u >= 0) & (u <= 0.3 * off_C)          # otherwise keep the transcription and flag it
C_rc_fixed = np.where(good, u, C_unclass)
```

## Step 3. Verification `code/03_verify.py`

- Outputs `verification/summary.txt`, `checks.csv` and others. Results are summarized in section 3 of the report

```python
def check(name, expected, observed, tol=0):
    ok = abs(expected - observed) <= tol
    log(f"[{'PASS' if ok else 'FAIL'}] {name}: expected {expected:,} observed {observed:,}")

# V1 example: does the 18th-election file total equal the official national vote?
check("18 file total Park = official national Park", official(18, "박근혜"), k18["계_박근혜"].sum())
```

- V5, the check against original tally-sheet images, is done by reading the images, so instead of code it is recorded in `verification/v5_image_sample.csv` with each page's address and the values read

## Step 4. Estimation `code/04_analysis.py`

- Mantel–Haenszel K stratified by counting unit, with a 95% confidence interval

```python
def mh(a, b, c, d):                 # a=C_rc b=C_cl c=D_rc d=D_cl (arrays per unit)
    n = a + b + c + d
    R, S = a * d / n, b * c / n     # per-unit contributions
    K = R.sum() / S.sum()
    # 95% interval for log K from the Robins–Breslow–Greenland variance
```

- District log K and a DerSimonian–Laird random-effects summary

```python
y = np.log(C_rc * D_cl / (C_cl * D_rc))         # district log K
v = 1/C_rc + 1/C_cl + 1/D_rc + 1/D_cl           # variance
t2 = max(0, (Q - df) / (sum(w) - sum(w**2)/sum(w)))   # tau^2
```

- Meta-regression: weights `1/(v+τ²)`, HC3 standard errors, standardized predictors

```python
sm.WLS(y, sm.add_constant(Z[["older60", "R1", "U"]]), weights=1/(v + t2)).fit(cov_type="HC3")
```

- Winner-based comparison: each election's official final margin beside the winner's gain in unclassified votes

```python
net_raw = W_rc.sum() - L_rc.sum()                                  # W = winner, L = runner-up
excess  = (W_rc - (W_rc + L_rc) * W_cl / (W_cl + L_cl)).sum()      # gain beyond the classified-vote split, per unit
```

- Outputs

| File | Contents |
|---|---|
| `results/k_by_election_votetype.csv` | Unclassified rate, K_agg, K_MH, KX and random-effects summary by election and vote type |
| `results/sensitivity.csv` | K_MH under different data-quality conditions |
| `results/district_logk.csv` | Log K by district |
| `results/meta_regression.csv` | Meta-regression coefficients |
| `results/district_logk_corr.csv` | Pearson correlation of district log K between elections |
| `results/district_logk_corr_spearman.csv` | Spearman correlation of district log K between elections |
| `results/reference_audit.csv` | Conservative- and winner-referenced K and verification quantities |
| `results/k_by_region_bloc.csv` | K_MH for Honam, Yeongnam and the rest |
| `results/winner_margin_vs_unclassified.csv` | Winner-based final margin, raw difference and excess in unclassified votes, winner-based K |

## Step 5. Figures `code/05_figures.py`

| Figure | Contents |
|---|---|
| `fig1_k_by_election_en.png` | K_agg and K_MH by election with 95% confidence intervals |
| `fig2_district_spread_en.png` | Distribution of district K and the 95% prediction interval |
| `fig3_unclassified_rate_en.png` | Unclassified rate by candidate group and vote type |
| `fig4_logk_vs_r1_en.png` | District log K against R1, the conservative candidate's share |
| `fig5_persistence_18_21_en.png` | District log K, 18th vs 21st election |
| `fig6_k_winner_reference_en.png` | Conservative-referenced vs winner-referenced K (K < 1 in the 19th and 21st) |

- Colors: conservative group orange, Democratic group blue, third candidate aqua. Every figure carries value labels, and the report repeats the numbers in tables.
- Language: `python3 -I code/05_figures.py . en` writes the English figures (`*_en.png`), `ko` the Korean ones (`*.png`), and `all` (the default) both.

## License

- Code (`code/`): MIT License. See `LICENSE`
- Report, READMEs, figures, result tables and verification tables (`report_*.md`, `README*.md`, `figures/`, `results/`, `verification/`): CC BY 4.0. See `LICENSE-CC-BY-4.0.md`
- Copyright (c) 2026 OhMyCode LLC
- Source data (`data/raw/`) and data derived from it (`data/derived/`): the competition's public archive files and the verified 21st-election transcription listed in Step 1. These remain under the terms of their original sources
