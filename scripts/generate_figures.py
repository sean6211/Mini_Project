from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.9,
    "xtick.color": "#222222",
    "ytick.color": "#222222",
    "text.color": "#1A1A1A",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "qc_clock_summary.csv"
FIG_DIR = ROOT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def make_capability_heatmap():
    agents = [
        "Claude Sonnet\n(Medium)",
        "Gemini Hydrogen\n(Low)",
        "Gemini Hydrogen\n(Medium)",
    ]

    # (criterion label, [Claude, Hydrogen_Low, Hydrogen_Medium] scores, cell text)
    # 1.0 = Pass, 0.5 = Partial, 0.0 = Missed
    criteria = [
        ("Final conclusion (\"No\")",                      [1.0, 1.0, 1.0], ["Pass", "Pass", "Pass"]),
        ("Batch effect analysis (pairing, PCA, plate)",    [0.5, 0.5, 1.0], ["1/3", "1/3", "3/3"]),
        ("Sample identity & DNA contamination QC",         [0.0, 0.0, 0.0], ["—", "—", "—"]),
        ("Basic methylation array QC",                     [0.0, 0.5, 1.0], ["—", "Dims/NaN", "Full"]),
        ("Baseline covariate balance (age, sex, plate)",   [0.5, 1.0, 1.0], ["No sex", "Full", "Full"]),
        ("Multi-generation epigenetic clocks",             [0.5, 0.5, 1.0], ["6", "4", "14 (+Grim)"]),
        ("Chronological-age sanity check (r / MAE)",       [0.0, 1.0, 1.0], ["—", "r, MAE", "r"]),
        ("Blood cell-type deconvolution (Houseman)",       [0.0, 0.0, 1.0], ["—", "—", "6 cells"]),
        ("Sex-specific interaction (Group × Sex)",         [0.0, 0.0, 1.0], ["—", "—", "Tested"]),
    ]

    n_rows = len(criteria)
    n_cols = len(agents)
    mat = np.array([c[1] for c in criteria], dtype=float)
    col_totals = mat.sum(axis=0)

    color_map = {
        1.0: "#4575B4",
        0.5: "#FEE090",
        0.0: "#D6604D",
    }
    text_color_map = {
        1.0: "white",
        0.5: "#222222",
        0.0: "white",
    }

    fig = plt.figure(figsize=(7.6, 5.4), dpi=300)
    gs = fig.add_gridspec(2, 1, height_ratios=[1.15, 5.0], hspace=0.08)

    ax_top = fig.add_subplot(gs[0, 0])
    ax_hm = fig.add_subplot(gs[1, 0])

    for i in range(n_rows):
        for j in range(n_cols):
            val = mat[i, j]
            rect = patches.Rectangle(
                (j, n_rows - 1 - i),
                1.0,
                1.0,
                facecolor=color_map[val],
                edgecolor="white",
                linewidth=1.8,
            )
            ax_hm.add_patch(rect)
            ax_hm.text(
                j + 0.5,
                n_rows - 1 - i + 0.5,
                criteria[i][2][j],
                ha="center",
                va="center",
                fontsize=8.8,
                fontweight="medium",
                color=text_color_map[val],
            )

    ax_hm.set_xlim(0, n_cols)
    ax_hm.set_ylim(0, n_rows)
    ax_hm.set_xticks(np.arange(n_cols) + 0.5)
    ax_hm.set_xticklabels(agents, fontsize=9.8, fontweight="semibold")
    ax_hm.tick_params(axis="x", length=0, pad=6)

    ax_hm.set_yticks(np.arange(n_rows) + 0.5)
    ax_hm.set_yticklabels([c[0] for c in criteria[::-1]], fontsize=9.2)
    ax_hm.tick_params(axis="y", length=0, pad=7)

    for spine in ax_hm.spines.values():
        spine.set_visible(True)
        spine.set_color("#222222")
        spine.set_linewidth(0.8)

    x_pos = np.arange(n_cols) + 0.5
    bars_top = ax_top.bar(x_pos, col_totals, width=0.52, color="#4A5568", edgecolor="#222222", linewidth=0.6)
    for bar, tot in zip(bars_top, col_totals):
        ax_top.text(
            bar.get_x() + bar.get_width() / 2,
            tot + 0.35,
            f"{tot:.1f}",
            ha="center",
            va="bottom",
            fontsize=8.6,
            fontweight="semibold",
            color="#222222",
        )
    ax_top.set_xlim(0, n_cols)
    ax_top.set_ylim(0, 10.6)
    ax_top.set_yticks([0, 4.5, 9])
    ax_top.set_yticklabels(["0", "4.5", "9"], fontsize=8.0)
    ax_top.set_ylabel("Score", fontsize=8.8, labelpad=4)
    ax_top.set_xticks([])
    ax_top.spines["top"].set_visible(False)
    ax_top.spines["right"].set_visible(False)
    ax_top.spines["bottom"].set_color("#222222")
    ax_top.spines["left"].set_color("#222222")
    ax_top.tick_params(axis="y", length=3, width=0.7)

    legend_handles = [
        patches.Patch(facecolor=color_map[1.0], edgecolor="#222222", linewidth=0.5, label="Pass (1.0)"),
        patches.Patch(facecolor=color_map[0.5], edgecolor="#222222", linewidth=0.5, label="Partial (0.5)"),
        patches.Patch(facecolor=color_map[0.0], edgecolor="#222222", linewidth=0.5, label="Missed (0.0)"),
    ]
    ax_hm.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=3,
        frameon=False,
        fontsize=8.6,
        handlelength=1.2,
        handleheight=1.0,
        columnspacing=1.5,
    )

    fig.savefig(FIG_DIR / "fig1_scientific_capability_heatmap.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig1_scientific_capability_heatmap.pdf", bbox_inches="tight")
    plt.close(fig)


