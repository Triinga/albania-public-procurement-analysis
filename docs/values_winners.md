# Vlerat dhe fituesit

Kolonat: `Fondi_limit`, `Vlera_e_fituesit`, `Vlera_e_fituesit_ne_lidhjen_e_kontrates`, `Lidhja_e_kontrates_me_TVSH`, `Fituesi`, `NIPT_i_fituesit`

> Të dhënat: 10 skedarët vjetorë **2016–2025** (277,764 procedura). Kodi ekzekutohet nga rrënja e repo-s me `python -m <moduli> <dosja_me_csv>`.
>
> | Hapi | Kodi | Rezultatet |
> |---|---|---|
> | 1. Tipet e të dhënave | [`src/values_winners/data_types.py`](../src/values_winners/data_types.py) | [`data_types.csv`](../reports/values_winners/data_types.csv) |
> | 2. Kualiteti i të dhënave | [`src/values_winners/quality.py`](../src/values_winners/quality.py) | [`quality_checks.csv`](../reports/values_winners/quality_checks.csv), [`shared_references.csv`](../reports/values_winners/shared_references.csv), [`invalid_nipt.csv`](../reports/values_winners/invalid_nipt.csv), [`winner_inconsistencies.csv`](../reports/values_winners/winner_inconsistencies.csv), [`winner_names.csv`](../reports/values_winners/winner_names.csv) |
> | 3. Pastrimi | [`src/values_winners/cleaning.py`](../src/values_winners/cleaning.py) | [`cleaning_summary.csv`](../reports/values_winners/cleaning_summary.csv) |
> | 3.1 Kualiteti pas pastrimit | [`src/values_winners/quality_after.py`](../src/values_winners/quality_after.py) | [`quality_before_after.csv`](../reports/values_winners/quality_before_after.csv) |
> | 4. Vlerat e zbrazëta | [`src/values_winners/missing_values.py`](../src/values_winners/missing_values.py) | [`missing_summary.csv`](../reports/values_winners/missing_summary.csv), [`missing_by_year.csv`](../reports/values_winners/missing_by_year.csv), [`missing_winner_by_cancellation.csv`](../reports/values_winners/missing_winner_by_cancellation.csv), [`missing_fund_by_procedure_type.csv`](../reports/values_winners/missing_fund_by_procedure_type.csv), [`missing_value_vs_winner.csv`](../reports/values_winners/missing_value_vs_winner.csv), [`missing_strategies.csv`](../reports/values_winners/missing_strategies.csv) |
> | 5. Krijimi i vetive, diskretizimi, binarizimi | [`src/values_winners/features.py`](../src/values_winners/features.py) | [`features_summary.csv`](../reports/values_winners/features_summary.csv), [`discretization_fund.csv`](../reports/values_winners/discretization_fund.csv), [`fund_categories.csv`](../reports/values_winners/fund_categories.csv) |
> | 6. Transformimi | [`src/values_winners/transformation.py`](../src/values_winners/transformation.py) | [`transformation_summary.csv`](../reports/values_winners/transformation_summary.csv) |
> | 7. Agregimi | [`src/values_winners/aggregation.py`](../src/values_winners/aggregation.py) | [`aggregation_year.csv`](../reports/values_winners/aggregation_year.csv), [`aggregation_procedure_type.csv`](../reports/values_winners/aggregation_procedure_type.csv), [`aggregation_election_period.csv`](../reports/values_winners/aggregation_election_period.csv), [`aggregation_covid_period.csv`](../reports/values_winners/aggregation_covid_period.csv), [`aggregation_fund_category.csv`](../reports/values_winners/aggregation_fund_category.csv), [`aggregation_top_authorities.csv`](../reports/values_winners/aggregation_top_authorities.csv), [`aggregation_top_winners.csv`](../reports/values_winners/aggregation_top_winners.csv), [`aggregation_winner_concentration.csv`](../reports/values_winners/aggregation_winner_concentration.csv) |
> | 8. Reduktimi i dimensionit (PCA) | [`src/values_winners/pca.py`](../src/values_winners/pca.py) | [`pca_summary.csv`](../reports/values_winners/pca_summary.csv), [`pca_features.csv`](../reports/values_winners/pca_features.csv), [`pca_feature_correlation.csv`](../reports/values_winners/pca_feature_correlation.csv), [`pca_explained_variance.csv`](../reports/values_winners/pca_explained_variance.csv), [`pca_loadings.csv`](../reports/values_winners/pca_loadings.csv) |
>
> Të dhënat e pastruara ruhen te `data/processed/` (jashtë git-it).

## 1. Tipet e të dhënave

**Objekti** i të dhënave është një procedurë prokurimi (tender). Çdo rresht është një procedurë; kolonat e mëposhtme janë atributet e saj që lidhen me vlerat dhe fituesin.

