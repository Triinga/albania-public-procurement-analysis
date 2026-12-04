"""Phase II: outlier detection for the amounts and the time columns.

Detects outliers with IQR and a robust (MAD) z-score, globally and within
`Lloji_i_procedures` (small and large procedures have a different scale, so a
single global threshold would flag almost every large procedure). The status
(gabim / e vërtetë por e rrallë / e pasigurt) is decided from the within-group
flags only, same as src.outliers.competition_winners: a flag that only fires
globally is itself a false detection caused by scale, not evidence that the
value is unusual (see `global_vs_group`). Separates known impossible values
from genuine large-but-real values (see `src.common.outliers.outlier_status`);
nothing is removed, only flagged.

Also checks the two cases Phase I left for Part II:
- 26,749 procedures where the contract value differs from the winner value
  (could be VAT, negotiation or lots, or a real data problem).
- The 13 procedures published later than February of the year after the file
  (`late_publication`, after Phase I's date cleaning).

Thresholds (see `docs/outliers.md` for the data behind each one):
- A value above `AMOUNT_ERROR_ABOVE` is a known error: the largest real amount
  is ~39 billion lek, and the only values above 100 billion are the ~35,000
  billion lek entries Phase I already flagged as impossible.
- For `Fondi_limit`/`Vlera_e_fituesit`: a value <= 1 lek (Phase I already called
  this "logjikisht e pamundur"), or a winner value 100x above/below the fund
  (`SCALE_ERROR_FACTOR`, the same rule src.outliers.competition_winners uses
  for its multivariate detection) is also a known error.
- A contract/winner ratio in `[0.75, 1.25]` covers the entire real pattern
  (almost all cases are a ratio of exactly 1.0 or 1.2 = 20% TVSH); the 122
  cases outside it are mostly a contract value of 0 next to a real winner
  value, not a scale difference, so they go to Part II for review instead of
  being dropped.

Usage (from the repository root):
    python -m src.outliers.amounts_time [csv_folder]
"""
import sys
from pathlib import Path

import pandas as pd

from src.common.data_loading import DATA_DIR, read_years
from src.common.outliers import detect, drop_zero_spread, log_safe, outlier_status, status_counts
from src.common.transform import describe_transformation, min_max, signed_log_transform, summarize, z_score
from src.final.final_dataset import build
from src.time_integration.quality import late_publication

OUT_DIR = Path("reports/outliers")
PROCESSED_DIR = Path("data/processed")
KEYS = ["Numri_i_references", "Autoriteti_kontraktues", "year"]

# Column -> short Albanian name used in the flag/report columns (outlier_status_<name>).
COLUMN_NAMES = {
    "Fondi_limit": "fondi_limit",
    "Vlera_e_fituesit": "vlera_fituese",
    "Vlera_e_fituesit_ne_lidhjen_e_kontrates": "vlera_kontrate",
    "ditet_publikim_hapje": "ditet_publikim_hapje",
    "kohezgjatja_e_tenderit": "kohezgjatja_tenderit",
    "ditet_nga_zgjedhjet": "ditet_nga_zgjedhjet",
}

# Columns checked here, with whether the log scale applies (amounts and most
# durations are right-skewed and non-negative; days-to-election can be
# negative, so it is left on its original scale).
AMOUNT_COLUMNS = ["Fondi_limit", "Vlera_e_fituesit", "Vlera_e_fituesit_ne_lidhjen_e_kontrates"]
TIME_COLUMNS_LOG = ["ditet_publikim_hapje", "kohezgjatja_e_tenderit"]
TIME_COLUMNS_LINEAR = ["ditet_nga_zgjedhjet"]
GROUP = "Lloji_i_procedures"

# A value this large is not a real procurement amount in Albania; it is the kind
# of entry Phase I already saw for other columns (a misplaced decimal/extra
# digits), so it is a known error rather than a genuine rare large procedure.
AMOUNT_ERROR_ABOVE = 1e11  # 100 billion lek (~ EUR 1 billion)
DURATION_ERROR_ABOVE = 3650  # 10 years; Phase I's cleaning already caps this near 440 days

