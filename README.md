# Etnomapa Slovácka – podklady pro vektorový plakát

Cíl: vektorová mapa etnografických podregionů Slovácka pro tisk na velký plakát. Podnětem byla „Folklorní mapa
Moravy“ (J. Plocek, Gnosis Brno 2002, soubor `mapa moravy.png`); kresba a rozvržení jsou vlastní.

Stav ke 2026-12-11: sesbírané podklady, mapová data a první tabulka obec → podregion podle pramenů.
Samotná mapa ještě není nakreslená.

---

## 1. Doporučené mapové zobrazení

| zobrazení | sbíhavost poledníků uprostřed Slovácka | poznámka |
|---|---|---|
| **S-JTSK / Křovák East-North (EPSG:5514)** | −5,5° | nativní pro všechna česká data (RÚIAN, GISTRALIK, mapa Malach–Válka); vzhled českých atlasů včetně Plockovy mapy (Morava je mírně „pootočená“) |
| **lokální příčný Mercator** `+proj=tmerc +lat_0=48.95 +lon_0=17.45 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m` | 0,0° | sever přesně nahoru, zkreslení nulové; **doporučeno pro samostatný plakát Slovácka** |
| UTM 33N (EPSG:32633) | +1,9° | standardní alternativa |
| ETRS89-LAEA (EPSG:3035) | +5,7° | spíš pro celoevropské mapy |

Na ploše asi 100 × 62 km se všechna konformní zobrazení liší jen pootočením. Délkové zkreslení
je všude pod 0,05 %. Data proto nechávám v S-JTSK (EPSG:5514) a zobrazení se zvolí až při sazbě (QGIS → vlastní CRS).

**Rozsah a měřítko.** KÚ uvedená v pramenech zabírají ~2 980 km² (wiki uvádí 2 500–3 000 km²)
a mají rozsah 99,8 × 62,3 km. Obdélník v S-JTSK: `-598715, -1227296, -498884, -1165018`.
Měřítka při orientaci na šířku a okraji 6 cm na legendu:

| formát | měřítko | výška mapového pole |
|---|---|---|
| A1 841×594 | ~1 : 155 000 | 479 mm |
| B1 1000×707 | ~1 : 127 000 | 584 mm |
| A0 1189×841 | ~1 : 105 000 | 710 mm |
| B0 1414×1000 | ~1 : 86 000 | 859 mm |

Pro A0/B0 stačí RÚIAN (hranice v plném rozlišení) a DIBAVOD (vodstvo 1 : 10 000).
Pro reliéf se hodí Copernicus DEM 30 m.

**Doporučený postup.** Podregiony skládat z **katastrálních území** (ne z obcí). Starší
prameny uvádějí dnes sloučené vesnice a velká města (Uh. Brod, Kyjov, Břeclav) mají části
v různých podregionech. Hranice pak vzniknou rozpuštěním (dissolve) KÚ podle přiřazení.
Na plakátu je lze změkčit nebo „rozmazat“ do zubatých
a přechodových hranic.

---

## 2. Obsah adresáře

### `gis/` – mapová data
| složka | obsah | zdroj / licence |
|---|---|---|
| `cuzk_ruian_cr_shp/rozbaleno/1/` | hranice celé ČR v plném rozlišení, S-JTSK: `OBCE_P`, `KATUZE_P` (katastrální území), `OKRESY_P`, `ORP_P`, `VUSC_P` (kraje), `STATY_P`, `ZSJ_P` … | ČÚZK RÚIAN, https://services.cuzk.gov.cz/shp/stat/epsg-5514/1.zip, CC BY 4.0 |
| `copernicus_dem_glo30/` | digitální model povrchu 30 m, dlaždice N48–49 / E016–018, pokrývá i SK a AT; na stínovaný reliéf | Copernicus DEM GLO-30, © DLR/Airbus, volná licence Copernicus |
| `slovacko_KU_zdroje.gpkg` | **pracovní vrstva:** 850 KÚ v okresech HO, BV, UH, ZL, KM, VY, BO s atributy podle pramenů (viz kap. 3); otevřít v QGIS | vytvořeno skriptem `skripty/sparuj_obce.py` |