| Atributi | Përshkrimi | Kategoria | Tipi | Diskret / i vazhdueshëm | Tipi në CSV | Vlera unike | Shembuj |
|---|---|---|---|---|---|---|---|
| `Fondi_limit` | Vlera maksimale e parashikuar për procedurën (lekë) | Numerik | Ratio | I vazhdueshëm | tekst | 102,064 | `741,600.00` |
| `Vlera_e_fituesit` | Vlera e ofertës fituese (lekë) | Numerik | Ratio | I vazhdueshëm | tekst | 70,706 | `390,000.00` |
| `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | Vlera e kontratës së lidhur (lekë) | Numerik | Ratio | I vazhdueshëm | tekst | 37,018 | `2,252,232.00` |
| `Lidhja_e_kontrates_me_TVSH` | A përfshin kontrata TVSH | Kategorik | Binar | Diskret | tekst | 2 | `Jo`, `Po` |
| `Fituesi` | Emri i operatorit ekonomik fitues | Kategorik | Nominal | Diskret | tekst | 8,269 | `ALTEC SHPK` |
| `NIPT_i_fituesit` | Numri unik i identifikimit të fituesit | Kategorik | Nominal (identifikues) | Diskret | tekst | 8,305 | `K57923807W` |

**Pse këto tipe:**
- Vlerat në lekë janë **ratio**: kanë zero absolute (0 lekë do të thotë mungesë vlere), prandaj raportet kanë kuptim (p.sh. një fond është dy herë më i madh se tjetri). Janë **të vazhdueshme**, sepse mund të marrin çdo vlerë, edhe me presje dhjetore.
- **TVSH** ka vetëm dy vlera (Po/Jo), pra është **binar**. Është **simetrik**, sepse të dyja vlerat kanë rëndësi njësoj.
- **Fituesi** dhe **NIPT** janë **nominale**: janë emra/kode pa renditje. NIPT-i është **identifikues**: çdo vlerë i përket një kompanie, prandaj nuk përdoret si veti në analizë, por për të lidhur dhe njësuar fituesit.

**Tipi në CSV nuk përputhet me tipin real:** të gjitha kolonat ruhen si **tekst**. Vlerat numerike shkruhen me presje si ndarës i mijësheve (`"741,600.00"`) dhe TVSH si `Po`/`Jo`. Konvertimi në tipin e saktë bëhet në hapin e pastrimit.

## 2. Kualiteti i të dhënave

Në Pjesën I problemet vetëm **identifikohen dhe dokumentohen**. Asnjë rresht nuk ndryshohet ose fshihet këtu: pastrimi bëhet në hapin e pastrimit, ndërsa vlerat e pamundura dhe përjashtuesit trajtohen në Pjesën II. Kontrollet ndahen sipas dimensioneve të kualitetit nga leksioni (duplikatet, kompletësia, interpretueshmëria/formati, saktësia, konsistenca).

Për kontrollin e duplikateve lexohen të 21 kolonat. Kolona `Anulluar` (nga pjesa e procedurave dhe konkurrencës) përdoret vetëm për kontrollin "procedurë e anuluar me fitues".

### 2.1 Duplikatet (unike)

| Kontrolli | Rreshta | % |
|---|---|---|
| Rreshta krejtësisht të njëjtë (të 21 kolonat) | 0 | 0.00 |
| `Numri_i_references` i përdorur nga më shumë se një procedurë | 14 (7 referenca) | 0.01 |
| Nga këto: e njëjta referencë, fitues i ndryshëm | 10 | 71.4 e tyre |

**Vërejtje:**
- Nuk ka **asnjë rresht të dyfishtë**: secila procedurë shfaqet vetëm një herë në 10 vitet.
- **7 numra reference** përdoren nga dy procedura secili. Nuk janë kopje: procedurat i përkasin autoriteteve të ndryshme dhe kanë fond e fitues të ndryshëm (p.sh. `REF-20571-09-19-2024`: Spitali Skrapar dhe Agjencia Kombëtare e Planifikimit të Territorit). Pra `Numri_i_references` **nuk është çelës plotësisht unik**. Kur bashkohen tabelat, procedura duhet identifikuar me referencën bashkë me autoritetin. Lista: [`shared_references.csv`](../reports/values_winners/shared_references.csv).

### 2.2 Kompletësia

| Kolona | Mungon | % |
|---|---|---|
| `Fondi_limit` | 25,564 | 9.2 |
| `Vlera_e_fituesit` | 57,382 | 20.7 |
| `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | 226,259 | **81.5** |
| `Lidhja_e_kontrates_me_TVSH` | 0 | 0.0 |
| `Fituesi` | 53,894 | 19.4 |
| `NIPT_i_fituesit` | 53,880 | 19.4 |

**Vërejtje:** Të gjitha kolonat, përveç TVSH-së, kanë vlera që mungojnë; `Vlera_e_fituesit_ne_lidhjen_e_kontrates` është pothuajse bosh. Analiza e hollësishme e mungesave dhe strategjia e trajtimit bëhen në hapin e vlerave të zbrazëta.

### 2.3 Formati (interpretueshmëria)

| Kontrolli | Rreshta | % |
|---|---|---|
| Shumat jo në formatin APP `1,234.56` (të tri kolonat) | 0 | 0.00 |
| `NIPT_i_fituesit` me hapësira/rreshta të rinj (`\n`) tepër | 7,946 | 3.55 |
| `Fituesi` me hapësira/rreshta të rinj tepër | 21,523 | 9.61 |
| Disa fitues/NIPT në një qelizë (fitues të përbashkët, konsorcium) | 169 | 0.08 |
| NIPT i vetëm që nuk është në formatin shqiptar `K12345678A` | 244 | 0.11 |

**Vërejtje:**
- Shumat janë të gjitha në të njëjtin format tekst (`"741,600.00"`). Konvertimi në numër (heqja e presjes) funksionon për të gjitha vlerat.
- Shumica e NIPT-eve "të pavlefshme" janë në fakt të sakta, por kanë `\n` ose hapësira në fund (p.sh. `'K31503045V\n'`). Pas heqjes së tyre mbeten vetëm **244 rreshta** (79 NIPT të ndryshëm) jashtë formatit shqiptar. Këta janë kryesisht **kompani të huaja** me numër TVSH të vendit të tyre (p.sh. `SI24635812` Slloveni, `HR33116950552` Kroaci), plus disa gabime shtypi (p.sh. `21406043R`, `L61727452J-OE`). Lista: [`invalid_nipt.csv`](../reports/values_winners/invalid_nipt.csv).
- **Konsorciumet** ruhen si disa emra dhe NIPT në të njëjtën qelizë, të ndarë me `\n`. Në pastrim duhet vendosur nëse ndahen në disa fitues apo mbahen si një fitues i përbashkët.

### 2.4 Saktësia (vlera logjikisht të pamundura)

