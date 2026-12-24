# Etnomapy – etnografické mapy

Vektorové mapy národopisných regionů pro tisk na velký plakát, kreslené vlastním kódem v Pythonu z otevřených dat,
a jejich stránka **https://etnomapy.kosarky.cz**. Každá mapa má vlastní složku v `mapy/` a vlastní část webu;
kreslicí nástroje, data pro celou ČR a web mají mapy společné.

| mapa | složka | stránka | obsah |
|---|---|---|---|
| **Slovácko** | [`mapy/slovacko/`](mapy/slovacko/README.md) | https://etnomapy.kosarky.cz/slovacko/ | devět podregionů po katastrech, dvanáct podob mapy (A–L), dvanáct sporných území s názory pramenů |
| **Valašsko** | [`mapy/valassko/`](mapy/valassko/README.md) | https://etnomapy.kosarky.cz/valassko/ | třináct podoblastí po katastrech, tři podoby mapy (A–C), čtrnáct sporných území |
| **Morava a Slezsko** | [`mapy/morava/`](mapy/morava/README.md) | https://etnomapy.kosarky.cz/morava/ | 21 regionů včetně oblastí nově osídlených po roce 1945, přehledná mapa na A3, třináct sporných území |
| **Česko** | [`mapy/cesko/`](mapy/cesko/README.md) | https://etnomapy.kosarky.cz/cesko/ | deset širších oblastí Čech s oblastmi J. Vařeky a česká část Hřebečska, Morava a Slezsko podle vlastní mapy, přehledná mapa na A3, třináct sporných území v Čechách |
| **Slovensko** | [`mapy/slovensko/`](mapy/slovensko/README.md) | https://etnomapy.kosarky.cz/slovensko/ | dvě členění: 22 tradičních etnografických regionů a 31 dnešních kulturních regionů, přehledné mapy na A3, texty slovensky, sedmnáct sporných území |
| **Maďarsko** | [`mapy/madarsko/`](mapy/madarsko/README.md) | https://etnomapy.kosarky.cz/madarsko/ | 12 národopisných regionů ve čtyřech velkých oblastech a 23 pojmenovaných skupin, přehledná mapa na A3, texty česky, jména maďarsky, sedmnáct sporných území |

Jak s projektem pracovat, jak si mapu upravit a jak přidat další,
popisuje **`AGENTS.md`**. Co se o území zjistilo a z jakých pramenů, je v `README.md` ve složce mapy.

---

## 1. Struktura projektu

```
mapy/<mapa>/             všechno, co patří jedné mapě (kód mapy = jméno složky, např. slovacko)
  mapa.py                nastavení: název, střed zobrazení, výřez, regiony, barvy, popisky okolí, řeky; NA_WEB
  web_obsah.py           texty a oddíly stránky mapy na webu
  README.md              rešerše: prameny, co se ví o hranicích, obsah složky
  skripty/               vlastní skripty: zařazení katastrů, kresba podob mapy, sporná území
  seznamy_obci/          tabulky pramenů a zařazení katastrů
  sporne_body/           sporná území: názory pramenů, doklady, přehled
  gis/                   data ve výřezu mapy a mezivýsledky
  koncepty/              vykreslené mapy (PNG, PDF, SVG; mimo git)
skripty/                 společné skripty
  katalog.py             seznam map, cesty a zobrazení
  stahni_podklady.py     stáhne podklady jedné mapy
  priprav_podklad.py     z podkladů připraví vrstvy pro kreslení
  koncepty_spolecne.py   kreslicí nástroje: popisky, reliéf, měřítko, tiráž
  sporna_uzemi.py        sporná území: výběr katastrů, detailní mapy, tabulky a PREHLED.md (web_sporna.py = jejich stránky)
  web.py                 sestaví celý web (web_spolecne.py = společné části stránek, licence)
  web_sablony/           styl, skript stránky, písma a oddíly úvodní stránky „Jak mapy číst“ a „Upravte si mapu podle sebe“
gis/                     stažená data společná všem mapám (RÚIAN, výškový model, sčítání)
literatura/              prameny; mapy_hranic/ = cizí mapy k porovnání hranic (většinou pokrývají celou Moravu)
web/                     vygenerovaný web (mimo git)
```

