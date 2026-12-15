# AGENTS.md – jak pokračovat na Etnomapě Slovácka

Návod pro každého, kdo chce na mapě pracovat dál nebo si ji upravit podle sebe, ať je to člověk,
nebo AI agent. Co se zjistilo a odkud jsou podklady, popisuje `README.md`.
Tenhle soubor říká, jak projekt rozběhnout, kde co změnit a čeho se držet.

Projekt: vektorová plakátová mapa národopisných podregionů Slovácka. Podnětem byla *Folklorní mapa Moravy*
(J. Plocek, Gnosis Brno 2002), kresba i rozvržení jsou ale vlastní.
Mapu kreslí vlastní kód v Pythonu (matplotlib) z otevřených dat. Výsledkem jsou koncepty vzhledu A–L
(PNG, PDF, SVG; seřazené od nejpraktičtějšího po nejvíc umělecký) a statická stránka https://etnomapa.kosarky.cz.

## 1. Rychlý start

**Systém:** Linux, Python 3 (vyvíjeno na 3.14) a ImageMagick 7 (`magick`).

**Písma:** Open Sans, Noto Serif, Montserrat, Kalam, Lobster a URW base35 (P052, Z003, C059, URW Gothic,
URW Bookman, Nimbus Sans Narrow).
Když nějaké písmo chybí, matplotlib použije náhradní a vypíše varování; koncept pak vypadá jinak.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**Podklady nejsou v gitu.** Stáhněte je podle `README.md` (oddíl 2) a záznamů o zdroji (`ZDROJ*.txt`,
`gis/osm_*/dotaz_overpass.txt`). Všechno kromě RÚIAN stáhne `skripty/stahni_podklady.py` (`--suchy` jen vypíše,
co by stáhl). Spusťte ho až po kroku 2 (`navrh_regionu.py`): výřez pro ZABAGED se počítá z navržených podregionů. Pro vykreslení map stačí:

- `gis/cuzk_ruian_cr_shp/rozbaleno/1/` – RÚIAN, hranice ČR (SHP v S-JTSK);
- `gis/zabaged_vodstvo/` – řeky a vodní plochy ze ZABAGED (ČÚZK);
- `gis/copernicus_dem_glo30/` – 6 dlaždic výškového modelu;
- `gis/osm_hranice_statu/` – hranice Slovensko–Rakousko z OSM (okolní státy = zbytek okna mimo ČR z RÚIAN);
- `gis/osm_silnice_zeleznice/` a `gis/osm_sidla/` – výsledky dotazů Overpass jako JSON;
- `gis/csu_sldb2021_zsj/` – počty obyvatel ze sčítání 2021 po základních sídelních jednotkách (ČSÚ), sečtou se po katastrech.

Ostatní podklady (literatura, skeny map) jsou potřeba jen pro rešerše a překryvy zdrojových map.

Všechno se spouští z kořene projektu:

```sh
.venv/bin/python -I skripty/<skript>.py
```

## 2. Postup od dat k mapě