| Kolona | Kontrolli | Rreshta | % e vlerave |
|---|---|---|---|
| `Fondi_limit` | = 0 | 13,329 | 5.29 |
| `Fondi_limit` | mes 0 dhe 1 lek | 3,394 | 1.35 |
| `Vlera_e_fituesit` | = 0 | 37 | 0.02 |
| `Vlera_e_fituesit` | mes 0 dhe 1 lek | 19 | 0.01 |
| `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | = 0 | 112 | 0.22 |
| `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | mes 0 dhe 1 lek | 6 | 0.01 |
| `Vlera_e_fituesit` | mbi fondin limit (fondi > 0) | 8,571 | 4.18 |
| `Fondi_limit` | fondi 0, por ka vlerë fituese | 13,234 | 99.29 e fondeve 0 |

**Vërejtje:**
- **Fondi 0 ose 1 lek** nuk është fond real. Pothuajse të gjitha procedurat me fond 0 (99.3%) kanë vlerë fituese, pra fondi ka shumë gjasa të mos jetë publikuar, ose 0/1 është përdorur si **vlerë e paracaktuar** (si "1 janar" te datëlindjet në leksion). Këto janë **mungesa të maskuara** (*disguised missing data*), jo vlera të vërteta.
- **Vlera e fituesit mbi fondin limit** nuk duhet të ndodhë, sepse fondi limit është vlera maksimale e lejuar.
- Këto raste vetëm identifikohen këtu. Trajtimi i tyre (fshirje, zëvendësim, flag) i takon **Pjesës II**.

### 2.5 Konsistenca

| Kontrolli | Rreshta | % |
|---|---|---|
| Procedurë e anuluar (`Anulluar = Po`) me fitues | 27,708 | 37.7 e të anuluarave |
| Procedurë e anuluar me vlerë fituese | 27,619 | 37.6 e të anuluarave |
| NIPT pa emër fituesi | 14 | 0.01 |
| Vlera në kontratë ≠ vlera e fituesit (kur ekzistojnë të dyja) | 26,749 | 51.9 |
| Emra fituesish me disa NIPT | 30 emra | – |
| NIPT me emrin e shkruar në disa mënyra | 861 NIPT | – |

**Vërejtje:**
- Mbi një e treta e procedurave të anuluara kanë fitues dhe vlerë fituese. Ka gjasa që anulimi të ketë ndodhur **pas** shpalljes së fituesit (p.sh. pas ankimit). Për analizat e vlerës, këto procedura nuk duhet të numërohen si kontrata të lidhura. Kjo koordinohet me pjesën e procedurave dhe konkurrencës (kolona `Anulluar`).
- Vlera në kontratë ndryshon nga vlera e fituesit te gjysma e rasteve. Kjo mund të jetë normale (negociata, TVSH, kontrata në disa lote), prandaj s'është domosdoshmërisht gabim. Nevojitet kontroll para se të mbahet vetëm njëra kolonë.
- **Emrat e fituesve janë jokonsistentë.** I njëjti NIPT shfaqet me emrin e shkruar në disa mënyra (861 NIPT), kryesisht nga hapësirat dhe `\n`. Disa emra (30) kanë disa NIPT, p.sh. persona fizikë me të njëjtin emër ose kompani të ndryshme me emër të njëjtë. Shembujt: [`winner_inconsistencies.csv`](../reports/values_winners/winner_inconsistencies.csv).
- Numri i emrave unikë bie nga **8,269** (bruto) në **7,438** pas heqjes së hapësirave dhe në **7,422** pas normalizimit (shkronja të mëdha, pa pikësim). Prandaj **NIPT-i** (i pastruar) duhet të jetë çelësi për identifikimin e fituesit, jo emri. Njësimi i fituesve bëhet në hapin e pastrimit.

## 3. Pastrimi

Pastrimi rregullon problemet e **formatit** dhe të **konsistencës** që u gjetën te kualiteti. Vlerat logjikisht të pamundura (p.sh. vlera e fituesit mbi fondin) **nuk ndryshohen** këtu: ato i takojnë Pjesës II.

