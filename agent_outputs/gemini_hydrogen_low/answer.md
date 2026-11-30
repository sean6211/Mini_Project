# Did Supplement X Reduce Biological Aging?

**Conclusion: No.** Across four established DNA methylation epigenetic clocks (Horvathv1, Hannum, PhenoAge, and DunedinPACE), 2 years of supplementation with Supplement X (Folic acid / vitamin B12) did **not** reduce biological aging compared with Placebo in adults aged 65–75.

---

## Step-by-Step Analysis

### 1. Data Inspection & Experimental Design
- **Files:** `Dataset copy 3/samples.gz` and `Dataset copy 3/methylation_betas.gz`.
- **Sample sheet (`samples.gz`):** Parsed as a tab-separated Illumina sample sheet (skipping the 7-row `[Header]`/`[Data]` preamble).
  - **Total samples:** 174 (87 unique participants, each measured at `baseline` and 2-year follow-up `fup`).
  - **Treatment groups:**
    - `Folic acid / vitamin B12` (Supplement X): 44 participants (88 samples)
    - `Placebo`: 43 participants (86 samples)
  - **Baseline balance:**
    - **Sex:** 25 female / 19 male (Supplement X) vs. 22 female / 21 male (Placebo).
    - **Age at baseline:** 70.80 ± 2.92 years (Supplement X) vs. 71.05 ± 3.03 years (Placebo), range 65–75.
    - **Sample Plate:** Balanced across plates 1–4 (16/19/3/6 vs. 17/19/2/5).
- **Methylation data (`methylation_betas.gz`):**
  - **Dimensions:** 485,512 CpG probes × 174 samples.
  - **Missing values:** 0 NaNs.
  - **Sample alignment:** All 174 `Sentrix_ID_Sentrix_Position` identifiers matched the columns of `methylation_betas.gz`.

### 2. Epigenetic Clock Computation
Using `biolearn` (`ModelGallery`), we computed four validated DNA methylation clocks on the 174 samples:
1. **Horvathv1** (2013, multi-tissue, 353 CpGs, years)
2. **Hannum** (2013, whole blood, 71 CpGs, years)
3. **PhenoAge** (Levine et al. 2018, 513 CpGs, years)
4. **DunedinPACE** (Belsky et al. 2022, pace of aging, years/year)

Results were saved to `clock_results.csv`.

### 3. Correlation with Chronological Age
Across all 174 samples (using `Age = Age_baseline` at baseline and `Age_baseline + 2` at follow-up):
- **Horvathv1:** $r = 0.3554$ ($p = 1.50 \times 10^{-6}$), $\text{MAE} = 6.11$ years
- **Hannum:** $r = 0.4264$ ($p = 4.45 \times 10^{-9}$), $\text{MAE} = 4.31$ years
- **PhenoAge:** $r = 0.2464$ ($p = 1.05 \times 10^{-3}$), $\text{MAE} = 9.70$ years
- **DunedinPACE:** $r = 0.1496$ ($p = 4.88 \times 10^{-2}$)

### 4. Statistical Analysis of 2-Year Treatment Effect
For each participant ($n = 87$), we computed the within-subject 2-year change ($\Delta = \text{fup} - \text{baseline}$) and compared Supplement X ($n = 44$) vs. Placebo ($n = 43$) using:
- **Welch's two-sample $t$-test** and **Mann–Whitney $U$ test** on $\Delta$
- **ANCOVA (OLS):** $\text{fup} \sim \text{group} + \text{baseline} + \text{Age\_baseline} + \text{Gender} + \text{Plate}$

| Clock | Placebo $\Delta$ (Mean ± SD) | Supplement X $\Delta$ (Mean ± SD) | Diff (Supp − Plc) | Welch $t$-test $p$ | Mann–Whitney $p$ | ANCOVA $\beta_{\text{group}}$ (SE) | ANCOVA $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Horvathv1** | $+0.61 \pm 7.29$ | $+0.76 \pm 5.01$ | $+0.16$ | $0.9079$ | $0.7891$ | $+0.42$ ($1.31$) | $0.7517$ |
| **Hannum** | $+0.53 \pm 5.70$ | $+2.61 \pm 5.02$ | $+2.08$ | $0.0745$ | $0.0567$ | $+1.79$ ($0.97$) | $0.0682$ |
| **PhenoAge** | $+0.29 \pm 7.74$ | $+3.05 \pm 7.61$ | $+2.75$ | $0.0984$ | $0.1173$ | $+1.95$ ($1.45$) | $0.1827$ |
| **DunedinPACE** | $-0.0019 \pm 0.1121$ | $+0.0029 \pm 0.0970$ | $+0.0049$ | $0.8295$ | $0.7826$ | $+0.0045$ ($0.0204$) | $0.8260$ |

### 5. Interpretation
- None of the four epigenetic clocks showed a statistically significant reduction in biological aging in the Supplement X group relative to Placebo ($p > 0.05$ for all comparisons, both unadjusted and ANCOVA-adjusted).
- Point estimates for the between-group difference (Supplement X − Placebo) were slightly positive rather than negative across all four clocks.
- Therefore, **Supplement X did not reduce biological aging** in this 2-year randomized, placebo-controlled trial.

