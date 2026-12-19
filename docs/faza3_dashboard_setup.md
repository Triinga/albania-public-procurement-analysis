# Faza III — Vizualizimi: baza e dashboard-it dhe faqet 1, 2, 5 (Semine)

Kjo shënim mbulon vetëm pjesën e Semines sipas planit të punës (seksioni 6):
baza e skedarit `.pbix` dhe faqet **1 (Pasqyra)**, **2 (Konkurrenca dhe anulimet)**
dhe **5 (Shumë dimensionale)**. Nuk është README-ja përfundimtare e Fazës III —
atë e plotëson Tringa në fund (seksioni 6, radha 2), pas faqeve 3, 4 dhe 6.

Skedari `.pbix` ndërtohet në Power BI Desktop (GUI); nuk mund të automatizohet
nga këtu. Ky dokument jep: (1) të dhënat dhe kodin gati për t'u ngjitur te
Power Query/DAX, (2) hapat e sakta për çdo faqe, (3) numrat e kontrollit të
verifikuar kundrejt `data/processed/prokurimi_final.csv`.

## 0. Çfarë u verifikua

Të gjithë numrat e seksionit 3 dhe 5 të planit u rillogaritën direkt nga
`prokurimi_final.csv` (skripti [`src/dashboard/prepare.py`](../src/dashboard/prepare.py),
`python -m src.dashboard.prepare`) dhe përputhen:

| Kontrolli | Plani | E verifikuar |
|---|---|---|
| Rreshta gjithsej | 277,764 | 277,764 |
| `ka_gabim` = TRUE | 10,802 (3.9%) | 10,802 (3.89%) |
| Rreshta me `PC1` (për `pca_mostra`) | 201,837 | 201,837 |
| `outlier_status_fondi_limit` = gabim | 5,985 | 5,985 |
| `outlier_status_multivariant`: gabim / e rrallë / e pasigurt | 5,985 / 6,668 / 2,890 | 5,985 / 6,668 / 2,890 |
| Mediana e `Fondi_limit` | 390,000 | 390,000 |
| % me një ofertues | 13.4% | 13.42% |
| % anuluar, 2016 → 2025 | 33.4% → 21.9% | 33.40% → 21.91% |
| Mesatarja e ofertave, 2016 → 2025 | 7.25 → 10.42 | 7.25 → 10.42 |
| `qualified_offer_share` mesatar, 2016 → 2025 | 0.87 → 0.65 | 0.87 → 0.65 |
| % me një ofertues, "Negotiated without Notice" / "Purchase Tickets" | 50.3% / 5.3% | 50.3% / 5.3% |
| Korrelacioni Fondi_limit–Vlera_e_fituesit, me gabime / pa to | 0.72 / 0.98 | 0.718 / 0.983 |

**Një mospërputhje e gjetur dhe e zgjidhur:** plani (seksioni 5) e quan një nga
gjashtë kolonat e statusit `outlier_status_vlera_kontrate`. Ajo kolonë nuk
ekziston te `prokurimi_final.csv`: kontrolli vlerë-kontrate-kundrejt-vlerë-fituesi
(`docs/outliers.md`, 2.2) prodhon `statusi_kontrate_vs_vlere`, me vlera
"E rregullt" / "Për shqyrtim" — jo "gabim". Prandaj:
- te 36 kolonat mbahet `statusi_kontrate_vs_vlere` në vend të saj (e njëjta
  grupe informacioni, "Statuset e përjashtuesve"), por
- formula e `ka_gabim` përdor 5 kolona (jo 6), sepse kolona e gjashtë nuk
  merr kurrë vlerën "gabim" — duke e lënë jashtë, numri del saktësisht 10,802,
  siç kërkon plani.

Shiko [`src/dashboard/columns.py`](../src/dashboard/columns.py) për listën e
plotë dhe arsyetimin (koment në kod).

## 1. Skripti i përgatitjes (Python, opsional)

`python -m src.dashboard.prepare` (kërkon `data/processed/prokurimi_final.csv`,
krijuar nga `python -m src.final.final_dataset`) prodhon:

- `data/processed/faza3_procedurat.csv` — 37 kolonat (36 + `ka_gabim`), 277,764 rreshta
- `data/processed/faza3_pca_mostra.csv` — mostra ~20,000 pikash për faqen 5
- `reports/dashboard/faza3_prep_summary.csv` — numrat e kontrollit më sipër

