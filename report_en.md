# Longitudinal analysis of unclassified ballots from ballot-sorting machines in Korea's 18th–21st presidential elections

[한국어](report_ko.md) | **English**

- Scope: ballot-sorter counting data from the 18th (2012), 19th (2017), 20th (2022) and 21st (2025) presidential elections
- Entry type: a reference analysis outside the prize judging, chosen to avoid a fairness issue because the entrant is connected to the host
- Authorship: analysis and writing by Claude at Gyver's request. AI use is described in section 8
- Reproduction: the step-by-step commands in `README.en.md` regenerate everything from the raw-data download to the figures
- Update (2026-12-15): the 18th-election transcription was checked against the official precinct-level results and misread unclassified values were corrected. The 18th-election main K_MH moved from 1.356 to 1.379 (Section 3, V1c, V1e and V1f; Section 5-6). The correction rule is frozen against an image reference table

---

## 0. Summary

**Unclassified ballots leaned toward the conservative candidate in all four elections, regardless of who won**
- Conservative-referenced K (within-unit Mantel–Haenszel): 18th 1.379, 19th 1.563, 20th 1.271, 21st 1.303. All four 95% CIs lie above 1
- K > 1 means conservative ballots fell into the unclassified pile more often than Democratic ballots, so the conservative share of unclassified ballots exceeds its share of classified ballots
- At district level, conservative-referenced K > 1 in 99% of districts in the 18th, 99% in the 19th, 90% in the 20th and 92% in the 21st
- The 18th-election value is corrected against the official precinct counts. The raw transcription gives 1.355, and the sheets that already match the official counts give 1.383 (Section 3, V1c and V1f; Section 5-6)

**Winner-referenced K shows the lean is not toward the winner**
- K can be computed two ways: conservative reference (C_rc / C_cl) ÷ (D_rc / D_cl), and winner reference (W_rc / W_cl) ÷ (L_rc / L_cl), L = loser
- Winner-referenced K: 18th Park Geun-hye 1.379 [1.372, 1.386], 19th Moon Jae-in 0.640 [0.637, 0.643], 20th Yoon Suk-yeol 1.271 [1.266, 1.276], 21st Lee Jae-myung 0.767 [0.763, 0.771] (brackets are 95% CIs)
- In the 19th and 21st, which the Democratic candidate won, winner-referenced K < 1. Even the upper CI bound is below 1, and K < 1 in 99% (19th) and 92% (21st) of districts
- Winner-referenced K changes direction across elections, while conservative-referenced K exceeds 1 in all four. The lean moves with the conservative camp, not with the winner (Figure 6, Section 5-7)
- This lean alone cannot establish or rule out manipulation. Marking habits, sorter settings and operation, and the recheck assignment can all produce the same pattern (Section 6)

**K does not converge to a single value**
- Share of district-level variance in K that is not sampling error, I²: 0.87–0.99
- The 20th election has the widest 95% prediction interval, 0.78–2.08. Part of the reason is that the 20th-election data are machine readings

**The district ranking of K persists over 13 years**
- Correlation of district log K between the 18th and 21st elections: 0.54; between any two elections: 0.24–0.54

**K is larger where the conservative candidate's share is higher**
- In a weighted meta-regression, the standardized R1 coefficient is positive in all four elections, p < 0.001
- The share of people aged 60 and over changes sign across elections and is not a consistent explanatory variable

**Strength of evidence**
- "Conservative ballots are unclassified more often": strong evidence, confirmed in four elections, in two independent data sources (human transcription and machine reading), and against original tally-sheet images
- K asymmetry alone cannot decide whether manipulation occurred
- Several paths, including marking habits, sorter settings and operation, and the recheck assignment, can produce the same pattern. Separate evidence is needed to tell these paths apart
- That unclassified ballots are added into the final count means only that no ballots were lost. It does not mean that sorting and the recheck assignment were accurate

**Proposed verification criterion**
- The case for verification is not the asymmetry itself but an asymmetry whose beneficiary is the winner
- The recheck assignment of unclassified ballots is a human judgment. If the winner gained in that process, a recount or audit is warranted
- An asymmetry that runs against the winner does not undermine the legitimacy of the result
- Elections that meet this criterion: the 18th and the 20th. The final margin and the winner's gain in unclassified votes are compared in section 5-5

---

## 1. Questions and terms

**Research questions**
- Q1: Toward which candidate does the gap in unclassified rates run, and how does it look with the winner as reference?
- Q2: How much does the gap vary by region, and does the regional ranking persist across elections?
- Q3: Are there regional characteristics that explain the gap?