## 2. Postup od pramenů po web

Spouští se z kořene projektu přes `.venv/bin/python -I …` (prostředí má geopandas, rasterio, scipy, matplotlib):

1. `mapy/slovacko/skripty/sparuj_obce.py` – spáruje seznamy obcí z pramenů s katastry;
2. `mapy/slovacko/skripty/navrh_regionu.py` – zařadí katastry do podregionů;
3. `skripty/stahni_podklady.py slovacko` a `skripty/priprav_podklad.py slovacko` – podklad ve výřezu mapy;
4. `mapy/slovacko/skripty/koncepty.py` – vykreslí podoby mapy;
5. `mapy/slovacko/skripty/sporne_mapy.py` a `sporne_prehled.py` – detaily a přehled sporných území;
6. `skripty/web.py` – sestaví `web/`.

Vstupy, výstupy a co spustit po které změně, je v `AGENTS.md` (oddíl 2).

## 3. Společná data (`gis/`)

| složka | obsah | zdroj / licence |
|---|---|---|
| `cuzk_ruian_cr_shp/rozbaleno/1/` | hranice celé ČR v plném rozlišení, S-JTSK: `OBCE_P`, `KATUZE_P` (katastrální území), `OKRESY_P`, `ORP_P`, `VUSC_P` (kraje), `STATY_P`, `ZSJ_P` … | ČÚZK RÚIAN, https://services.cuzk.gov.cz/shp/stat/epsg-5514/1.zip, CC BY 4.0 |
| `copernicus_dem_glo30/` | digitální model povrchu 30 m na stínovaný reliéf, dlaždice 1° × 1°; stahují se jen ty, které mapa potřebuje (Slovácko N48–49 / E016–018) | Copernicus DEM GLO-30, © DLR/Airbus, volná licence Copernicus |
| `csu_sldb2021_zsj/` | počet obyvatel a obydlených bytů ze sčítání 2021 za části obcí a základní sídelní jednotky celé ČR, CSV se schématem; `priprav_podklad.py` je sečte po katastrech (ZSJ → KÚ podle RÚIAN `ZSJ_P`) do sloupce `obyv` vrstvy `ku` | ČSÚ, Výsledky sčítání 2021 – otevřená data, https://csu.gov.cz/produkty/vysledky-scitani-2021-otevrena-data, CC BY 4.0 a podmínky ČSÚ (viz `ZDROJ.txt`) |

Vodstvo ze ZABAGED a data z OpenStreetMap se stahují jen ve výřezu mapy do `mapy/<mapa>/gis/`.
Všechno kromě RÚIAN stáhne `skripty/stahni_podklady.py <mapa>`. Soubory, které už existují, přeskočí; `--suchy` jen
vypíše, co by stáhl a kam. RÚIAN (SHP do `gis/cuzk_ruian_cr_shp/rozbaleno/1/`) se stahuje ručně z adresy v tabulce.
Chybí-li něco, `priprav_podklad.py` to vypíše a odkáže na tento skript.

Data200 (ČÚZK) se nepoužívají. Jsou na https://geoportal.cuzk.gov.cz (vrstva Vodstvo, Sídla, Reliéf); RÚIAN a ZABAGED
je zastanou.

## 4. Web

`skripty/web.py` vytvoří pro každou mapu s `NA_WEB = True` složku `web/<mapa>/` (stránka, zmenšené obrázky, PDF, data)
a úvodní stránku `web/index.html`: náhled každé mapy, oddíly „Jak mapy číst“ a „Upravte si mapu podle sebe“, licence a kontakt; stránky map na sebe navzájem odkazují. Odkazy na oddíly
někdejší úvodní stránky (`/#sporne`) vedou na stránku Slovácka. Kdyby byla na webu jediná mapa, úvodní stránka na ni přesměruje.