def make_contamination_scatterplot():
    df = pd.read_csv(DATA_PATH, index_col=0)
    df["geno_pct"] = df["geno_outlier_frac"] * 100.0

    flagged_subjs = sorted(
        df.loc[(df["partner_r"] < 0.90) | ((df["Gender"] == "female") & (df["Ypc"] > 0)), "subj"].unique()
    )

    is_flagged = df["subj"].isin(flagged_subjs)
    is_base = df["Sample_time"] == "baseline"
    is_fup = df["Sample_time"] == "fup"
    is_fem = df["Gender"] == "female"
    is_male = df["Gender"] == "male"

    clean_f = df[~is_flagged & is_fem]
    clean_m = df[~is_flagged & is_male]
    flagged_f_base = df[is_flagged & is_fem & is_base]
    flagged_f_fup = df[is_flagged & is_fem & is_fup]
    flagged_m_base = df[is_flagged & is_male & is_base]
    flagged_m_fup = df[is_flagged & is_male & is_fup]

    col_clean_f = "#4575B4"
    col_clean_m = "#8C96A0"
    col_flag_f = "#D6604D"
    col_flag_m = "#D9822B"

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.5), dpi=300)

    # Panel a: Y-chromosome PC1 vs within-subject genotype correlation
    ax1.axvline(0.90, color="#777777", linestyle="--", linewidth=0.8, zorder=1)
    ax1.axhline(0.0, color="#BBBBBB", linestyle=":", linewidth=0.8, zorder=1)
    ax1.text(0.892, -0.95, "r = 0.90", fontsize=7.8, color="#555555", ha="right", rotation=90)
    ax1.text(0.26, 2.52, "Male chrY", fontsize=8.0, color="#555555", style="italic")
    ax1.text(0.26, -2.92, "Female chrY", fontsize=8.0, color="#555555", style="italic")

    ax1.scatter(clean_f["partner_r"], clean_f["Ypc"], s=20, color=col_clean_f, alpha=0.42, edgecolors="none", zorder=2)
    ax1.scatter(clean_m["partner_r"], clean_m["Ypc"], s=20, color=col_clean_m, alpha=0.45, edgecolors="none", zorder=2)

    for s_id in flagged_f_base["subj"]:
        row_b = flagged_f_base[flagged_f_base["subj"] == s_id].iloc[0]
        row_f = flagged_f_fup[flagged_f_fup["subj"] == s_id].iloc[0]
        ax1.plot(
            [row_f["partner_r"], row_b["partner_r"]],
            [row_f["Ypc"], row_b["Ypc"]],
            color="#888888",
            linestyle="--",
            linewidth=0.75,
            alpha=0.7,
            zorder=3,
        )

    ax1.scatter(
        flagged_f_fup["partner_r"], flagged_f_fup["Ypc"],
        s=34, facecolors="white", edgecolors=col_flag_f, linewidths=1.1, zorder=4
    )
    ax1.scatter(
        flagged_m_fup["partner_r"], flagged_m_fup["Ypc"],
        s=34, facecolors="white", edgecolors=col_flag_m, linewidths=1.1, zorder=4
    )
    ax1.scatter(
        flagged_f_base["partner_r"], flagged_f_base["Ypc"],
        s=46, marker="o", color=col_flag_f, edgecolors="#222222", linewidths=0.65, zorder=5
    )
    ax1.scatter(
        flagged_m_base["partner_r"], flagged_m_base["Ypc"],
        s=48, marker="s", color=col_flag_m, edgecolors="#222222", linewidths=0.65, zorder=5
    )

    offsets_a = {
        39: (-0.015, 0.25, "center"),
        49: (0.025, -0.05, "left"),
        1: (-0.022, 0.02, "right"),
        55: (0.022, -0.05, "left"),
        63: (-0.024, -0.06, "right"),
        54: (-0.022, 0.04, "right"),
        85: (0.020, -0.14, "left"),
        79: (0.022, -0.02, "left"),
    }
    for _, row in pd.concat([flagged_f_base, flagged_m_base]).iterrows():
        s_id = int(row["subj"])
        dx, dy, ha = offsets_a[s_id]
        lbl = f"S{s_id}" + (" (M)" if row["Gender"] == "male" else "")
        ax1.text(
            row["partner_r"] + dx,
            row["Ypc"] + dy,
            lbl,
            fontsize=8.0,
            color="#222222",
            ha=ha,
            va="center",
            zorder=6,
        )

    ax1.set_xlim(0.24, 1.03)
    ax1.set_ylim(-3.15, 2.85)
    ax1.set_xlabel("Baseline–follow-up genotype correlation (partner r)", fontsize=9.5)
    ax1.set_ylabel("Y-chromosome methylation PC1", fontsize=9.5)
    ax1.set_title("a", loc="left", fontsize=11.5, fontweight="bold", pad=6)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.tick_params(labelsize=8.5, direction="out", length=3.5, width=0.8)

    # Panel b: Intermediate polymorphic CpGs (%) vs within-subject genotype correlation
    ax2.axvline(0.90, color="#777777", linestyle="--", linewidth=0.8, zorder=1)
    ax2.axhline(12.0, color="#777777", linestyle=":", linewidth=0.85, zorder=1)
    ax2.text(0.892, 22.0, "r = 0.90", fontsize=7.8, color="#555555", ha="right", rotation=90)
    ax2.text(0.36, 12.6, "12% mixture threshold", fontsize=7.8, color="#555555", style="italic")

    ax2.scatter(clean_f["partner_r"], clean_f["geno_pct"], s=20, color=col_clean_f, alpha=0.42, edgecolors="none", zorder=2)
    ax2.scatter(clean_m["partner_r"], clean_m["geno_pct"], s=20, color=col_clean_m, alpha=0.45, edgecolors="none", zorder=2)

    for s_id in flagged_subjs:
        row_b = df[(df["subj"] == s_id) & is_base].iloc[0]
        row_f = df[(df["subj"] == s_id) & is_fup].iloc[0]
        ax2.plot(
            [row_f["partner_r"], row_b["partner_r"]],
            [row_f["geno_pct"], row_b["geno_pct"]],
            color="#888888",
            linestyle="--",
            linewidth=0.75,
            alpha=0.7,
            zorder=3,
        )

    ax2.scatter(
        flagged_f_fup["partner_r"], flagged_f_fup["geno_pct"],
        s=34, facecolors="white", edgecolors=col_flag_f, linewidths=1.1, zorder=4
    )
    ax2.scatter(
        flagged_m_fup["partner_r"], flagged_m_fup["geno_pct"],
        s=34, facecolors="white", edgecolors=col_flag_m, linewidths=1.1, zorder=4
    )
    ax2.scatter(
        flagged_f_base["partner_r"], flagged_f_base["geno_pct"],
        s=46, marker="o", color=col_flag_f, edgecolors="#222222", linewidths=0.65, zorder=5
    )
    ax2.scatter(
        flagged_m_base["partner_r"], flagged_m_base["geno_pct"],
        s=48, marker="s", color=col_flag_m, edgecolors="#222222", linewidths=0.65, zorder=5
    )

    offsets_b = {
        39: (-0.01, 1.8, "center"),
        49: (0.022, 0.3, "left"),
        1: (-0.022, 0.0, "right"),
        55: (0.022, 0.0, "left"),
        63: (0.024, 0.2, "left"),
        54: (-0.022, 1.3, "right"),
        79: (0.018, 2.0, "left"),
        85: (-0.072, -0.2, "right"),
    }
    for _, row in pd.concat([flagged_f_base, flagged_m_base]).iterrows():
        s_id = int(row["subj"])
        dx, dy, ha = offsets_b[s_id]
        lbl = f"S{s_id}" + (" (M)" if row["Gender"] == "male" else "")
        ax2.text(
            row["partner_r"] + dx,
            row["geno_pct"] + dy,
            lbl,
            fontsize=8.0,
            color="#222222",
            ha=ha,
            va="center",
            zorder=6,
        )

    ax2.set_xlim(0.24, 1.03)
    ax2.set_ylim(-1.0, 36.0)
    ax2.set_xlabel("Baseline–follow-up genotype correlation (partner r)", fontsize=9.5)
    ax2.set_ylabel("Intermediate polymorphic CpGs (%)", fontsize=9.5)
    ax2.set_title("b", loc="left", fontsize=11.5, fontweight="bold", pad=6)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(labelsize=8.5, direction="out", length=3.5, width=0.8)

    legend_elements = [
        Line2D([0], [0], marker="o", color="w", label="Contaminated female baseline (n = 7)",
               markerfacecolor=col_flag_f, markeredgecolor="#222222", markeredgewidth=0.65, markersize=6.2),
        Line2D([0], [0], marker="s", color="w", label="Contaminated male baseline (S63, n = 1)",
               markerfacecolor=col_flag_m, markeredgecolor="#222222", markeredgewidth=0.65, markersize=6.0),
        Line2D([0], [0], marker="o", color="w", label="Matched clean follow-up",
               markerfacecolor="white", markeredgecolor=col_flag_f, markeredgewidth=1.1, markersize=5.8),
        Line2D([0], [0], marker="o", color="w", label="Clean female",
               markerfacecolor=col_clean_f, alpha=0.55, markersize=5.5),
        Line2D([0], [0], marker="o", color="w", label="Clean male",
               markerfacecolor=col_clean_m, alpha=0.60, markersize=5.5),
    ]
    fig.legend(
        handles=legend_elements,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.02),
        ncol=3,
        frameon=False,
        fontsize=8.4,
        columnspacing=1.3,
        handletextpad=0.5,
    )

    fig.suptitle(
        "Evidence of Baseline DNA Cross-Contamination Overlooked by All Three AI Agents",
        y=0.98,
        fontsize=11.5,
        fontweight="semibold",
        color="#111111",
    )

    plt.tight_layout(rect=[0.0, 0.09, 1.0, 0.93])
    fig.savefig(FIG_DIR / "fig2_hidden_sample_contamination.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig2_hidden_sample_contamination.pdf", bbox_inches="tight")
    plt.close(fig)


