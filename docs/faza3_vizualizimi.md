# Faza III — Vizualizimi

Dashboard interaktiv në **Power BI Desktop** (`Faza3_v2_Tringa.pbix`, 6 faqe)
dhe figura statike në Python (`reports/figures/faza3/`), mbi dataset-in
përfundimtar të fazave I dhe II (`prokurimi_final.csv`: 277,764 procedura,
2016–2025).

Grupi 13: Semine Muharremi, Tringa Baftiu.

| Dorëzimi | Ku |
|---|---|
| Dashboard-i (`.pbix`) | Google Classroom (skedari është i madh, nuk ruhet në Git) |
| Prezantimi (`.pptx`) | Google Classroom |
| Kodi i tri fazave | ky repository |

## Si krijohet

```bash
python -m src.final.final_dataset        # Faza I + II: data/processed/prokurimi_final.csv
python -m src.dashboard.prepare          # tabela procedurat + ka_gabim + pca_mostra
python -m src.dashboard.page_checks      # numrat e kontrollit për faqet 3, 4, 6
python -m src.dashboard.static_figures   # figurat statike PNG
```

Hapat në Power BI (Power Query, DAX, tema, vizualet):

- [`faza3_dashboard_setup.md`](faza3_dashboard_setup.md) — baza e modelit dhe faqet 1, 2, 5 (Semine);
- [`faza3_faqet_3_4_6.md`](faza3_faqet_3_4_6.md) — faqet 3, 4, 6, renditja dhe ruajtja (Tringa).

## Të dhënat në model

| Tabela | Burimi | Rreshta | Përdoret te |
|---|---|---|---|
| `procedurat` | `data/processed/faza3_procedurat.csv` (`src.dashboard.prepare`), 37 kolona + `ka_gabim` | 277,764 | të gjitha faqet |
| `pca_mostra` | `procedurat`, çdo i 10-ti rresht me `PC1` | 20,184 | faqja 5 |
| `korrelacioni` | `reports/exploration/correlation_pearson_9_features.csv` (unpivot) | 81 | faqja 5 |
| `hhi_vjetor` | `reports/exploration/concentration_by_year.csv` | 10 | faqja 3 |
| `hhi_cpv` | `reports/exploration/concentration_by_cpv.csv` | 15 | faqja 3 |
| `top_fituesit` | `reports/exploration/concentration_top_winners.csv` | 20 | faqja 3 |
| `Masat` | tabelë bosh vetëm për masat DAX | — | — |

**Hapat e Power Query për `procedurat`:**

1. Leximi i CSV-së (UTF-8).
2. Rreshti i parë bëhet titull.
3. Mbahen 37 kolonat e [`src/dashboard/columns.py`](../src/dashboard/columns.py) (zgjedhja bëhet në Python nga `prepare`).
4. Vendosen tipet (numra, data, logjike).
5. Shtohet kolona `ka_gabim` = TRUE nëse një nga 5 statuset e përjashtuesve të Fazës II është "gabim" (10,802 rreshta, 3.9%).

**Rregulli i gabimeve:** gabimet nuk fshihen. Slicer-i "Përjashto gabimet"
(`ka_gabim`) i heq nga llogaritjet kur duhet. E kuqja përdoret **vetëm** për
gabimet.

## Faqet e dashboard-it

| # | Faqja | Pyetja që i përgjigjet | Vizualet kryesore |
|---|---|---|---|
| 1 | Pasqyra | Sa procedura, sa vlerë, si ndryshojnë ndër vite? | kartela, linjë sipas vitit, kolona sipas tipit të kontratës |
| 2 | Konkurrenca dhe anulimet | Ku ka pak konkurrencë dhe shumë anulime? | % një ofertues sipas llojit të procedurës, ofertat ndër vite, matricë anulimesh |
| 3 | Shumat dhe përqendrimi | Sa janë shumat tipike dhe kush i fiton? | mediana e fondit dhe e vlerës fituese, klasat e fondit, HHI sipas CPV |
| 4 | Koha: COVID dhe zgjedhjet | A ndryshojnë shumat rreth COVID dhe zgjedhjeve? | mediana e fondit sipas periudhës COVID dhe sipas 4 grupeve zgjedhore |
| 5 | Shumë dimensionale | Si duken gabimet në shumë dimensione? | scatter PCA, matricë korrelacioni, fond kundrejt vlerës (me/pa gabime) |
| 6 | Institucionet dhe muajt | Cilat institucione dhe cilët muaj dallohen? | 15 institucionet me më shumë procedura, procedurat sipas muajve |

Llojet e vizualizimit sipas tipit të të dhënave:

- **Kategorike:** bar dhe kolonë.
- **Numerike:** klasat e fondit, scatter.
- **Kohore:** linjë sipas vitit, kolona sipas muajve dhe periudhave.
- **Shumëdimensionale:** PCA, matricë korrelacioni.

**Interaktiviteti:**

- Slicer-a të sinkronizuar në të gjitha faqet (viti, lloji i procedurës, tipi i kontratës, gabimet).
- Cross-filter mes vizualeve.
- Tooltip.
- Drill-through sipas llojit të procedurës.
- Slicer-i "Përjashto gabimet" kalon çdo faqe mes pamjes me dhe pa gabimet.
- Bookmark-e "Me gabimet" / "Pa gabimet" te faqja 5, me dy butona për të kaluar mes tyre.