Data200 (ČÚZK) se nepoužívají.
Lze je stáhnout ručně z https://geoportal.cuzk.gov.cz (vrstva Vodstvo, Sídla, Reliéf). RÚIAN a DIBAVOD je ale zastanou.

### `mapy_hranic/` – obrazové podklady hranic (rastry k georeferenci / porovnání)
- `malach_valka_2015/` – **nejdůležitější odborný podklad.** R. Malach, M. Válka: *Etnografická
  a kulturně-geografická diferenciace a rajonizace Moravy a Slezska* (MU Brno 2015,
  1 : 900 000), 9919 × 7019 px, 600 dpi. Vyznačuje Slovácko a podoblasti Podluží, Horňácko,
  Kopanice, Hanácké Slovácko a Luhačovské Zálesí (šrafy). Hranice odpovídají stavu
  2. pol. 19. a začátku 20. stol. Dolňácko na Kyjovsko, Strážnicko apod. nedělí.
  Obsahuje i hranici oblasti německy mluvícího obyvatelstva. `vyrez_Slovacko.png` = detail.
- `seckova_2007/` – mapy z DP L. Sečkové (UP Olomouc 2007): vymezení podle Koristky 1861,
  Dudíka 1873, **podoblasti podle kroje (Niederle 1923)**, rozšíření krojů (Tarcalová 2005),
  oblast verbuňku (NÚLK), nářečí (Trávníček 1926), mentální mapy, vinařská podoblast aj.
- `jabornik_2013_podluzi/` – DP L. Jaborníka (JČU 2013): Podluží podle respondentů,
  **syntéza etnografických map** (superpozice) a 6 zdrojových map Podluží.
- `nareci/` – mapy moravských nářečí z Wikimedia Commons (slovácká podskupina).
- `wikimedia_commons/` – schéma Slovácka, regiony Moravy podle Plocka (**SVG**), Haná, MAS
  Východní Slovácko; licence v `ZDROJE_licence.txt`.
- `historicke_mapy/` – Komenského mapa Moravy 1627 (8575 px, public domain; historické názvy krajů,
  např. Zálesí). Hodí se i jako ozdoba plakátu.
- `nahled_KU_Niederle_a_pocet_zdroju.png` – kontrolní náhled pracovní vrstvy.

### `literatura/`
- `2007_Seckova_…pdf` – *Slovácko a moravští Slováci: pokus o vymezení pojmu* (DP UPOL); přehled
  všech historických vymezení, přílohy s Niederleho seznamy obcí.
- `2013_Jabornik_…pdf` – *Geograficko-etnografická charakteristika regionu Podluží* (DP JČU).
- `Gistralik_02_Malach_Valka_2015_…pdf` – mapa rajonizace s doprovodným textem.
- `narodopisna_revue/` – Národopisná revue (NÚLK):
  - 2014/3 Drápala & Pavlicová, *Etnografická rajonizace* (Slovácko a moravské Záhoří);
  - 1996/1 Jeřábek, *Hanácké Slovácko a hanáčtí Slováci* (vymezení podle *Moravského Slovenska*);
  - 1998/1 číslo věnované Podluží;
  - 2015/1 Charváti a Podluží;
  - 2007/3 etnografické oblasti a rajonizace;
  - 2025/2 Šimečková, *Hranice tzv. hanáckých nářečí* (severozápadní hranice Slovácka).
- `verbunk_UNESCO/` – nominace slováckého verbuňku (NÚLK). Obsahuje slovní vymezení Slovácka
  a šest typů verbuňku podle subregionů. Mapy příloh v PDF nejsou.