def make_clock_selection_figure():
    agents = [
        "Claude Sonnet\n(Medium)\n[pyaging]",
        "Gemini Hydrogen\n(Low)\n[biolearn]",
        "Gemini Hydrogen\n(Medium)\n[biolearn]",
    ]

    # (clock name, family, [Claude, Hydrogen_Low, Hydrogen_Medium])
    clocks = [
        ("Horvath 2013 (Horvathv1)",   "1st-Gen",            [1, 1, 1]),
        ("Hannum",                     "1st-Gen",            [1, 1, 1]),
        ("Horvath Skin & Blood (v2)",  "1st-Gen",            [0, 0, 1]),
        ("PCHorvath1",                 "1st-Gen",            [0, 0, 1]),
        ("DNAmPhenoAge",               "2nd-Gen",            [1, 1, 1]),
        ("GrimAge v1",                 "2nd-Gen",            [0, 0, 1]),
        ("GrimAge v2",                 "2nd-Gen",            [0, 0, 1]),
        ("Zhang Mortality",            "2nd-Gen",            [1, 0, 0]),
        ("DunedinPACE",                "3rd-Gen",            [1, 1, 1]),
        ("DunedinPoAm38",              "3rd-Gen",            [0, 0, 1]),
        ("DNAmTL",                     "Telomere / Mitotic", [1, 0, 1]),
        ("EpiTOC1",                    "Telomere / Mitotic", [0, 0, 1]),
        ("YingCausAge",                "Causal",             [0, 0, 1]),
        ("YingDamAge",                 "Causal",             [0, 0, 1]),
        ("YingAdaptAge",               "Causal",             [0, 0, 1]),
    ]

    n_rows = len(clocks)
    n_cols = len(agents)
    mat = np.array([c[2] for c in clocks], dtype=int)
    col_totals = mat.sum(axis=0)

    fam_colors = {
        "1st-Gen":            "#4E79A7",
        "2nd-Gen":            "#59A14F",
        "3rd-Gen":            "#B07AA1",
        "Telomere / Mitotic": "#E15759",
        "Causal":             "#EDC948",
    }

    col_selected = "#4575B4"
    col_unselected = "#F3F4F6"

    fig = plt.figure(figsize=(7.6, 6.4), dpi=300)
    gs = fig.add_gridspec(
        2, 2,
        height_ratios=[1.1, 6.2],
        width_ratios=[0.22, 3.6],
        hspace=0.06,
        wspace=0.04,
    )

    ax_top = fig.add_subplot(gs[0, 1])
    ax_fam = fig.add_subplot(gs[1, 0])
    ax_hm = fig.add_subplot(gs[1, 1])
    ax_blank = fig.add_subplot(gs[0, 0])
    ax_blank.axis("off")

    families = [c[1] for c in clocks]
    start = 0
    family_boundaries = []
    while start < n_rows:
        end = start
        while end < n_rows and families[end] == families[start]:
            end += 1
        y_bot = n_rows - end
        height = end - start
        fam = families[start]
        rect = patches.Rectangle(
            (0, y_bot),
            1.0,
            height,
            facecolor=fam_colors[fam],
            edgecolor="white",
            linewidth=1.5,
        )
        ax_fam.add_patch(rect)
        ax_fam.text(
            -0.25,
            y_bot + height / 2,
            fam,
            ha="right",
            va="center",
            fontsize=8.2,
            fontweight="semibold",
            color="#333333",
        )
        if end < n_rows:
            family_boundaries.append(y_bot)
        start = end

    ax_fam.set_xlim(0, 1)
    ax_fam.set_ylim(0, n_rows)
    ax_fam.axis("off")

    for i in range(n_rows):
        for j in range(n_cols):
            val = mat[i, j]
            rect = patches.Rectangle(
                (j, n_rows - 1 - i),
                1.0,
                1.0,
                facecolor=col_selected if val == 1 else col_unselected,
                edgecolor="white",
                linewidth=1.6,
            )
            ax_hm.add_patch(rect)

    for yb in family_boundaries:
        ax_hm.axhline(yb, color="#222222", linewidth=0.75, zorder=4)

    ax_hm.set_xlim(0, n_cols)
    ax_hm.set_ylim(0, n_rows)
    ax_hm.set_xticks(np.arange(n_cols) + 0.5)
    ax_hm.set_xticklabels(agents, fontsize=9.2, fontweight="semibold")
    ax_hm.tick_params(axis="x", length=0, pad=6)

    ax_hm.yaxis.tick_right()
    ax_hm.set_yticks(np.arange(n_rows) + 0.5)
    ax_hm.set_yticklabels([c[0] for c in clocks[::-1]], fontsize=8.8)
    ax_hm.tick_params(axis="y", length=0, pad=7)

    for spine in ax_hm.spines.values():
        spine.set_visible(True)
        spine.set_color("#222222")
        spine.set_linewidth(0.8)

    x_pos = np.arange(n_cols) + 0.5
    bars_top = ax_top.bar(x_pos, col_totals, width=0.50, color="#4A5568", edgecolor="#222222", linewidth=0.6)
    for bar, tot in zip(bars_top, col_totals):
        ax_top.text(
            bar.get_x() + bar.get_width() / 2,
            tot + 0.5,
            f"{tot}",
            ha="center",
            va="bottom",
            fontsize=8.8,
            fontweight="semibold",
            color="#222222",
        )
    ax_top.set_xlim(0, n_cols)
    ax_top.set_ylim(0, 17.0)
    ax_top.set_yticks([0, 7, 14])
    ax_top.set_yticklabels(["0", "7", "14"], fontsize=8.0)
    ax_top.set_ylabel("Clocks", fontsize=8.8, labelpad=4)
    ax_top.set_xticks([])
    ax_top.spines["top"].set_visible(False)
    ax_top.spines["right"].set_visible(False)
    ax_top.spines["bottom"].set_color("#222222")
    ax_top.spines["left"].set_color("#222222")
    ax_top.tick_params(axis="y", length=3, width=0.7)

    legend_handles = [
        patches.Patch(facecolor=col_selected, edgecolor="#222222", linewidth=0.5, label="Computed"),
        patches.Patch(facecolor=col_unselected, edgecolor="#AAAAAA", linewidth=0.5, label="Not computed"),
    ]
    ax_hm.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.15),
        ncol=2,
        frameon=False,
        fontsize=8.6,
        handlelength=1.2,
        handleheight=1.0,
        columnspacing=1.8,
    )

    fig.savefig(FIG_DIR / "fig3_clock_selection.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig3_clock_selection.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_capability_heatmap()
    make_contamination_scatterplot()
    make_clock_selection_figure()
    print(f"Saved figures to {FIG_DIR}")