| Kolona | Hapi | Para | Pas |
|---|---|---|---|
| `Fondi_limit`, `Vlera_e_fituesit`, `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | Tekst (`"741,600.00"`) → numër | tekst | `float` (të gjitha vlerat u konvertuan, asnjë nuk humbi) |
| `Lidhja_e_kontrates_me_TVSH` | `Po`/`Jo` → boolean | `Jo` 251,197 · `Po` 26,567 | `False` 251,197 · `True` 26,567 |
| `NIPT_i_fituesit` | Heqja e hapësirave dhe `\n`, shkronja të mëdha | 8,305 të ndryshëm | **7,444** |
| `Fituesi` | Heqja e hapësirave dhe `\n`, shkronja të mëdha, **një emër për çdo NIPT** | 8,269 të ndryshëm | **7,403** |

**Vendimet:**
- **Fitues të përbashkët (konsorciume):** emrat dhe NIPT-et që ishin në rreshta të veçantë brenda qelizës bashkohen me ` | ` (p.sh. `ALBANIAN TELECOMMUNICATIONS UNION | ABISSNET | ...`). Mbahen si **një fitues i përbashkët**, sepse kontrata është fituar bashkërisht.
- **Një emër për çdo NIPT:** kur i njëjti NIPT shfaqet me emra të shkruar ndryshe, merret emri që përdoret më shpesh me atë NIPT. Pas pastrimit, **asnjë NIPT nuk ka më shumë se një emër** (para pastrimit: 861).
- Emrat që kanë disa NIPT (p.sh. persona fizikë me të njëjtin emër) **nuk bashkohen**, sepse janë subjekte të ndryshme. Prandaj ka pak më shumë NIPT (7,444) se emra (7,403).
- NIPT-et e huaja (p.sh. `SI24635812`) mbahen siç janë, sepse janë të vlefshme në vendin e tyre.

### 3.1 Kualiteti pas pastrimit

Të njëjtat kontrolle të kualitetit (seksioni 2) ekzekutohen përsëri mbi të dhënat e pastruara, bashkë me mungesat e maskuara (seksioni 4). Për çdo kontroll shënohet nëse problemi **u rregullua** apo **mbetet qëllimisht**, dhe pse.

**U rregulluan:**

| Kontrolli | Para | Pas | Si |
|---|---|---|---|
| `Fituesi` me hapësira ose `\n` | 21,523 | **0** | Hapësirat dhe `\n` u hoqën |
| `NIPT_i_fituesit` me hapësira ose `\n` | 7,946 | **0** | Hapësirat dhe `\n` u hoqën |
| NIPT me disa emra fituesi | 861 | **0** | Çdo NIPT merr emrin që përdoret më shpesh |
| Shumat të ruajtura si tekst (3 kolona) | 252,200 / 220,382 / 51,505 | **0** | U kthyen në numra |
| TVSH e ruajtur si tekst (`Po`/`Jo`) | 277,764 | **0** | U kthye në boolean |
| `Fondi_limit` = 0 | 13,329 | **0** | U shënua si mungesë e maskuar |
| `Fondi_limit` mes 0 dhe 1 lek | 3,394 | **0** | U shënua si mungesë e maskuar |
| Fondi 0, por ka vlerë fituese | 13,234 | **0** | Fondi u shënua si mungesë e maskuar |

**Mbeten qëllimisht:**

| Kontrolli | Para | Pas | Pse mbetet |
|---|---|---|---|
| Mungesa e `Fondi_limit` | 25,564 | **42,287** | Rritet, sepse fondet 0 / ≤ 1 lek u bënë mungesë; strategjia: `NaN` + flag |
| Mungesa e vlerës, fituesit, NIPT-it, kontratës | 57,382 / 53,894 / 53,880 / 226,259 | të njëjta | Strategjia e vlerave të zbrazëta: `NaN` + flag, pa imputim |
| Referenca e përdorur nga dy procedura | 14 | 14 | Procedura të ndryshme; identifikohen me referencë + autoritet |
| Konsorciume (disa fitues në një qelizë) | 169 | 169 | Mbahen si një fitues i përbashkët, të ndarë me ` \| ` |
| NIPT jashtë formatit shqiptar | 244 | 244 | Kompani të huaja me numër TVSH të vendit të tyre |
| Vlera fituese ose e kontratës = 0 ose ≤ 1 lek | 37 + 19 + 112 + 6 | të njëjta | Vlera logjikisht të pamundura: Pjesa II |
| Vlera e fituesit mbi fondin limit | 8,571 | **5,178** | Pjesa II; bie sepse fondet ≤ 1 lek u bënë mungesë dhe nuk krahasohen më |
| Procedurë e anuluar me fitues / me vlerë | 27,708 / 27,619 | të njëjta | Shënohen me `kontrate_e_lidhur` dhe `anulim_kontradiktor` ([`final_dataset.md`](final_dataset.md)) |
| Vlera e kontratës ≠ vlera e fituesit | 26,749 | 26,749 | Mund të jetë e rregullt (negociata, TVSH, lote); kontrollohet në Pjesën II |
| NIPT pa emër fituesi | 14 | 14 | Emri mungon në burim; NIPT-i mbahet si identifikues |

Duplikate nuk kishte as para, as pas pastrimit. Tabela e plotë: [`quality_before_after.csv`](../reports/values_winners/quality_before_after.csv).

## 4. Vlerat e zbrazëta

### 4.1 Identifikimi

| Kolona | Mungon (bruto) | % | Mungon (me mungesat e maskuara) | % |
|---|---|---|---|---|
| `Fondi_limit` | 25,564 | 9.20 | **42,287** | **15.22** |
| `Vlera_e_fituesit` | 57,382 | 20.66 | 57,382 | 20.66 |
| `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | 226,259 | 81.46 | 226,259 | 81.46 |
| `Lidhja_e_kontrates_me_TVSH` | 0 | 0.00 | 0 | 0.00 |
| `Fituesi` | 53,894 | 19.40 | 53,894 | 19.40 |
| `NIPT_i_fituesit` | 53,880 | 19.40 | 53,880 | 19.40 |

**Mungesat e maskuara:** fondet **0 ose ≤ 1 lek** (16,723) nuk janë shuma reale, por vlera të paracaktuara kur fondi nuk publikohet. Ato shënohen si **mungesë** (`NaN`). Me to, mungesa e fondit rritet nga 9.2% në 15.2%.

### 4.2 Nga vijnë mungesat

**Sipas vitit (%):**

| Viti | Procedura | Fondi_limit | Vlera_e_fituesit | Vlera në kontratë | Fituesi | NIPT |
|---|---|---|---|---|---|---|
| 2016 | 33,375 | 12.4 | 19.8 | 85.9 | 19.8 | 19.8 |
| 2017 | 31,769 | 9.5 | 17.6 | **47.7** | 17.7 | 17.7 |
| 2018 | 33,880 | 12.8 | 22.6 | 80.4 | **26.8** | **26.8** |
| 2019 | 28,313 | 19.0 | 18.7 | 84.9 | 23.2 | 23.2 |
| 2020 | 23,670 | 11.3 | 18.3 | 83.8 | 18.6 | 18.6 |
| 2021 | 22,653 | 13.0 | 19.7 | 86.4 | 16.0 | 15.9 |
| 2022 | 26,034 | 17.7 | 24.5 | 88.2 | 19.1 | 19.1 |
| 2023 | 25,137 | 19.9 | 20.9 | 88.8 | 16.4 | 16.4 |
| 2024 | 27,466 | 19.6 | 24.0 | 87.2 | 18.0 | 18.0 |
| 2025 | 25,467 | 19.0 | 20.6 | 88.5 | 15.6 | 15.6 |