Këto skedarë **nuk zëvendësojnë** hapat e Power Query më poshtë — plani kërkon
burim të vetëm (`prokurimi_final.csv`, Import, jo DirectQuery) dhe pastrim brenda
Power Query, që Tringa të shohë dhe kuptojë çdo hap kur të vazhdojë. Përdori
vetëm si kontroll paralel ose, nëse importi i skedarit prej 256 MB bëhet shumë
i ngadaltë në Power BI Desktop, si burim alternativ më i lehtë (37 kolona në
vend të 108).

## 2. Power Query (M): baza e skedarit

Krijo query-n **`procedurat`** (Get Data → Text/CSV →
`data/processed/prokurimi_final.csv`), pastaj **Advanced Editor** dhe ngjit:

```m
let
    Source = Csv.Document(
        File.Contents("C:\...\data\processed\prokurimi_final.csv"),
        [Delimiter=",", Columns=108, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Selected = Table.SelectColumns(PromotedHeaders, {
        "Numri_i_references", "Autoriteti_kontraktues",
        "year", "muaji_publikimit", "tremujori_publikimit", "Data_e_publikimit_corrected",
        "periudha_covid", "periudhe_parazgjedhore", "ditet_nga_zgjedhjet",
        "Lloji_i_procedures", "Tipi_i_kontrates", "Anulluar",
        "kohezgjatja_e_tenderit", "ditet_publikim_hapje",
        "Fondi_limit", "Fondi_limit_log", "Vlera_e_fituesit", "Vlera_e_fituesit_log",
        "Fituesi", "NIPT_i_fituesit", "primary_cpv_division", "primary_cpv_division_name",
        "cpv_count",
        "Numri_i_ofertave_te_dorezuara", "Numri_i_ofertave_te_kualifikuara",
        "qualified_offer_share", "single_bidder",
        "PC1", "PC2", "mahalanobis_d2",
        "outlier_status_fondi_limit", "outlier_status_vlera_fituese",
        "statusi_kontrate_vs_vlere", "outlier_status_fituesi",
        "outlier_status_konsistenca", "outlier_status_multivariant"
    }),
    TypedColumns = Table.TransformColumnTypes(Selected, {
        {"single_bidder", type logical}, {"Anulluar", type logical},
        {"year", Int64.Type}, {"Fondi_limit", type number}, {"Vlera_e_fituesit", type number},
        {"Fondi_limit_log", type number}, {"Vlera_e_fituesit_log", type number},
        {"PC1", type number}, {"PC2", type number}, {"mahalanobis_d2", type number},
        {"qualified_offer_share", type number}, {"cpv_count", Int64.Type},
        {"Numri_i_ofertave_te_dorezuara", Int64.Type}, {"Numri_i_ofertave_te_kualifikuara", Int64.Type},
        {"kohezgjatja_e_tenderit", Int64.Type}, {"ditet_publikim_hapje", Int64.Type},
        {"ditet_nga_zgjedhjet", Int64.Type}, {"Data_e_publikimit_corrected", type date}
    }),
    AddKaGabim = Table.AddColumn(TypedColumns, "ka_gabim", each
        List.Contains(
            {[outlier_status_fondi_limit], [outlier_status_vlera_fituese],
             [outlier_status_fituesi], [outlier_status_konsistenca],
             [outlier_status_multivariant]},
            "gabim"
        ), type logical)
in
    AddKaGabim
```

**Kontroll pas ngarkimit:** `Table.RowCount` = 277,764; filtro `ka_gabim` = TRUE
→ 10,802 rreshta.

> Shënim: nëse Power Query te `List.Contains` nuk gjen vlerën "gabim" për
> shkak të kodimit të karaktereve, krahaso drejtpërdrejt me string literal
> `"gabim"` (jo `"gabim "` me hapësirë) — kontrolluar te skripti Python, vlera
> është saktësisht `gabim` pa hapësira.

### 2.1 `pca_mostra` (Reference e `procedurat`)

```m
let
    Source = procedurat,
    FilterHasPC1 = Table.SelectRows(Source, each [PC1] <> null),
    AddIndex = Table.AddIndexColumn(FilterHasPC1, "Index", 0, 1, Int64.Type),
    Every10th = Table.SelectRows(AddIndex, each Number.Mod([Index], 10) = 0),
    RemoveIndex = Table.RemoveColumns(Every10th, {"Index"})
in
    RemoveIndex
```

