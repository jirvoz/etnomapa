# AGENTS.md – jak pokračovat na Etnomapách

Návod pro každého, kdo chce na mapách pracovat dál, upravit si je podle sebe nebo přidat další mapu, ať je to člověk,
nebo AI agent. Přehled projektu a jeho složek je v `README.md`; co se zjistilo o území a odkud jsou podklady, popisuje
`README.md` ve složce mapy (`mapy/slovacko/README.md`).
Tenhle soubor říká, jak projekt rozběhnout, kde co změnit a čeho se držet.

Projekt: vektorové plakátové mapy národopisných regionů. Každá mapa má svoji složku `mapy/<mapa>/`; na webu jsou mapy
Slovácka (`slovacko`), Valašska (`valassko`), Moravy a Slezska (`morava`) a Česka (`cesko`). Podnětem k mapě Slovácka byla *Folklorní mapa Moravy* (J. Plocek, Gnosis Brno 2002), kresba
i rozvržení jsou ale vlastní.
Mapy kreslí vlastní kód v Pythonu (matplotlib) z otevřených dat. Výsledkem jsou u Slovácka koncepty vzhledu A–L
(PNG, PDF, SVG; seřazené od nejpraktičtějšího po nejvíc umělecký) a statický web https://etnomapy.kosarky.cz,
na kterém má každá mapa vlastní stránku.

## 1. Rychlý start

**Systém:** Linux, Python 3 (vyvíjeno na 3.14) a ImageMagick 7 (`magick`).

**Písma:** Open Sans, Noto Serif, Montserrat, Kalam, Lobster a URW base35 (P052, Z003, C059, URW Gothic,
URW Bookman, Nimbus Sans Narrow).
Když nějaké písmo chybí, matplotlib použije náhradní a vypíše varování; koncept pak vypadá jinak.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**Podklady nejsou v gitu.** Stáhněte je podle `README.md` (oddíl 3) a záznamů o zdroji (`ZDROJ*.txt`,
`mapy/*/gis/osm_*/dotaz_overpass.txt`). Všechno kromě RÚIAN stáhne `skripty/stahni_podklady.py <mapa>` (`--suchy` jen
vypíše, co by stáhl). Spusťte ho až po kroku 2 (`navrh_regionu.py`): výřez se počítá z navržených regionů. Pro vykreslení
mapy stačí:

- společná data v `gis/`:
  - `cuzk_ruian_cr_shp/rozbaleno/1/` – RÚIAN, hranice ČR (SHP v S-JTSK);
  - `copernicus_dem_glo30/` – dlaždice výškového modelu, které mapa potřebuje (Slovácko jich má 6);
  - `csu_sldb2021_zsj/` – počty obyvatel ze sčítání 2021 po základních sídelních jednotkách (ČSÚ), sečtou se po katastrech;
- data ve výřezu mapy v `mapy/<mapa>/gis/`:
  - `zabaged_vodstvo/` – řeky a vodní plochy ze ZABAGED (ČÚZK);
  - `osm_hranice_statu/` – hranice mezi sousedními státy z OSM, u Slovácka Slovensko–Rakousko (okolní státy = zbytek
    výřezu mimo ČR z RÚIAN);
  - `osm_silnice_zeleznice/` a `osm_sidla/` – výsledky dotazů Overpass jako JSON.

Ostatní podklady (literatura, skeny map) jsou potřeba jen pro rešerše a překryvy zdrojových map.

Všechno se spouští z kořene projektu. Společné skripty chtějí kód mapy, vlastní skripty mapy ho poznají podle složky:

```sh
.venv/bin/python -I skripty/<skript>.py slovacko
.venv/bin/python -I mapy/slovacko/skripty/<skript>.py
```

## 2. Postup od dat k mapě

Cesty v tabulce bez `skripty/` na začátku jsou od složky mapy (`mapy/slovacko/`).

