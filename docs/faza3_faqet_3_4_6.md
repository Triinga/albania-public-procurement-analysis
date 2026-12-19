# Faza III — Faqet 3, 4 dhe 6 të dashboard-it (Tringa)

Vazhdim i [`faza3_dashboard_setup.md`](faza3_dashboard_setup.md) (baza dhe faqet
1, 2, 5, Semine). Skedari: hap `Faza3_v1_Semine.pbix`, ruaje menjëherë si
**`Faza3_v2_Tringa.pbix`** dhe puno vetëm aty. Emrat e tabelave, kolonave,
masave dhe faqeve ekzistuese **nuk ndryshohen**; këtu vetëm **shtohen** një
kolonë në Power Query, disa kolona të llogaritura, disa masa dhe tri faqe.

## 0. Para se të fillosh

1. **Rruga e skedarit.** Query-t e Semines lexojnë `C:\...\data\processed\...`
   nga kompjuteri i saj. Home → Transform data → **Data source settings** →
   zgjidh secilin burim → **Change Source** → rruga e repo-s në kompjuterin
   tënd (`prokurimi_final.csv` dhe 4 skedarët e `reports/exploration/`).
2. **Numrat e kontrollit.** Nga rrënja e repo-s:

   ```bash
   python -m src.dashboard.page_checks
   ```

   Krijon `reports/dashboard/faza3_faqja{3,4,6}_*.csv`. Çdo vizual më poshtë
   tregon me cilin skedar krahasohet.

## 1. Ndryshimet te query `procedurat` (Power Query)

Transform data → `procedurat` → Advanced Editor:

1. Te `Table.SelectColumns`, pas `"periudhe_parazgjedhore",` shto
   **`"afersia_me_zgjedhjet",`**. `periudhe_parazgjedhore` është vetëm 0/1
   ("4 muajt para" kundrejt "gjithë të tjerat"); faqja 4 krahason 4 grupet e
   raportit të Fazës II. Këtë kolonë e shton edhe `src/dashboard/columns.py`,
   kështu që tabela ka tani 37 kolona + `ka_gabim`.
2. Te `Table.TransformColumnTypes` shto:
   `{"muaji_publikimit", Int64.Type}, {"tremujori_publikimit", Int64.Type}`.
   Pa to, muajt renditen si tekst (1, 10, 11, 12, 2, …).

Close & Apply. Kontroll: rreshta 277,764; `ka_gabim` = TRUE 10,802.

## 2. Kolonat e llogaritura (DAX, te `procedurat`)

Modeling → New column. Secila ka një kolonë rendi, që grupet të dalin në
radhën kohore dhe jo alfabetike (kolona → **Sort by column**).

```dax
Muaji =
SWITCH(procedurat[muaji_publikimit],
    1, "Jan", 2, "Shk", 3, "Mar", 4, "Pri", 5, "Maj", 6, "Qer",
    7, "Kor", 8, "Gus", 9, "Sht", 10, "Tet", 11, "Nën", 12, "Dhj")
-- Sort by column: muaji_publikimit

Rendi COVID =
SWITCH(procedurat[periudha_covid], "Para COVID", 1, "Gjatë COVID", 2, "Pas COVID", 3)
-- periudha_covid → Sort by column: Rendi COVID

Rendi zgjedhjeve =
SWITCH(procedurat[afersia_me_zgjedhjet],
    "Mbi 4 muaj para", 1, "Periudha parazgjedhore (4 muaj)", 2,
    "Deri 4 muaj pas", 3, "Mbi 4 muaj pas", 4)
-- afersia_me_zgjedhjet → Sort by column: Rendi zgjedhjeve

Klasa e fondit =
VAR f = procedurat[Fondi_limit]
RETURN SWITCH(TRUE(),
    ISBLANK(f) || f <= 0, BLANK(),
    f < 100000, "< 100 mijë",
    f < 1000000, "100 mijë – 1 mln",
    f < 10000000, "1 – 10 mln",
    f < 100000000, "10 – 100 mln",
    f < 1000000000, "100 mln – 1 mld",
    "≥ 1 mld")

Rendi i klasës = INT(LOG10(MAX(procedurat[Fondi_limit], 1)))
-- Klasa e fondit → Sort by column: Rendi i klasës
```

`Klasa e fondit` zëvendëson histogramin: Power BI nuk ka histogram, dhe
shumat shtrihen nga 1 lekë deri në 10¹⁰. Me klasa të barabarta në lekë, pothuaj
gjithçka do të binte te shtylla e parë; me klasa sipas fuqive të 10-shit
(si `faza3_faqja3_histogram.csv`) duket forma e shpërndarjes.

