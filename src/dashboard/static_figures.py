"""Phase III: static figures (PNG) for the README and the presentation.

The Power BI dashboard is the interactive part of Phase III; these figures are
its static counterpart, made in Python with matplotlib, one finding each:

1. fig1_shperndarja_log.png    -- fund and winning value on a log scale
                                   (the amounts are right-skewed).
2. fig2_fondi_vs_vlera.png     -- fund vs winning value: the scale errors
                                   (funds in thousands, winning values of 1-100 lekë).
3. fig3_korrelacioni.png       -- Pearson vs Spearman for the 9 features.
4. fig4_pca.png                -- PC1 vs PC2, the errors coloured in red.
5. fig5_konkurrenca_vjetore.png -- competition by year, three small panels
                                   (never a second y-axis).
6. fig6_hhi_cpv.png            -- HHI by CPV division against the
                                   1,000 / 1,800 thresholds.

Figures 3, 5 and 6 are drawn from the Phase II reports in reports/exploration/
(tracked by git), so they can always be made. Figures 1, 2 and 4 need
data/processed/prokurimi_final.csv (not tracked by git); they are skipped,
with a message, if it is missing.

Colours: blue for the data, gray for context, red only for the errors
("gabim"), orange for "e pasigurt" and aqua for "e vërtetë por e rrallë".

Usage (from the repository root):
    python -m src.dashboard.static_figures
Writes to reports/figures/faza3/.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.common.outliers import ERROR, RARE, UNCERTAIN
from src.dashboard.columns import SELECTED_COLUMNS
from src.dashboard.prepare import SOURCE, add_ka_gabim

EXPLORATION = Path("reports/exploration")
OUT_DIR = Path("reports/figures/faza3")

BLUE, ORANGE, AQUA, RED = "#257de0", "#f47230", "#00b894", "#ec4647"
GRAY, INK, MUTED, GRID = "#b4b2a9", "#1f1e1d", "#6b6a65", "#e6e4dc"
SCATTER_SAMPLE = 40_000  # points drawn in figures 2 and 4 (errors always all drawn)

SHORT_NAMES = {
    "Fondi_limit": "Fondi limit",
    "Vlera_e_fituesit": "Vlera fituese",
    "ditet_publikim_hapje": "Ditë publikim-hapje",
    "kohezgjatja_e_tenderit": "Kohëzgjatja",
    "ditet_nga_zgjedhjet": "Ditë nga zgjedhjet",
    "Numri_i_ofertave_te_dorezuara": "Oferta të dorëzuara",
    "Numri_i_ofertave_te_kualifikuara": "Oferta të kualifikuara",
    "qualified_offer_share": "Pjesa e kualifikuar",
    "cpv_count": "Nr. kodesh CPV",
}


def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
        "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "axes.titlesize": 12,
        "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "xtick.color": MUTED, "ytick.color": MUTED, "legend.frameon": False,
        "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight",
    })


def save(fig, name, source, y=-0.02):
    fig.text(0.01, y, f"Burimi: {source}", fontsize=8, color=MUTED)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_DIR / name, facecolor="white")
    plt.close(fig)
    print(f"Saved {OUT_DIR / name}")


def lek_ticks(ax, axis="x", only=None):
    """Label a log10 axis in lekë (1K, 1M, 1B ...) instead of exponents."""
    labels = {0: "1", 1: "10", 2: "100", 3: "1 mijë", 4: "10 mijë", 5: "100 mijë", 6: "1 mln", 7: "10 mln",
              8: "100 mln", 9: "1 mld", 10: "10 mld", 11: "100 mld"}
    ticks = only or list(labels)
    if axis == "x":
        ax.set_xticks(ticks, [labels[t] for t in ticks])
    else:
        ax.set_yticks(ticks, [labels[t] for t in ticks])


# ---------------------------------------------------------------- from data

def fig_distribution(df):
    clean = df[~df["ka_gabim"]]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), sharey=True)
    for ax, col, label in zip(axes, ["Fondi_limit", "Vlera_e_fituesit"],
                              ["Fondi limit", "Vlera fituese"]):
        values = np.log10(clean[col][clean[col] > 0])
        ax.hist(values, bins=np.arange(2, 11.01, 0.25), color=BLUE,
                edgecolor="white", linewidth=0.6)
        median = values.median()
        ax.axvline(median, color=INK, linewidth=1, linestyle="--")
        ax.text(median + 0.1, ax.get_ylim()[1] * 0.92,
                f"mediana {10 ** median:,.0f} lekë", fontsize=9)
        ax.set_title(label, fontsize=11, fontweight="normal")
        lek_ticks(ax)
        ax.set_xlim(2.5, 10.5)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Procedura")
    fig.suptitle("Shumat janë shumë të anuara djathtas: gjysma e tenderëve kanë "
                 "fond nën 400 mijë lekë", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    save(fig, "fig1_shperndarja_log.png",
         "prokurimi_final.csv, pa rreshtat me gabim (shkallë log10)")


def _sample(df, mask):
    """All rows in `mask`, plus a random sample of the rest."""
    rest = df[~mask]
    rest = rest.sample(min(len(rest), SCATTER_SAMPLE), random_state=0)
    return rest, df[mask]


def fig_fund_vs_value(df):
    """Red: the scale errors as defined in Phase II (winning value >= x100 or
    <= x1/100 of the fund, docs/outliers.md). Other `ka_gabim` rows (e.g.
    multivariate or consistency errors) sit on the diagonal and stay gray, so
    the red marks only what this figure is about."""
    data = df[(df["Fondi_limit"] > 0) & (df["Vlera_e_fituesit"] > 0)]
    data = data.assign(x=np.log10(data["Fondi_limit"]), y=np.log10(data["Vlera_e_fituesit"]))
    ratio = data["y"] - data["x"]
    scale_error = (ratio >= 2) | (ratio <= -2)
    rest, errors = _sample(data, scale_error)
    fig, ax = plt.subplots(figsize=(7.5, 6.5))
    ax.scatter(rest["x"], rest["y"], s=4, color=GRAY, alpha=0.35, linewidths=0,
               label="Të tjerat (mostër)", rasterized=True)
    ax.scatter(errors["x"], errors["y"], s=6, color=RED, alpha=0.7, linewidths=0,
               label=f"Gabim shkalle: ≥ ×100 ose ≤ ×1/100 ({len(errors):,})",
               rasterized=True)
    line = np.array([-1, 13])
    for shift, text, x_text in [(0, "vlera = fondi", 10.3), (3, "× 1.000", 7.6),
                                (-3, "× 1/1.000", 10.3)]:
        ax.plot(line, line + shift, color=INK, linewidth=0.8, linestyle=":")
        ax.text(x_text, x_text + shift + 0.25, text, fontsize=8, color=INK,
                ha="right", rotation=40, rotation_mode="anchor")
    lek_ticks(ax, "x", only=[0, 2, 4, 6, 8, 10])
    lek_ticks(ax, "y")
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 12)
    ax.set_xlabel("Fondi limit (lekë, shkallë log)")
    ax.set_ylabel("Vlera fituese (lekë, shkallë log)")
    ax.set_title("Gabimet e shkallës: fonde në mijëra lekë (× 1.000)\n"
                 "dhe vlera fituese prej 1–100 lekë")
    ax.legend(loc="upper left", markerscale=3)
    save(fig, "fig2_fondi_vs_vlera.png",
         f"prokurimi_final.csv; të tjerat: mostër {SCATTER_SAMPLE:,} pikë, gabimet e shkallës të gjitha")


def fig_pca(df):
    data = df[df["PC1"].notna() & df["PC2"].notna()]
    status = data["outlier_status_multivariant"]
    special = data["ka_gabim"] | status.isin([RARE, UNCERTAIN])
    rest, marked = _sample(data, special)
    fig, ax = plt.subplots(figsize=(7.5, 6))
    ax.scatter(rest["PC1"], rest["PC2"], s=4, color=GRAY, alpha=0.35, linewidths=0,
               label="Të tjerat (mostër)", rasterized=True)
    groups = [
        (marked[~marked["ka_gabim"] & (marked["outlier_status_multivariant"] == RARE)],
         AQUA, "E vërtetë por e rrallë"),
        (marked[~marked["ka_gabim"] & (marked["outlier_status_multivariant"] == UNCERTAIN)],
         ORANGE, "E pasigurt"),
        (marked[marked["ka_gabim"]], RED, "Gabim (ka_gabim)"),
    ]
    for part, color, label in groups:
        if len(part):
            ax.scatter(part["PC1"], part["PC2"], s=6, color=color, alpha=0.75,
                       linewidths=0, label=f"{label} ({len(part):,})", rasterized=True)
    ax.set_xlabel("PC1: madhësia dhe kompleksiteti kundrejt konkurrencës")
    ax.set_ylabel("PC2: shkalla e përgjithshme")
    ax.set_title("Gabimet grumbullohen te PC1 negativ;\nrastet e rralla dhe të pasigurta te PC1 pozitiv")
    ax.legend(loc="best", markerscale=3)
    save(fig, "fig4_pca.png", "prokurimi_final.csv (PC1, PC2, outlier_status_multivariant)")


# ------------------------------------------------------- from Phase II reports

def fig_correlation():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
    for ax, method in zip(axes, ["pearson", "spearman"]):
        matrix = pd.read_csv(EXPLORATION / f"correlation_{method}_9_features.csv", index_col=0)
        labels = [SHORT_NAMES.get(c, c) for c in matrix.columns]
        image = ax.imshow(matrix.values, cmap=_diverging(), vmin=-1, vmax=1)
        for i in range(len(matrix)):
            for j in range(len(matrix)):
                value = matrix.iat[i, j]
                ax.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=7.5,
                        color="white" if abs(value) > 0.6 else INK)
        ax.set_xticks(range(len(labels)), labels, rotation=45, ha="right", fontsize=8)
        ax.set_yticks(range(len(labels)), labels if method == "pearson" else [], fontsize=8)
        ax.tick_params(length=0)
        ax.grid(False)
        ax.set_title(method.capitalize(), fontsize=11, fontweight="normal")
    bar = fig.colorbar(image, ax=axes, shrink=0.8, pad=0.02)
    bar.outline.set_visible(False)
    fig.suptitle("Fond-vlerë: Pearson 0.72, Spearman 0.90 -- gabimet e shkallës "
                 "ulin vetëm Pearson-in", x=0.01, ha="left", fontweight="bold")
    save(fig, "fig3_korrelacioni.png",
         "reports/exploration/correlation_{pearson,spearman}_9_features.csv", y=-0.12)


def _diverging():
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list("blu_gri_portokalli",
                                             [ORANGE, "#f3f2ee", BLUE])


def fig_competition():
    table = pd.read_csv(EXPLORATION / "competition_by_year.csv")
    table["year"] = table["year"].astype(int)
    panels = [("mean_offers", "Oferta mesatarisht për procedurë", ""),
              ("single_bidder_pct", "Procedura me një ofertues", "%"),
              ("cancelled_pct", "Procedura të anuluara", "%")]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6))
    for ax, (col, title, unit) in zip(axes, panels):
        ax.plot(table["year"], table[col], color=BLUE, linewidth=2, marker="o",
                markersize=5)
        for row in table.iloc[[0, -1]].itertuples():
            ax.annotate(f"{getattr(row, col):.1f}{unit}", (row.year, getattr(row, col)),
                        textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9)
        ax.set_title(title, fontsize=11, fontweight="normal")
        ax.set_xticks(table["year"][::3])
        ax.set_ylim(0, table[col].max() * 1.25)
        ax.grid(axis="x", visible=False)
    fig.suptitle("Më shumë oferta, më pak anulime: 33.4% (2016) → 21.9% (2025); "
                 "një ofertues mbetet ~12-16%", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    save(fig, "fig5_konkurrenca_vjetore.png", "reports/exploration/competition_by_year.csv")


def fig_hhi():
    table = pd.read_csv(EXPLORATION / "concentration_by_cpv.csv").sort_values("hhi")
    names = [n if len(n) <= 42 else n[:40].rstrip(" ,;") + "…"
             for n in table["primary_cpv_division_name"]]
    colors = [BLUE if h >= 1000 else GRAY for h in table["hhi"]]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(names, table["hhi"], color=colors, height=0.7)
    for y, value in enumerate(table["hhi"]):
        ax.text(value + 15, y, f"{value:,.0f}", va="center", fontsize=8, color=INK)
    for x, text in [(1000, "1.000: mesatarisht\ni përqendruar"),
                    (1800, "1.800: shumë\ni përqendruar")]:
        ax.axvline(x, color=INK, linewidth=0.8, linestyle=":")
        ax.text(x + 15, 0.2, text, fontsize=8, color=MUTED, va="bottom")
    ax.set_xlim(0, 2100)
    ax.set_xlabel("HHI sipas vlerës (0-10.000)")
    ax.tick_params(axis="y", labelsize=8)
    ax.grid(axis="y", visible=False)
    fig.suptitle("Vetëm shërbimet financiare kalojnë pragun 1.000; tregu në tërësi: HHI 78",
                 x=0.01, ha="left", fontweight="bold")
    save(fig, "fig6_hhi_cpv.png",
         "reports/exploration/concentration_by_cpv.csv; pragjet: US DOJ/FTC (2023)")


def main():
    style()
    fig_correlation()
    fig_competition()
    fig_hhi()
    if not SOURCE.exists():
        print(f"\n{SOURCE} not found: figures 1, 2 and 4 skipped. "
              "Run `python -m src.final.final_dataset` first.")
        return
    df = add_ka_gabim(pd.read_csv(SOURCE, usecols=SELECTED_COLUMNS, low_memory=False))
    fig_distribution(df)
    fig_fund_vs_value(df)
    fig_pca(df)


if __name__ == "__main__":
    main()