**Fituesi sipas anulimit:**

| Procedura | Gjithsej | Pa fitues | % |
|---|---|---|---|
| Jo e anuluar | 204,341 | 8,178 | 4.0 |
| E anuluar | 73,425 | 45,717 | **62.3** |

**Fondi sipas llojit të procedurës** (llojet kryesore):

| Lloji i procedurës | Procedura | Pa fond | % |
|---|---|---|---|
| Small Value | 183,329 | 27,330 | 14.9 |
| Purchase Tickets | 17,766 | 14,842 | **83.5** |
| Negotiated without Notice | 5,307 | 44 | 0.8 |
| Open Local | 21,980 | 43 | 0.2 |
| Request for Proposals | 25,549 | 10 | 0.0 |

**Vlera e fituesit krahasuar me fituesin:**

| Rasti | Rreshta |
|---|---|
| Ka fitues, mungon vlera | 6,583 |
| Mungon fituesi, ka vlerë | 3,095 |
| Mungojnë të dyja | 50,799 |

**Vërejtje (lloji i mungesës):**
- **Fituesi/NIPT:** 84.8% e procedurave pa fitues janë **të anuluara**. Mungesa ka shpjegim (procedura nuk përfundoi me fitues), pra është **MAR** (*Missing At Random*, e lidhur me një kolonë tjetër), jo gabim.
- **Fondi:** mungesa përqendrohet te **blerja e biletave** (83.5%), ku fondi zakonisht nuk publikohet. Edhe kjo është **MAR**.
- **Vlera e fituesit:** në shumicën e rasteve mungon bashkë me fituesin (50,799). Vetëm 6,583 procedura kanë fitues pa vlerë.
- **Vlera në kontratë:** mungon te 81.5%, por te 2017 vetëm te 47.7%. Mungesa varet nga mënyra e plotësimit të fushës ndër vite.
- Mungesat sipas vitit janë të qëndrueshme; nuk ka një vit që i shkakton ato.

### 4.3 Krahasimi i strategjive

| Kolona | Strategjia | Rreshta që mbeten | Mbeten bosh | Mediana | Mesatarja |
|---|---|---|---|---|---|
| `Fondi_limit` | Origjinali (me `NaN`) | 277,764 | 42,287 | 390,000 | 9,150,130 |
| | Fshirje e rreshtave | 235,477 | 0 | 390,000 | 9,150,130 |
| | Imputim me medianë | 277,764 | 0 | 390,000 | 7,816,482 |
| | Imputim me medianë sipas llojit të procedurës | 277,764 | 0 | 263,277 | 7,789,469 |
| | `NaN` + flag për mungesën | 277,764 | 42,287 | 390,000 | 9,150,130 |
| `Vlera_e_fituesit` | Origjinali (me `NaN`) | 277,764 | 57,382 | 234,900 | 163,343,337 |
| | Fshirje e rreshtave | 220,382 | 0 | 234,900 | 163,343,337 |
| | Imputim me medianë | 277,764 | 0 | 234,900 | 129,647,507 |
| | Imputim me medianë sipas llojit të procedurës | 277,764 | 0 | 250,000 | 131,019,235 |
| | `NaN` + flag për mungesën | 277,764 | 57,382 | 234,900 | 163,343,337 |

**Çfarë tregon krahasimi:**
- **Fshirja** humb 15–21% të procedurave. Për analizat e vlerës kjo do të hiqte kryesisht procedurat e anuluara dhe blerjet e biletave, pra e shtrembëron pamjen e prokurimit.
- **Imputimi me medianë** mbush të gjitha vlerat, por e ul mesataren dhe krijon shuma artificiale për procedura që nuk kanë pasur fond ose fitues. Me medianë sipas llojit të procedurës, mediana e fondit ndryshon (390,000 → 263,277), sepse shumica e mungesave janë te procedurat e vogla.
- **`NaN` + flag** nuk shpik vlera dhe ruan të gjitha procedurat.

### 4.4 Strategjia e zgjedhur