| krok | skript | vstup | výstup |
|---|---|---|---|
| 1 | `mapy/slovacko/skripty/sparuj_obce.py` | `seznamy_obci/zdrojove_seznamy_obci.csv`, RÚIAN | `gis/KU_zdroje.gpkg`, `seznamy_obci/matice_KU_x_zdroje.csv`, `parovani_zdroju_na_KU.csv` |
| 2 | `mapy/slovacko/skripty/navrh_regionu.py` | krok 1 + `seznamy_obci/navrh_regionu_rucni_opravy.csv` | `gis/regiony_navrh.gpkg`, `seznamy_obci/navrh_prirazeni_KU.csv` |
| 3 | `skripty/priprav_podklad.py slovacko` | krok 2 + stažená GIS data (kromě RÚIAN je předtím stáhne `skripty/stahni_podklady.py slovacko`) | `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| 4 | `mapy/slovacko/skripty/koncepty.py [A B …]` | krok 3 | `koncepty/koncept_*.png/pdf/svg` (5–60 s na koncept) |
| 5 | `mapy/slovacko/skripty/sporne_mapy.py`, pak `sporne_prehled.py` | krok 3, tabulky, texty v `sporne_prehled.py` | `sporne_body/` |
| 6 | `skripty/web.py` | koncepty, `sporne_body/`, tabulky, `web_obsah.py` | `web/` (všechny zveřejněné mapy) |

Ke kroku 5:

- `sporne_mapy.py` kreslí detailní mapy a překryvy do `sporne_body/mapy/`;
- `sporne_prehled.py` vytvoří `sporne_body/PREHLED.md`, `index.html` a zúženou `seznamy_obci/cteni_map_KU.csv` (jen
  katastry, které ukazuje web);
- u map `valassko`, `morava`, `cesko`, `slovensko` a `madarsko` je krok 5 jen `mapy/<mapa>/skripty/sporne_prehled.py [kód území …]`: nakreslí detaily
  a zapíše `PREHLED.md` (u Valašska, Moravy a Česka i `cteni_map_KU.csv`). Formát textů, výběr katastrů a kresbu má společný modul
  `skripty/sporna_uzemi.py` (popis v jeho záhlaví), stránky na webu `skripty/web_sporna.py`;
- `cti_mapy.py` strojově čte georeferencované mapy podle `gis/georeference_zdrojovych_map.json` do
  `seznamy_obci/cteni_map_KU_vse.csv` (jen místně; potřebuje skeny map, které v gitu nejsou);
- `seznamy_obci/doplnky/mkcsv_*.py` doplní prameny do seznamu obcí (před krokem 1).

**Co spustit po změně:**

- Po změně přiřazení katastrů projděte kroky **2 → 3 → 4 (→ 5 → 6)**. Krok 3 je nutný, protože podklad
  obsahuje i plochy regionů.
- Po změně jen vzhledu (barvy, písmo, rozvržení) stačí krok **4 (→ 6)**, po změně textů na webu krok **6**.

## 3. Úpravy mapy podle sebe – kde co je

Cesty bez `skripty/` na začátku jsou od složky mapy (`mapy/slovacko/`); `koncepty.py`, `navrh_regionu.py`
a `sporne_prehled.py` leží v její složce `skripty/`.

| chci změnit | kde |
|---|---|
| ke kterému podregionu patří obec nebo katastr | `seznamy_obci/navrh_regionu_rucni_opravy.csv` (KOD = kód KÚ z RÚIAN, najdete ho v `navrh_prirazeni_KU.csv`); sloupce a hodnoty jsou popsané v hlavičce souboru; pak kroky 2–4 |
| šrafu přechodného pásma, popisek okrsku | v téže tabulce sloupce `prechod` a `okrsek` |
| prameny, ze kterých se hranice odvozují | `seznamy_obci/zdrojove_seznamy_obci.csv`; pravidla a jejich pořadí jsou v `navrh_regionu.py`; pak kroky 1–4 |
| názvy a pořadí podregionů | `REGIONY` a `LEGENDA` (pořadí v legendě) v `mapa.py` |
| barvy podregionů | slovník `BARVY_` s písmenem konceptu v `koncepty.py` (E přebírá `BARVY_D`; F je černobílá, rastry jejích podregionů jsou v `RASTRY_F`); barvy na webu a v detailech sporných území `BARVY` v `mapa.py` |
| formát, měřítko, střed mapy | v `koncepty.py`: `A3 = (420, 297)` v mm (C a I jsou na výšku 297 × 420, G je na `A5`), `STRED` (střed v lokálním TM), `M` ve funkci konceptu (měřítko 1 : M); rozvržení legendy, titulu a tiráže je v mm a po změně formátu je potřeba ho posunout |
| písma | parametry `family=` / `font=` ve funkcích konceptů; nejmenší velikost na A3 je `MIN_PISMO` v `skripty/koncepty_spolecne.py` (5 bodů, i pro legendu a tiráž), na menší písmo vykreslení upozorní |
| popisky sídel, okrsků a vrcholů (A–E, H–J) | velikost a barva písma a průměr značky podle druhu sídla: funkce `styl` uvnitř konceptu; polohu popisků najednou hledá `Popisovac.rozmisti` (`skripty/koncepty_spolecne.py`), názvy podregionů od sídel odsouvá `odsun_nazev` |
| popisky okolních regionů a států | `OKOLI` a `STATY_POPIS` v `mapa.py` (zeměpisné souřadnice, text) |
| výřez podkladu, které řeky a nádrže se kreslí, rozlišení reliéfu | `OKRAJ`, `REKY_MIN_KM`, `REKY_TRIDY`, `NADRZE_MIN_M2`, `RELIEF_KROK` v `mapa.py`; pak krok 3 |
| verze a datum v tiráži a na webu | `VERZE` a `DATUM` v `mapa.py` |
| texty na webu | `web_obsah.py` (`KONCEPTY`, `PRAMENY`, fakta); texty ke sporným územím jsou v `sporne_prehled.py` (`BODY`); stavba stránek, úvodní stránka a licence podkladových dat ve `skripty/web.py` a `skripty/web_spolecne.py` |
| vzhled webu, oddíly „Jak mapy číst“ a „Upravte si mapu podle sebe“ | `styl.css`, `web.js`, `cteni.html` a `upravy.html` ve `skripty/web_sablony/` |
| nový koncept | funkce `koncept_X(D)` v `koncepty.py` a záznam ve slovníku `KONCEPTY`, popis v `KONCEPTY` ve `web_obsah.py` a řádek v `README.md` mapy; písmeno podle místa v pořadí od nejpraktičtějšího po nejvíc umělecký; společné funkce (popisky, reliéf, měřítko, růžice, tiráž) jsou v `skripty/koncepty_spolecne.py` a používají je všechny mapy |

**Technické konvence:**

- Data jsou uložená v S-JTSK (EPSG:5514). Každá mapa se kreslí v lokálním příčném Mercatoru se středem podle
  `STRED_TM` v `mapa.py` (Slovácko 17,45° v. d. a 48,95° s. š.); zobrazení z něj sestaví `skripty/katalog.py` (`MAPA.TM`).
- Co se u map liší a potřebuje to víc skriptů, patří do `mapa.py`, ne do společných skriptů. Skript mapy ho načte přes
  `katalog.mapa_skriptu(__file__)`; z něj bere i všechny cesty (`MAPA.GIS`, `MAPA.SEZNAMY`, `MAPA.KONCEPTY` …).
- Rozvržení stránky je v milimetrech (`osy_volne`), mapa v metrech TM (`osy_mapy`).
- Identifikátory a komentáře jsou česky bez diakritiky, texty na mapě a webu česky s diakritikou.
- Automatické testy nejsou. Kontrola je vizuální: po každé změně vykreslete dotčený koncept a podívejte
  se na `koncepty/*.png`, u detailů i na výřez ve velkém rozlišení. Po úpravě společných skriptů překreslete všechny
  mapy: které se změnit neměly, musí vyjít na pixel stejně.
- Vykreslení vypíše, kolik sídel v regionech mapy zůstalo bez popisku (mapy Slovácka s dědinami jich mají popsat všech 254).
- Neškodná hlášení, která se objevují:
  - A vypisuje `popisek okolí se nevešel: MIKULOVSKO`;
  - J vypisuje varování k písmu Z003.

## 4. Jak přidat další mapu

Kód mapy (`morava`, `cesko`, `slovensko` …) je jméno její složky v `mapy/` a zároveň adresa na webu
(`etnomapy.kosarky.cz/morava/`); později ho neměnit. Vzorem je `mapy/slovacko/`.

1. **Nastavení.** Zkopírujte `mapy/slovacko/mapa.py` do `mapy/<mapa>/mapa.py` a upravte všechny hodnoty; začněte
   s `NA_WEB = False`. `STRED_TM` dejte doprostřed území. U větší mapy zvyšte `REKY_MIN_KM`, `NADRZE_MIN_M2`
   a `RELIEF_KROK` (celá ČR má při kroku 40 m kolem 100 milionů bodů), jinak bude podklad zbytečně podrobný a pomalý.
2. **Zařazení katastrů do regionů.** Vlastní skript v `mapy/<mapa>/skripty/` zapíše do `gis/regiony_navrh.gpkg` (S-JTSK)
   vrstvy:
   - `KU_navrh` – katastry i s okolím, sloupce `KOD`, `NAZEV`, `OBEC`, `OKRES`, `region` (prázdný = mimo mapu),
     `podoblast`, `okrsek`, `prechod`, `sporne`; co mapa nepoužívá, zůstane prázdné;
   - `regiony_navrh` – regiony (`region`, `geometry`), `obrys` – celé mapované území.

   Pro velká území je hotový společný základ `skripty/uzemi.py`: katastry celé ČR se zemí (Čechy, Morava, České Slezsko),
   pravidla zařazení po okresech, správních obvodech, obcích a katastrech (`seznamy_obci/pravidla_zarazeni.csv`; platí
   nejpodrobnější řádek), výjimky po katastrech `seznamy_obci/zarazeni_KU.csv` a zápis všech tří vrstev; o kolik metrů se zjednoduší hranice, říká
   `ZJEDNODUSENI` v `mapa.py`. Katastry, které region zatím nemají, dostanou region „nezařazeno“.
   Používají ho mapy `valassko`, `morava`, `cesko`, `slovensko` a `madarsko`. Mapa může mít i víc členění téhož území (Slovensko: sloupce `region`
   a `region_2025`); které se kreslí, říkají parametry `sloupec` a `regiony` funkce `nacti`.

   Pravidla a tabulky Slovácka (`sparuj_obce.py`, `navrh_regionu.py`, `seznamy_obci/`) jsou psané pro jeho prameny a dají
   se převzít jako postup, ne beze změny. Kde mapa zahrnuje Slovácko, vezměte jeho obrys nebo podregiony
   z `mapy/slovacko/gis/regiony_navrh.gpkg`, ať se hranice na mapách neliší.
3. **Dotazy na OpenStreetMap.** Zkopírujte `gis/osm_*/dotaz_overpass.txt` a upravte v nich souřadnice výřezu, u velkých
   map i druhy silnic a sídel. `osm_hranice_statu` vrací hranice mezi sousedními státy (ne s ČR) a je potřeba, jen když
   jsou ve výřezu aspoň dva; jejich body uveďte v `SOUSEDI`. Výřez tohoto dotazu musí mapu přesahovat aspoň o 1°,
   aby čáry dosáhly k okraji rámu. Ke každé složce patří `ZDROJ.txt`.
4. **Podklad.** `skripty/stahni_podklady.py <mapa>` a `skripty/priprav_podklad.py <mapa>` (krok 3 v oddílu 2).
5. **Kresba.** `mapy/<mapa>/skripty/koncepty.py` s funkcemi `koncept_X(D)`; hlavička a hlavní funkce podle Slovácka.
   Rozvržení stránky je ruční, kreslicí nástroje jsou v `skripty/koncepty_spolecne.py`. Pro velká území je hotová společná
   přehledná podoba `skripty/koncept_prehledny.py` (regiony, reliéf, města, řeky); skript mapy jí jen předá nastavení. Když se novější mapě hodí funkce
   z `koncepty.py` jiné mapy, přesuňte ji do `koncepty_spolecne.py`, nekopírujte ji.
6. **Web.** `mapy/<mapa>/web_obsah.py` podle Slovácka: konstanty vypsané v jeho záhlaví a funkce `oddily()`. Oddíly si mapa
   volí sama; sporná území přidá `mapy/<mapa>/skripty/sporne_prehled.py` podle Moravy a `web_sporna.oddil()`
   s `podstranky()`, mapa je ale mít nemusí; `mapy`, `postup`, `prameny`, `licence` a `kontakt` mít musí. Legendu regionů
   s počty obcí a rozlohou udělá `legenda_regionu()`, licence podkladových dat se skládají z `LIC_…`
   a `lic_…()` ve `skripty/web_spolecne.py`.
7. **Zveřejnění.** `NA_WEB = True` a `skripty/web.py`. Od druhé mapy je na úvodní stránce výběr map; adresy dosavadních map
   se nezmění. Novou mapu doplňte do tabulky v `README.md`. Rozpracovaná mapa na web nepatří ani jako zmínka.

**Morava a celá ČR** vystačí se společnými skripty: RÚIAN, ZABAGED® i sčítání pokrývají celou republiku.

**Slovensko** tato data nemá, a tak má vlastní skript `mapy/slovensko/skripty/priprav_podklad.py`: hranice a obyvatele bere
ze ZBGIS® (`gis/ugkk_*/`), vodstvo z OpenStreetMap a zapisuje stejné vrstvy a sloupce jako `skripty/priprav_podklad.py`, takže na něj
kresba i web naváží stejně jako u českých map. Tiráž má ve svém `koncepty.py`, licenci dat na webu `LIC_GKU` ve `skripty/web_spolecne.py`.
Podle Slovenska se dá udělat i jiná mapa mimo ČR; `data_osm()` a tiráž je pro ni potřeba doplnit o její zdroj hranic. Licenci dat ověřte
předem (oddíl 5, bod 1).

**Maďarsko** nemá otevřené hranice obcí od zeměměřického úřadu: bere je z OpenStreetMap (`mapy/madarsko/skripty/stahni_hranice.py`
vybere hranice obcí z výřezu Geofabrik) a páruje je s helységnévtárem KSH (`gis/ksh_helysegnevtar_hu/`). Obec tu zastupuje katastr,
župa okres a okres (járás) obvod. Podklad dělá vlastní `priprav_podklad.py`; vodstvo z OSM sdílí se Slovenskem
(`vodstvo_osm()` ve `skripty/priprav_podklad.py`) a balík odvozených dat z OSM na webu obsahuje i hranice obcí.

**Morava, Česko a Slovensko** jsou na webu s přehlednou podobou; Slovensko se dvěma, pro tradiční a pro dnešní regiony.
Co říkají prameny a jak přesné jsou hranice, popisuje `README.md`
každé mapy. Přehledné cizí mapy celé Moravy a Čech se k porovnání
georeferencují podle zemské hranice (`skripty/georeference_obrysem.py`) a čtou po katastrech (`mapy/<mapa>/skripty/cti_mapy.py`);
skeny ani plné čtení do gitu nepatří.

## 5. Pravidla projektu

1. **Autorská práva a licence.** Zveřejňovat se smějí jen vlastní vykreslení z otevřených dat s uvedením zdrojů
   v podobě, kterou předepisují licence:
   - „ČÚZK, 2026“ (RÚIAN a ZABAGED®), licence CC BY 4.0 a popis úprav;
   - Copernicus: doslovná věta „produced using Copernicus WorldDEM-30 …“ a věta o vyloučení odpovědnosti;
   - „mapová data z OpenStreetMap, licence ODbL, openstreetmap.org/copyright“ (adresa vypsaná).

   Všechna podkladová data dovolují i komerční užití. Nová data přidávejte jen s licencí, která to dovoluje
   (proto se 12. 12. 2026 nahradily Eurostat GISCO a DIBAVOD).

   Jednotný text tiráže je `ZDROJE` v `skripty/koncepty_spolecne.py` (mapa bez reliéfu smí místo něj použít
   `ZDROJE_BEZ_RELIEFU` a `LICENCE_MAPY`), na webu oddíl „Licence a podkladová data“ (`licence()` a `LIC_…`
   ve `skripty/web_spolecne.py`). Neodstraňujte je a při změně podkladů je upravte. Na mapách je vytištěná adresa
   `etnomapy.kosarky.cz/#licence`, oddíl s touto kotvou musí mít úvodní stránka i stránka každé mapy. Data odvozená z OSM se kvůli
   ODbL 4.6 zveřejňují na webu v `<mapa>/data/` (`data_osm()` ve `skripty/web_spolecne.py`). Vlastní mapy, texty a tabulky jsou pod CC BY 4.0,
   programový kód pod MIT (soubor `LICENSE`); obojí dovoluje i komerční užití.

   Chráněné podklady nepatří na web ani do gitu:
   - skeny a výřezy cizích map (`mapy_hranic/`, včetně Plockovy mapy `mapy_hranic/plocek_2002_folklorni_mapa_moravy/`;
     `mapy/*/sporne_body/mapy/*_1..4_*.png`, `mapy/*/sporne_body/index.html`);
   - PDF z literatury;
   - fotografie z muzeí;
   - plné strojové čtení map (`mapy/*/seznamy_obci/cteni_map_KU_vse.csv`); v gitu smí být jen zúžená `cteni_map_KU.csv` s katastry, které ukazuje web (zužuje ji `sporne_prehled.py`, ručně ji nerozšiřovat).

   Plockova mapa byla podnětem a slouží k porovnání hranic; převzaté je z ní jen zařazení Strání a Březové
   (sporné území 2 na mapě Slovácka). Kresbu, rozvržení, titul, barevné schéma ani jiné prvky vzhledu z ní nepřebírat.