Kontroll: 20,184 rreshta (≈20,000, nga 201,837 me `PC1`).

### 2.2 Katër tabelat e vogla (Faza II)

Get Data → Text/CSV, nga dosja `reports/exploration/` e repos (jo nga Drive):

| Tabela | Skedari | Hapi shtesë |
|---|---|---|
| `korrelacioni` | `reports/exploration/correlation_pearson_9_features.csv` | Rinomo kolonën e parë në `Var1` → Transform → Unpivot Other Columns → rinomo `Attribute`/`Value` në `Var2`/`r` |
| `hhi_vjetor` | `reports/exploration/concentration_by_year.csv` | — |
| `hhi_cpv` | `reports/exploration/concentration_by_cpv.csv` | — |
| `top_fituesit` | `reports/exploration/concentration_top_winners.csv` | — |

Katër tabela këto janë pjesë e bazës (faqja 3 i përdor, por ngarkohen tani që
Tringa të mos presë).

### 2.3 Tabela `Masat`

Home → Enter Data → krijo tabelë bosh me një kolonë (`Masat`, pa rreshta);
masat shtohen si DAX measures te kjo tabelë (seksioni 3).

## 3. Masat (DAX)

Krijo këto në tabelën `Masat`. Emrat janë shqip, siç kërkon plani; jo
shkurtime.

```dax
Nr procedurave = COUNTROWS(procedurat)

Mediana e fondit = MEDIAN(procedurat[Fondi_limit])

% me një ofertues =
DIVIDE(
    COUNTROWS(FILTER(procedurat, procedurat[single_bidder] = TRUE())),
    COUNTROWS(procedurat)
)

% anuluar =
DIVIDE(
    COUNTROWS(FILTER(procedurat, procedurat[Anulluar] = TRUE())),
    COUNTROWS(procedurat)
)

Mesatarja e ofertave te dorezuara = AVERAGE(procedurat[Numri_i_ofertave_te_dorezuara])

Mesatarja e ofertave te kualifikuara = AVERAGE(procedurat[Numri_i_ofertave_te_kualifikuara])

Pjesa mesatare e ofertave te kualifikuara = AVERAGE(procedurat[qualified_offer_share])
```

Kontroll (pas filtrimit sipas vitit te 2016 dhe 2025):

| Masa | 2016 | 2025 |
|---|---|---|
| `% anuluar` | 33.4% | 21.9% |
| `Mesatarja e ofertave te dorezuara` | 7.25 | 10.42 |
| `Pjesa mesatare e ofertave te kualifikuara` | 0.87 | 0.65 |

## 4. Tema

View → Themes → Customize current theme: dy ngjyra kryesore + gri si paletë
bazë, e kuqe (`#C0392B` ose e ngjashme) e rezervuar vetëm për gabimet
(`ka_gabim` = TRUE, dhe statuset "gabim"). Zgjidh vetë dy ngjyrat kryesore
(p.sh. blu dhe gri-blu të errët) — plani nuk specifikon hex të sakta, vetëm
rregullin "dy + gri, e kuqe vetëm për gabime". Ruaje temën para se të fillosh
faqet (nuk ndryshohet më pas, që faqet e Tringës të jenë konsistente).

## 5. Faqja 1 — Pasqyra

Slicer-a (rreshti i sipërm, të sinkronizuar me View → Sync Slicers në të
gjitha faqet): `year`, `Lloji_i_procedures`, `Tipi_i_kontrates`,
`ka_gabim` (si slicer buton True/False, emërtuar "Përjashto gabimet").

Vizualizimet (≤ 6):
1. **4 kartela (Card)**: `Nr procedurave`, `Mediana e fondit`, `% me një ofertues`, `% anuluar`.
2. **Linjë** (Line chart): boshti X = `year`, vlera = `Nr procedurave`. Titull: "Numri i procedurave bie pas 2016, rritet pas 2021".
3. **Kolonë** (Clustered column): boshti X = `Tipi_i_kontrates`, vlera = `Nr procedurave`.

Kontroll: me asnjë filtër, `Nr procedurave` = 277,764; linja duhet të kalojë
33,375 (2016), ~22,653 (2021), ~25,467 (2025) — kontrollo me slicer-in `year`.
Me "Përjashto gabimet" = TRUE (filtro `ka_gabim` = FALSE), numrat ndryshojnë
(më pak procedura) — kjo është qëllimi i slicer-it.