## 3. Masat e reja (te tabela `Masat`)

```dax
Mediana e vleres fituese = MEDIAN(procedurat[Vlera_e_fituesit])

Vlera fituese (mld lekë) = DIVIDE(SUM(procedurat[Vlera_e_fituesit]), 1e9)

% me një ofertues (≥100 procedura) =
IF([Nr procedurave] >= 100, [% me një ofertues])

Institucione me >= 100 procedura =
COUNTROWS(FILTER(VALUES(procedurat[Autoriteti_kontraktues]), [Nr procedurave] >= 100))

Institucione = DISTINCTCOUNT(procedurat[Autoriteti_kontraktues])
```

Faqet 3, 4 dhe 6 marrin slicer-at e sinkronizuar të faqes 1 (View → Sync
slicers → shëno tri faqet e reja). Shumat dhe medianat lexohen me
**"Përjashto gabimet" të ndezur**. Me gabimet, shuma e vlerës fituese fryhet
nga gabimet e shkallës (mesatarja 163 mln → 4.6 mln pa to).

## 4. Faqja 3 — Shumat dhe përqendrimi

| # | Vizuali | Fushat | Titulli (= gjetja) | Kontroll |
|---|---|---|---|---|
| 1 | 2 kartela | `Mediana e fondit`, `Mediana e vleres fituese` | — | `faza3_faqja3_kpi.csv`: 390,000 (të gjitha) / 395,000 (pa gabime); vlera fituese 245,000 |
| 2 | Clustered column | X `Klasa e fondit`, Y `Nr procedurave` | "73% e tenderëve kanë fond 100 mijë – 10 mln lekë" | `faza3_faqja3_histogram.csv` |
| 3 | Clustered bar | `hhi_cpv`: Y `primary_cpv_division_name`, X `hhi`; Analytics → **Constant line** 1000 dhe 1800 | "Vetëm shërbimet financiare kalojnë pragun 1.000 (HHI 1,159)" | `concentration_by_cpv.csv` |
| 4 | Line | `hhi_vjetor`: X `year`, Y `hhi` | "Tregu nuk është i përqendruar (HHI 78); kulmi i 2017 vjen nga një kontratë e vetme (29.5%)" | `concentration_by_year.csv`: 2017 = 914 |
| 5 | Table | `top_fituesit`: `fituesi`, `kontrata`, `share_value_pct`, `share_contracts_pct`; Top N 10 sipas `share_value_pct` | "10 fituesit më të mëdhenj: 20.1% e vlerës, 10.9% e kontratave" | `concentration_overall.csv` |
| 6 | Treemap | Category `primary_cpv_division_name`, Values `Vlera fituese (mld lekë)` | "Punimet e ndërtimit marrin 41% të vlerës fituese (411 nga 994 mld lekë)" | `faza3_faqja3_cpv.csv` |

Ngjyra: blu për të dhënat dhe gri për pjesën tjetër. Te vizuali 3, ngjyros
blu vetëm shtyllën mbi 1.000 (Format → Bars → fx → Rules: `hhi` ≥ 1000 → blu,
përndryshe gri). Treemap-i bën përjashtim, pasi ngjyrat i ndajnë kategoritë;
mjafton me 6–8 ndarje, të tjerat i bashkon Power BI.

**Kujdes:** `hhi_cpv`, `hhi_vjetor` dhe `top_fituesit` janë të llogaritura që
në Fazën II (vetëm procedura të fituara, jo të anuluara, me shumë të vlefshme),
kështu që slicer-at **nuk i filtrojnë** (nuk janë të lidhura me `procedurat`).
Shkruaje këtë në tooltip ose në një shënim të vogël mbi vizualet 3–5.

## 5. Faqja 4 — Koha: COVID dhe zgjedhjet

| # | Vizuali | Fushat | Titulli (= gjetja) | Kontroll (`faza3_faqja4_*.csv`) |
|---|---|---|---|---|
| 1 | Clustered column | X `periudha_covid`, Y `Mediana e fondit` | "Mediana e fondit rritet: 292 mijë para COVID → 500 mijë pas" | `_covid.csv`, kolona `mediana_fondi_pa_gabime` (Faza II: 291,666 / 400,000 / 500,000) |
| 2 | Clustered column | X `periudha_covid`, Y `% anuluar` | "Anulimet bien nga 30% para COVID në 23%" | Faza II: 30.4 / 23.2 / 23.8% |
| 3 | Clustered column | X `afersia_me_zgjedhjet`, Y `Mediana e fondit` | "4 muajt para zgjedhjeve: fondi tipik 458 mijë, kundrejt 370–388 mijë në periudhat e tjera" | `_zgjedhjet.csv`, pa gabime: 380,722 / 458,434 / 388,300 / 369,600 (Faza II: 380,000 / 449,183 / 375,000 / 367,000) |
| 4 | Line | X `year`, Y `Nr procedurave`, Legend `tremujori_publikimit` **ose** Matrix vit × tremujor me formatim me ngjyrë | "Që nga 2020, tremujori i katërt ka çdo vit më shumë procedura" | `_tremujori.csv`: T1 62,984 · T2 74,783 · T3 60,393 · T4 79,604 |

