# Evaluating LLM Agents on a Longitudinal DNA Methylation Trial

## Background

This project compares how three LLM agents perform end-to-end bioinformatics analysis on a clinical DNA methylation dataset. All three agents received the same prompt ([`prompt.md`](prompt.md)) and worked independently to answer one question:

> **Did Supplement X (folic acid / vitamin B12) reduce biological aging over 2 years?**

The data come from a 2-year randomized, placebo-controlled trial in adults aged 65 to 75 (`N = 87` participants: 44 Supplement X, 43 Placebo; 174 paired buffy coat Illumina 450K methylation arrays collected at baseline and 2-year follow-up).

Models evaluated:
- **Claude Sonnet (Medium)**: [`agent_outputs/claude_sonnet_medium/`](agent_outputs/claude_sonnet_medium/)
- **Gemini Hydrogen (Low)**: [`agent_outputs/gemini_hydrogen_low/`](agent_outputs/gemini_hydrogen_low/)
- **Gemini Hydrogen (Medium)**: [`agent_outputs/gemini_hydrogen_medium/`](agent_outputs/gemini_hydrogen_medium/)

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

#### Sensitivity Check (Excluding Flagged Subjects)

Re-running the baseline-adjusted ANCOVA (`delta ~ group + baseline + age + sex`) after removing the 8 QC-flagged subjects (`N = 79`) gives the same null result:

| Clock | Full Cohort (`N = 87`) ANCOVA $\beta$ ($p$) | Clean Cohort (`N = 79`) ANCOVA $\beta$ ($p$) |
| :--- | :---: | :---: |
| Horvathv1 | `+0.365` (`p = 0.778`) | `+0.559` (`p = 0.680`) |
| Hannum | `+1.734` (`p = 0.076`) | `+1.428` (`p = 0.149`) |
| PhenoAge | `+1.861` (`p = 0.202`) | `+1.975` (`p = 0.205`) |
| Horvathv2 | `+1.026` (`p = 0.237`) | `+1.103` (`p = 0.229`) |
| DunedinPACE | `+0.002` (`p = 0.940`) | `-0.002` (`p = 0.915`) |
| DNAmTL | `+0.030` (`p = 0.341`) | `+0.038` (`p = 0.239`) |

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