## 6. Faqja 2 — Konkurrenca dhe anulimet

Slicer-a: të njëjtat (sinkronizuara nga faqja 1).

Vizualizimet:
1. **Kolonë horizontale** (Clustered bar): boshti Y = `Lloji_i_procedures`, vlera = `% me një ofertues`, renditur zbritës. Kontroll: "Negotiated without Notice" ≈ 50.3% në krye, "Purchase Tickets" ≈ 5.3%.
2. **Linjë me dy tregues**: boshti X = `year`, vlerat = `Mesatarja e ofertave te dorezuara` dhe `Pjesa mesatare e ofertave te kualifikuara` (bosht dytësor, pasi shkallët ndryshojnë: 7–10 kundrejt 0–1). Titull: "Ofertat rriten, por pjesa e ofertave të kualifikuara bie".
3. **Matricë** (Matrix): rreshtat = `Lloji_i_procedures`, kolonat = `year`, vlera = `% anuluar`, me formatim me kushte (ngjyra sipas vlerës, shkallë gri→e kuqe).

Interaktiviteti: Tooltip në grafikun 1 me `Nr procedurave` për atë lloj
procedure; drill-through në një faqe të re ("Detaje: lloji i procedurës")
që e filtron sipas `Lloji_i_procedures` të zgjedhur (krijohet si faqe e fshehur
me "Allow drill through" aktiv te fusha `Lloji_i_procedures`).

## 7. Faqja 5 — Shumë dimensionale

Slicer: statusi (krijo një kolonë `Statusi_PCA` nga `outlier_status_multivariant`
në `procedurat`, ose përdor direkt kolonën ekzistuese si slicer).

Vizualizimet:
1. **Scatter**: burim `pca_mostra`, X = `PC1`, Y = `PC2`, ngjyra (Legend) =
   `outlier_status_multivariant`. Kontroll: ~6,668 "e vërtetë por e rrallë",
   ~5,985 "gabim", ~2,890 "e pasigurt" (në të gjithë `procedurat`; në mostër
   proporcionalisht ~1/10).
2. **Matricë me ngjyra**: burim `korrelacioni`, rreshtat = `Var1`, kolonat =
   `Var2`, vlera = `r` (Sum, pasi është një rresht për çift), formatim me
   kushte skajet (-1 e kuqe/blu, 0 bosh, +1 ngjyra kryesore).
3. **Scatter fond kundrejt vlerës fituese (log)**: burim `procedurat`, X =
   `Fondi_limit_log`, Y = `Vlera_e_fituesit_log`, ngjyra = `ka_gabim`.
   Titull: "Korrelacioni bie nga 0.98 në 0.72 për shkak të 5,985 gabimeve të
   shkallës". Krijo **bookmark** "Pa grumbullin e gabimeve" (View → Bookmarks
   → Add, pasi filtron vizualisht `ka_gabim` = FALSE me një filtër të fshehur
   mbi vizualin) dhe një tjetër "Me gabimet" (pa filtër) — shto dy butona
   (Bookmark actions) mbi faqe për të kaluar mes tyre.

## 8. Dorëzimi im (çfarë mbetet për ty, pas kësaj faqeje)

I përfunduar: baza (`procedurat`, `ka_gabim`, `pca_mostra`, 4 tabelat e
vogla, `Masat`, tema) dhe faqet 1, 2, 5, me slides-et dhe screenshot-et e
tyre, siç kërkon plani (seksioni 6, radha 1).

Mbetet (Tringa, radha 2, seksioni 6): faqet 3 (Shumat dhe përqendrimi), 4
(Koha: COVID dhe zgjedhjet) dhe 6 (Institucionet dhe muajt) — të dhënat për
to (`hhi_vjetor`, `hhi_cpv`, `top_fituesit`) janë tashmë të ngarkuara te baza
(seksioni 2.2 këtu); plus renditja e faqeve 1–6, figurat statike nga
notebook-u, README-ja e Fazës III, përfundimet në PPT, kontrolli final dhe
dorëzimi (seksioni 7 i planit).

**Mos ndrysho:** emrat e tabelave (`procedurat`, `pca_mostra`, `korrelacioni`,
`hhi_vjetor`, `hhi_cpv`, `top_fituesit`, `Masat`), kolonave, masave apo faqeve
1/2/5 — vetëm kush ka radhën e redakton `.pbix`.