**Candidate groups**
- C (conservative candidate): 18th Park Geun-hye, 19th Hong Joon-pyo, 20th Yoon Suk-yeol, 21st Kim Moon-soo
- D (Democratic candidate): 18th Moon Jae-in, 19th Moon Jae-in, 20th Lee Jae-myung, 21st Lee Jae-myung
- X (third candidate): 18th all other candidates combined, 19th Ahn Cheol-soo, 20th Sim Sang-jung, 21st Lee Jun-seok

**Definition of unclassified**
- 18th and 19th: ballots the sorter could not send to a candidate's tray (미분류)
- 20th and 21st: recheck ballots (재확인대상) = final count − classified ballots
- Comparability: original 21st-election tally sheets show that recheck ballots include invalid ballots, e.g. 77 = 38 valid + 39 invalid. Both definitions therefore mean "ballots the sorter could not assign to a candidate directly"

---

## 2. Data

| Election | Source | Unit | Units | Note |
|---|---|---|---|---|
| 18th | k18-archive tally-sheet transcription | Counting unit (precinct bundle) | 11,236 (grade A or better) | Misreadings corrected against official precinct counts (Section 3, V1c). Covers 219 districts only. No tally sheets for all of Gyeongnam and Jeju, six districts in Gyeongbuk, Ganghwa-gun in Incheon, or Boeun-gun in Chungbuk |
| 18th (official) | k18-archive data.csv | District | 251 | Used for district distribution, correlations, meta-regression and sensitivity analysis |
| 19th | k19-archive data.csv | Precinct, in-district early, out-of-district early, overseas | 17,838 | Sorter operation records |
| 20th | k20-tally-archive digitization.csv | Tally-sheet page | 14,893 (grade A or better) | Machine reading. No data for Busan or Jeju |
| 21st | K18to21Election2 corrected_data transcription | Tally-sheet page | 18,084 | Human-verified transcription |
| 21st cross-check | k21-tally-archive digitization.csv | Tally-sheet page | 16,736 (grade A or better) | Machine reading |

- Official results: each archive's results.csv, used only as the verification benchmark
- Raw-data integrity: file hashes are in `data/raw/SHA256SUMS`. The 18th-election transcription created for this analysis is stored with its hash as `data/raw/k18_units_transcription.csv` (12,586 sheets)
- 18th-election transcription grades
  - A: sorter form; checked + unclassified = total for both Park Geun-hye and Moon Jae-in, with values in a sane range
  - A-repaired: arithmetic failed, so the unclassified value was derived as total − checked and repaired (483 sheets; flagged in the `repair` column)
  - B: everything else. Excluded from the main analysis
  - Official precinct correction: for 1,064 grade-A-or-better sheets, the unclassified value was replaced by official total − sorter value (quality flag `+official-fix`; Section 3, V1c)
  - Double reading: 6,675 sheets that failed arithmetic or belonged to districts whose sums differed from the official figures by more than 1% were read again with an arithmetic-check prompt; the reading with the higher arithmetic score was kept (875 sheets replaced)
- Page quality grades for the 20th election
  - A: reading status normal, constraints passed, and classified + recheck = final for C, D and X
  - A+nec: grade A and also matches the National Election Commission's official figures
  - B: everything else. Excluded from the main analysis and used only in sensitivity checks
  - Duplicate scans removed: among pages with the same district and the same 9 key numbers, only one is kept. 156 pages removed in the 20th, 3 in the 21st machine reading

---

## 3. Verification

**V1. 18th: does the file reproduce the official result?**
- File totals = official national vote: Park Geun-hye 15,773,128 and Moon Jae-in 14,692,632, both exact
- Classified + unclassified + hand-counted = total holds in all 251 districts
- In the 250 districts whose names match the official results, the vote difference is 0. The one unmatched district is Sejong City, created in 2012
- Scope: 29,484,122 ballots counted by sorter, 95.97% of all ballots. The rest, such as absentee ballots, were counted by hand

**V1b. 18th: tally-sheet transcription**
- All 12,586 tally sheets were transcribed: 12,021 sorter forms, 546 hand-count forms and 19 forms of unknown type. Grades: A 10,753, A-repaired 483 and B 785
- Tally sheets were present in 220 district folders, matching 219 of the 251 official districts. There are no originals for all of Gyeongnam and Jeju, six districts in Gyeongbuk, Ganghwa-gun in Incheon, or Boeun-gun in Chungbuk
- District-sum reconciliation over the 219 matched districts: sorter-column sums exactly matched the official classified figures in 97 districts for Park Geun-hye and 109 for Moon Jae-in; 124 districts matched within 0.1% for both candidates. Other districts appear to have missing sheets, duplicates or misreadings in the archive
- Transcribed unclassified sums exceed the official sums by 36,281 for Park Geun-hye and 77,181 for Moon Jae-in, mainly because of handwritten-digit misreadings concentrated in grade-B sheets. The main analysis therefore uses grade A or better only. Misreadings left within grade A or better are corrected in V1c
- Hand check of a stratified random sample of 30 sheets: 232 of 240 core fields matched (96.7%). Printed sorter columns were 98.3% accurate; handwritten checked, unclassified and total columns were 95–97% accurate
- Jongno-gu pilot: sorter-column sums matched the official figures exactly, and counting-unit-stratified K was 1.44, above the district-pooled 1.374. This is a local case whose direction can differ from the national unit-stratified result