- Texty stránky mapy jsou v `mapy/<mapa>/web_obsah.py`, stavba stránek ve `skripty/web.py`, společné části (listy map, legenda
  regionů, záhlaví, patička) a texty licencí podkladových dat ve `skripty/web_spolecne.py`.
- Styl `styl.css`, skript `web.js` (zvětšení mapy, hledání obce, lišta sporných území), oddíly úvodní stránky „Jak mapy číst“
  (`cteni.html`) a „Upravte si mapu podle sebe“ (`upravy.html`) a písma jsou ve `skripty/web_sablony/`. Bez JavaScriptu je na stránkách všechno kromě hledání obce.
- Písma Libre Franklin a Yrsa (SIL Open Font License 1.1) se načítají z webu samotného, ne z cizích serverů.
- Stránka Slovácka má v záhlaví hledání obce: seznam katastrů `web/slovacko/obce.js` se zapisuje z vrstvy `ku` podkladu mapy,
  u sporných katastrů s číslem území, na které výsledek odkazuje.
- Odkaz na PDF ukazuje velikost souboru. Úvodní stránka má pro menší mapy náhled `*_maly.jpg` (560 px), prohlížeč si vybere podle šířky.
- Stránky se dají vytisknout: `@media print` ve `styl.css` vynechá navigaci, hledání a tlačítka.
- Stránka každé mapy ukazuje přehled sporných území, podrobně jsou na podstránce `web/<mapa>/sporna/`. Starší odkazy
  `/slovacko/#uzemi-5` na ni vedou dál. Podstránka se skládá z textů v `mapy/<mapa>/skripty/sporne_prehled.py` (názory pramenů
  a doklady) a z vlastních detailních map `sporne_body/mapy/*_0_navrh.png`; překryvy cizích map se na web nekopírují.
- Na mapách je vytištěná adresa `etnomapy.kosarky.cz/#licence`: oddíl `licence` proto musí mít úvodní stránka i stránka
  každé mapy.
- Ve složce `web/<mapa>/data/` jsou kvůli ODbL 4.6 data odvozená z OpenStreetMap (GeoPackage), dotazy Overpass, skript
  `priprav_podklad.py` a nastavení `mapa.py`.
- `web/img`, `web/pdf` a `web/data` jsou odkazy do `web/slovacko/`, aby platily adresy z doby, kdy web nabízel jen
  Slovácko.
- Logo v záhlaví je v `logo/etnomapy.svg`. Ze symbolu `logo/znak.svg` vytváří `skripty/web.py` favicon
  ve formátech SVG a ICO i ikony PNG pro mobilní zařízení.

Kontakt pro návrhy a dotazy: etnomapy@kosarky.cz. Nasazení: obsah složky `web/` nahrát na webový server, např.
`rsync -az --delete web/ <server>:<cesta>/` (nejdřív zkušebně s `-n --itemize-changes`). Stránka je veřejná
a indexovatelná, bez osobních údajů (kromě kontaktní adresy projektu).

---

## 5. Úpravy, tisk a licence
- **Jiné zařazení obcí:** zapsat do `mapy/slovacko/seznamy_obci/navrh_regionu_rucni_opravy.csv` a spustit kroky 2–6. Nové
  prameny ke sporným územím se doplňují do textů v `mapy/<mapa>/skripty/sporne_prehled.py`. Podrobný návod je v `AGENTS.md`.
- **Prameny:** které jsou přečtené a které ne, uvádí `mapy/slovacko/sporne_body/PREHLED.md`.
- **Tisk:** PDF jsou vektorová a dají se zvětšit na A1 až B0; jen stínovaný reliéf a textura papíru jsou vložené
  obrázky, při velkém zvětšení měkčí než kresba. Nejmenší písmo (popisky, legenda i tiráž) má na A3 5 bodů, aby se dalo
  přečíst i z běžné kancelářské tiskárny; na A4 už je drobné, tam se hodí mapa G. Barvy jsou v RGB; pokud tiskárna žádá CMYK, je potřeba PDF převést.

