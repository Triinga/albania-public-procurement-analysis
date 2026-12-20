# Faza III — Faqet 3, 4 dhe 6 të dashboard-it (Tringa)

Vazhdim i [`faza3_dashboard_setup.md`](faza3_dashboard_setup.md) (baza dhe faqet
1, 2, 5, Semine). Skedari `Faza3_v1_Semine.pbix` u ruajt si
**`Faza3_v2_Tringa.pbix`** (versioni final). Emrat e tabelave, masave dhe
faqeve ekzistuese nuk u ndryshuan; u shtuan një kolonë në burim, disa kolona
të llogaritura, masa dhe tri faqe.

Numrat e kontrollit: `python -m src.dashboard.page_checks` →
`reports/dashboard/faza3_faqja{3,4,6}_*.csv`.

## 1. Query `procedurat` (Power Query)

`procedurat` lexon `data/processed/faza3_procedurat.csv` (krijuar nga
`python -m src.dashboard.prepare`: 37 kolona + `ka_gabim`). Pas shtimit të
`afersia_me_zgjedhjet` (faqja 4), skedari ka 38 kolona, kështu që query-ja u
rishkrua (Advanced Editor):

```m
let
    Source = Csv.Document(
        File.Contents("<repo>\data\processed\faza3_procedurat.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {
        {"Numri_i_references", type text}, {"Autoriteti_kontraktues", type text},
        {"year", Int64.Type}, {"muaji_publikimit", Int64.Type}, {"tremujori_publikimit", Int64.Type},
        {"Data_e_publikimit_corrected", type text}, {"periudha_covid", type text},
        {"periudhe_parazgjedhore", Int64.Type}, {"afersia_me_zgjedhjet", type text},
        {"ditet_nga_zgjedhjet", type number},
        {"Lloji_i_procedures", type text}, {"Tipi_i_kontrates", type text}, {"Anulluar", type logical},
        {"kohezgjatja_e_tenderit", type number}, {"ditet_publikim_hapje", type number},
        {"Fondi_limit", type number}, {"Fondi_limit_log", type number},
        {"Vlera_e_fituesit", type number}, {"Vlera_e_fituesit_log", type number},
        {"Fituesi", type text}, {"NIPT_i_fituesit", type text},
        {"primary_cpv_division", type text}, {"primary_cpv_division_name", type text},
        {"cpv_count", type number},
        {"Numri_i_ofertave_te_dorezuara", type number}, {"Numri_i_ofertave_te_kualifikuara", type number},
        {"qualified_offer_share", type number}, {"single_bidder", type logical},
        {"PC1", type number}, {"PC2", type number}, {"mahalanobis_d2", type number},
        {"outlier_status_fondi_limit", type text}, {"outlier_status_vlera_fituese", type text},
        {"statusi_kontrate_vs_vlere", type text}, {"outlier_status_fituesi", type text},
        {"outlier_status_konsistenca", type text}, {"outlier_status_multivariant", type text},
        {"ka_gabim", type logical}
    }, "en-US")
in
    #"Changed Type"
```

Pse kështu:

- **Pa `Columns=…`.** Me numër të fiksuar kolonash, kolona e fundit
  (`ka_gabim`) mbetej jashtë kur skedari fitoi një kolonë.
- **Tipet sipas emrit.** Nuk varen nga pozicioni i kolonës.
- **`"en-US"`.** Numrat me pikë dhjetore lexohen saktë edhe në Windows me
  gjuhë tjetër.
- **`Data_e_publikimit_corrected` si tekst.** Si `date`, jepte gabim në çdo
  rresht, sepse vlera ka edhe orën. Nuk përdoret në asnjë vizual: koha lexohet
  nga `year`, `muaji_publikimit` dhe `tremujori_publikimit`.

Kontroll pas ngarkimit: 277,764 rreshta pa gabime; me slicer-in "Përjashto
gabimet" 266,962 (= 277,764 − 10,802).

Te Options → CURRENT FILE → Data Load u çaktivizuan "Autodetect new
relationships" dhe "Auto date/time": tabelat nuk kanë lidhje mes tyre, dhe
hapi i zbulimit të lidhjeve e ngecte ngarkimin.

## 2. Kolonat e llogaritura (te `procedurat`)

Power BI nuk lejon "Sort by column" sipas një kolone që është llogaritur nga
vetë kolona e renditur (circular dependency). Prandaj grupet kohore marrin
një numër para emrit dhe renditen vetë, alfabetikisht:

