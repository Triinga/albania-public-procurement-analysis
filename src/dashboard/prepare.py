"""Phase III Power BI dashboard: data preparation for the `procedurat` table.

Builds the dashboard-ready extract of data/processed/prokurimi_final.csv: the
37 columns kept per the Phase III work plan (36 + afersia_me_zgjedhjet) (src.dashboard.columns), the new
`ka_gabim` flag, and the `pca_mostra` sample used by the PCA scatter
(page 5: ~20,000 of the rows that have a PC1 value, every 10th one).

This mirrors, in Python, the Power Query steps documented in
docs/faza3_dashboard_setup.md -- it does not replace them. It exists so the
control numbers can be checked ahead of building the .pbix file, and as a
lighter import than the full prokurimi_final.csv (256 MB, 108 columns) if
that is slow in Power BI Desktop.

Usage (from the repository root):
    python -m src.dashboard.prepare

Reads data/processed/prokurimi_final.csv (not tracked by git; run
`python -m src.final.final_dataset` first if it is missing). Writes
data/processed/faza3_procedurat.csv, data/processed/faza3_pca_mostra.csv
(neither tracked by git -- see data/processed/ in .gitignore) and
reports/dashboard/faza3_prep_summary.csv.
"""
from pathlib import Path

import pandas as pd

from src.dashboard.columns import GABIM_STATUS_COLUMNS, SELECTED_COLUMNS

SOURCE = Path("data/processed/prokurimi_final.csv")
OUT_DIR = Path("data/processed")
REPORT_DIR = Path("reports/dashboard")
PCA_SAMPLE_STEP = 10  # keep every 10th row with a PC1 value -> ~20,000 of 201,837


def add_ka_gabim(df):
    """True if any of GABIM_STATUS_COLUMNS reads 'gabim' for that row."""
    df = df.copy()
    df["ka_gabim"] = (df[GABIM_STATUS_COLUMNS] == "gabim").any(axis=1)
    return df


def pca_mostra(df):
    """Sample for the PCA scatter (page 5): every PCA_SAMPLE_STEP-th row that
    has a PC1 value, indexed from 0 as in the Power Query step."""
    with_pca = df[df["PC1"].notna()].reset_index(drop=True)
    with_pca = with_pca.assign(Index=with_pca.index)
    return with_pca[with_pca["Index"] % PCA_SAMPLE_STEP == 0]


def build(df):
    procedurat = add_ka_gabim(df[SELECTED_COLUMNS])
    mostra = pca_mostra(procedurat)
    summary = pd.DataFrame([
        ("Rows (procedurat)", len(procedurat)),
        ("Columns kept (36 + afersia_me_zgjedhjet + ka_gabim)", procedurat.shape[1]),
        ("ka_gabim = True", int(procedurat["ka_gabim"].sum())),
        ("ka_gabim = True, %", round(100 * procedurat["ka_gabim"].mean(), 2)),
        ("Rows with PC1 (eligible for pca_mostra)", int(procedurat["PC1"].notna().sum())),
        ("pca_mostra rows", len(mostra)),
    ], columns=["check", "value"])
    return procedurat, mostra, summary


def main():
    df = pd.read_csv(SOURCE, usecols=SELECTED_COLUMNS, low_memory=False)
    procedurat, mostra, summary = build(df)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    procedurat.to_csv(OUT_DIR / "faza3_procedurat.csv", index=False)
    mostra.drop(columns="Index").to_csv(OUT_DIR / "faza3_pca_mostra.csv", index=False)
    summary.to_csv(REPORT_DIR / "faza3_prep_summary.csv", index=False)

    print(summary.to_string(index=False))
    print(f"\nSaved {len(procedurat):,} rows x {procedurat.shape[1]} columns to "
          f"{OUT_DIR / 'faza3_procedurat.csv'}")
    print(f"Saved {len(mostra):,} rows to {OUT_DIR / 'faza3_pca_mostra.csv'}")


if __name__ == "__main__":
    main()