# A winner value 100x above or below the fund limit is a scale error, not a real
# price: above, the fund was entered in thousands of lek; below, the winner value
# is a meaningless small number (same rule and threshold as src.outliers.competition_winners'
# multivariate detection, which found a clear peak at exactly x1000 in the
# ratio; see docs/outliers.md section 4.5). Without this, these rows pass as
# "e vërtetë por e rrallë" here even though the other module already treats
# them as a known error, which would make the two parts disagree on the same
# procedure.
SCALE_ERROR_FACTOR = 100

# "Vlera e kontratës != vlera e fituesit" can be normal (VAT ~20%, negotiation
# after the offer, contracts covering several lots); treated as a data problem
# worth a closer look only outside a generous +/-25% band around the winner value.
CONTRACT_RATIO_LOW, CONTRACT_RATIO_HIGH = 0.75, 1.25

# kursimi_pct cannot exceed 100% (a winner value of 0) on the positive side, and
# the data confirms that; a value far beyond -100% on the negative side is not a
# genuine large overspend but a near-zero Fondi_limit distorting the percentage
# (e.g. a fund of 7 lek with a normal winner value gives -11,000,000%). -1000%
# already covers every overspend Phase I kept on purpose ("Vlera e fituesit mbi
# fondin limit", up to roughly 10x the fund); beyond it is a known error.
SAVINGS_PCT_ERROR_ABOVE = 1000


def value_fund_scale_error(df):
    """Winner value 100x above or below the fund limit (scale error)."""
    ratio = df["Vlera_e_fituesit"] / df["Fondi_limit"].where(df["Fondi_limit"] > 1)
    return (ratio.ge(SCALE_ERROR_FACTOR) | ratio.le(1 / SCALE_ERROR_FACTOR)).fillna(False)


def detect_column(df, column, log):
    """Outlier flags, status and a one-row-per-status summary for one column.

    The status (gabim / e vërtetë por e rrallë / e pasigurt) is decided from the
    within-group flags only, same as src.outliers.competition_winners: a flag
    that fires only globally is itself a false detection caused by scale (Small
    Value procedures dominate the global distribution), not evidence that the
    value is unusual. The global flags are still returned, for the
    global-vs-group comparison in `global_vs_group`.

    Groups where IQR or MAD is 0 are not judged by that method
    (`src.common.outliers.drop_zero_spread`, same as for the counts): when more
    than half of a procedure type has the same duration (or the same number of
    days from publication to opening), IQR or MAD is 0 there and every other
    value would otherwise be flagged.
    """
    flags = detect(df, column, group=GROUP, log=log)
    values = log_safe(df[column]) if log else df[column]
    flags = drop_zero_spread(values, flags, df[GROUP])
    if column in ("Fondi_limit", "Vlera_e_fituesit"):
        impossible = (df[column] > AMOUNT_ERROR_ABOVE) | df[column].le(1) | value_fund_scale_error(df)
    elif column in AMOUNT_COLUMNS:
        impossible = df[column] > AMOUNT_ERROR_ABOVE
    elif column in TIME_COLUMNS_LOG:
        impossible = (df[column] < 0) | (df[column] > DURATION_ERROR_ABOVE)
    else:
        impossible = pd.Series(False, index=df.index)
    group_flags = flags[["outlier_iqr_group", "outlier_mad_group"]]
    status = outlier_status(group_flags, impossible)
    return status, status_counts(status, column), flags


def global_vs_group(column, flags):
    """How often a global-only flag would have disagreed with the group-level one."""
    global_any = flags[["outlier_iqr_global", "outlier_mad_global"]].any(axis=1)
    group_any = flags[["outlier_iqr_group", "outlier_mad_group"]].any(axis=1)
    return {
        "column": column,
        "flagged_global": int(global_any.sum()),
        "flagged_within_group": int(group_any.sum()),
        "global_only (false detection, scale)": int((global_any & ~group_any).sum()),
        "group_only (hidden by the global scale)": int((group_any & ~global_any).sum()),
        "both": int((global_any & group_any).sum()),
    }