**V1c. 18th: transcription vs official precinct-level results (added 2026-12-15)**
- Data: the NEC precinct-level results (`data/raw/k18-archive_results_results.csv`), with electorate, ballots cast and votes by candidate for each precinct
- Scope: the 11,236 grade-A-or-better sorter-form sheets
- Precinct matching (`code/02a_k18_match_official.py`): within each district, a score matrix of sheets × official precincts, solved as a one-to-one assignment (Hungarian)
  - Score = 4·[same electorate] + 4·[same ballots cast] + 1.5·[one digit off] + 3·jamo similarity (name) + 1·[same precinct number] + 1·[same candidate total]
  - Accepted when the score is at least 5 and at least 1 above the runner-up
  - Result: 11,235 sheets assigned, 1 not matched (Yeongcheon Buam-dong, no numbers). The 11,226 sheets also matched by the former name-first method get the same precinct in every case
- Vote type: election day 11,190 sheets, absentee 36, overseas 10
- Why names did not match: no English spellings were involved
  - Transcription typos: "투표구" (precinct) read as 두표구, 부표구 or 루표구; 읍, 면 and 동 misread as similar characters; misspelled neighbourhood names (e.g. 대면 for 대연, 문헌 for 문현, 갑만 for 감만)
  - Labels with only the district name and no precinct name, single-polling-station names ("XX면투표소"), and absentee or overseas sheets
  - A bug in this analysis's name-extraction rule, which attached the heading "제18대 대통령선거" to the name (fixed)
  - Among district names, only Sejong is spelled differently (official "세종특별자치시")
- Result: of 11,234 matched precincts, 1,104 (9.8%) have a candidate total that differs from the official count; 445 (4.0%) differ by more than 10 votes
- On 98.8% of the mismatched sheets, ballots cast equals the official figure. The sheet is the right precinct and the difference is a reading difference
- Types of mismatched candidate cells: 1–2 votes 349, one unclassified digit misread 327, unclassified digit count misread 147, one total digit misread 114, other 54, checked value misread 23
- Gap in the grade-A rule: if the total is misread and the unclassified value is read to fit it, checked + unclassified = total still holds. Mismatch rate: grade A 7.6%, A-repaired 58.8%
- Direction of the misreadings: on the mismatched sheets, transcribed unclassified values exceed the values implied by the official counts (Park Geun-hye 45,738 vs 38,110; Moon Jae-in 36,998 vs 28,217). The excess is larger for Moon Jae-in, so the uncorrected K is lower
- Correction rule (set from the V1f image readings and then frozen, without looking at K)
  - Scope: single-sheet election-day precincts whose sheet ballots cast equal the official figure
  - Sorter-column check: if the sum of candidate sorter values + unclassified count = ballots cast, the transcribed sorter values are trusted (97.3%)
  - Trusted: unclassified = official total − sorter value. Not trusted: unclassified = official total − transcribed checked value
  - If the result is below 0 or above 30% of the official total (99.9th percentile of clean sheets), the value is not corrected and is flagged (24 Park cells, 19 Moon cells)
- Not corrected: 110 sheets in multi-sheet precincts, absentee or overseas, or with a ballots mismatch. Sheets may be missing or ballots misread, so the transcribed values are kept
- Records: `data/derived/k18_precinct_match.csv` (matching and correction per sheet), `verification/v1c_k18_precinct_mismatch.csv` (mismatched sheets and types)

**V1e. 18th: original tally-sheet images for mismatched sheets**
- Sample: 33 random sheets across the V1c types plus 4 examples checked earlier, 37 in all (original images, 640×905)
- Result: on all 37 sheets, the final value after the handwritten correction on the sheet equals the official count
- Causes: the pre-correction value was transcribed on 19 sheets; handwritten digits were misread on 18
- Implication: the differences from the official counts arise in transcription, not at the count. This supports deriving unclassified values from the official totals
- Record: `verification/v1e_k18_image_check.csv`