| Kolona | Trajtimi | Pse |
|---|---|---|
| `Fondi_limit` | 0 / ≤ 1 lek → `NaN`; mbetet `NaN` + flag `Fondi_limit_missing` | Mungesa ka shpjegim (bileta, fond i papublikuar); një fond i shpikur do të prishte llogaritjen e kursimit |
| `Vlera_e_fituesit` | Mbetet `NaN` + flag `Vlera_e_fituesit_missing` | Shumica mungon sepse nuk ka fitues; imputimi do të krijonte kontrata që nuk ekzistojnë |
| `Fituesi`, `NIPT_i_fituesit` | Mbetet `NaN` + flag `Fituesi_missing` | Procedura pa fitues (kryesisht të anuluara) janë informacion, jo gabim |
| `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | Nuk imputohet | Mungon te 81.5%; kandidate për heqje te zgjedhja e vetive |
| `Lidhja_e_kontrates_me_TVSH` | – | Nuk ka mungesa |

Rezultati ruhet te `data/processed/values_winners_missing_handled.csv`.

## 5. Krijimi i vetive, diskretizimi dhe binarizimi

Vetitë krijohen mbi të dhënat e pastruara, me strategjinë e zgjedhur për vlerat e zbrazëta. Këtu krijohen vetëm veti që dalin nga vetë rreshti; vetitë sipas fituesit (numri i kontratave, pjesa e tregut) llogariten në hapin e agregimit.

### 5.1 Krijimi i vetive

| Vetia | Përkufizimi | Vlera |
|---|---|---|
| `kursimi` | `Fondi_limit − Vlera_e_fituesit` (lekë) | 201,837 procedura (kur ka edhe fond edhe vlerë fituese) |
| `kursimi_pct` | `kursimi / Fondi_limit × 100` | 201,837 procedura |
| `nr_fituesve` | Numri i fituesve në qelizë (anëtarët e konsorciumit) | 1 te 223,701 procedura; 2–35 te 169 |
| `fitues_i_perbashket` | 1 nëse kontrata është fituar nga një konsorcium | 169 procedura |

**Vërejtje:**
- `kursimi` tregon sa më pak u paguan nga fondi i parashikuar; `kursimi_pct` e bën të krahasueshëm mes procedurave të madhësive të ndryshme.
- Te **5,178** procedura kursimi del negativ, sepse vlera e fituesit është mbi fondin limit (problemi i gjetur te saktësia). Vetia llogaritet siç është; trajtimi i këtyre rasteve i takon Pjesës II.

### 5.2 Diskretizimi i `Fondi_limit`

U krahasuan dy mënyra për ta ndarë fondin në 4 kategori:

| Kategoria | Gjerësi e barabartë: intervali (lekë) | Procedura | Frekuencë e barabartë: intervali (lekë) | Procedura |
|---|---|---|---|---|
| Shumë i vogël | deri në ~9.8 miliardë | 235,466 | deri në 134,964 | 58,870 |
| I vogël | 9.8 – 19.7 miliardë | 5 | 134,964 – 390,000 | 58,980 |
| I mesëm | 19.7 – 29.5 miliardë | 1 | 390,000 – 1,000,000 | 61,425 |
| I madh | 29.5 – 39.3 miliardë | 5 | mbi 1,000,000 | 56,202 |

**Pse frekuencë e barabartë:** me **gjerësi të barabartë**, pothuajse të gjitha procedurat (235,466) bien në kategorinë e parë, sepse disa fonde shumë të mëdha e zgjerojnë intervalin. Me **frekuencë të barabartë** (kuartilet), çdo kategori ka rreth një të katërtën e procedurave, prandaj kategoritë janë të dobishme për krahasim. Procedurat pa fond (42,287) mbeten pa kategori.

Vetia e re: `kategoria_e_fondit` (Shumë i vogël / I vogël / I mesëm / I madh).

### 5.3 Binarizimi

| Kolona | Para | Pas |
|---|---|---|
| `me_tvsh` (nga `Lidhja_e_kontrates_me_TVSH`) | `Po` / `Jo` | 1 (26,567) / 0 (251,197) |
| `fitues_i_perbashket` | po / jo | 1 / 0 |
| `Fondi_limit_missing`, `Vlera_e_fituesit_missing`, `Fituesi_missing` | po / jo | 1 / 0 |

Rezultati ruhet te `data/processed/values_winners_features.csv`.

## 6. Transformimi

Transformohen tri kolonat e shumave: `Fondi_limit`, `Vlera_e_fituesit` dhe `Vlera_e_fituesit_ne_lidhjen_e_kontrates`. Vlerat që mungojnë mbeten `NaN`.

### 6.1 Pse logaritmi

Shumat në lekë kanë një bisht shumë të gjatë djathtas: shumica e procedurave janë të vogla, por pak procedura janë miliarda lekë. **Asimetria (skewness)** e tyre është 136–469 (një shpërndarje simetrike ka 0). Prandaj fillimisht aplikohet **`log(1 + x)`** (`1 +` lejon edhe vlerat 0).

| Kolona | Asimetria para | Asimetria pas `log(1 + x)` |
|---|---|---|
| `Fondi_limit` | 135.74 | **0.02** |
| `Vlera_e_fituesit` | 469.45 | **−0.87** |
| `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | 226.95 | **−1.30** |

### 6.2 Normalizimi dhe standardizimi

| Kolona | Transformimi | Intervali pas | Mesatarja pas | Devijimi standard pas |
|---|---|---|---|---|
| `Fondi_limit` | min-max **pa** log | 0 – 1 | 0.0002 | 0.0052 |
| | log + min-max | 0 – 1 | 0.517 | 0.092 |
| | log + z-score | −5.64 – 5.27 | 0 | 1 |
| `Vlera_e_fituesit` | min-max **pa** log | 0 – 1 | 0.0000 | 0.0021 |
| | log + min-max | 0 – 1 | 0.396 | 0.071 |
| | log + z-score | −5.59 – 8.51 | 0 | 1 |
| `Vlera_e_fituesit_ne_lidhjen_e_kontrates` | min-max **pa** log | 0 – 1 | 0.0000 | 0.0044 |
| | log + min-max | 0 – 1 | 0.448 | 0.097 |
| | log + z-score | −4.60 – 5.66 | 0 | 1 |

**Vërejtje:**
- **Min-max pa log nuk funksionon:** për shkak të shumave shumë të mëdha, pothuajse të gjitha procedurat marrin vlerë afër 0 (mesatarja 0.0002). Pas logaritmit, vlerat shpërndahen në të gjithë intervalin [0, 1].
- **Log + min-max** përdoret kur duhen vlera në intervalin [0, 1]; **log + z-score** (mesatarja 0, devijimi 1) përdoret për PCA, që kolonat të kenë të njëjtën peshë.
- **Kursimi (`kursimi`, `kursimi_pct`) nuk transformohet ende.** Ai përmban vlerat logjikisht të pamundura (vlera e fituesit shumë mbi fondin, p.sh. `kursimi_pct` deri në −8.75 miliardë %), që do ta shtrembëronin çdo shkallëzim. Transformohet pasi këto raste të trajtohen në Pjesën II.

Kolonat e reja: `<kolona>_log`, `<kolona>_log_minmax`, `<kolona>_log_z`. Rezultati ruhet te `data/processed/values_winners_transformed.csv`.

## 7. Agregimi

Agregimi bëhet mbi **dataset-in e integruar** (277,764 procedura, kolonat e të treve), që procedurat të grupohen edhe sipas kolonave të koleges (lloji i procedurës, periudha zgjedhore, COVID-i).