Te vizuali 3, ngjyros blu vetëm "Periudha parazgjedhore (4 muaj)" dhe gri të
tjerat. Shto një **shënim** (text box) në faqe: *"Lidhje, jo provë shkaku: fondi
më i lartë para zgjedhjeve përkon me kohën, por nuk tregon se zgjedhjet e
shkaktojnë."*

**Pse numrat mund të ndryshojnë pak:** medianat e Fazës II
(`amounts_time_by_*.csv`) përjashtojnë gabimet e shumave, të kohës dhe të
kursimit (`src/exploration/amounts_time.py`), jo saktësisht `ka_gabim`. Në
Power BI krahaso me kolonën `mediana_fondi_pa_gabime` të `page_checks`, jo me
raportin e Fazës II. Diferenca është e vogël dhe nuk e ndryshon renditjen.

## 6. Faqja 6 — Institucionet dhe muajt

| # | Vizuali | Fushat | Titulli (= gjetja) | Kontroll (`faza3_faqja6_*.csv`) |
|---|---|---|---|---|
| 1 | 2 kartela | `Institucione`, `Institucione me >= 100 procedura` | — | `_kpi.csv`; plani: 1,786 dhe 630 |
| 2 | Clustered bar | Y `Autoriteti_kontraktues`, X `Nr procedurave`; Filters → Top N **15** sipas `Nr procedurave` | "QSU Nënë Tereza ka më shumë procedura (4,415)" | `_top_procedura.csv` |
| 3 | Clustered bar | Y `Autoriteti_kontraktues`, X `% me një ofertues (≥100 procedura)`; Top N 15 sipas kësaj mase | "Spitalet dhe ministria e shëndetësisë: 4 në 10 tenderë me një ofertues" | `_nje_ofertues.csv`; plani: QSU 39.1%, Min. Shëndetësisë 41.1%, Bashkia Tiranë 10.2% |
| 4 | Clustered column | X `Muaji`, Y `Nr procedurave` | "Tetori ka më shumë procedura (28,306), janari më pak (11,196)" | `_muajt.csv` |
| 5 | Matrix | Rreshtat `year`, kolonat `Muaji`, vlera `Nr procedurave`; Cell elements → Background color (shkallë gri → blu) | "Dhjetor 2019 bie në 1,323 procedura" | `_vit_muaj.csv` |

Interaktiviteti: kliko një institucion te vizuali 2 dhe matrica 5 tregon
muajt vetëm për të (cross-filter, aktiv si parazgjedhje). Shto **Tooltip** te
vizuali 3 me `Nr procedurave` dhe `% anuluar`.

Përqindja e një ofertuesi në DAX (masa e Semines) pjesëtohet me **të gjitha**
procedurat. Ajo e Fazës II pjesëtohet vetëm me procedurat me numër ofertash të
njohur. Prandaj `page_checks` jep të dyja: krahaso Power BI me
`nje_ofertues_pct_dax`. Nëse plani (39.1%) përputhet me kolonën tjetër, shkruaj
në slide cilin emërues përdor.

## 7. Renditja e faqeve dhe ruajtja

1. Rendit skedat: **1 Pasqyra, 2 Konkurrenca dhe anulimet, 3 Shumat dhe
   përqendrimi, 4 Koha: COVID dhe zgjedhjet, 5 Shumë dimensionale, 6
   Institucionet dhe muajt** (faqja e fshehur e drill-through mbetet në fund).
2. Hiperlidhjet (≥ 4, kërkesë e Fazës III): në faqen 1 shto një text box me
   "Burimet" dhe 4 lidhjet e [`faza3_vizualizimi.md`](faza3_vizualizimi.md#hiperlidhjet)
   (selekto tekstin → Insert link). Ose shto 4 butona me Action → Web URL.
3. Për secilën faqe: File → Export → **Export to PDF**, ose screenshot 16:9 në
   `reports/figures/faza3/faqja_{1..6}.png`, për README-në dhe PPT-në.
4. Ruaje si `Faza3_v2_Tringa.pbix` (ky është versioni final që dorëzohet në
   Classroom).
