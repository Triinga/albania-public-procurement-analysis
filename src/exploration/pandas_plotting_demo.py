"""Demo requested by the professor: df.boxplot(), df.plot.scatter(),
pd.plotting.scatter_matrix() and df.corr(), applied to this project's data
instead of the Iris dataset used in the course demo.

- boxplot: Fondi_limit_log grouped by Lloji_i_procedures;
- scatter: Fondi_limit_log vs Vlera_e_fituesit_log, colored by ka_gabim
  (src.dashboard.prepare.add_ka_gabim -- the same flag used in the Phase III
  dashboard);
- scatter_matrix + corr: the 9 features already used for PCA and for the
  Phase II correlation study (src.values_winners.pca.feature_matrix: log +
  z-score on the skewed ones). corr() is invariant to the z-score, so this
  table matches reports/exploration/correlation_pearson_9_features.csv.

Usage (from the repository root):
    python -m src.exploration.pandas_plotting_demo

Reads data/processed/prokurimi_final.csv (not tracked by git; run
`python -m src.final.final_dataset` first if it is missing). Writes the 3
figures and the rounded correlation table to reports/exploration/pandas_demo/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.dashboard.columns import GABIM_STATUS_COLUMNS
from src.dashboard.prepare import add_ka_gabim
from src.values_winners.pca import FEATURES, feature_matrix

SOURCE = Path("data/processed/prokurimi_final.csv")
OUT_DIR = Path("reports/exploration/pandas_demo")

NEEDED_COLUMNS = list({
    "Lloji_i_procedures", "Fondi_limit_log", "Vlera_e_fituesit_log",
    *FEATURES, *GABIM_STATUS_COLUMNS,
})


def boxplot_by_procedure_type(df, out_dir):
    """Fondi_limit_log by Lloji_i_procedures: spread and outliers per type."""
    fig, ax = plt.subplots(figsize=(10, 6))
    df.boxplot(column="Fondi_limit_log", by="Lloji_i_procedures", ax=ax, rot=30)
    ax.set_title("Fondi_limit_log sipas Lloji_i_procedures")
    ax.set_xlabel("Lloji i procedurës")
    ax.set_ylabel("Fondi_limit_log")
    fig.suptitle("")
    fig.tight_layout()
    fig.savefig(out_dir / "boxplot_fondi_log_by_lloji_procedures.png", dpi=150)
    plt.close(fig)


def scatter_fondi_vs_vlera(df, out_dir):
    """Fondi_limit_log vs Vlera_e_fituesit_log, colored by ka_gabim."""
    fig, ax = plt.subplots(figsize=(8, 8))
    df.plot.scatter(x="Fondi_limit_log", y="Vlera_e_fituesit_log",
                    c=df["ka_gabim"].map({True: "#C0392B", False: "#2980B9"}),
                    alpha=0.3, s=8, ax=ax)
    ax.set_title("Fondi_limit_log kundrejt Vlera_e_fituesit_log (ka_gabim: kuq=True, blu=False)")
    fig.tight_layout()
    fig.savefig(out_dir / "scatter_fondi_vs_vlera.png", dpi=150)
    plt.close(fig)


def scatter_matrix_9_features(df, out_dir):
    """pd.plotting.scatter_matrix on the 9 PCA features.

    Uses src.values_winners.pca.feature_matrix (log + z-score on the skewed
    features, same as the PCA itself), not the raw columns: a handful of
    extreme raw values would otherwise squash every other point into one
    corner of each panel, and df.corr() is scale-invariant so the correlation
    table below still matches reports/exploration/correlation_pearson_9_features.csv.
    """
    X = feature_matrix(df)
    axes = pd.plotting.scatter_matrix(X, figsize=(14, 14), diagonal="hist",
                                      alpha=0.2, s=5)
    for ax in axes.flatten():
        ax.xaxis.label.set_rotation(45)
        ax.yaxis.label.set_rotation(0)
        ax.yaxis.label.set_ha("right")
    fig = axes[0, 0].get_figure()
    fig.suptitle("Matrica scatter e 9 veçorive (PCA)", y=0.995)
    fig.tight_layout()
    fig.savefig(out_dir / "scatter_matrix_9_features.png", dpi=150)
    plt.close(fig)
    return X


def correlation_table(X, out_dir):
    """df.corr(numeric_only=True).round(2) on the 9 features."""
    corr = X.corr(numeric_only=True).round(2)
    corr.to_csv(out_dir / "corr_9_features.csv")
    return corr


def main():
    df = pd.read_csv(SOURCE, usecols=NEEDED_COLUMNS, low_memory=False)
    df = add_ka_gabim(df)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    boxplot_by_procedure_type(df, OUT_DIR)
    scatter_fondi_vs_vlera(df, OUT_DIR)
    X = scatter_matrix_9_features(df, OUT_DIR)
    corr = correlation_table(X, OUT_DIR)

    print(f"Rreshta: {len(df):,} | ka_gabim=True: {int(df['ka_gabim'].sum()):,} "
          f"({100 * df['ka_gabim'].mean():.2f}%)")
    print(f"Rreshta pa NaN në 9 veçoritë: {len(X):,}")
    print(f"\ndf.corr(numeric_only=True).round(2):\n{corr.to_string()}")
    print(f"\nFigurat dhe tabela u ruajtën te {OUT_DIR}/")


if __name__ == "__main__":
    main()