def contract_vs_winner_value(df):
    """The 26,749 cases where the contract value differs from the winner value."""
    both = df["Vlera_e_fituesit"].notna() & df["Vlera_e_fituesit_ne_lidhjen_e_kontrates"].notna()
    # Same tolerance as src.values_winners.quality_after: differences under 1 lek are rounding.
    differ = both & (df["Vlera_e_fituesit_ne_lidhjen_e_kontrates"] - df["Vlera_e_fituesit"]).abs().gt(1)
    ratio = df["Vlera_e_fituesit_ne_lidhjen_e_kontrates"] / df["Vlera_e_fituesit"]
    plausible = ratio.between(CONTRACT_RATIO_LOW, CONTRACT_RATIO_HIGH)
    status = pd.Series(pd.NA, index=df.index, dtype="object")
    status[differ & plausible] = "E rregullt (brenda +/-25%)"
    status[differ & ~plausible] = "Për shqyrtim (jashtë +/-25%)"
    counts = (status[differ].value_counts()
              .rename_axis("statusi").reset_index(name="procedures"))
    return status, counts


def transform_savings(df):
    """Transform `kursimi` and `kursimi_pct`, now that the impossible values are known.

    Both can be negative (a winner above the fund), so they use a signed log
    (`src.common.transform.signed_log_transform`) instead of the plain log used
    for the amounts. Rows with an impossible `Fondi_limit`/`Vlera_e_fituesit`
    (see `AMOUNT_ERROR_ABOVE`) or an impossible `kursimi_pct` are excluded from
    the transformed columns (left `NaN`) and flagged in `kursimi_impossible`;
    `kursimi` and `kursimi_pct` themselves are never changed.
    """
    df = df.copy()
    impossible = (df["Fondi_limit"] > AMOUNT_ERROR_ABOVE) | (df["Vlera_e_fituesit"] > AMOUNT_ERROR_ABOVE) \
        | df["Fondi_limit"].le(1) | df["Vlera_e_fituesit"].le(1) \
        | (df["kursimi_pct"].abs() > SAVINGS_PCT_ERROR_ABOVE) | value_fund_scale_error(df)
    df["kursimi_impossible"] = impossible.fillna(False)

    rows = []
    for col in ["kursimi", "kursimi_pct"]:
        usable = df[col].where(~df["kursimi_impossible"])
        signed_log = signed_log_transform(usable)
        df[f"{col}_signed_log"] = signed_log
        df[f"{col}_signed_log_minmax"] = min_max(signed_log)
        df[f"{col}_signed_log_z"] = z_score(signed_log)
        rows.append(describe_transformation(usable, signed_log, col, "sign(x) * log(1 + |x|)"))
    counts = pd.DataFrame([
        ("kursimi/kursimi_pct me vlerë", int(df["kursimi"].notna().sum())),
        ("Nga këto, të pamundura (Fondi_limit/Vlera_e_fituesit gabim, ose |kursimi_pct| > "
         f"{SAVINGS_PCT_ERROR_ABOVE}%)", int(df["kursimi_impossible"].sum())),
        ("Transformuar", int((df["kursimi"].notna() & ~df["kursimi_impossible"]).sum())),
    ], columns=["kontrolli", "procedura"])
    return df, summarize(rows), counts


def late_publications_phase2(df):
    """The procedures still published later than February of the next year, after cleaning."""
    late = late_publication(df, df["Data_e_publikimit"])
    columns = ["Numri_i_references", "Autoriteti_kontraktues", "Data_e_publikimit", "year"]
    rows = df.loc[late, columns].copy()
    rows["ditet_vonese"] = (rows["Data_e_publikimit"]
                             - pd.to_datetime(rows["year"].astype(str) + "-03-01")).dt.days
    return rows.sort_values("ditet_vonese", ascending=False)