<!-- Screenshot-et e faqeve: shto pasi të eksportohen nga Power BI -->
| Faqja 1 | Faqja 2 | Faqja 3 |
|---|---|---|
| ![](../reports/figures/faza3/faqja_1.png) | ![](../reports/figures/faza3/faqja_2.png) | ![](../reports/figures/faza3/faqja_3.png) |
| **Faqja 4** | **Faqja 5** | **Faqja 6** |
| ![](../reports/figures/faza3/faqja_4.png) | ![](../reports/figures/faza3/faqja_5.png) | ![](../reports/figures/faza3/faqja_6.png) |

## Figurat statike

Krijohen me `python -m src.dashboard.static_figures`
([`src/dashboard/static_figures.py`](../src/dashboard/static_figures.py)).
Figurat 3, 5 dhe 6 vijnë nga raportet e Fazës II; figurat 1, 2 dhe 4 kërkojnë
`prokurimi_final.csv`.

| Figura | Gjetja |
|---|---|
| ![](../reports/figures/faza3/fig1_shperndarja_log.png) | Shumat janë shumë të anuara djathtas; në shkallë log del forma e tyre |
| ![](../reports/figures/faza3/fig2_fondi_vs_vlera.png) | Gabimet e shkallës: fonde të shënuara në mijëra lekë (× 1.000) dhe vlera fituese prej 1–100 lekë |
| ![](../reports/figures/faza3/fig3_korrelacioni.png) | Fond–vlerë: Pearson 0.72, Spearman 0.90 — gabimet ulin vetëm Pearson-in |
| ![](../reports/figures/faza3/fig4_pca.png) | Gabimet grumbullohen te PC1 negativ; rastet e rralla dhe të pasigurta te PC1 pozitiv |
| ![](../reports/figures/faza3/fig5_konkurrenca_vjetore.png) | Më shumë oferta dhe më pak anulime: 33.4% → 21.9% |
| ![](../reports/figures/faza3/fig6_hhi_cpv.png) | Vetëm shërbimet financiare kalojnë pragun 1.000 të HHI-së |

**Ngjyrat:**

- Blu `#257de0`: të dhënat.
- Gri: konteksti.
- E kuqe `#ec4647`: vetëm gabimet.
- Portokalli dhe gjelbër uji: statuset "e pasigurt" dhe "e vërtetë por e rrallë".

Asnjë grafik nuk ka bosht të dytë. Dy masa me shkallë të ndryshme vizatohen
në panele të veçanta.

## Hiperlidhjet

| Burimi | Lidhja | Përse |
|---|---|---|
| Agjencia e Prokurimit Publik (APP) | <https://www.app.gov.al/eksportimi-i-procedurave-te-publikuara/> | të dhënat e procedurave |
| Komisioni Qendror i Zgjedhjeve (KQZ) | <https://kqz.gov.al/rezultate-zgjedhore> | datat e zgjedhjeve |
| Fjalori CPV 2008 (TED / SIMAP) | <https://ted.europa.eu/en/simap/cpv> | emrat e ndarjeve CPV |
| Repository i projektit (GitHub) | <https://github.com/Triinga/albania-public-procurement-analysis> | kodi i tri fazave |

Këto 4 lidhje vendosen edhe në faqen 1 të dashboard-it dhe në slide-in e fundit
të PPT-së.

## Përfundimet (për PPT)

1. **Gabimet e shkallës janë pak, por ndikojnë shumë.** 10,802 procedura
   (3.9%) kanë të paktën një status "gabim", dhe prej tyre 5,985 janë gabime
   shkalle. Ato e çojnë mesataren e vlerës fituese nga 4.6 mln në 163 mln dhe
   korrelacionin Pearson në 0.72 (Spearman 0.90). Prandaj dashboard-i ka
   slicer-in "Përjashto gabimet" dhe përdor medianën, jo mesataren.
2. **Konkurrenca përmirësohet ngadalë.** Anulimet bien nga 33.4% (2016) në
   21.9% (2025) dhe ofertat mesatare rriten nga 7.2 në 10.4. Pjesa e tenderëve
   me një ofertues mbetet rreth 12–16% çdo vit.
3. **Tregu në tërësi nuk është i përqendruar.** HHI është 78, kurse 10
   fituesit më të mëdhenj marrin 20.1% të vlerës dhe 10.9% të kontratave (nga
   6,567 fitues). Përjashtim bëjnë shërbimet financiare (HHI 1,159,
   mesatarisht të përqendruara).
4. **Shumat rriten pas COVID.** Mediana e fondit kalon nga 291,666 lekë para
   COVID në 400,000 gjatë tij dhe 500,000 pas tij, ndërsa anulimet bien nga 30%
   në 23%.
5. **Para zgjedhjeve fondi tipik është më i lartë.** Në 4 muajt para zgjedhjeve
   mediana e fondit është 458,434 lekë pa gabimet (449,183 në raportin e Fazës
   II), kundrejt 369,600–388,300 në periudhat e tjera. Kjo është **lidhje, jo provë shkaku**.
6. **Institucionet dhe muajt dallohen shumë.**
   - Shëndetësia ka shumë tenderë me një ofertues: QSU "Nënë Tereza" 39.1%
     (4,415 procedura), Ministria e Shëndetësisë 41.1%, kundrejt Bashkisë së
     Tiranës me 10.2%.
   - Tetori ka më shumë procedura (28,306) dhe janari më pak (11,196).
   - Punimet e ndërtimit marrin 41% të vlerës fituese, dhe Autoriteti Rrugor
     Shqiptar është institucioni me vlerën më të madhe (140 mld lekë).

Numrat e pikave 4–6 janë kontrolluar me `reports/dashboard/faza3_faqja*.csv`
(`page_checks` mbi të dhënat reale).