**V1f. 18th: image reference table for the correction rule (added 2026-12-15)**
- Purpose: to stop the value from changing each time a rule is added, the rule was set from image readings, which do not depend on K, and then frozen
- Reading basis: checked + unclassified = total in each row, the column sums in the valid-votes row, and visible handwritten corrections
- Design sample: 20 random cells from the 60 sheets where the former rule and a per-cell misreading-cost rule disagree
  - Former rule right on 17 cells (total error 53 votes); per-cell cost rule right on 3
  - The 3 cells the former rule got wrong all failed the sorter-column check, which was added to the frozen rule; it gets all 20 right
- Holdout sample: 11 random cells drawn after the rule was frozen, from sheets where it differs from the former rule (one image failed to download)
  - Frozen rule right on 7 (total error 7 votes); former rule right on 3 (total error 89 votes)
  - Remaining errors are 1–3 votes per cell: a checked value that legitimately differs from the sorter by 1–2, or both values misread
- Effect: 18th K_MH 1.378 → 1.379. Across rules it stays within 1.378–1.384 (Section 5-6)
- Record: `verification/v1f_k18_image_reference.csv`

**V2. 19th: counting-unit arithmetic**
- After filling 412 blank cells with 0, classified + unclassified = total holds for all 5 candidates in all 17,838 units
- 5 districts where the district subtotal differs from the sum of its units: Songpa-gu 43,341, Yeongdong-gun 1,575, Bonghwa-gun −343, Jeungpyeong-gun 267, Cheongju Sangdang-gu 238
- Dropping these 5 districts moves K_MH from 1.563 to 1.564, with no effect on the result
- The file's Moon Jae-in total is 99.10% of the official vote. The gap is hand-counted ballots such as home and shipboard voting

**V3. 20th: coverage and quality of the machine reading**
- Pages by grade: A+nec 8,575, A 6,318, B 2,328
- Grade A or better covers 77.8% of the two candidates' official vote; the district median is 91.6%
- 11 districts exceed the official count by more than 0.5%, which points to district-label errors. In Boseong-gun the conservative candidate's count is 2.25 times the official figure
- Boseong-gun and Jeonju Deokjin-gu are the 20th-election district K outliers (15.8 and 4.6). Both are among the 11 districts, so they are treated as reading errors

**V4. 21st: transcription vs machine reading**
- The transcription covers 98.04% of the official vote: 252 of 253 districts, district median 99.5%
- Comparing 15,086 matching pages, all 4 key values agree on 94.3% of pages
- Agreement by machine-reading grade: A+nec 97.7%, A 99.1%, B 55.3%
- Implication: machine readings of grade A or better nearly reproduce the human transcription. This supports using the 20th-election grade A or better data, produced the same way, in the main analysis

**V5. Direct check against original tally-sheet images**
- Sample: 10 random pages of grade A or better (5 from the 20th, 5 from the 21st, random seed 2026)
- Result: all 60 values on the 10 pages match the data. The 5 pages from the 21st also match the transcription
- One handwritten value that looked like "66" was confirmed as 60 by arithmetic: 1,053 + 60 = 1,113
- Record: `verification/v5_image_sample.csv`, including each page's original image address

---

## 4. Methods

**2×2 table for counting unit i**

| | Unclassified | Classified |
|---|---|---|
| C | C_rc,i | C_cl,i |
| D | D_rc,i | D_cl,i |

**K estimators**

```
K_agg = (ΣC_rc / ΣD_rc) ÷ (ΣC_cl / ΣD_cl)                     national pooled
K_MH  = Σ_i (C_rc,i · D_cl,i / n_i) ÷ Σ_i (D_rc,i · C_cl,i / n_i)   stratified by counting unit, n_i = sum of the four cells
95% CI: Robins–Breslow–Greenland variance
KX_MH = same formula with X in place of C
```

- K_agg mixes in compositional differences between units. K_MH pools only comparisons within the same counting unit
- K = 1: both candidates' ballots are unclassified at the same rate. K > 1: the conservative candidate's ballots are unclassified relatively more often

**District heterogeneity**

```
y_j = log K_j,  v_j = 1/C_rc + 1/C_cl + 1/D_rc + 1/D_cl   (district j)
y_j = μ + u_j + e_j,  u_j ~ N(0, τ²),  e_j ~ N(0, v_j)        DerSimonian–Laird
I² = (Q − df) / Q
95% prediction interval = exp(μ ± 1.96 τ)   (estimation error in μ ignored, with over 200 districts)
```

**Meta-regression**

