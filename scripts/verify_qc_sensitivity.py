from pathlib import Path
import pandas as pd
import scipy.stats as st
import statsmodels.formula.api as smf

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "qc_clock_summary.csv"

CLOCKS = [
    "Horvathv1",
    "Hannum",
    "PhenoAge",
    "Horvathv2",
    "DunedinPACE",
    "DNAmTL",
    "Zhang_10",
    "YingCausAge",
    "YingDamAge",
    "YingAdaptAge",
]


def evaluate_cohort(b, f, mask, label):
    print(f"\n=== {label} (N = {int(mask.sum())}) ===")
    print(f"{'Clock':14s} | {'dPlacebo':>8s} | {'dSuppX':>8s} | {'ANCOVA b':>9s} | {'ANCOVA p':>8s} | {'Welch p':>8s}")
    print("-" * 70)
    for k in CLOCKS:
        d = pd.DataFrame({
            "grp": (b.loc[mask, "Sample_Group"] != "Placebo").astype(int),
            "age": b.loc[mask, "Age_baseline"],
            "sex": b.loc[mask, "Gender"],
            "base": b.loc[mask, k],
            "fup": f.loc[mask, k],
        })
        d["delta"] = d["fup"] - d["base"]
        model = smf.ols("delta ~ grp + base + age + sex", d).fit()
        _, t_p = st.ttest_ind(d[d.grp == 1].delta, d[d.grp == 0].delta, equal_var=False)
        print(
            f"{k:14s} | {d[d.grp == 0].delta.mean():+8.3f} | {d[d.grp == 1].delta.mean():+8.3f} "
            f"| {model.params['grp']:+9.3f} | {model.pvalues['grp']:8.4f} | {t_p:8.4f}"
        )


def main():
    df = pd.read_csv(DATA_PATH, index_col=0)
    b = df[df["Sample_time"] == "baseline"].set_index("subj")
    f = df[df["Sample_time"] == "fup"].set_index("subj")

    flagged = (b["partner_r"] < 0.90) | ((b["Gender"] == "female") & (b["Ypc"] > 0))
    print("QC-flagged baseline subjects:", sorted(b.index[flagged].tolist()))

    evaluate_cohort(b, f, pd.Series(True, index=b.index), "Full cohort")
    evaluate_cohort(b, f, ~flagged, "Excluding 8 QC-flagged subjects")


if __name__ == "__main__":
    main()
