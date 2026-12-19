"""Phase III Power BI dashboard: control numbers for pages 3, 4 and 6.

Each dashboard page is checked against numbers computed here in Python from
the same extract Power BI loads (data/processed/prokurimi_final.csv, the
columns in src.dashboard.columns, plus `ka_gabim`). After building a page in
Power BI Desktop, its cards and tables should show the same values (rounding
aside); docs/faza3_faqet_3_4_6.md says which visual matches which file.

- Page 3 "Shumat dhe përqendrimi": medians of the fund and the winning value,
  log-scale histogram bins, value and procedures by CPV division (treemap).
  HHI and the top winners come from reports/exploration/concentration_*.csv
  (Phase II) and are not recomputed.
- Page 4 "Koha: COVID dhe zgjedhjet": median fund by COVID period and by the
  4 election groups, procedures by quarter and by year x quarter.
- Page 6 "Institucionet dhe muajt": top institutions by procedures and by
  value, single-bidder share for institutions with >= 100 procedures,
  procedures by month and the year x month matrix.

The medians are given twice: on all rows ("te_gjitha") and without the rows
where `ka_gabim` is True ("pa_gabime"), which is what the dashboard shows when
the "përjashto gabimet" slicer is on. The Phase II reports
(amounts_time_by_*.csv) leave out a slightly different set of rows (the amount,
time and savings errors of src.exploration.amounts_time), so their medians can
differ a little from "pa_gabime".

Usage (from the repository root):
    python -m src.dashboard.page_checks

Reads data/processed/prokurimi_final.csv (not tracked by git). Writes the
CSV files below to reports/dashboard/.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.dashboard.columns import SELECTED_COLUMNS
from src.dashboard.prepare import SOURCE, add_ka_gabim

REPORT_DIR = Path("reports/dashboard")
MIN_PROCEDURES = 100  # institutions shown on page 6 (plan: 630 of 1,786)
TOP_N = 15

COVID_ORDER = ["Para COVID", "Gjatë COVID", "Pas COVID"]
ELECTION_ORDER = ["Mbi 4 muaj para", "Periudha parazgjedhore (4 muaj)",
                  "Deri 4 muaj pas", "Mbi 4 muaj pas"]
MONTHS = ["Janar", "Shkurt", "Mars", "Prill", "Maj", "Qershor", "Korrik",
          "Gusht", "Shtator", "Tetor", "Nëntor", "Dhjetor"]


def _medians(df, by, order):
    """Procedures and median fund / winning value by `by`, all rows and
    without `ka_gabim`, in the fixed category order."""
    clean = df[~df["ka_gabim"]]
    out = pd.DataFrame({
        "procedurat": df.groupby(by, observed=True).size(),
        "mediana_fondi_te_gjitha": df.groupby(by, observed=True)["Fondi_limit"].median(),
        "mediana_fondi_pa_gabime": clean.groupby(by, observed=True)["Fondi_limit"].median(),
        "mediana_vlera_pa_gabime": clean.groupby(by, observed=True)["Vlera_e_fituesit"].median(),
    })
    out = out.reindex([c for c in order if c in out.index]).round(0)
    return out.rename_axis(by).reset_index()


def page3(df):
    clean = df[~df["ka_gabim"]]
    kpi = pd.DataFrame([
        ("Mediana e fondit (të gjitha)", df["Fondi_limit"].median()),
        ("Mediana e fondit (pa gabime)", clean["Fondi_limit"].median()),
        ("Mediana e vlerës fituese (pa gabime)", clean["Vlera_e_fituesit"].median()),
        ("Shuma e vlerës fituese (pa gabime), mld lekë",
         round(clean["Vlera_e_fituesit"].sum() / 1e9, 1)),
        ("Fitues të ndryshëm (NIPT)", df["NIPT_i_fituesit"].nunique()),
    ], columns=["kontrolli", "vlera"])

    # Histogram on log10 bins: the amounts span 1 to 10^10 lekë, so equal-width
    # bins in lekë would put almost everything in the first bar.
    edges = np.arange(0, 12)
    hist = pd.DataFrame({"nga_lek": 10.0 ** edges[:-1], "deri_lek": 10.0 ** edges[1:]})
    for col in ["Fondi_limit", "Vlera_e_fituesit"]:
        values = clean[col][clean[col] > 0]
        hist[col] = np.histogram(np.log10(values), bins=edges)[0]

    cpv = (clean.groupby("primary_cpv_division_name", observed=True)
           .agg(procedurat=("Fondi_limit", "size"),
                vlera_fituese_mld=("Vlera_e_fituesit", lambda s: s.sum() / 1e9))
           .sort_values("vlera_fituese_mld", ascending=False).round(2).reset_index())
    return {"faza3_faqja3_kpi.csv": kpi, "faza3_faqja3_histogram.csv": hist,
            "faza3_faqja3_cpv.csv": cpv}


def page4(df):
    covid = _medians(df, "periudha_covid", COVID_ORDER)
    election = _medians(df, "afersia_me_zgjedhjet", ELECTION_ORDER)
    quarter = (df.groupby("tremujori_publikimit").size().rename("procedurat")
               .reset_index())
    year_quarter = pd.crosstab(df["year"], df["tremujori_publikimit"])
    return {"faza3_faqja4_covid.csv": covid, "faza3_faqja4_zgjedhjet.csv": election,
            "faza3_faqja4_tremujori.csv": quarter,
            "faza3_faqja4_vit_tremujor.csv": year_quarter.reset_index()}


def page6(df):
    clean = df[~df["ka_gabim"]]
    by_inst = df.groupby("Autoriteti_kontraktues").agg(
        procedurat=("Fondi_limit", "size"),
        # Two denominators: procedures with a known number of offers (as in the
        # Phase II reports), and all procedures (as the DAX measure
        # `% me një ofertues` in docs/faza3_dashboard_setup.md).
        nje_ofertues_pct=("single_bidder", lambda s: 100 * s.mean()),
        nje_ofertues_pct_dax=("single_bidder", lambda s: 100 * s.eq(True).mean()),
        anuluar_pct=("Anulluar", lambda s: 100 * s.eq(True).mean()))
    by_inst["vlera_fituese_mld_pa_gabime"] = (
        clean.groupby("Autoriteti_kontraktues")["Vlera_e_fituesit"].sum() / 1e9)
    by_inst = by_inst.round(2)

    top_count = by_inst.sort_values("procedurat", ascending=False).head(TOP_N)
    top_value = by_inst.sort_values("vlera_fituese_mld_pa_gabime", ascending=False).head(TOP_N)
    big = by_inst[by_inst["procedurat"] >= MIN_PROCEDURES]
    single = big.sort_values("nje_ofertues_pct", ascending=False).head(TOP_N)

    month = df.groupby("muaji_publikimit").size().rename("procedurat").reset_index()
    month.insert(1, "muaji", month["muaji_publikimit"].map(lambda m: MONTHS[int(m) - 1]))
    year_month = pd.crosstab(df["year"], df["muaji_publikimit"])
    year_month.columns = [MONTHS[int(m) - 1] for m in year_month.columns]

    kpi = pd.DataFrame([
        ("Institucione gjithsej", len(by_inst)),
        (f"Institucione me >= {MIN_PROCEDURES} procedura", len(big)),
        ("Muaji me më shumë procedura", month.loc[month["procedurat"].idxmax(), "muaji"]),
        ("Muaji me më pak procedura", month.loc[month["procedurat"].idxmin(), "muaji"]),
    ], columns=["kontrolli", "vlera"])
    return {"faza3_faqja6_kpi.csv": kpi,
            "faza3_faqja6_top_procedura.csv": top_count.reset_index(),
            "faza3_faqja6_top_vlera.csv": top_value.reset_index(),
            "faza3_faqja6_nje_ofertues.csv": single.reset_index(),
            "faza3_faqja6_muajt.csv": month,
            "faza3_faqja6_vit_muaj.csv": year_month.reset_index()}


def build(df):
    df = add_ka_gabim(df)
    return {**page3(df), **page4(df), **page6(df)}


def main():
    df = pd.read_csv(SOURCE, usecols=SELECTED_COLUMNS, low_memory=False)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    for name, table in build(df).items():
        table.to_csv(REPORT_DIR / name, index=False)
        print(f"\n== {name}\n{table.head(15).to_string(index=False)}")
    print(f"\nSaved to {REPORT_DIR}/")


if __name__ == "__main__":
    main()