```
y_j = β0 + β1·older60_j + β2·R1_j + β3·U_j + ε_j,  weights 1/(v_j + τ²),  HC3 standard errors
R1 = C_cl / (C_cl + D_cl)     conservative share of classified ballots
U  = overall unclassified rate
older60 = share aged 60+ in 2012 (the value in the 18th-election data, used as a proxy for every election)
All three predictors standardized
```

**Persistence:** Pearson and Spearman correlations of district log K between elections

---

## 5. Results

### 5-1. K by election

| | 18th | 19th | 20th | 21st |
|---|---|---|---|---|
| Counting units | 11,236 | 17,838 | 14,893 | 18,084 |
| Stratification unit | Counting unit (219 districts) | Counting unit | Counting unit | Counting unit |
| Unclassified rate | 3.25% | 3.78% | 5.13% | 2.32% |
| Conservative unclassified rate | 3.67% | 5.07% | 5.60% | 2.61% |
| Democratic unclassified rate | 2.75% | 3.22% | 4.70% | 2.13% |
| K_agg | 1.348 | 1.606 | 1.204 | 1.230 |
| K_MH [95% CI] | 1.379 [1.372, 1.386] | 1.563 [1.555, 1.570] | 1.271 [1.266, 1.276] | 1.303 [1.296, 1.310] |
| Third candidate KX_MH | 4.05 | 1.19 | 0.96 | 1.01 |
| District median K | 1.467 | 1.619 | 1.265 | 1.335 |
| Random-effects K | 1.467 | 1.615 | 1.276 | 1.304 |
| τ | 0.133 | 0.101 | 0.250 | 0.138 |
| I² | 0.93 | 0.87 | 0.99 | 0.92 |
| 95% prediction interval | 1.13–1.90 | 1.33–1.97 | 0.78–2.08 | 1.00–1.71 |

![Figure 1](figures/fig1_k_by_election_en.png)

**Interpretation**
- With the conservative candidate as reference, the K_MH confidence interval excludes 1 in all four elections
- The 18th-election counting-unit-stratified K of 1.379 is below the former district-stratified 1.435, the national pooled 1.394 and the district median 1.467. The value depends on both the stratification level and the coverage. The "18th K = 1.5" cited by The Plan is close to district-median or regression-type summaries and does not contradict the pooled or stratified values
- K_agg is often smaller than K_MH (18th, 20th, 21st). Pooling the whole country partly hides within-unit differences. Only the 19th goes the other way
- The third-candidate KX is near 1 in the 19th to 21st elections. The 18th value of 4.05 (4.41 in the official district data) combines several minor candidates and is not interpreted

### 5-2. K_MH by vote type

| Vote type | 18th | 19th | 20th | 21st |
|---|---|---|---|---|
| In-district early voting | — | 1.58 | 1.24 | 1.43 |
| Out-of-district early voting | — | 1.48 | 1.35 | 1.21 |
| Election day | 1.38 | 1.57 | 1.29 | 1.27 |

![Figure 3](figures/fig3_unclassified_rate_en.png)

**Interpretation**
- With the conservative candidate as reference, K > 1 for every vote type, so the pattern is not specific to one way of voting
- The order among vote types changes by election. In-district early voting is highest in the 21st (1.43) but lowest in the 20th
- The 18th had no early voting. Sorter-form sheets are mostly election-day precincts; 35 absentee sheets (K_MH 1.40) and 10 overseas sheets are included in the overall value

### 5-3. District distribution and persistence

![Figure 2](figures/fig2_district_spread_en.png)

| Pearson correlation | 19th | 20th | 21st |
|---|---|---|---|
| 18th | 0.44 | 0.28 | 0.54 |
| 19th | | 0.24 | 0.48 |
| 20th | | | 0.38 |

| Spearman correlation | 19th | 20th | 21st |
|---|---|---|---|
| 18th | 0.45 | 0.55 | 0.56 |
| 19th | | 0.54 | 0.42 |
| 20th | | | 0.70 |

- District K for the 18th is calculated from the complete official district data (251 districts). Pairwise district counts range from 184 to 244

![Figure 5](figures/fig5_persistence_18_21_en.png)

**Interpretation**
- Within each election, district differences in K are too large to be sampling error (I² 0.87 or higher)
- Districts with high K tend to have high K in other elections too
- Correlations involving the 20th are lowest. Districts with reading errors and lower coverage both pull these correlations down

### 5-4. Regional characteristics and K

| Standardized coefficient | 18th | 19th | 20th | 21st |
|---|---|---|---|---|
| R1 | 0.064*** | 0.070*** | 0.085*** | 0.116*** |
| older60 | 0.035** | −0.028 | −0.115 | 0.008 |
| U | −0.050*** | −0.059** | 0.167 | −0.005 |
| Weighted R² | 0.26 | 0.40 | 0.30 | 0.45 |
| Districts | 251 | 245 | 214 | 244 |