**Pse mediana:** shumat përmblidhen me **medianë**, jo me shumë ose mesatare. Shuma dhe mesatarja do të dominoheshin nga vlerat logjikisht të pamundura (deri në 35 mijë miliardë lekë), që trajtohen në Pjesën II; mediana nuk ndikohet prej tyre.

Për çdo grup llogariten: numri i procedurave, procedurat me fitues (dhe %), konsorciumet, procedurat me TVSH (dhe %), mediana e fondit, mediana e vlerës fituese dhe mediana e kursimit (%).

### 7.1 Sipas vitit

| Viti | Procedura | Me fitues % | Me TVSH % | Mediana e fondit | Mediana e vlerës fituese | Mediana e kursimit % |
|---|---|---|---|---|---|---|
| 2016 | 33,375 | 80.2 | 0.0 | 250,000 | 169,875 | 12.4 |
| 2017 | 31,769 | 82.3 | 2.2 | 272,000 | 176,700 | 12.3 |
| 2018 | 33,880 | 73.2 | 13.6 | 297,390 | 199,700 | 8.3 |
| 2019 | 28,313 | 76.8 | 12.7 | 356,400 | 199,000 | 9.1 |
| 2020 | 23,670 | 81.4 | 14.2 | 400,000 | 244,880 | 8.5 |
| 2021 | 22,653 | 84.1 | 12.1 | 404,050 | 270,050 | 8.1 |
| 2022 | 26,034 | 80.9 | 11.1 | 468,656 | 293,000 | 8.0 |
| 2023 | 25,137 | 83.6 | 10.5 | 499,000 | 280,000 | 10.2 |
| 2024 | 27,466 | 82.0 | 11.9 | 560,607 | 300,000 | 11.1 |
| 2025 | 25,467 | 84.4 | 10.9 | 500,000 | 289,850 | 13.6 |

**Vërejtje mbi të dhënat:** TVSH-ja shënohet pothuajse vetëm nga **2018** (2016: 0.02%), dhe konsorciumet shfaqen vetëm nga **2020**. Këto ndryshime vijnë nga mënyra si plotësohen fushat ndër vite, jo domosdoshmërisht nga prokurimi vetë; duhen mbajtur parasysh kur krahasohen vitet.

### 7.2 Sipas periudhës zgjedhore dhe COVID-it

| Periudha | Procedura | Me fitues % | Mediana e fondit | Mediana e vlerës fituese | Mediana e kursimit % |
|---|---|---|---|---|---|
| Mbi 4 muaj para zgjedhjeve | 95,986 | 80.0 | 375,000 | 230,000 | 9.9 |
| Periudha parazgjedhore (4 muaj) | 47,804 | 80.2 | 441,859 | 257,890 | 10.1 |
| Deri 4 muaj pas zgjedhjeve | 40,002 | 82.8 | 372,000 | 230,000 | 10.7 |
| Mbi 4 muaj pas zgjedhjeve | 93,972 | 80.5 | 372,050 | 226,000 | 10.4 |
| Para COVID | 131,436 | 78.3 | 297,000 | 187,000 | 10.6 |
| Gjatë COVID | 42,198 | 82.5 | 400,000 | 264,400 | 8.2 |
| Pas COVID | 104,130 | 82.7 | 500,000 | 291,730 | 10.6 |

Periudhat zgjedhore dhe të COVID-it vijnë nga vetitë kohore (`afersia_me_zgjedhjet`, `periudha_covid`). Interpretimi i dallimeve (p.sh. a janë fondet më të mëdha para zgjedhjeve) bëhet në analizën e Pjesës II.

### 7.3 Sipas kategorisë së fondit dhe llojit të procedurës

| Kategoria e fondit | Procedura | Me fitues % | Me TVSH % | Mediana e vlerës fituese |
|---|---|---|---|---|
| Shumë i vogël | 58,870 | 87.5 | 0.9 | 50,500 |
| I vogël | 58,980 | 96.4 | 1.7 | 187,450 |
| I mesëm | 61,425 | 96.0 | 3.1 | 525,000 |
| I madh | 56,202 | 67.6 | 41.2 | 4,076,608 |
| Pa fond | 42,287 | 43.9 | 0.0 | 94,860 |

Sipas llojit të procedurës, **Small Value** ka shumicën e procedurave (183,329) dhe **Purchase Tickets** ka përqindjen më të lartë me fitues (92.9%). Tabela e plotë: [`aggregation_by_procedure_type.csv`](../reports/values_winners/aggregation_by_procedure_type.csv). 20 autoritetet me më shumë procedura: [`aggregation_top_authorities.csv`](../reports/values_winners/aggregation_top_authorities.csv).

### 7.4 Sipas fituesit

Për çdo fitues (NIPT) llogariten: numri i kontratave, **pjesa e tregut** (% e kontratave me fitues), vitet aktive dhe mediana e vlerës fituese. Tabela e plotë (7,444 fitues) ruhet te `data/processed/values_winners_by_winner.csv`; 20 të parët: [`aggregation_top_winners.csv`](../reports/values_winners/aggregation_top_winners.csv).

| Fituesit | Kontrata | Pjesa e tregut % |
|---|---|---|
| Të gjithë (7,444) | 223,884 | 100.0 |
| 1 më i madhi (AMADEUS TRAWELL AND TOURS) | 5,762 | 2.57 |
| 10 më të mëdhenjtë | 22,368 | 9.99 |
| 100 më të mëdhenjtë | 82,146 | 36.69 |

Pjesa e tregut matet me **numrin e kontratave**, jo me vlerën, për të njëjtën arsye si mediana: vlerat e pamundura do ta shtrembëronin.

## 8. Reduktimi i dimensionit (PCA)

