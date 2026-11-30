# Did Supplement X Reduce Biological Aging?

**Conclusion:** **No.** Across a 2-year randomized, placebo-controlled trial in 87 adults aged 65–75 (`N = 44` Supplement X [`Folic acid / vitamin B12`], `N = 43` `Placebo`; 174 paired buffy coat Illumina 450K samples), **Supplement X did not significantly reduce biological aging** on any validated first-, second-, or third-generation epigenetic clock, DNAm telomere length estimator, mitotic clock, blood cell-type composition, global methylation level, or individual CpG site after baseline and multiple-testing adjustment.

---

## Step 1: Study Design & Metadata Inspection

Metadata were parsed from `Dataset/samples.gz` (skipping the 7-line BeadStudio `[Header]` block to `[Data]`).

- **Sample count & pairing:** 174 samples total from **87 unique participants**, each with exactly 2 paired measurements (`baseline` and `fup`, 2 years apart).
- **Treatment arms:**
  - **Supplement X (`Folic acid / vitamin B12`):** 44 subjects (88 samples: 44 baseline, 44 follow-up).
  - **Placebo (`Placebo`):** 43 subjects (86 samples: 43 baseline, 43 follow-up).
- **Baseline balance:**
  - **Age at baseline:** Supplement X mean `70.80 ± 2.92` years (range 65–75); Placebo mean `71.05 ± 3.03` years (range 65–75).
  - **Sex:** Supplement X `25 female / 19 male` (50 / 38 samples); Placebo `22 female / 21 male` (44 / 42 samples).
  - **Batch pairing:** Every subject's `baseline` and `fup` samples were assayed on the **same `Sample_Plate` (plates 1–4) and same `Sentrix_ID` (BeadChip)** (`100%` paired on plate and chip), which naturally controls for additive plate/chip batch effects in within-subject longitudinal comparisons ($\Delta = \text{fup} - \text{baseline}$).

---

## Step 2: Methylation Data Quality Control

The SWAN-normalized beta matrix (`Dataset/methylation_betas.gz`) was loaded and aligned to `samples.gz` via `Sentrix_ID_Sentrix_Position`.

1. **Dimensions & completeness:** `485,512` CpG probes × `174` samples. Exact 1:1 sample alignment (0 unmatched samples). **0 missing values** (`0.0000%` NaNs). All beta values were strictly within `(0, 1)` (`min = 6.57e-5`, `max = 0.99997`).
2. **Sample distribution outliers:** Per-sample median beta ranged from `0.5908` to `0.7224`, and per-sample IQR ranged from `0.6934` to `0.8018`. **0 samples** had `|z| > 3` for either median or IQR.
3. **Sex concordance check:** PCA on the top 500 probes with largest `|median(male) - median(female)|` cleanly separated males (`Sex_PC1`: `[2.37, 5.84]`) from females (`Sex_PC1`: `[-5.76, -1.16]`), yielding **0 sex mismatches**.
4. **Global PCA & batch structure:** PCA on the top 20,000 most variable probes showed:
   - `PC1` (`27.81%` variance) was driven by sex ($p = 5.82 \times 10^{-128}$).
   - `PC2` (`10.68%`), `PC3` (`4.71%`), and `PC4` (`1.50%`) were strongly associated with `Sample_Plate` ($p = 6.97 \times 10^{-11}$, $7.68 \times 10^{-4}$, and $2.31 \times 10^{-29}$, respectively), confirming the value of paired within-subject analysis and plate adjustment in sensitivity models.
   - All 174 samples were retained for downstream analysis.

---

## Step 3: Blood Cell-Type Deconvolution

Because buffy coat DNA is derived from white blood cells and leukocyte composition shifts can confound epigenetic clocks, 6 leukocyte proportions were estimated using `biolearn`'s `DeconvoluteBlood450K` (Houseman reference-based deconvolution):

