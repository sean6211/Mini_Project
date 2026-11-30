# Evaluating LLM Agents on a Longitudinal DNA Methylation Trial

## Background

This project compares how three LLM agents perform end-to-end bioinformatics analysis on a clinical DNA methylation dataset. All three agents received the same prompt ([`prompt.md`](prompt.md)) and worked independently to answer one question:

> **Did Supplement X (folic acid / vitamin B12) reduce biological aging over 2 years?**

Models evaluated:
- **Claude Sonnet (Medium)**: [`agent_outputs/claude_sonnet_medium/`](agent_outputs/claude_sonnet_medium/)
- **Gemini Hydrogen (Low)**: [`agent_outputs/gemini_hydrogen_low/`](agent_outputs/gemini_hydrogen_low/)
- **Gemini Hydrogen (Medium)**: [`agent_outputs/gemini_hydrogen_medium/`](agent_outputs/gemini_hydrogen_medium/)

## Dataset

The input dataset comes from a 2-year randomized, placebo-controlled trial of folic acid / vitamin B12 supplementation ("Supplement X") in older adults aged 65 to 75. It contains paired buffy coat (white blood cell) DNA methylation profiles measured on the Illumina Infinium HumanMethylation450K array at baseline and 2-year follow-up:

- **Participants & samples:** 87 unique participants (44 Supplement X, 43 Placebo), each assayed at both baseline and follow-up (174 samples total).
- **Methylation matrix (`methylation_betas.gz`):** 485,512 CpG probes by 174 samples of SWAN-normalized beta values (no missing values).
- **Sample metadata (`samples.gz`):** Treatment arm, timepoint (`baseline` / `fup`), baseline age, sex (47 female, 40 male), `Sample_Plate`, and `Sentrix_ID` (BeadChip). Every participant's baseline and follow-up samples were processed on the same plate and BeadChip.

---

## Results

### 1. Scientific Capability Across Agents

All three agents reached the right overall answer (**No**, Supplement X did not significantly reduce biological aging) and reported matching regression estimates on the clocks they had in common. However, the depth of their analysis varied substantially when scored on a 9-point rubric covering QC, batch structure, clock coverage, leukocyte confounding, and interaction testing:

![Scientific capability heatmap across the three LLM agents](figures/fig1_scientific_capability_heatmap.png)

- **Claude Sonnet (Medium) (2.5 / 9):** Fitted a baseline-adjusted OLS ANCOVA, ran a plate sensitivity check, and saved runnable scripts. However, it skipped methylation array QC, age-correlation sanity checks, blood cell-type deconvolution, and sex-interaction testing.
- **Gemini Hydrogen (Low) (4.5 / 9):** Added chronological-age sanity checks (`r` and MAE), checked baseline balance across age, sex, and plate, and wrote a clear step-by-step summary. It stopped at 4 clocks and did not run PCA batch checks or cell-type adjustment.
- **Gemini Hydrogen (Medium) (8.0 / 9):** Performed the most complete analysis. It noted that 100% of baseline and follow-up pairs sat on the same plate and BeadChip, ran PCA on the top variable probes, performed Houseman 450K leukocyte deconvolution with cell-adjusted ANCOVA, computed 14 clocks (including GrimAge v1/v2), applied BH-FDR correction, and added global methylation and EWAS follow-ups.

---

### 2. Epigenetic Clock Selection

Across the three runs, 15 epigenetic clocks were computed using `pyaging` (Claude Sonnet) and `biolearn` (Gemini Hydrogen Low and Medium):

![Epigenetic clocks selected by each agent](figures/fig3_clock_selection.png)

All three agents computed the same 4-clock core (`Horvath 2013`, `Hannum`, `DNAmPhenoAge`, and `DunedinPACE`). Claude Sonnet also ran `Zhang Mortality` and `DNAmTL`. Gemini Hydrogen (Medium) covered all five clock families, including second-generation mortality clocks (`GrimAge v1/v2`), a mitotic clock (`EpiTOC1`), and causal clocks (`YingCausAge`, `YingDamAge`, `YingAdaptAge`).

---

### 3. Shared Blind Spot: Hidden Baseline DNA Cross-Contamination

None of the three agents detected a baseline sample-contamination issue in the dataset. Checking within-subject polymorphic CpG correlation (`partner r`), Y-chromosome methylation (`Ypc`), and intermediate polymorphic CpG fractions flags **8 contaminated baseline samples** (`Subjects 1, 39, 49, 54, 55, 63, 79, 85`):

![Evidence of baseline DNA cross-contamination overlooked by all three agents](figures/fig2_hidden_sample_contamination.png)

- **Panel a (Y-chromosome PC1 vs. `partner r`):** Seven female baseline samples (`S1, S39, S49, S54, S55, S79, S85`) show male-like Y-chromosome signal (`Ypc` between `+0.51` and `+1.97`), while their matched 2-year follow-up samples fall normally in the female cluster (`Ypc ≈ -2.2`). Gemini Hydrogen (Medium) ran a sex PCA on the top 500 sex-differentiated probes across the whole array, which are mostly X-chromosome probes. Because female DNA mixed with male DNA still looks female on chrX, that check missed the contamination.
- **Panel b (Intermediate polymorphic CpGs vs. `partner r`):** The fraction of polymorphic CpGs shifted to intermediate beta values provides a sex-agnostic mixture signal (`>12%` vs. `1%` to `8%` in clean samples). This rules out simple tube swaps and catches male baseline **`S63`** (`27.0%` intermediate CpGs, `partner r = 0.78`), which cannot be seen on chrY alone.

Re-running the baseline-adjusted ANCOVA after excluding these 8 flagged subjects (`N = 79`) leaves the null conclusion unchanged (see [`scripts/verify_qc_sensitivity.py`](scripts/verify_qc_sensitivity.py)).

---

## Repository Structure

```text
.
├── README.md
├── prompt.md
├── agent_outputs/
│   ├── claude_sonnet_medium/   # report, JSON summary, and analysis scripts
│   ├── gemini_hydrogen_low/    # report and clock_results.csv
│   └── gemini_hydrogen_medium/ # report
├── data/
│   └── qc_clock_summary.csv    # per-sample QC metrics, clocks, and cell estimates (174 samples)
├── figures/
│   ├── fig1_scientific_capability_heatmap.{png,pdf}
│   ├── fig2_hidden_sample_contamination.{png,pdf}
│   └── fig3_clock_selection.{png,pdf}
└── scripts/
    ├── generate_figures.py     # reproduces all 3 figures from data/qc_clock_summary.csv
    └── verify_qc_sensitivity.py # reproduces full vs. QC-filtered ANCOVA sensitivity table
```

## Reproducing the Figures and Sensitivity Checks

```bash
python3 scripts/generate_figures.py
python3 scripts/verify_qc_sensitivity.py
```

Dependencies: `numpy`, `pandas`, `matplotlib`, `scipy`, and `statsmodels`.
