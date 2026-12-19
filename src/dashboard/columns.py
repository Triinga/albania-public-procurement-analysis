"""Column selection for the Phase III Power BI dashboard.

Phase III keeps only the 37 columns needed by the dashboard (the plan's 36
plus `afersia_me_zgjedhjet` for page 4, and the new `ka_gabim` flag) from data/processed/prokurimi_final.csv (108 columns); see
the Phase III work plan, section 5, and docs/faza3_dashboard_setup.md.
Everything else is dropped so the .pbix file stays fast to load and refresh.
"""

IDENTIFICATION = ["Numri_i_references", "Autoriteti_kontraktues"]
# `afersia_me_zgjedhjet` (4 groups around each election) is added for page 4:
# `periudhe_parazgjedhore` is only its 0/1 binarisation and cannot show the
# four periods the Phase II report compares (docs/exploration.md).
TIME = ["year", "muaji_publikimit", "tremujori_publikimit", "Data_e_publikimit_corrected",
        "periudha_covid", "periudhe_parazgjedhore", "afersia_me_zgjedhjet",
        "ditet_nga_zgjedhjet"]
PROCEDURE = ["Lloji_i_procedures", "Tipi_i_kontrates", "Anulluar",
             "kohezgjatja_e_tenderit", "ditet_publikim_hapje"]
VALUE = ["Fondi_limit", "Fondi_limit_log", "Vlera_e_fituesit", "Vlera_e_fituesit_log"]
WINNERS_CPV = ["Fituesi", "NIPT_i_fituesit", "primary_cpv_division",
               "primary_cpv_division_name", "cpv_count"]
COMPETITION = ["Numri_i_ofertave_te_dorezuara", "Numri_i_ofertave_te_kualifikuara",
               "qualified_offer_share", "single_bidder"]
PCA = ["PC1", "PC2", "mahalanobis_d2"]

# The plan (section 5) lists `outlier_status_vlera_kontrate` as one of the six
# "statuset e përjashtuesve" columns. That exact column does not exist in
# prokurimi_final.csv: the contract-vs-winner-value check (docs/outliers.md,
# 2.2) uses a different rule ("E rregullt" / "Për shqyrtim", never "gabim")
# and is stored instead as `statusi_kontrate_vs_vlere`. It is kept here, in
# its place, for the same information group -- but see GABIM_STATUS_COLUMNS
# below: it is not one of the columns `ka_gabim` checks for "gabim", since it
# never takes that value.
OUTLIER_STATUS = [
    "outlier_status_fondi_limit", "outlier_status_vlera_fituese",
    "statusi_kontrate_vs_vlere", "outlier_status_fituesi",
    "outlier_status_konsistenca", "outlier_status_multivariant",
]

SELECTED_COLUMNS = (IDENTIFICATION + TIME + PROCEDURE + VALUE + WINNERS_CPV
                     + COMPETITION + PCA + OUTLIER_STATUS)

# Columns whose "gabim" status feeds `ka_gabim` (plan section 5). Verified
# against data/processed/prokurimi_final.csv: this gives exactly 10,802 TRUE
# rows (3.9%), matching the plan's control number -- `statusi_kontrate_vs_vlere`
# is correctly left out, since including a column that is never "gabim"
# cannot change the result.
GABIM_STATUS_COLUMNS = [
    "outlier_status_fondi_limit", "outlier_status_vlera_fituese",
    "outlier_status_fituesi", "outlier_status_konsistenca",
    "outlier_status_multivariant",
]