Licence repozitáře je v `LICENSE`: programový kód MIT, mapy, texty a tabulky CC BY 4.0.
Odvozená mapa musí uvést zdroje v podobě, kterou předepisují licence: „ČÚZK, 2026“ (RÚIAN a ZABAGED®,
CC BY 4.0, s popisem úprav), Copernicus (doslovná věta a vyloučení odpovědnosti) a OpenStreetMap (ODbL s vypsanou
adresou openstreetmap.org/copyright), u mapy K i ČSÚ (CC BY 4.0), u Slovenska ZBGIS® (GKÚ Bratislava, CC BY 4.0) a u Maďarska
KSH („Forrás: KSH“, CC BY 4.0). Všechna podkladová data od 12. 12. 2026 dovolují i komerční užití (GISCO
a DIBAVOD byly nahrazeny). Jednotný
text pro mapy z těchto dat je `ZDROJE` v `skripty/koncepty_spolecne.py`. Mapa J. Plocka (Gnosis) je chráněná autorským právem; byla podnětem k projektu a slouží k porovnání hranic, převzaté je z ní
jen zařazení Strání a Březové (sporné území 2 na mapě Slovácka).
Sloupce se čtením cizích map (Plocek 2002, Jeřábek, Malach–Válka 2015, Vařeka) v `mapy/*/seznamy_obci/cteni_map_KU.csv`, v tabulkách „Po katastrech“ v `mapy/*/sporne_body/PREHLED.md` a na webu jsou orientační strojové čtení, ne údaje autorů map, a licence projektu se na ně nevztahuje.
Nevztahuje se ani na zařazení maďarských obcí do středních regionů podle mapy B. Borsose a na výčty obcí převzaté z maďarské
Wikipedie (CC BY-SA 4.0) v `mapy/madarsko/seznamy_obci/`; přesně to uvádí `LICENSE`.

---

## 6. Verzování (git)
V gitu je vlastní práce: skripty, nastavení a texty map (`mapa.py`, `web_obsah.py`), tabulky obcí a katastrů
(`mapy/*/seznamy_obci/`), doklady a přehledy ke sporným územím (`mapy/*/sporne_body/*.csv`, `*.md`), georeference
zdrojových map, poznámky a `requirements.txt` (balíčky prostředí `.venv`).
Textové výstupy skriptů (CSV, přehledy) v gitu jsou také, aby bylo v rozdílech vidět, co se změnilo
(např. které katastry přešly do jiného podregionu v `navrh_prirazeni_KU.csv`).

Mimo git (viz `.gitignore`, pravidla platí pro každou mapu stejně):
- **stažené podklady** – `literatura/`, `mapy_hranic/`, surová data v `gis/*/` a `mapy/*/gis/*/`,
  texty stránek a Wikipedie v `mapy/*/seznamy_obci/`; z nich je v gitu jen záznam,
  odkud jsou (`ZDROJ*.txt`, `ZDROJE*`, dotazy Overpass `dotaz_overpass.txt`);
- **vykreslené výstupy** – `web/`, `mapy/*/koncepty/`, `mapy/*/sporne_body/mapy/`, `mapy/*/sporne_body/index.html`;
- **odvozená binární GIS data** – `mapy/*/gis/*.gpkg`, `mapy/*/gis/*.npz`;
- **plné strojové čtení chráněných map** – `mapy/*/seznamy_obci/cteni_map_KU_vse.csv`; v gitu je jen zúžená
  `cteni_map_KU.csv` s katastry, které ukazuje web.

Repozitář se zveřejňuje jen přes `git push` nebo z čistého klonu, nikdy kopií složky: ve složce leží i skeny map, plné čtení map a další místní soubory. Před zveřejněním projít `git ls-files`.

Obnova na novém stroji: stáhnout podklady podle záznamů o zdrojích, `python3 -m venv .venv &&
.venv/bin/pip install -r requirements.txt`, pak skripty v pořadí podle oddílu 2 výše. `web.py` potřebuje ImageMagick
(`magick`).