def flag_columns(df):
    """One row per procedure: this part's Phase II flags, for the final dataset.

    Pure function of `df` (no file I/O), so `src.final.final_dataset.build` can
    call it directly and merge the result, instead of reading a report file.
    """
    flags = pd.DataFrame(index=df.index)
    for column in AMOUNT_COLUMNS + TIME_COLUMNS_LOG:
        status, _, _ = detect_column(df, column, log=True)
        flags[f"outlier_status_{COLUMN_NAMES[column]}"] = status
    for column in TIME_COLUMNS_LINEAR:
        status, _, _ = detect_column(df, column, log=False)
        flags[f"outlier_status_{COLUMN_NAMES[column]}"] = status

    contract_status, _ = contract_vs_winner_value(df)
    flags["statusi_kontrate_vs_vlere"] = contract_status

    flags["publikim_i_vonuar"] = late_publication(df, df["Data_e_publikimit"])

    with_savings, _, _ = transform_savings(df)
    savings_columns = ["kursimi_impossible", "kursimi_signed_log", "kursimi_signed_log_minmax",
                       "kursimi_signed_log_z", "kursimi_pct_signed_log", "kursimi_pct_signed_log_minmax",
                       "kursimi_pct_signed_log_z"]
    for column in savings_columns:
        flags[column] = with_savings[column]
    return flags


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA_DIR
    raw = read_years(folder)
    df, _ = build(raw)

    statuses, summaries, comparison = {}, [], []
    for column in AMOUNT_COLUMNS:
        statuses[column], summary, flags = detect_column(df, column, log=True)
        summaries.append(summary)
        comparison.append(global_vs_group(column, flags))
    for column in TIME_COLUMNS_LOG:
        statuses[column], summary, flags = detect_column(df, column, log=True)
        summaries.append(summary)
        comparison.append(global_vs_group(column, flags))
    for column in TIME_COLUMNS_LINEAR:
        statuses[column], summary, flags = detect_column(df, column, log=False)
        summaries.append(summary)
        comparison.append(global_vs_group(column, flags))

    outlier_summary = pd.concat(summaries, ignore_index=True)
    global_vs_group_summary = pd.DataFrame(comparison)
    contract_status, contract_summary = contract_vs_winner_value(df)
    late = late_publications_phase2(df)
    _, savings_transform_summary, savings_counts = transform_savings(df)
    flags = flag_columns(df)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    outlier_summary.to_csv(OUT_DIR / "amounts_time_outlier_summary.csv", index=False)
    global_vs_group_summary.to_csv(OUT_DIR / "amounts_time_global_vs_group.csv", index=False)
    contract_summary.to_csv(OUT_DIR / "contract_vs_winner_value.csv", index=False)
    late.to_csv(OUT_DIR / "late_publications_phase2.csv", index=False)
    savings_counts.to_csv(OUT_DIR / "savings_transformation_counts.csv", index=False)
    savings_transform_summary.to_csv(OUT_DIR / "savings_transformation_summary.csv", index=False)
    pd.concat([df[KEYS], flags], axis=1).to_csv(PROCESSED_DIR / "outliers_amounts_time.csv", index=False)

    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print("Outliers (amounts and time), by column and status:")
        print(outlier_summary.to_string(index=False))
        print("\nGlobal vs within-group flags:")
        print(global_vs_group_summary.to_string(index=False))
        print(f"\nContract value vs winner value ({int((contract_status.notna()).sum()):,} differ):")
        print(contract_summary.to_string(index=False))
        print(f"\nPublished later than February of the next year, after cleaning ({len(late)}):")
        print(late.to_string(index=False))
        print("\nTransformation of kursimi/kursimi_pct:")
        print(savings_counts.to_string(index=False))
        print(savings_transform_summary.to_string(index=False))
    print(f"\nFlags for {len(flags):,} procedures saved to "
          f"{PROCESSED_DIR / 'outliers_amounts_time.csv'}")


if __name__ == "__main__":
    main()