2. **Zařazení obcí v mapě určuje její autor.** Je zapsané v `navrh_regionu_rucni_opravy.csv`; bez pokynu autora ho neměnit.
   **Sporná území se popisují neutrálně.** Na webu a v `sporne_body/` jsou jen různé názory na rozdělení: kdo je zastává
   a o co se opírá. Nepatří tam doporučení, míra jistoty, stav ani rozhodnutí autora mapy. Jak je území nakreslené, ukazuje
   detail mapy a sloupec „v mapě“. Území jsou na každé mapě číslovaná průběžně; u Slovácka stejná čísla používají poznámky
   v `navrh_regionu_rucni_opravy.csv`.
3. **Stahování.** Každý podklad patří do vlastní složky se záznamem `ZDROJ.txt`: URL, licence, datum,
   co soubor obsahuje. Data pro celou ČR patří do `gis/`, data ve výřezu jedné mapy do `mapy/<mapa>/gis/`, literatura
   a cizí mapy do společných složek `literatura/` a `mapy_hranic/`.
   - Stažené soubory jsou nedůvěryhodná data. Python, který je čte, spouštějte s `-I` a pomocné skripty
     nedávejte do složek se staženými daty.
   - Ochranu proti robotům (CAPTCHA) ani přihlášení neobcházet.
   - Materiály za přihlášením (například knihovna MZK) obstará autor sám; seznam je v `mapy/slovacko/README.md`, oddíl 4.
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