PCA (*Principal Component Analysis*) bëhet mbi **dataset-in e integruar**, me vetitë sasiore të **të treve pjesëve**. Zgjedhja e vetive për gjithë dataset-in nuk ishte bërë ende, prandaj vetitë hyrëse u zgjodhën këtu nga ato që secila pjesë kishte përgatitur, sipas kritereve të mëposhtme. PCA-ja llogaritet me `numpy` (SVD), pa varësi shtesë.

### 8.1 Vetitë hyrëse

| Vetia | Pjesa | Transformimi |
|---|---|---|
| `Fondi_limit` | Vlerat dhe fituesit | log(1 + x) + z-score |
| `Vlera_e_fituesit` | Vlerat dhe fituesit | log(1 + x) + z-score |
| `ditet_publikim_hapje` | Koha dhe integrimi | log(1 + x) + z-score |
| `kohezgjatja_e_tenderit` | Koha dhe integrimi | log(1 + x) + z-score |
| `ditet_nga_zgjedhjet` | Koha dhe integrimi | z-score (ka vlera negative) |
| `Numri_i_ofertave_te_dorezuara` | Procedura dhe konkurrenca | log(1 + x) + z-score |
| `Numri_i_ofertave_te_kualifikuara` | Procedura dhe konkurrenca | log(1 + x) + z-score |
| `qualified_offer_share` | Procedura dhe konkurrenca | z-score (është përqindje 0–1) |
| `cpv_count` | Procedura dhe konkurrenca | log(1 + x) + z-score |

**Pse këto vetë:**
- PCA përmbledh **variacionin e vazhdueshëm**, prandaj merren vetitë sasiore. Flag-et 0/1 dhe kolonat one-hot lihen jashtë, sepse do ta dominonin rezultatin.
- Lihen jashtë qëllimisht: `Vlera_e_fituesit_ne_lidhjen_e_kontrates` (mungon te 81.5%), `kursimi` dhe `kursimi_pct` (përmbajnë vlerat e pamundura, Pjesa II) dhe `muaji_publikimit` (numër ciklik, jo sasi).
- **Z-score** u jep të gjitha vetive të njëjtën peshë; pa të, shumat në lekë do të dominonin.
- PCA kërkon rreshta të plotë. Meqë strategjia e vlerave të zbrazëta nuk imputon, përdoren **201,837 procedura** (72.7%) që kanë të gjitha vetitë.

**Korrelacioni** (pas transformimit) tregon që vetitë nuk janë të pavarura: `Numri_i_ofertave_te_dorezuara` ↔ `_kualifikuara` **0.86**, `Fondi_limit` ↔ `Vlera_e_fituesit` **0.72**, `Fondi_limit` ↔ `kohezgjatja_e_tenderit` **0.60**. Pa log-transformimin, korrelacioni fond–vlerë dilte 0.00, sepse vlerat ekstreme e fshihnin lidhjen. Tabela: [`pca_feature_correlation.csv`](../reports/values_winners/pca_feature_correlation.csv). (Faza II, pas detektimit të gabimeve të shkallës, e rillogarit këtë lidhje më saktë: Spearman 0.904 mbi të gjitha procedurat — shih [`docs/exploration.md`](exploration.md#12-matrica-e-korrelacionit-9-vetitë-e-pca-së); 0.72 këtu është vlera e papastruar e Fazës I, para se gabimet e shkallës të njiheshin.)

### 8.2 Varianca e shpjeguar

| Komponenti | Varianca % | Kumulative % |
|---|---|---|
| PC1 | 29.19 | 29.19 |
| PC2 | 18.53 | 47.71 |
| PC3 | 14.46 | 62.17 |
| PC4 | 11.38 | 73.55 |
| PC5 | 9.95 | **83.50** |
| PC6 | 8.56 | **92.06** |
| PC7 | 5.16 | 97.22 |
| PC8 | 2.64 | 99.86 |
| PC9 | 0.14 | 100.00 |

**Rezultati:** **5 komponentë** shpjegojnë mbi **80%** të variancës dhe **6 komponentë** mbi **90%**. Pra 9 vetitë mund të zëvendësohen me 5–6 komponentë, me humbje të vogël informacioni. PC9 shpjegon vetëm 0.14%: ai është diferenca mes ofertave të dorëzuara dhe të kualifikuara, që janë pothuajse e njëjta informatë (korrelacion 0.86).

### 8.3 Çfarë përfaqësojnë komponentët kryesorë

Peshat (*loadings*) tregojnë sa kontribuon çdo veti në çdo komponent ([`pca_loadings.csv`](../reports/values_winners/pca_loadings.csv)):

| Komponenti | Vetitë me peshë më të madhe | Kuptimi |
|---|---|---|
| **PC1** (29%) | + fondi, + vlera fituese, + kohëzgjatja e tenderit; − numri i ofertave | **Madhësia e procedurës kundrejt konkurrencës**: procedurat e mëdha dhe të gjata kanë më pak oferta |
| **PC2** (19%) | − ofertat (të dyja), − fondi, − vlera fituese | **Volumi i përgjithshëm** (oferta dhe vlerë njëkohësisht) |
| **PC3** (14%) | − pjesa e ofertave të kualifikuara, + numri i kodeve CPV | **Cilësia e ofertave kundrejt gjerësisë së objektit** |
| **PC4** (11%) | − ditët nga zgjedhjet (−0.88) | **Koha në raport me zgjedhjet**: një dimension pothuajse i pavarur nga të tjerët |
| **PC5** (10%) | + ditët nga publikimi te hapja (0.85) | **Afati për përgatitjen e ofertave** |

Koha në raport me zgjedhjet (PC4) del si dimension më vete, i palidhur me madhësinë dhe konkurrencën. Nëse ka efekt zgjedhor, ai analizohet në Pjesën II.

Komponentët e çdo procedure ruhen te `data/processed/pca_scores.csv`, bashkë me çelësin e procedurës.
