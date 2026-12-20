# Albania Public Procurement Analysis

Analizë e prokurimit publik në Shqipëri për vitet **2016–2025** (277,764 procedura), e integruar me zgjedhjet kombëtare dhe periudhën COVID-19.

Projekt grupor (Grupi 13) për lëndën **Përgatitja dhe vizualizimi i të dhënave**. Projekti ka 3 faza:

| Faza | Përmbajtja | Statusi |
|---|---|---|
| **I — Përgatitja e të dhënave** | Mbledhja, tipet, kualiteti, integrimi, agregimi, mostrimi, pastrimi, vlerat e zbrazëta, krijimi i vetive, diskretizimi, binarizimi, transformimi, zgjedhja e vetive, PCA | ✅ E kompletuar |
| **II — Detektimi i përjashtuesve dhe eksplorimi** | Detektim univariant (IQR, z-score i fortë/MAD) dhe multivariant (distanca Mahalanobis); ndarja e gabimeve reale nga vlerat e vërteta por të rralla; statistika përmbledhëse, korrelacione, krahasime sipas grupeve, tabela kryqëzimi, përqendrimi i tregut | ✅ E kompletuar |
| **III — Vizualizimi** | Dashboard interaktiv në Power BI dhe figura statike në Python; baza e të dhënave, masat dhe faqet 1, 2, 5 (Semine); faqet 3, 4, 6, figurat statike dhe dorëzimi përfundimtar (Tringa) — [`docs/faza3_vizualizimi.md`](docs/faza3_vizualizimi.md) | ✅ E kompletuar |

## Përmbajtja