\*\*\* p < 0.001, \*\* p < 0.01

![Figure 4](figures/fig4_logk_vs_r1_en.png)

| K_MH by region | 18th | 19th | 20th | 21st |
|---|---|---|---|---|
| Honam (Gwangju, Jeonbuk, Jeonnam) | 1.30 | 1.28 | 1.26 | 1.05 |
| Yeongnam (Daegu, Gyeongbuk, Busan, Ulsan, Gyeongnam) | 1.42 | 1.55 | 1.34 | 1.40 |
| Rest of the country | 1.38 | 1.58 | 1.25 | 1.29 |

- Yeongnam in the 18th excludes Gyeongnam, for which no tally sheets are available, and part of Gyeongbuk, so its composition differs from Yeongnam in the other elections. The official district-data value for 18th-election Yeongnam is 1.55

**Interpretation**
- K is larger where the conservative candidate's share is higher. The R1 coefficient is positive in all four elections
- K > 1 even in Honam. Yeongnam is largest in the 18th, 20th and 21st; in the 19th, the rest of the country (1.58) and Yeongnam (1.55) are close. Honam in the 21st (1.05) is closest to 1
- In the uncorrected 18th-election transcription, Honam (1.41) exceeded Yeongnam (1.37); the correction reverses the order. Regional values are sensitive to transcription quality
- This data cannot tell what causes the regional differences in K (residents' habits, sorter operation and so on). It only shows that K moves with the conservative candidate's vote share
- The 60-and-over share changes direction by election. Because it is a 2012 proxy, this analysis cannot judge an age effect

### 5-5. Winner as reference: final margin and the winner's gain in unclassified votes

| | 18th | 19th | 20th | 21st |
|---|---|---|---|---|
| Winner / runner-up | Park Geun-hye / Moon Jae-in | Moon Jae-in / Hong Joon-pyo | Yoon Suk-yeol / Lee Jae-myung | Lee Jae-myung / Kim Moon-soo |
| Official final margin | 1,080,496 | 5,570,951 | 247,077 | 2,891,874 |
| Winner's unclassified votes | 559,138 | 428,417 | 708,851 | 358,604 |
| Runner-up's unclassified votes | 374,615 | 396,292 | 596,139 | 370,286 |
| Raw difference | +184,523 | +32,125 | +112,712 | −11,682 |
| Excess | +69,320 | −73,346 | +67,798 | −38,164 |
| Winner-referenced K_MH | 1.379 | 0.640 | 1.271 | 0.767 |
| Data coverage of the two candidates' official vote | 96.0% | 99.2% | 77.8% | 98.0% |

```
Raw difference = Σ W_rc − Σ L_rc                             W = winner, L = runner-up
Excess = Σ_i [W_rc,i − (W_rc,i + L_rc,i) · W_cl,i / (W_cl,i + L_cl,i)]
         votes the winner received beyond what a split of unclassified ballots
         in proportion to classified ballots within counting unit i would give
         (official district level for the 18th excess; K from transcribed counting units in 219 districts)
```

**Interpretation**
- The raw difference depends on vote size. Moon Jae-in in the 19th has a raw difference of +32,125, but an excess of −73,346 once vote shares are accounted for
- K or the excess is the better measure of who benefited. By that measure the winner benefited in the 18th and 20th
- 18th: even if every unclassified assignment were reversed, the raw difference of 184,523 falls short of the 1,080,496 margin. The criterion is not whether the result could flip but whether the beneficiary is the winner
- 20th: the data cover only 77.8% of the official vote, so the gain is a lower bound. Scaling up on the assumption that uncovered areas resemble covered ones gives a raw difference of about 145,000 and an excess of about 87,000, both below the 247,077 margin. This assumption is weak because Busan and Jeju are missing
- Of the 1,054,343 unclassified ballots in the 18th, 107,138 invalid ballots were not assigned to any candidate and are excluded from these calculations

### 5-6. Sensitivity

| Condition | K_MH |
|---|---|
| 18th counting units, grade A or better, corrected against official precincts (main analysis) | 1.379 |
| 18th uncorrected transcription (former main analysis) | 1.355 |
| 18th sheets matching the official precinct totals only (10,130 sheets) | 1.383 |
| 18th election-day precincts only (excluding absentee and overseas) | 1.379 |
| 18th official district stratification (former method) | 1.435 |
| 20th main analysis (grade A or better) | 1.271 |
| 20th A+nec only | 1.241 |
| 20th including grade B | 1.270 |
| 20th excluding the 11 districts above the official count | 1.253 |
| 21st main analysis (transcription) | 1.303 |
| 21st machine reading, grade A or better | 1.305 |
| 21st machine reading, A+nec only | 1.302 |
| 19th excluding the 5 subtotal-mismatch districts | 1.564 |

**Interpretation**
- For the 19th–21st elections, changing the data-quality conditions moves K_MH by 0.03 or less
- The corrected 18th value (1.379) and the value from sheets that already match the official counts (1.383) are nearly the same, so the correction rule does not create the result
- The image-checked frozen rule, the former rule, the per-cell cost rule and sheets passing the sorter-column check all give 1.378–1.384 (V1f)
- Transcription misreadings pull the 18th value down by about 0.02 (uncorrected 1.355)
- For the 18th, K ranges from 1.36 to 1.44 depending on transcription quality and stratification level, so the direction and ordering are more robust than the exact value

### 5-7. Two definitions of K: conservative reference and winner reference, and verification quantities

Changing the reference candidate reciprocates K. The Plan (Jeon Hee-kyung and Hyun Hwa-shin, 2017) used the winner as reference and reported 1.5 for the 18th and 0.6 for the 19th; this analysis uses the conservative candidate as its main reference and reports the winner reference alongside. These are opposite-reference presentations of the same data, not a contradiction.

Two definitions of K:
- Conservative-referenced K = (C_rc / C_cl) ÷ (D_rc / D_cl), C = conservative candidate, D = Democratic candidate
- Winner-referenced K = (W_rc / W_cl) ÷ (L_rc / L_cl), W = winner, L = loser (runner-up)
- The two are equal in the 18th and 20th, which the conservative candidate won, and reciprocals in the 19th and 21st, which the Democratic candidate won. The 95% CI is reciprocated too

| Election | Winner / loser | Conservative-ref. K_agg | Conservative-ref. K_MH | Winner-ref. K_agg | Winner-ref. K_MH [95% CI] | Districts with winner-ref. K < 1 |
|---|---|---|---|---|---|---|
| 18th | Park Geun-hye / Moon Jae-in | 1.394 | 1.379 | 1.394 | 1.379 [1.372, 1.386] | 2 / 251 (1%) |
| 19th | Moon Jae-in / Hong Joon-pyo | 1.606 | 1.563 | 0.623 | 0.640 [0.637, 0.643] | 248 / 250 (99%) |
| 20th | Yoon Suk-yeol / Lee Jae-myung | 1.204 | 1.271 | 1.204 | 1.271 [1.266, 1.276] | 22 / 223 (10%) |
| 21st | Lee Jae-myung / Kim Moon-soo | 1.230 | 1.303 | 0.813 | 0.767 [0.763, 0.771] | 232 / 252 (92%) |

![Figure 6](figures/fig6_k_winner_reference_en.png)

- For the 18th, K_agg is the official national pooled value and K_MH is counting-unit-stratified from the transcription (219 districts). The district column uses the complete official 18th data (251 districts) and, for the other elections, the main-analysis district-level K (results/district_logk.csv)
- Conservative-referenced K exceeds 1 in all four elections, while winner-referenced K is below 1 in the 19th and 21st. Unclassified ballots lean toward the conservative candidate, not the winner
- In the 19th and 21st, winner-referenced K stays below 1 up to the upper CI bound (0.643, 0.771) and in 92–99% of districts. This is a nationwide pattern, not sampling noise or a few regions
- Reading the lean as "toward the winner" holds only in the 18th and 20th, which the conservative candidate won. In the 19th and 21st the winner's ballots were less often unclassified than the loser's
- Winner-reference K < 1 in the 19th and 21st is the same asymmetry as conservative-reference K > 1. The reference direction alone does not establish or rule out manipulation

The quantities below apply a proposed audit trigger: verification is called for when the winner is the one who gains more from the unclassified/recheck pool. This does not assert a legal recount requirement; it shows where each election stands under that criterion.

| Election | Classified-ballot margin (conservative − Democratic) | Unclassified-pool difference (winner − runner-up) | Official final margin | Coverage |
|---|---|---|---|---|
| 18th | +967,057 | +184,523 | 1,080,496 | Official national data |
| 19th | −5,460,332 | +32,125 | 5,570,951 | Sorter-counted ballots (hand count excluded) |
| 20th | −151,801 | +112,712 | 247,077 | Grade A or better; 77.8% of official vote (Busan and Jeju missing) |
| 21st | −2,651,977 | −11,682 | 2,891,874 | Verified transcription; 98.0% of official vote |

- The winner gained relatively more from the unclassified pool in the 18th and 20th. In the 19th the winner gained more in absolute votes but less relative to the classified base (K < 1); in the 21st the winner gained less by both measures
- In the covered 77.8% of the 20th election, classified ballots alone put the Democratic candidate ahead, and the unclassified-pool difference is close to half the final margin. Because coverage is incomplete, this must not be read as a national classified-ballot margin

---

## 6. Alternative explanations

**What the final total does and does not tell us**
- 18th: classified + unclassified + hand-counted = official vote; 20th and 21st: classified + recheck = final. This means no ballots were lost
- Unclassified ballots include invalid ballots and ambiguous ballots (marked in another candidate's box, or across two boxes). A person decides which candidate each goes to, and that assignment is itself something to verify
- If the sorter misclassifies a ballot into another candidate's bundle, it never shows up in the unclassified count and stays in the final count
- The final total is therefore not evidence that sorting and assignment were accurate

**Paths that could produce K > 1**

| Path | Evidence in this analysis | Judgment |
|---|---|---|
| Different marking habits (stamp position, smudging, marks across two boxes) | No data on marking habits by voter group | Cannot be ruled out |
| Age composition | 2012 proxy shows no consistent direction | Unresolved |
| Ballot position (candidate number) | C was number 1 in the 18th and number 2 in the 19th–21st; K > 1 in both cases | Ballot order alone is a poor explanation |
| Invalid-ballot rulings | Invalid ballots are excluded from K, but invalid rulings and candidate assignment happen in the same recheck process | To be verified together with the recheck assignment |
| Sorter settings and operation | Regional differences and persistence of K exist, but there is no equipment information | Unresolved |
| Recheck assignment | No record that separates candidate votes before and after assignment | Cannot be judged from this data alone |
| Deliberate manipulation | No data that directly show or rule out a manipulation path | Cannot be judged from this data alone |

---

## 7. Limitations

- The 18th-election counting-unit transcription covers only 219 districts. There are no tally-sheet originals for all of Gyeongnam and Jeju, six districts in Gyeongbuk, Ganghwa-gun in Incheon, or Boeun-gun in Chungbuk; within covered districts there are also missing sheets and misreadings, so the main analysis uses grade-A-or-better units only. District distribution, correlations and meta-regression use the complete official district data
- The 18th-election correction assumes the transcribed sorter values are right and subtracts them from the official totals. Sorter-column district sums match the official figures exactly in only 97 of 219 districts for Park Geun-hye, so sorter misreadings may remain
- The 39 mismatched sheets that were not corrected and the 10 unmatched sheets keep their transcribed values
- The 18th-election image check is a sample of 37 sheets, read directly by Claude from low-resolution images
- The 20th is a machine reading covering only 77.8% of the official vote, with no data for Busan or Jeju
- The age variable is from 2012 and does not reflect 13 years of population change
- The cause of the 18th-election third-candidate KX of 4.05 (4.41 in the official district data) is not identified
- In all four elections, unclassified and recheck ballots include invalid ballots. K uses only ballots assigned to candidates after recheck, so it takes the assignment as given
- K_MH confidence intervals that ignore correlation between counting units may be too narrow. This is why district random-effects results are shown alongside

---

## 8. Neutrality and AI use

**Neutrality**
- The analysis neither supports nor opposes any candidate, party or interpretation of the result
- Every number comes with its data source and calculation, and the reproduction code is public
- Conclusions are stated only as far as the data support them

**AI use**
- Claude (Anthropic) carried out the whole process: analysis design, code, verification, figures and report writing
- Claude also read the original tally-sheet images directly for the checks in V5 (10 pages, 20th and 21st) V1e (37 sheets, 18th) and V1f (31 cells, 18th)
- Gyver made the analysis request and decided how to enter

---

## 9. Files

- `code/`: reproduction steps, including the 18th-election transcription script and precinct matching (`02a_k18_match_official.py`)
- `data/raw/`: raw files and their hashes, including the 18th-election tally-sheet transcription (`k18_units_transcription.csv`)
- `data/derived/units.csv`: combined counting-unit table for the four elections
- `data/derived/k18_precinct_match.csv`: 18th-election sheet-to-precinct matching and corrected values
- `verification/`: verification results V1–V6, including the 18th-election district reconciliation, 30-sheet hand check, precinct check (V1c), image check (V1e) and the correction rule's image reference table (V1f)
- `results/`: K estimates, winner-referenced margin and gain, reference-candidate and verification quantities (`reference_audit.csv`), sensitivity, district log K, meta-regression, Pearson and Spearman correlations, regional blocs
- `figures/`: 6 figures in Korean and English