```dax
Muaji = SWITCH(procedurat[muaji_publikimit], 1,"Jan",2,"Shk",3,"Mar",4,"Pri",5,"Maj",6,"Qer",7,"Kor",8,"Gus",9,"Sht",10,"Tet",11,"Nën",12,"Dhj")
-- Sort by column: muaji_publikimit (kolonë burimi, pa varësi rrethore)

Periudha COVID = SWITCH(procedurat[periudha_covid], "Para COVID","1. Para COVID", "Gjatë COVID","2. Gjatë COVID", "Pas COVID","3. Pas COVID")

Afersia me zgjedhjet = SWITCH(procedurat[afersia_me_zgjedhjet], "Mbi 4 muaj para","1. Mbi 4 muaj para", "Periudha parazgjedhore (4 muaj)","2. 4 muaj para zgjedhjeve", "Deri 4 muaj pas","3. Deri 4 muaj pas", "Mbi 4 muaj pas","4. Mbi 4 muaj pas")

Klasa e fondit = VAR f = procedurat[Fondi_limit] RETURN SWITCH(TRUE(), ISBLANK(f) || f <= 0, BLANK(), f < 100000, "1. < 100 mijë", f < 1000000, "2. 100 mijë – 1 mln", f < 10000000, "3. 1 – 10 mln", f < 100000000, "4. 10 – 100 mln", f < 1000000000, "5. 100 mln – 1 mld", "6. ≥ 1 mld")
```

`Klasa e fondit` zëvendëson histogramin, që Power BI nuk e ka. Klasat janë
sipas fuqive të 10-shit, si `faza3_faqja3_histogram.csv`, sepse shumat
shtrihen nga 1 lekë deri në 10¹⁰.

Në vizuale, renditja vendoset me **… → Sort axis → (kolona) → Sort ascending**.

## 3. Masat e reja

```dax
Mediana e vleres fituese = MEDIAN(procedurat[Vlera_e_fituesit])
```

Emri i një mase nuk mund të përmbajë `=`, prandaj emra si
`Institucione me >= 100 procedura` nuk pranohen.

## 4. Faqja 3 — Shumat dhe përqendrimi

| Vizuali | Fushat | Titulli | Kontroll |
|---|---|---|---|
| 2 kartela | `Mediana e fondit`, `Mediana e vleres fituese` | — | 390,000 / 234,900 (të gjitha); 395,000 pa gabime |
| Clustered column | X `Klasa e fondit` (filtër: pa Blank), Y `Nr procedurave` | 73% e tenderëve kanë fond 100 mijë – 10 mln lekë | `faza3_faqja3_histogram.csv` |
| Clustered bar | `hhi_cpv`: Y `primary_cpv_division_name`, X `hhi` | Vetëm shërbimet financiare kalojnë pragun 1.000 (HHI 1,159) | `concentration_by_cpv.csv` |

`hhi_cpv` vjen nga Faza II, ndaj nuk filtrohet nga slicer-at.

## 5. Faqja 4 — Koha: COVID dhe zgjedhjet

| Vizuali | Fushat | Titulli | Kontroll |
|---|---|---|---|
| Clustered column | X `Periudha COVID`, Y `Mediana e fondit` | Mediana e fondit rritet: ~300 mijë para COVID → 500 mijë pas | `faza3_faqja4_covid.csv`: 297,000 / 400,000 / 500,000 (pa gabime 291,666 / 400,000 / 500,000) |
| Clustered column | X `Afersia me zgjedhjet`, Y `Mediana e fondit` | Para zgjedhjeve fondi tipik është më i lartë (lidhje, jo provë shkaku) | `faza3_faqja4_zgjedhjet.csv`: 441,859 kundrejt 372,000–375,000 (pa gabime 458,434 kundrejt 369,600–388,300) |

Medianat e Fazës II (`amounts_time_by_*.csv`: 449,183 para zgjedhjeve)
përjashtojnë një grup pak më ndryshe gabimesh (`src/exploration/amounts_time.py`),
ndaj diferenca me Power BI është e pritur.

## 6. Faqja 6 — Institucionet dhe muajt

| Vizuali | Fushat | Titulli | Kontroll |
|---|---|---|---|
| Clustered bar | Y `Autoriteti_kontraktues`, X `Nr procedurave`; filtër Top N 15 sipas `Nr procedurave` | QSU Nënë Tereza ka më shumë procedura (4,415) | `faza3_faqja6_top_procedura.csv` |
| Clustered column | X `Muaji` (Sort ascending), Y `Nr procedurave` | Tetori ka më shumë procedura, janari më pak | `faza3_faqja6_muajt.csv`: Tet 28,306, Jan 11,196 |

## 7. Renditja, hiperlidhjet dhe ruajtja

- **Faqet:** 1 Pasqyra, 2 Konkurrenca dhe Anulimet, 3 Shumat dhe përqendrimi,
  4 Koha: COVID dhe zgjedhjet, 5 Shumë dimensionale, 6 Institucionet dhe
  muajt, dhe në fund faqja e drill-through "Detaje: lloji i procedurës".
- **Hiperlidhjet:** te faqja 1, text box "Burimet: APP · KQZ · CPV · GitHub"
  me 4 lidhjet e [`faza3_vizualizimi.md`](faza3_vizualizimi.md#hiperlidhjet).
- **Screenshot-et:** `reports/figures/faza3/faqja_1.png` … `faqja_6.png`.