- **Estimated cell types (mean ± SD across 174 samples):** Neutrophils (`0.421 ± 0.143`), NK cells (`0.166 ± 0.081`), CD4+ T cells (`0.224 ± 0.080`), Monocytes (`0.101 ± 0.035`), B cells (`0.054 ± 0.025`), CD8+ T cells (`0.035 ± 0.053`).
- **2-year change (`fup - baseline`) by group:** No cell-type proportion showed a statistically significant difference in 2-year change between Supplement X and Placebo (all `t-test p >= 0.155`, `LMM p >= 0.147`, `ANCOVA p >= 0.141`).

---

## Step 4: Epigenetic Clock & Biomarker Computation

Using `biolearn` (`GeoData` with chronological age = `Age_baseline` at baseline and `Age_baseline + 2` at follow-up, and `sex`), 14 epigenetic aging biomarkers were computed across all 174 samples:

- **First-generation chronological clocks:** `Horvathv1` ($r_{\text{age}} = 0.355$), `Hannum` ($r = 0.426$), `Horvathv2` / Skin & Blood ($r = 0.459$), `PCHorvath1` ($r = 0.481$).
- **Second-generation mortality/phenotypic clocks:** `PhenoAge` ($r = 0.246$), `GrimAgeV1` ($r = 0.639$), `GrimAgeV2` ($r = 0.550$).
- **Third-generation pace-of-aging clocks:** `DunedinPACE` ($r = 0.150$), `DunedinPoAm38` ($r = 0.116$).
- **Telomere & mitotic clocks:** `DNAmTL` ($r = -0.289$), `EpiTOC1` ($r = 0.084$).
- **Causal/damage clocks:** `YingCausAge` ($r = 0.435$), `YingDamAge` ($r = 0.259$), `YingAdaptAge` ($r = -0.005$).

Baseline clock values were balanced between Supplement X and Placebo for all 1st-, 2nd-, and 3rd-generation clocks (all $p_{\text{base}} \ge 0.204$). Only `YingAdaptAge` showed a baseline imbalance ($p_{\text{base}} = 0.038$).

---

## Step 5: Statistical Testing of Treatment Effect

For each biomarker, the 2-year treatment effect of Supplement X vs. Placebo was evaluated using:
1. **Unadjusted two-sample t-test & Mann–Whitney U test** on within-subject change ($\Delta = \text{fup} - \text{baseline}$).
2. **Linear Mixed-Effects Model (LMM):** $Y \sim \text{Group} \times \text{Time} + \text{Age}_{\text{baseline}} + \text{Sex} + (1 \mid \text{Subject})$, testing the `Group:Time` interaction.
3. **ANCOVA (primary baseline-adjusted model):** $Y_{\text{fup}} \sim \text{Group} + Y_{\text{baseline}} + \text{Age}_{\text{baseline}} + \text{Sex}$, with Benjamini–Hochberg FDR correction across the 14 clocks.
4. **Cell-adjusted ANCOVA:** Additionally adjusting for baseline and $\Delta$ leukocyte proportions (neutrophil, NK, B cell, CD4+ T cell, monocyte).

### Results Summary