- `bibliografie/` – seznam literatury k *Lidová kultura na Moravě* (Jančář 2000) a bibliografie V. Frolce.
- `2015_Mracnova_…pdf` – BP o folklorním festivalu v Tvrdonicích (okrajové).

### `seznamy_obci/`
- `Niederle1923_kroje_a_obce_dle_Seckova2007_prilohy5-7.txt` – přepis Niederleho
  (*Moravské Slovensko*, 1923): **28 krojových typů s obcemi** (skupiny A–H), Klvaňova západní hranice
  a úplný seznam obcí Moravského Slovenska podle hejtmanství. Pravopis je původní.
- `zdrojove_seznamy_obci.csv` – **všechny seznamy obcí z pramenů v jedné tabulce**
  (zdroj · kategorie · název · poznámka). Historické názvy jsem při přepisu převedl na dnešní
  (Lanštorf → Ladná, Potvorov → Poddvorov, Velká → Velká nad Veličkou, Hor./Dolněmčí → Horní/Dolní Němčí …).
  Ručně určená KÚ jsou ve sloupci `KU_explicitne`, pochybnosti ve sloupci `poznamka_parovani`.
- `parovani_zdroju_na_KU.csv` – výsledek párování každého řádku na KÚ RÚIAN.
- `matice_KU_x_zdroje.csv` – KÚ × zdroje (co o kterém KÚ říká který pramen); totéž je v `gis/slovacko_KU_zdroje.gpkg`.
- `wikipedie/` – wikitext článků cs/en/de Wikipedie (Slovácko, Dolňácko, Horňácko, Podluží, Kopanice,
  Hanácké Slovácko s hraniční linií podle Jelínkové 1984, Luhačovské Zálesí se seznamem obcí podle Václavíka …).

### `skripty/sparuj_obce.py`
Spáruje `zdrojove_seznamy_obci.csv` s KÚ a znovu vytvoří obě CSV i GPKG. Spuštění z kořene projektu:
`.venv/bin/python skripty/sparuj_obce.py`. Prostředí `.venv/` obsahuje geopandas, pyproj a matplotlib.
Když do CSV přidáte nový pramen (zdroj, kategorie, název), stačí skript spustit znovu.

---

## 3. Co se zatím z pramenů ví o hranicích podregionů

| podregion | nejlepší podklady ve složce | shoda pramenů |
|---|---|---|
| **Horňácko** | Wiki (9 obcí), Niederle D17, Malach–Válka | výborná (Velká n. V., Javorník, Nová Lhota, Kuželov, Hrubá a Malá Vrbka, Lipov, Louka, Suchov) |
| **Moravské Kopanice** | Wiki (užší i širší vymezení), Niederle E18 | užší: St. Hrozenkov, Vápenice, Žítková, Vyškovec, Lopeník; **sporné jsou Březová a Strání** (Niederle je řadí ke kroji uherskobrodskému) |
| **Podluží** | Jaborník 2013 (syntéza), DSO Region Podluží, Niederle B9 | jádro jasné; **sporné jsou Velké Bílovice, Podivín, Moravský Žižkov, Nový Poddvorov, Čejkovice** (přechod k Hanáckému Slovácku) a západ (Lednice, Valtice, Hlohovec – dříve německé) |
| **Hanácké Slovácko** | hraniční linie podle Jelínkové (wiki), Niederle H27/H28, Jeřábek NR 1996 | obrys dobře popsaný; ke Ždánsku a Klobucku přechází v Hanou |
| **Luhačovské Zálesí** | Václavík (wiki), Niederle G25/G26 | jádro jasné; **slavičsko-bojkovská oblast (G26)** je přechodová k Valašsku |
| **Dolňácko** a dělení na **Uherskohradišťsko, Strážnicko, Kyjovsko, Uherskobrodsko** | Niederle A, B7–B8, C, F; nominace verbuňku; Plockova mapa | dělení se opírá hlavně o kroje (Niederle); veřejný seznam obcí podle subregionů jsem nenašel. **Nejvíc ruční práce bude tady.** |