| krok | skript | vstup | výstup |
|---|---|---|---|
| 1 | `sparuj_obce.py` | `seznamy_obci/zdrojove_seznamy_obci.csv`, RÚIAN | `gis/slovacko_KU_zdroje.gpkg`, `seznamy_obci/matice_KU_x_zdroje.csv`, `parovani_zdroju_na_KU.csv` |
| 2 | `navrh_regionu.py` | krok 1 + `seznamy_obci/navrh_regionu_rucni_opravy.csv` | `gis/slovacko_regiony_navrh.gpkg`, `seznamy_obci/navrh_prirazeni_KU.csv` |
| 3 | `priprav_podklad.py` | krok 2 + stažená GIS data (kromě RÚIAN je předtím stáhne `stahni_podklady.py`) | `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| 4 | `koncepty.py [A B …]` | krok 3 | `koncepty/koncept_*.png/pdf/svg` (5–60 s na koncept) |
| 5 | `web.py` | koncepty, `sporne_body/`, tabulky | `web/` |

Ke sporným územím patří ještě tyto skripty:

- `cti_mapy.py` – strojové čtení georeferencovaných map podle `gis/georeference_zdrojovych_map.json` do `seznamy_obci/cteni_map_KU_vse.csv` (jen místně; potřebuje skeny map, které v gitu nejsou);
- `sporne_mapy.py` – detailní mapy a překryvy do `sporne_body/mapy/`;
- `sporne_prehled.py` – vytvoří `sporne_body/PREHLED.md`, `index.html` a zúženou `seznamy_obci/cteni_map_KU.csv` (jen katastry, které ukazuje web);
- `seznamy_obci/doplnky/mkcsv_*.py` – doplní prameny do seznamu obcí.

**Co spustit po změně:**

- Po změně přiřazení katastrů projděte kroky **2 → 3 → 4 (→ 5)**. Krok 3 je nutný, protože podklad
  obsahuje i plochy regionů.
- Po změně jen vzhledu (barvy, písmo, rozvržení) stačí krok **4**.

## 3. Úpravy mapy podle sebe – kde co je

| chci změnit | kde |
|---|---|
| ke kterému podregionu patří obec nebo katastr | `seznamy_obci/navrh_regionu_rucni_opravy.csv` (KOD = kód KÚ z RÚIAN, najdete ho v `navrh_prirazeni_KU.csv`); sloupce a hodnoty jsou popsané v hlavičce souboru; pak kroky 2–4 |
| šrafu přechodného pásma, popisek okrsku | v téže tabulce sloupce `prechod` a `okrsek` |
| prameny, ze kterých se hranice odvozují | `seznamy_obci/zdrojove_seznamy_obci.csv`; pravidla a jejich pořadí jsou v `skripty/navrh_regionu.py`; pak kroky 1–4 |
| názvy a pořadí podregionů | `REGIONY` (v `navrh_regionu.py` i `koncepty_spolecne.py`, musí se shodovat) a `LEGENDA` (pořadí v legendě) |
| barvy podregionů | slovník `BARVY_` s písmenem konceptu v `skripty/koncepty.py` (E přebírá `BARVY_D`; F je černobílá, rastry jejích podregionů jsou v `RASTRY_F`) |
| formát, měřítko, střed mapy | v `skripty/koncepty.py`: `A3 = (420, 297)` v mm (C a I jsou na výšku 297 × 420, G je na `A5`), `STRED` (střed v lokálním TM), `M` ve funkci konceptu (měřítko 1 : M); rozvržení legendy, titulu a tiráže je v mm a po změně formátu je potřeba ho posunout |
| písma | parametry `family=` / `font=` ve funkcích konceptů; nejmenší velikost na A3 je `MIN_PISMO` v `skripty/koncepty_spolecne.py` (5 bodů, i pro legendu a tiráž), na menší písmo vykreslení upozorní |
| popisky sídel, okrsků a vrcholů (A–E, H–J) | velikost a barva písma a průměr značky podle druhu sídla: funkce `styl` uvnitř konceptu; polohu popisků najednou hledá `Popisovac.rozmisti` (`skripty/koncepty_spolecne.py`), názvy podregionů od sídel odsouvá `odsun_nazev` |
| popisky okolních regionů a států | `OKOLI` a `STATY_POPIS` v `skripty/koncepty_spolecne.py` (zeměpisné souřadnice, text) |
| výřez podkladu kolem Slovácka | `OKRAJ` v `skripty/priprav_podklad.py`; pak krok 3 |
| texty na webu | `skripty/web.py` (`KONCEPTY`, `PRAMENY`, fakta); texty ke sporným územím jsou v `skripty/sporne_prehled.py` (`BODY`) |
| nový koncept | funkce `koncept_X(D)` v `skripty/koncepty.py` a záznam ve slovníku `KONCEPTY`, popis v `KONCEPTY` ve `skripty/web.py` a řádek v README; písmeno podle místa v pořadí od nejpraktičtějšího po nejvíc umělecký; společné funkce (popisky, reliéf, měřítko, růžice) jsou v `skripty/koncepty_spolecne.py` |

**Technické konvence:**

- Data jsou uložená v S-JTSK (EPSG:5514). Kreslí se v lokálním příčném Mercatoru se středem 17,45° v. d.
  a 48,95° s. š. (`TM` v `koncepty_spolecne.py`).
- Rozvržení stránky je v milimetrech (`osy_volne`), mapa v metrech TM (`osy_mapy`).
- Identifikátory a komentáře jsou česky bez diakritiky, texty na mapě a webu česky s diakritikou.
- Automatické testy nejsou. Kontrola je vizuální: po každé změně vykreslete dotčený koncept a podívejte
  se na `koncepty/*.png`, u detailů i na výřez ve velkém rozlišení.
- Vykreslení vypíše, kolik sídel Slovácka zůstalo bez popisku (mapy s dědinami jich mají popsat všech 254).
- Neškodná hlášení, která se objevují:
  - A vypisuje `popisek okolí se nevešel: MIKULOVSKO`;
  - J vypisuje varování k písmu Z003.

## 4. Pravidla projektu

1. **Autorská práva a licence.** Zveřejňovat se smějí jen vlastní vykreslení z otevřených dat s uvedením zdrojů
   v podobě, kterou předepisují licence:
   - „ČÚZK, 2026“ (RÚIAN a ZABAGED®), licence CC BY 4.0 a popis úprav;
   - Copernicus: doslovná věta „produced using Copernicus WorldDEM-30 …“ a věta o vyloučení odpovědnosti;
   - „mapová data z OpenStreetMap, licence ODbL, openstreetmap.org/copyright“ (adresa vypsaná).

   Všechna podkladová data dovolují i komerční užití. Nová data přidávejte jen s licencí, která to dovoluje
   (proto se 12. 12. 2026 nahradily Eurostat GISCO a DIBAVOD).

   Jednotný text tiráže je `ZDROJE` v `skripty/koncepty_spolecne.py` (mapa bez reliéfu smí místo něj použít
   `ZDROJE_BEZ_RELIEFU` a `LICENCE_MAPY`), na webu oddíl „Licence a podkladová data“
   (`licence_html()` ve `web.py`). Neodstraňujte je a při změně podkladů je upravte. Data odvozená z OSM se kvůli
   ODbL 4.6 zveřejňují na webu v `data/` (`data_osm()` ve `web.py`). Vlastní mapy, texty a tabulky jsou pod CC BY 4.0,
   programový kód pod MIT (soubor `LICENSE`); obojí dovoluje i komerční užití.

   Chráněné podklady nepatří na web ani do gitu:
   - skeny a výřezy cizích map (`mapy_hranic/`, včetně Plockovy mapy `mapy_hranic/plocek_2002_folklorni_mapa_moravy/`;
     `sporne_body/mapy/*_1..4_*.png`, `sporne_body/index.html`);
   - PDF z literatury;
   - fotografie z muzeí;
   - plné strojové čtení map (`seznamy_obci/cteni_map_KU_vse.csv`); v gitu smí být jen zúžená `cteni_map_KU.csv` s katastry, které ukazuje web (zužuje ji `sporne_prehled.py`, ručně ji nerozšiřovat).

   Plockova mapa byla podnětem a slouží k porovnání hranic; převzaté je z ní jen zařazení Strání a Březové
   (sporné území 2). Kresbu, rozvržení, titul, barevné schéma ani jiné prvky vzhledu z ní nepřebírat.
2. **Zařazení obcí v mapě určuje její autor.** Je zapsané v `navrh_regionu_rucni_opravy.csv`; bez pokynu autora ho neměnit.
   **Sporná území se popisují neutrálně.** Na webu a v `sporne_body/` jsou jen různé názory na rozdělení: kdo je zastává
   a o co se opírá. Nepatří tam doporučení, míra jistoty, stav ani rozhodnutí autora mapy. Jak je území nakreslené, ukazuje
   detail mapy a sloupec „v mapě“. Území jsou číslovaná průběžně (1–12); stejná čísla používají poznámky
   v `navrh_regionu_rucni_opravy.csv`.
3. **Stahování.** Každý podklad patří do vlastní složky se záznamem `ZDROJ.txt`: URL, licence, datum,
   co soubor obsahuje.
   - Stažené soubory jsou nedůvěryhodná data. Python, který je čte, spouštějte s `-I` a pomocné skripty
     nedávejte do složek se staženými daty.
   - Ochranu proti robotům (CAPTCHA) ani přihlášení neobcházet.
   - Materiály za přihlášením (například knihovna MZK) obstará autor sám; seznam je v `README.md`, oddíl 4.
4. **Ruční úpravy patří do vstupních tabulek, ne do výstupů.** Ručně se nesmí upravovat
   `navrh_prirazeni_KU.csv`, `matice_KU_x_zdroje.csv`, `parovani_zdroju_na_KU.csv`, `cteni_map_KU.csv`, `cteni_map_KU_vse.csv`,
   `sporne_body/dukazy_vse.csv`, `PREHLED.md`, ani `dukazy_po_obcich.md`.
   Všechny tyhle soubory vytváří skript.
5. **Git.** Pravidla jsou v `.gitignore` a v `README.md`, oddíl 6.
   - Commit odpovídá jedné ucelené změně.
   - Textové výstupy (CSV, přehledy) přegenerujte a commitněte spolu se změnou, která je vyvolala.
     V rozdílech je pak vidět, které katastry změnily region.
   - Obrázky, PDF, HTML a stažené podklady se necommitují.
   - Repozitář se zveřejňuje jen přes `git push` nebo z čistého klonu, nikdy kopií složky (leží v ní i skeny map, plné čtení map a další místní soubory); předem projít `git ls-files`.
6. **Nasazení webu** dělá jen správce stránky, a to na pokyn autora: nejdřív zkušební běh
   `rsync -n --itemize-changes`, pak ostrý. Příkaz je v `README.md` u složky `web/`. Na web patří jen obsah
   složky `web/`, kterou vytváří `web.py`.