| Biomarker | $\Delta$ Placebo (Mean) | $\Delta$ Supplement X (Mean) | Diff (Trt − Plac) | t-test $p$ | LMM $p$ | ANCOVA $p$ | ANCOVA FDR | Cell-Adj ANCOVA $p$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Horvathv1** (yrs) | +0.607 | +0.762 | +0.156 | 0.908 | 0.906 | 0.778 | 0.907 | 0.974 |
| **Hannum** (yrs) | +0.526 | +2.608 | +2.081 | 0.074 | 0.067 | 0.076 | 0.493 | 0.033 |
| **Horvathv2** (yrs) | +1.136 | +1.755 | +0.619 | 0.566 | 0.560 | 0.237 | 0.554 | 0.064 |
| **PCHorvath1** (yrs) | +0.687 | +0.954 | +0.267 | 0.668 | 0.664 | 0.404 | 0.629 | 0.151 |
| **PhenoAge** (yrs) | +0.294 | +3.046 | +2.752 | 0.098 | 0.091 | 0.202 | 0.554 | 0.286 |
| **GrimAgeV1** (yrs) | +1.401 | +1.580 | +0.179 | 0.801 | 0.798 | 0.848 | 0.914 | 0.539 |
| **GrimAgeV2** (yrs) | +1.532 | +1.133 | −0.399 | 0.635 | 0.629 | 0.573 | 0.802 | 0.861 |
| **DunedinPACE** (yr/yr) | −0.002 | +0.003 | +0.005 | 0.829 | 0.827 | 0.940 | 0.940 | 0.962 |
| **DunedinPoAm38** (yr/yr) | −0.002 | +0.000 | +0.002 | 0.866 | 0.864 | 0.665 | 0.846 | 0.483 |
| **DNAmTL** | −0.047 | −0.016 | +0.031 | 0.356 | 0.347 | 0.341 | 0.629 | 0.363 |
| **EpiTOC1** | −0.001 | +0.005 | +0.005 | 0.069 | 0.062 | 0.113 | 0.493 | 0.178 |
| **YingCausAge** (yrs) | +0.122 | +2.220 | +2.098 | 0.095 | 0.087 | 0.392 | 0.629 | 0.188 |
| **YingDamAge** (yrs) | +0.016 | −4.243 | −4.259 | 0.040 | 0.034 | 0.141 | 0.493 | 0.113 |
| **YingAdaptAge** (yrs) | +1.957 | +6.571 | +4.614 | 0.034 | 0.029 | 0.112 | 0.493 | 0.023 |

- None of the 14 epigenetic clocks reached statistical significance after FDR correction (`ANCOVA FDR >= 0.493`, `LMM FDR >= 0.212`).
- The nominal unadjusted differences in `YingDamAge` ($p = 0.040$) and `YingAdaptAge` ($p = 0.034$) reflected baseline imbalances ($p_{\text{base}} = 0.057$ and $0.038$, respectively) and regression to the mean; both became non-significant in baseline-adjusted ANCOVA ($p = 0.141$ and $p = 0.112$).
- `Hannum` showed a nominal difference only after cell-type adjustment ($p = 0.033$, unadjusted for multiple testing), in the direction of **higher** (+2.08 years) rather than lower epigenetic age in the Supplement X group.

---

## Step 6: Sensitivity, Global Methylation, & Epigenome-Wide Checks

1. **Plate-adjusted ANCOVA:** Adding `Sample_Plate` as a categorical covariate to ANCOVA did not alter the null findings across any key clock (all $p \ge 0.068$).
2. **Treatment × Sex interaction:** Testing `Group * Sex` in ANCOVA showed no significant sex-specific treatment effect across any key clock (all interaction $p \ge 0.068$).
3. **Global DNA methylation:** Given that Supplement X is folic acid / vitamin B12 (methyl donors), we tested 2-year changes in global mean and median beta across all 485,512 CpGs:
   - `Global_Mean_Beta`: $\Delta_{\text{Placebo}} = -0.00016$, $\Delta_{\text{Trt}} = +0.00258$ ($t\text{-test } p = 0.128$, $\text{ANCOVA } p = 0.358$).
   - `Global_Median_Beta`: $\Delta_{\text{Placebo}} = -0.00182$, $\Delta_{\text{Trt}} = +0.00239$ ($t\text{-test } p = 0.417$, $\text{ANCOVA } p = 0.629$).
4. **Epigenome-Wide Association Study (EWAS) on $\Delta\beta$:** Two-sample t-tests comparing within-subject $\Delta\beta = \beta_{\text{fup}} - \beta_{\text{baseline}}$ between Supplement X and Placebo across all `485,512` CpGs found **0 CpGs** passing Benjamini–Hochberg `FDR < 0.05` (minimum raw $p = 8.22 \times 10^{-6}$, minimum $\text{FDR} = 0.809$).