Návrh přiřazení Niederleho krojových typů k dnešním podregionům (jen pracovní, k posouzení):
A1–A3 → Uherskohradišťsko · A4 veselský → Uherskohradišťsko/Strážnicko (Veselsko) ·
A5–A6 → Strážnicko · B7 → Kyjovsko · B8 mutěnsko-hovoranský → Kyjovsko/Podluží (přechod) ·
B9 → Podluží · C10–C14 → Uherskobrodsko · C15–C16 → Uherskobrodsko / širší Kopanice ·
D17 → Horňácko · E18 → Kopanice · F19–F21, F23–F24 → Kyjovsko (podhorácké) · F22 buchlovský →
Uherskohradišťsko · G25 → Luhačovské Zálesí · G26 → Zálesí/Valašsko (přechod) · H27–H28 → Hanácké Slovácko.

Neztotožněné historické názvy (ověřit v Historickém lexikonu obcí): Březovice, Cerony,
Derfla, Keprník, Mladotice, Němčice (u Kyjova), Olšovec, Roketnice, Spytinov, Těšice,
Kostelany (v okr. Kyjov). Zvolenov a Znorovy jsou přiřazeny k Vnorovům, to je potřeba ověřit.

---

## 4. Materiály, které nejsou volně online

Knihy a mapy, které nejsou volně online (knihovna / DNNT / koupě):
- L. Niederle (ed.): *Moravské Slovensko* I–II (1918, 1922–23). V Krameriu MZK je pod licencí DNNT,
  přístup s průkazem čtenáře na https://dnnt.nkp.cz. Kapitola Niederle *Hranice Moravského Slovenska*
  a Klvaňa *Lidové kroje*. Přetisk Kyjov 2014.
- J. Jančář a kol.: *Lidová kultura na Moravě* (Vlastivěda moravská, 2000), včetně mapy národopisných oblastí.
- R. Jeřábek: *Etnické a etnografické skupiny a oblasti*. In: *Etnografický atlas Čech, Moravy a Slezska IV* (EÚ AV ČR 2004).
- *Lidová kultura. Národopisná encyklopedie Čech, Moravy a Slezska* (2007) – hesla regionů se seznamy obcí.
- L. Tarcalová: *Mapa krojů na Slovácku* (Slovácké muzeum 2006).
- V. Frolec: *Horňácko* (1966); A. Václavík: *Luhačovské Zálesí* (1930); Z. Jelínková: *Zavádka a skočná* (1984).
- Data200 (ČÚZK) – viz výše.

---

## 5. Další kroky
1. V QGIS otevřít `gis/slovacko_KU_zdroje.gpkg` a přes ni položit georeferencovanou mapu Malach–Válka
   (Georeferencer, S-JTSK, kontrolní body na státní hranici a soutocích řek).
2. Do `zdrojove_seznamy_obci.csv` doplnit sloupec s finálním přiřazením KÚ → podregion
   (nebo přidat samostatnou tabulku) a rozhodnout sporné obce.
3. Rozpustit KÚ podle podregionů, hranice generalizovat a vyhladit. Přidat vodstvo (DIBAVOD),
   reliéf (Copernicus DEM), sídla a okolí (GISCO).
4. Export do SVG/PDF (QGIS Layout, CMYK) a dokončení v Inkscapu: rám s ornamenty, legenda, popisky.

Licence: odvozená mapa musí uvést ČÚZK (CC BY 4.0), Copernicus, © EuroGeographics (GISCO),
VÚV TGM (DIBAVOD); u převzatých obrázků z Commons viz `ZDROJE_licence.txt`. Mapa J. Plocka
(Gnosis) je chráněná autorským právem, slouží jen k porovnání hranic.