1. [Gjetjet kryesore](#gjetjet-kryesore)
2. [Rezultatet](#rezultatet)
3. [Mbledhja e të dhënave](#mbledhja-e-të-dhënave)
4. [Struktura e repository-t](#struktura-e-repository-t)
5. [Si ekzekutohet](#si-ekzekutohet)
6. [Faza III — Vizualizimi](#faza-iii--vizualizimi)

## Gjetjet kryesore

- **7,170 procedura (2.58%)** kishin datë hapjeje para datës së publikimit — logjikisht e pamundur; u gjet se publikimi ishte regjistruar me vonesë dhe u korrigjua ([`docs/time_integration.md`](docs/time_integration.md)).
- **27,708 tenderë** janë të shënuar të anuluar, por kanë fitues — jo domosdoshmërisht gabim (93% janë procedura me vlerë të vogël, ku anulimi mund të vijë pas shpalljes); secili u klasifikua në një status analitik të qartë, pa fshirë apo ndryshuar asnjë vlerë origjinale ([`docs/final_dataset.md`](docs/final_dataset.md)).
- **5,985 gabime shkalle** te shumat (vlera fituese ≥ ×100 ose ≤ ×1/100 e fondit), të dy llojeve: fonde të shënuara në mijëra lekë (kulmi te saktësisht ×1,000 në `value_fund_ratio.csv`) dhe vlera fituese të pakuptimta rreth 1–100 lekë. Grafiku fond–vlerë tregon cila shumë është e gabuar, ndërsa kontrolli i pavarur me KNN (6.2× më shumë përputhje se rastësia) e konfirmon se nuk janë shuma reale ([`docs/outliers.md`](docs/outliers.md)).
- Korrelacioni mes fondit të parashikuar dhe vlerës fituese, mbi **të gjitha** procedurat pa hequr asgjë, del **0.904 (Spearman)** — lidhje e fortë dhe e vërtetuar, ndryshe nga Pearson (0.718), që e nënvlerëson sepse ndikohet shumë nga ~6,000 rastet me gabim shkalle ([`docs/exploration.md`](docs/exploration.md)).
- `kursimi_pct` (përqindja e kursimit) shkonte deri në **-8.75 miliardë%** — jo nga mbishpenzime të mëdha reale, por nga një `Fondi_limit` thuajse zero (p.sh. 7 lekë) që e bënte përqindjen artificialisht gjigante; u identifikua, u shënua me flag dhe u transformua veçmas ([`docs/outliers.md`](docs/outliers.md)).

## Rezultatet

| Çfarë | Përshkrimi |
|---|---|
| **Dataset-i final** — [`prokurimi_final.csv`](docs/final_dataset.md) | 277,764 procedura × **108 kolona**: 84 nga Faza I (tipet, pastrimi, vetitë, transformimi, PCA) + 24 flag-e nga Faza II (detektimi i përjashtuesve). |
| **Detektimi i përjashtuesve** — [`docs/outliers.md`](docs/outliers.md) | Metoda, pragjet dhe arsyetimi pas çdo vendimi (çka është "gabim" dhe çka është "e vërtetë por e rrallë"). |
| **Eksplorimi** — [`docs/exploration.md`](docs/exploration.md) | Statistika përmbledhëse, korrelacione, krahasime COVID/zgjedhje, përqendrimi i tregut, interpretimi i PCA-së. |
| **Hapat e Fazës I** — [`notebooks/01_parapercesimi.ipynb`](notebooks/01_parapercesimi.ipynb) | Çdo hap i përgatitjes së të dhënave, me shpjegime dhe rezultate. |
| **Hapat e Fazës II** — [`notebooks/02_perjashtuesit_eksplorimi.ipynb`](notebooks/02_perjashtuesit_eksplorimi.ipynb) | Detektimi, mënjanimi i zbulimeve jo të sakta dhe eksplorimi, me shpjegime dhe rezultate. |
| **Dashboard-i (Faza III)** — [`docs/faza3_dashboard_setup.md`](docs/faza3_dashboard_setup.md) | Baza e `.pbix`-it dhe faqet 1, 2, 5 (Pasqyra, Konkurrenca dhe anulimet, Shumë dimensionale); kodi Power Query/DAX, hapat dhe numrat e kontrollit. Screenshot-et: [`reports/dashboard/screenshots/`](reports/dashboard/screenshots/). |

Dokumentimi i detajuar i secilës pjesë të Fazës I: [`docs/values_winners.md`](docs/values_winners.md) (vlerat dhe fituesit), [`docs/time_integration.md`](docs/time_integration.md) (koha dhe integrimi), [`docs/procedure_competition.md`](docs/procedure_competition.md) (procedura dhe konkurrenca).

## Mbledhja e të dhënave

### Burimi kryesor: Agjencia e Prokurimit Publik (APP)

| | |
|---|---|
| **Burimi** | Agjencia e Prokurimit Publik e Shqipërisë (APP) |
| **Faqja** | [Eksportimi i procedurave të publikuara](https://www.app.gov.al/eksportimi-i-procedurave-te-publikuara/) |
| **Çfarë u shkarkua** | Një skedar CSV për çdo vit, 2016–2025 (10 skedarë), me 21 kolona për procedurë |
| **Data e eksportit** | 19.10.2026 (shihet në emrin e skedarit: `Gjeneruar_me_19102026`) |
| **Madhësia** | 277,764 procedura, ~85 MB |
| **Kopja e grupit** | [Google Drive](https://drive.google.com/drive/folders/13KJ_SU6EgI5bSg2fhqaC3aZEcLcJkuGo?usp=drive_link) (dosja `data_raw`) |
| **Emri i skedarëve** | `Procedurat_e_prokurimit_-_viti_<VITI>_-_Gjeneruar_me_19102026.csv` |

- **Objekti** i të dhënave është një procedurë prokurimi (tender): çdo rresht është një procedurë.
- **Viti 2026 përjashtohet**, sepse në datën e eksportit nuk ishte i plotë.
- Të 10 skedarët bashkohen në një tabelë dhe secilit rresht i shtohet kolona `year` (viti i skedarit); kolonat lexohen si tekst që të ruhet formati origjinal ([`src/common/data_loading.py`](src/common/data_loading.py)).
- Nëse për një vit ka disa eksporte, p.sh. `... (1).csv` nga një shkarkim i dyfishtë, kopjet anashkalohen.

### Burimet shtesë për integrim

| Burimi | Përdorimi | Ku |
|---|---|---|
| [Komisioni Qendror i Zgjedhjeve (KQZ)](https://kqz.gov.al/rezultate-zgjedhore) | Datat e zgjedhjeve kombëtare 2015–2025, për vetitë zgjedhore dhe periudhën parazgjedhore | [`src/time_integration/elections.py`](src/time_integration/elections.py) |
| [Fjalori i përbashkët i prokurimit (CPV 2008)](https://ted.europa.eu/en/simap/cpv), [Rregullorja (EC) Nr. 213/2008](https://eur-lex.europa.eu/eli/reg/2008/213/oj) | Emrat e 45 ndarjeve CPV (2 shifrat e para të kodit) | [`data/reference/cpv_divisions.csv`](data/reference/cpv_divisions.csv) |

## Struktura e repository-t

```
├── data/
│   ├── raw/          # 10 CSV-të e APP-së (jo në git, ndahen në Google Drive)
│   ├── processed/    # dataset-et e gjeneruara nga skriptet (jo në git)
│   └── reference/    # tabelat ndihmëse (ndarjet CPV)
├── docs/             # dokumentimi i secilës pjesë, i dataset-it final, i detektimit, i eksplorimit dhe i Fazës III
├── notebooks/        # 01: hapat e Fazës I · 02: detektimi, mënjanimi dhe eksplorimi i Fazës II
├── reports/          # tabelat e rezultateve (CSV), një folder për secilën pjesë/hap; dashboard/ për Fazën III
└── src/
    ├── common/                 # funksione të përbashkëta (leximi, kualiteti, transformimi, PCA, detektimi)
    ├── values_winners/          # Faza I: vlerat dhe fituesit (+ transformimi, agregimi, PCA)
    ├── time_integration/        # Faza I: koha dhe integrimi (+ dataset-i i integruar, mostrimi)
    ├── procedure_competition/   # Faza I: procedura dhe konkurrenca (+ CPV, encoding, zgjedhja e vetive)
    ├── final/                   # Faza I + II: dataset-i përfundimtar (bashkon gjithçka)
    ├── outliers/                # Faza II: detektimi i përjashtuesve
    ├── exploration/             # Faza II: eksplorimi
    └── dashboard/               # Faza III: përgatitja e të dhënave (procedurat, ka_gabim, pca_mostra), numrat e kontrollit, figurat statike
```

Të dhënat raw dhe dataset-et e gjeneruara nuk ruhen në git, sepse janë të mëdha dhe rikrijohen nga kodi. Në git ruhen vetëm kodi, dokumentimi dhe raportet.

## Si ekzekutohet

**1. Instalimi** (Python 3.11+):

```bash
pip install -r requirements.txt
```

**2. Të dhënat:** shkarkoni 10 skedarët CSV nga [Google Drive i grupit](https://drive.google.com/drive/folders/13KJ_SU6EgI5bSg2fhqaC3aZEcLcJkuGo?usp=drive_link) (dosja `data_raw`) ose nga faqja e APP-së, dhe vendosini në `data/raw/` pa ua ndryshuar emrat. Dataset-i i integruar i gatshëm (`prokurimi_integruar.csv`) gjendet në të njëjtin Drive, te dosja `data_processed`.

**3. Dataset-i përfundimtar.** Mjafton **një komandë**, nga rrënja e repository-t:

```bash
python -m src.final.final_dataset
```

Skripti i bën vetë të gjithë hapat — pastrimin, vlerat e zbrazëta, vetitë, integrimin e zgjedhjeve dhe CPV, transformimin, PCA-në, **dhe detektimin e përjashtuesve të Fazës II** — ndaj nuk duhet ekzekutuar asnjë skript tjetër më parë. Krijon `data/processed/prokurimi_final.csv` (277,764 rreshta × **108 kolona**: 84 nga Faza I + 24 flag-e nga Faza II, ~220 MB). Përshkrimi i kolonave: [`reports/final/final_columns.csv`](reports/final/final_columns.csv).

Nëse duhet vetëm dataset-i i integruar i Fazës I, pa transformimin dhe PCA-në (64 kolona, ~155 MB): `python -m src.time_integration.integrated_dataset`.

**4. Notebook-et** (opsionale, për të parë hapat dhe rezultatet):

```bash
jupyter notebook notebooks/01_parapercesimi.ipynb        # Faza I
jupyter notebook notebooks/02_perjashtuesit_eksplorimi.ipynb  # Faza II
```

**5. Hapat e veçantë** (opsionale: për të rigjeneruar raportet e secilës pjesë apo hapi). Çdo skript pranon si argument opsional dosjen me CSV-të (parazgjedhja: `data/raw/`):

```bash
# Faza I — Vlerat dhe fituesit
python -m src.values_winners.data_types
python -m src.values_winners.quality
python -m src.values_winners.cleaning
python -m src.values_winners.missing_values
python -m src.values_winners.features
python -m src.values_winners.transformation
python -m src.values_winners.aggregation
python -m src.values_winners.pca

# Faza I — Koha dhe integrimi
python -m src.time_integration.data_types
python -m src.time_integration.quality
python -m src.time_integration.cleaning
python -m src.time_integration.missing_values
python -m src.time_integration.features
python -m src.time_integration.sampling
python -m src.time_integration.integrated_dataset

# Faza I — Procedura dhe konkurrenca (dosja dhe intervali i viteve)
python -m src.procedure_competition.prepare data/raw 2016 2025

# Faza I — Dataset-i final (bashkon të tria pjesët + flag-et e Fazës II)
python -m src.final.final_dataset

# Faza II — Detektimi i përjashtuesve
python -m src.outliers.amounts_time            # shumat dhe koha
python -m src.outliers.competition_winners     # konkurrenca, procedura dhe fituesit

# Faza II — Eksplorimi (kërkon raportet e detektimit më sipër)
python -m src.exploration.amounts_time
python -m src.exploration.competition_winners

# Faza III — Dashboard-i (Power BI) dhe figurat statike (docs/faza3_vizualizimi.md)
python -m src.dashboard.prepare
python -m src.dashboard.page_checks
python -m src.dashboard.static_figures
```

Raportet ruhen te `reports/<pjesa>/`. Dataset-et dhe flag-et e gjeneruara ruhen te `data/processed/`; për procedurat dhe konkurrencën, te `reports/procedure_competition/<intervali>/` (edhe këto jashtë git-it).

## Faza III — Vizualizimi

Dashboard interaktiv në **Power BI Desktop** (6 faqe), mbi `prokurimi_final.csv`. Ndarja e punës: Semine ndërton bazën dhe faqet 1, 2, 5; Tringa vazhdon me faqet 3, 4, 6 dhe dorëzimin përfundimtar. Detajet, kodi Power Query/DAX dhe numrat e kontrollit: [`docs/faza3_dashboard_setup.md`](docs/faza3_dashboard_setup.md).

**E kompletuar (Semine):**

- **Baza e `.pbix`-it**: tabela `procedurat` (36 kolona nga 108, sipas planit të punës, + flag-u i ri `ka_gabim`), mostra `pca_mostra` (~20,000 nga 201,837 rreshta me PCA, për faqen 5), katër tabelat e vogla nga Faza II (`korrelacioni`, `hhi_vjetor`, `hhi_cpv`, `top_fituesit`), tabela `Masat` me 7 DAX measures, dhe tema (ngjyra kryesore + e kuqe vetëm për gabimet)
- **Faqja 1 — Pasqyra**: kartela përmbledhëse, numri i procedurave sipas vitit, sipas tipit të kontratës, 4 slicer
- **Faqja 2 — Konkurrenca dhe anulimet**: % me një ofertues sipas llojit të procedurës, ofertat kundrejt ofertave të kualifikuara sipas vitit, matricë anulimesh lloj×vit, tooltip
- **Faqja 5 — Shumë dimensionale**: scatter PC1/PC2 sipas statusit Mahalanobis, matrica e korrelacionit (9 veti), scatter fond kundrejt vlerës fituese në log (sipas `ka_gabim`)
- Screenshot-et e të treve faqeve: [`reports/dashboard/screenshots/`](reports/dashboard/screenshots/)
- Skripti [`src/dashboard/prepare.py`](src/dashboard/prepare.py) (`python -m src.dashboard.prepare`) riprodhon dhe verifikon numrat e `procedurat`/`ka_gabim`/`pca_mostra` jashtë Power BI-së; raporti: [`reports/dashboard/faza3_prep_summary.csv`](reports/dashboard/faza3_prep_summary.csv)

Një mospërputhje mes planit dhe dataset-it u gjet dhe u zgjidh gjatë kësaj pune (`outlier_status_vlera_kontrate` i planit nuk ekziston si i tillë; zëvendësohet me `statusi_kontrate_vs_vlere`, pa ndikuar numrin e `ka_gabim` — shpjeguar te `docs/faza3_dashboard_setup.md`, seksioni 0).

**E kompletuar (Tringa):**

- **Faqja 3 — Shumat dhe përqendrimi**, **Faqja 4 — Koha: COVID dhe zgjedhjet**, **Faqja 6 — Institucionet dhe muajt**; renditja përfundimtare e faqeve dhe hyperlink-et (APP, KQZ, CPV, GitHub)
- Numrat e kontrollit ([`src/dashboard/page_checks.py`](src/dashboard/page_checks.py)) dhe figurat statike ([`src/dashboard/static_figures.py`](src/dashboard/static_figures.py), [`reports/figures/faza3/`](reports/figures/faza3/))
- Dokumentimi: [`docs/faza3_faqet_3_4_6.md`](docs/faza3_faqet_3_4_6.md) dhe README-ja e fazës [`docs/faza3_vizualizimi.md`](docs/faza3_vizualizimi.md); screenshot-et përfundimtare të faqeve: `reports/figures/faza3/faqja_1..6.png`

Skedari `.pbix` nuk ruhet në git (shumë i madh) — dorëzohet në Google Classroom bashkë me prezantimin.
