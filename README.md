# Etnomapa Slovácka – podklady pro vektorový plakát

Cíl: vektorová mapa etnografických podregionů Slovácka pro tisk na velký plakát. Podnětem byla „Folklorní mapa
Moravy“ (J. Plocek, Gnosis Brno 2002, soubor `mapy_hranic/plocek_2002_folklorni_mapa_moravy/mapa moravy.png`);
kresba a rozvržení jsou vlastní.

Stav ke 2026-12-11: do mapy jsou zapracované předběžné návrhy ke sporným bodům (viz `seznamy_obci/navrh_regionu_rucni_opravy.csv`) a koncepty jsou překreslené. Dál: sesbírané podklady, podklady k rozhodnutí sporných bodů, pracovní přiřazení katastrů k podregionům, **devět konceptů
vzhledu mapy** (A–F z 11. 12., G–I z 12. 12. 2026) (`koncepty/`) a veřejná stránka **https://etnomapa.kosarky.cz** s koncepty, zajímavostmi
a spornými body. Vzhled zatím rozhodnutý není; finální mapa nakreslená není. Ze sporných bodů je rozhodnutý bod 1
(Veselsko a Ostrožsko: ponechat, jak je zapracováno); body s vysokou jistotou návrhu (9b, 11 a části bodů 3, 4 a 7)
jsou označené jako vyřešené (`STAV` a `VYRESENE_KU` ve `skripty/sporne_prehled.py`). Popis a doklady zůstávají
u všech bodů i na webu.

**Podklady k rozhodnutí sporných bodů** jsou v adresáři **`sporne_body/`**: otevřít `sporne_body/index.html`
(nebo `PREHLED.md`). Ke každému bodu jsou tam varianty s důkazy pro a proti, výřezy čtyř zdrojových map
s hranicemi katastrů, můj návrh a tabulka po katastrech.

Druhé kolo sběru podkladů (seznamy obcí NÚLK, Jeřábkova mapa, Boháč 1922, Bartoš 1886, staré mapy, ornamenty)
popisují oddíly „Podklady druhého kola“ (kap. 2), „Co přineslo druhé kolo“ (kap. 3) a „Nalezeno, ale nestaženo“ (kap. 4);
dřív to byl samostatný soubor `DOPLNKY_2.md`.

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

Pro A0/B0 stačí RÚIAN (hranice v plném rozlišení) a ZABAGED (vodstvo 1 : 10 000).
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
| `zabaged_vodstvo/` | vodní toky s názvem a vodní plochy nad 0,1 km² v okně mapy, S-JTSK, GeoJSON (stahuje `skripty/stahni_podklady.py`) | ČÚZK ZABAGED®, https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer, CC BY 4.0 |
| `osm_hranice_statu/` | hranice Slovensko–Rakousko (cesty sdílené oběma státními relacemi); spolu s hranicí ČR z RÚIAN dává okolní státy (stahuje `skripty/stahni_podklady.py`) | OpenStreetMap přes Overpass API, © přispěvatelé OSM, ODbL |
| `copernicus_dem_glo30/` | digitální model povrchu 30 m, dlaždice N48–49 / E016–018, pokrývá i SK a AT; na stínovaný reliéf (stahuje `skripty/stahni_podklady.py`) | Copernicus DEM GLO-30, © DLR/Airbus, volná licence Copernicus |
| `slovacko_KU_zdroje.gpkg` | **pracovní vrstva:** 850 KÚ v okresech HO, BV, UH, ZL, KM, VY, BO s atributy podle pramenů (viz kap. 3); otevřít v QGIS | vytvořeno skriptem `skripty/sparuj_obce.py` |
| `slovacko_regiony_navrh.gpkg` | **pracovní návrh podregionů:** vrstvy `KU_navrh` (region, podoblast, sporné, důvod), `regiony_navrh`, `obrys_slovacka`; S-JTSK | `skripty/navrh_regionu.py` |
| `podklad_mapy_TM.gpkg`, `relief_TM.npz` | podklad pro vykreslení v lokálním příčném Mercatoru: KÚ, obce, řeky, nádrže, silnice, železnice, státy, sídla, vrcholy; výškový model 40 m | `skripty/priprav_podklad.py` |
| `osm_silnice_zeleznice/`, `osm_sidla/` | hlavní silnice, železnice, sídla (i SK a AT) a pojmenované vrcholy; dotazy v `dotaz_overpass.txt`, výsledky stahuje `skripty/stahni_podklady.py` | OpenStreetMap přes Overpass API, © přispěvatelé OSM, ODbL |

Data200 (ČÚZK) se nepoužívají.
Jsou na https://geoportal.cuzk.gov.cz (vrstva Vodstvo, Sídla, Reliéf); RÚIAN a ZABAGED je zastanou.

`skripty/stahni_podklady.py` stáhne všechno kromě RÚIAN: vodstvo ze ZABAGED, hranici SK–AT, výsledky obou dotazů
Overpass a šest dlaždic Copernicus DEM (z veřejného úložiště na AWS). Soubory, které už existují, přeskočí;
`--suchy` jen vypíše, co by stáhl a kam. RÚIAN (SHP do `gis/cuzk_ruian_cr_shp/rozbaleno/1/`) se stahuje ručně
z adresy v tabulce. Chybí-li něco, `priprav_podklad.py` to vypíše a odkáže na tento skript.

### `mapy_hranic/` – obrazové podklady hranic (rastry k georeferenci / porovnání)
- `plocek_2002_folklorni_mapa_moravy/` – **Folklorní mapa Moravy** J. Plocka (Gnosis Brno 2002, `mapa moravy.png`,
  3000 × 2223 px); dodal autor projektu. Byla podnětem k projektu, slouží k porovnání hranic, u bodu 2
  i k rozhodnutí. Chráněné dílo, nepublikovat.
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

### `koncepty/` – devět návrhů vzhledu (PNG náhled, PDF a SVG vektor, formát A3)
| soubor | pojetí |
|---|---|
| `koncept_A_krojova` | barvy krojových nití, plochy prošité stehem, titulní pás s pruhem obtažených výšivek, legenda jako karty se znaky |
| `koncept_B_atlasova_s_reliefem` | stínovaný reliéf, tlumené barvy, všechny obce, klasická kartografie |
| `koncept_C_stara_mapa` | pergamen, kopečky, akvarelové lemy hranic, kartuš s karafiáty, růžice; v rozích lanžhotské růžice |
| `koncept_D_moderni_plakat` | na výšku, ploché barvy, velká typografie, devět karet podregionů s ornamentem |
| `koncept_E_vsechny_dediny` | každý katastr, krojové okrsky odstínem, šrafa na sporných místech |
| `koncept_F_vysivana` | mapa z křížkových stehů (1 křížek = 900 m), lem z počítaných slováckých motivů |
| `koncept_G_s_rejstrikem` | na výšku: mapa se sítí 10 × 10 km a všemi obcemi, pod ní abecední rejstřík měst a dědin (sídla z OSM) s barvou podregionu a čtvercem sítě |
| `koncept_H_plynule_prechody` | podregiony bez ostrých hranic: sytá jádra, v přechodných a sporných pásmech se barvy prolínají (váhy v `clenstvi_H`), na okraji blednou |
| `koncept_I_modrobila` | jedna barva bez polotónů (bílá na indigu), podregiony odlišené rastrem; pro sítotisk, textil, gravírování; pruh výšivek jednou barvou |
| `vzornik_vysivek` | vzorník ornamentů: každý motiv s obcí, předmětem a předlohou |

Všechny kreslí `skripty/koncepty.py` ze stejných dat; po změně hranic stačí skripty spustit znovu (viz níže).

**Ornamenty** (pruh výšivek v A, znaky regionů v legendách, karty v D, lem v F, rohy v C) jsou **vektorové obtahy** konkrétních
doložených výšivek **jen ze Slovácka** v původních barvách, bez vlastní stylizace (rozhodnutí autora 11. 12. 2026).
Obtahy dělá `skripty/obtahni_vysivky.py` do `ornamenty_a_fotky/obtazene/` (JSON s polygony, náhledy předloha × obtah),
kreslí je `skripty/vysivky.py`. Předlohy: Wanklová, Moravské ornamenty II (1890), Klvaňa–Kretz in Niederle, Moravské
Slovensko II (1922), a fotografie starých předmětů Národního muzea a NÚLK v eSbírkách (CC BY 4.0) pro Hanácké Slovácko,
Kopanice a Zálesí. Soupis s předlohami: `ornamenty_a_fotky/VZORY_VYSIVEK.md`; vzorník: `.venv/bin/python -I skripty/vysivky.py`.
Obtahy nejsou v gitu; hotové jsou ke stažení na https://etnomapa.kosarky.cz/data/obtahy_vysivek.zip (rozbalit do
`ornamenty_a_fotky/obtazene/`). Bez nich se koncepty vykreslí bez ornamentů (znaky regionů v legendách B, E a H zůstanou
jako barevná dýnka bez motivu, vypíše se varování `! chybí obtah …`) a `vysivky.py` skončí s hlášením, nic nezapíše.

### `web/` – statická stránka https://etnomapa.kosarky.cz
Generuje `skripty/web.py` (index.html, zmenšené obrázky, PDF, favicon). Oddíl „Sporné body a doklady“ se skládá
z textů ve `skripty/sporne_prehled.py` (varianty, doklady, předběžný návrh) a z vlastních detailních map
`sporne_body/mapy/*_0_navrh.png`; překryvy cizích map se na web nekopírují. Favicon (vyšívaný kvítek) je jako SVG
přímo ve `web.py`. Oddíl „Licence a podkladová data“ uvádí zdroje podle licencí a licenci vlastních map
(CC BY-NC 4.0); ve složce `web/data/` jsou kvůli ODbL 4.6 data odvozená z OpenStreetMap (GeoPackage), dotazy
Overpass a skript `priprav_podklad.py`, a `web/data/obtahy_vysivek.zip` s vektorovými obtahy výšivek (JSON, CC BY-NC 4.0). Kontakt pro návrhy a dotazy: etnomapa@kosarky.cz. Nasazení: obsah složky `web/`
nahrát na webový server, např. `rsync -az --delete web/ <server>:<cesta>/` (nejdřív zkušebně s `-n --itemize-changes`).
Stránka je veřejná a indexovatelná, bez osobních údajů (kromě kontaktní adresy projektu).

### `sporne_body/` – podklady k rozhodnutí sporných bodů (třetí kolo, 2026-12-11)
| soubor | obsah |
|---|---|
| `index.html`, `PREHLED.md` | souhrn: rozhodovací list, 10 sporných míst s variantami, důkazy, mapami a návrhem; opravy, které stojí za to udělat vždy; co chybí. Generuje `skripty/sporne_prehled.py`. **Obsahuje výřezy chráněných map – nepatří na web.** |
| `podklady_A.md` … `podklady_D.md` | čtyři podrobné rešerše s tabulkami pramenů (strana, odkaz, lokální soubor) a tabulkami po obcích |
| `dukazy_vse.csv`, `dukazy_po_obcich.md` | 1 697 jednotlivých důkazů (obec · pramen · rok · typ · tvrzení) ze 176 pramenů |
| `mapy/` | pro každé sporné místo detail návrhu a překryv Plockovy mapy, mapy Malach–Válka, atlasu JMK a Jeřábkovy mapy hranicemi katastrů (`skripty/sporne_mapy.py`) |
| `dalsi_prameny.md` | další prameny a co z nich plyne |

Nové prameny třetího kola: J. Klvaňa, *Kroj lidu slovenského na Moravě* (1899, volné dílo, celý text v
`literatura/stare_tisky_volna_dila/Klvana_kroje/`) – původní typologie 28 krojových okrsků se seznamy obcí
a s vnější hranicí; seznam obcí z nominace slováckého verbuňku (2004); *Atlas krajiny ČR* (2009), mapa
Národopisné regiony (`mapy_hranic/atlas_krajiny_CR/`); osm dalších prací a studií
(`literatura/sporne_body/dalsi/`) a prameny čtyř rešerší (`literatura/sporne_body/A`–`D`); z digitální knihovny
NÚLK volně dostupná *Lidová kultura na Moravě* (2000, s kapitolou R. Jeřábka o etnografických oblastech)
a článek J. Pajera o strážnickém Dolňácku (1973) v `literatura/nulk_digitalni_knihovna/`.

Jak se dostat ke zbylým pramenům (stav v digitálních knihovnách ověřen 2026-12-11): Klvaňa 1918, *Veselsko* (1999),
Václavík 1930, *Podluží* (1962), Jelínkové *Zavádka a skočná 1* (1984) a sborník *Slovácko* 1968–69 jsou v režimu „díla nedostupná na trhu“ – čtou se online po přihlášení čtenáře
zapojené knihovny (MZK, NK ČR, KFBZ Zlín…); *Národopisná encyklopedie* (2007) a Tarcalové *Kroj na Uherskohradišťsku*
(2013) jen v budově knihovny; Tarcalové *Mapa krojů na Slovácku* (2006), Matuszkové *Kroje na Podluží a Hodonínsku*
(2015) a *Lidový oděv na Kyjovsku* (2021) jen tištěné, všechny tři jsou v katalogu MZK Brno.

### Podklady druhého kola (2026-12-11)
Druhé kolo sběru doplnilo věci, které se při prvním přehlédly; všechno je staženo z veřejných stránek (vyhledávání
a veřejná API).

**Nejcennější nálezy:**

1. **NÚLK – řada „Mužské taneční projevy“ (slovácký verbuňk), díly I–VI, 2000–2003.** Šest brožur, každá má kapitolu
   *Územní vymezení* s **výčtem obcí** a schematickou mapku. Tím je poprvé pokryto **dělení Dolňácka po obcích**:
   Kyjovsko (severní / jižní), Strážnicko, Veselsko, Uherskoostrožsko, Uherskohradišťsko (48 obcí), Uherskobrodsko (19 obcí),
   plus Podluží (jižní / severní), Hanácké Slovácko (Ždánicko, Kloboucko, jih) a Horňácko.
2. **Mapa R. Jeřábka „Národopisné oblasti Moravy a Slezska“** (kartografie K. Zpěvák) v rozlišení 4724 × 3406 px – mapa
   z *Lidové kultury na Moravě* / *Národopisné encyklopedie*, kterou README dřív vedlo jako „není online“.
3. **A. Boháč 1922 (Moravské Slovensko II, volné dílo): slovní popis vnější hranice** Moravského Slovenska „podle určení
   prof. Niederla a řed. Klvani“ s výčtem všech krajních obcí (od Lanžhota přes Hustopečsko, Chřiby, Napajedla, Luhačovicko
   po Vláru). Svazek II je v Krameriu KFBZ Zlín volně; svazek I (kroje, hranice) jen v DNNT.
4. **F. Bartoš 1886, Dialektologie moravská I (volné dílo)** – nářeční členění s výčty obcí: Záhoří/Zálešáci
   (Uherskobrodsko + Luhačovicko), 18 „uherskoslovenských“ osad (Horňácko, Kopanice, Strání, Březová, Radějov, Halenkovice…),
   Doláci kroje slovenského a „polohanáckého“ (Kyjovsko + Hanácké Slovácko), západní mez slovenského nářečí.
5. **Tematický atlas Jihomoravského kraje (2017), mapa „Národopisné oblasti“ 1 : 900 000** – výřez 4400 × 3230 px.
6. **Staré mapy z MZK (volná díla) ve vysokém rozlišení** – Šembera 1881, Chytil 1907 (národnostní mapa), Lepař 1854.
7. **Volné ornamenty a obrazy**: barevné tabulky výšivek z *Moravského Slovenska II*, Wanklová *Moravské ornamenty* I–II
   a 10 obrázků z Wikimedia Commons.

**Přidané soubory:**

| cesta | co to je | zdroj | licence | k čemu |
|---|---|---|---|---|
| `seznamy_obci/doplnky_seznamy_obci.csv` | **382 řádků nových seznamů obcí** ve stejném formátu jako `zdrojove_seznamy_obci.csv` (zdroj · kategorie · název · poznámka · KU_explicitne); zdroje `NULK_verbunk_2000-2003`, `NULK_LidoveTance_Slovacko_web`, `Bohac1922_hranice_MS`, `Bartos1886_Dialektologie`. Všechny názvy ověřeny proti KÚ v `matice_KU_x_zdroje.csv` (0 nespárovaných). | přepis z níže uvedených pramenů | vlastní přepis faktů | už připojeno k `zdrojove_seznamy_obci.csv` |
| `seznamy_obci/doplnky/mkcsv_doplnky.py` | skript, který CSV generuje a validuje (`.venv/bin/python -I seznamy_obci/doplnky/mkcsv_doplnky.py <out.csv> seznamy_obci/matice_KU_x_zdroje.csv`) | – | – | opravy přepisu |
| `seznamy_obci/doplnky/NULK_verbunk_*_uvod_s1-14.txt` | text úvodních stran 6 brožur (kapitoly Územní vymezení) | viz další řádek | © NÚLK | citace, kontrola přepisu |
| `seznamy_obci/doplnky/lidovakultura_*.txt` | texty webu NÚLK k 10 tanečním oblastem Slovácka (Z. Jelínková) + stránka Etnografické regiony | https://www.lidovakultura.cz/lidove-tance/slovacko-2-cast/ aj. | © NÚLK | slovní vymezení Kyjovska, Veselska, UH, UB, Zálesí, Kopanic |
| `literatura/lidovakultura_cz_regiony/*.pdf` (7 PDF, 92 MB) | *Lidové tance z Čech, Moravy a Slezska, řada druhá: Mužské taneční projevy*, díl I Kyjovsko, II Podluží, III Hanácké Slovácko, IV Strážnicko–Veselsko–Uherskoostrožsko, V Uherskohradišťsko a Uherskobrodsko, VI Horňácko; + *Slovácko 3* (popisy tanců) | https://www.lidovakultura.cz/wp-content/uploads/2026/02/kyjovsko.pdf (a obdobně `podluzi`, `hanacke-slovacko`, `straznicko-veselsko-a-uherskoostrozsko`, `uherskohradistsko-a-uherskobrodsko`, `hornacko`); https://www.lidovakultura.cz/wp-content/uploads/2019/07/Slovacko3.pdf | © NÚLK, studijní | hlavní pramen pro dělení Dolňácka |
| `mapy_hranic/nulk_verbunk_2000-2003/*.png` (6) | schematické mapky regionů z těchto brožur, 300 dpi (Kyjovsko sev./již. se sousedy, Podluží, Hanácké Slovácko A/B, Strážnicko–Veselsko–Ostrožsko, UH/UB, Horňácko) | tamtéž | © NÚLK, studijní | tvar a sousedství podregionů |
| `mapy_hranic/nulk_lidovakultura_cz/mapa_regiony_morava.jpg` | **Jeřábek: Národopisné oblasti Moravy a Slezska**, 4724 × 3406 | https://www.lidovakultura.cz/wp-content/uploads/2016/11/mapa_regiony_morava.jpg | © autoři/NÚLK, studijní | druhá odborná mapa vedle Malach–Válka; vyznačuje i „Zálesí (do pol. 19. stol.)“ na Uherskobrodsku a Charváty |
| `mapy_hranic/nulk_lidovakultura_cz/etnografické-oblasti-page-001.jpg`, `Cesko_EtnoOblasti.cz_.jpg`, `mapa_regiony_cechy_2.jpg` | přehledové mapy etnografických oblastí ČR | https://www.lidovakultura.cz/lidova-kultura/lidova-kultura-v-cr/etnograficke-regiony/ | © NÚLK | kontext, sousedé |
| `mapy_hranic/jmk_tematicky_atlas_2017/*.png` + `literatura/Tematicky_atlas_JMK_3_vydani.pdf` | mapa Národopisné oblasti 1 : 900 000 (celá strana 300 dpi, výřez mapy 600 dpi) | https://mapy.jmk.cz/geoportal/JMKStranky/files/documents/tematicky_atlas_jmk_3_vydani.pdf | © JMK / Kartografie Praha | třetí nezávislá mapa; Dolňácko, Hanácké Slovácko, Podluží, Horňácko, Luhačovické Zálesí |
| `literatura/Moravske_Slovensko_II_1922_KFBZ_volne_dilo/` (91 MB; skeny stran + `OCR_text.txt`) | Niederle (ed.): *Moravské Slovensko II* – kap. XI Boháč (statistika, **hranice**), XIII Klvaňa (Moravští Hrvati), VII Folprecht (nářečí), VIII Klvaňa–Kretz (výšivky), seznamy tabulek a obsah | https://www.digitalniknihovna.cz/kfbz/uuid/uuid:ceaef91b-ebe0-4a77-bddb-1a97ce9398e7 , …/uuid:e5c53ef5-4e28-4a03-b0d2-bada300c5213 | volné dílo (Kramerius „public“) | vnější hranice; ornamenty podle obvodů |
| `literatura/stare_tisky_volna_dila/1886_Bartos_Dialektologie_moravska_I_*.pdf` + `_OCR.txt` | F. Bartoš: *Dialektologie moravská I* (nářečí slovenské, dolské, valašské, lašské) | https://archive.org/details/dialektologiemor01bartuoft | volné dílo | nářeční hranice a výčty obcí z r. 1886 |
| `mapy_hranic/historicke_mapy/1881_Sembera_*_HR.jpg` (4 listy), `1907_Chytil_*_HR.jpg` (mapa + 4 listy příloh), `1854_Lepac_*_HR.jpg` (2) | A. V. Šembera: *Mapa země Moravské* 1881, 1 : 288 000 (**Slovácko je na listu 4**); A. Chytil: *Národnostní mapa Moravy* 1907; J. Lepař: *Národopisná mapka Moravy* 1854 (jen česko-německá hranice). Delší strana 9000 px (originály skenů až 23923 px) | Kramerius MZK: uuid:04f156c1-3b5f-469b-83b9-54d331e984ec, uuid:85de9983-2456-41c0-9441-8e9f049f29db, uuid:30a8f15c-dda6-4992-91a5-aa9b226c2703 (https://www.digitalniknihovna.cz/mzk/uuid/…) | volná díla | hranice německých obcí u Podluží a Hanáckého Slovácka; dekorativní podklad |
| `literatura/clanky_regiony/2007_Siwek_Bogdova_*.pdf` | České kulturně-historické regiony ve vědomí svých obyvatel (Sociologický časopis 2007) | https://sreview.soc.cas.cz/pdfs/csr/2007/05/09.pdf | © autoři, volně přístupné | vnímání regionů |
| `literatura/clanky_regiony/2013_Sery_Simacek_*.pdf` | Vnímání hranic obyvatelstvem regionů (Geografie 2013) | https://geografie.cz/media/pdf/geo_2013118040392.pdf | © ČGS | metodika mentálních hranic |
| `literatura/clanky_regiony/2020_Holubec_Mocickova_*.pdf` | Národnostní hranice na mapách 1820–1940 (Historická geografie) | https://www.hiu.cas.cz/user_uploads/…/holubec_mocickova_narodnostni_hranice_web.pdf | © HÚ AV ČR | kontext k národnostním mapám |
| `literatura/clanky_regiony/2009_Seifertova_*.pdf` | Rekonstrukce slavnostního kroje na hanáckém Slovácku (RegioM 2009) | https://www.rmm.cz/regiom/2009/seifertova_kroj.pdf | © RMM | Klvaňovo dělení Hanáckého Slovácka |
| `literatura/slovacko_sbornik_SM/*.pdf` (6) | články sborníku *Slovácko* (Kondrová 2004 – krojové okrsky ve sbírce; Habartová 2006; Floriánová 2007 – Kopanice; Tarcalová 2014; Hrbáčová 2020 – jižní Kyjovsko) | https://eknihy.slovackemuzeum.cz/slovacko/slovacko-2004-01.pdf aj. (viz `ZDROJ.txt`) | © Slovácké muzeum | krojové okrsky, jižní Kyjovsko |
| `literatura/SlovackeMuzeum_Lidove_stavby_zname_nezname_Uherskohradistsko.pdf` | Lidové stavby známé neznámé – Uherskohradišťsko (88 s.) | https://www.slovackemuzeum.cz/cardfiles/card-slovackemuzeum/card-4265/files/lidove-stavby-zname-nezname-uherskohradistsko.pdf | © Slovácké muzeum | regionální charakteristiky, ilustrace |
| `literatura/2021_Gabrhelova_BP_UK_*.pdf` | BP UK: Tradiční aspekty života na Moravských Kopanicích | https://dspace.cuni.cz/bitstream/20.500.11956/172939/1/130328021.pdf | © autorka | vymezení Kopanic (4 obce, dříve i Lopeník) |
| `literatura/verbunk_UNESCO/ZLK_krajsky_seznam_Slovacky_verbunk_popis_statku.pdf` | popis statku pro krajský seznam (6 typů verbuňku, regionální kola UH/UB) | https://zlinskykraj.cz/file/641c23b454915632a60d88dc | veřejný dokument | doplněk k nominaci |
| `ornamenty_a_fotky/Moravske_Slovensko_II_1922_barevne_tabulky_PD/` (6 JPG) | barevné tabulky: vyšívání na zástěrce od Kyjova, vyšívaná úvodnice od Uh. Hradiště, čepec s dýnkem, keramika, Uprka – jízda králů ve Vlčnově, družičky z Hroznové Lhoty | Kramerius KFBZ (viz výše) | volné dílo | předlohy ornamentů; jen 1500 px – pro tisk stáhnout znovu ve vyšším rozlišení |
| `ornamenty_a_fotky/vzorniky_PD/*.pdf` | M. Wanklová: *Moravské ornamenty* I (1888), II (1890, výšivky) | https://archive.org/details/moravske_ornamenty-I , …-II | volné dílo | vektorizovatelné vzory (pozor: převážně hanácké) |
| `ornamenty_a_fotky/commons_kroje_a_slavnosti/` + `ZDROJE.txt` | **jen 10 souborů**: 8 detailů krojů ze Slováckých slavností vína 2011 (Atillak; region v popisu neuveden) a 2 obrazy J. Uprky (Poslední velká pouť u sv. Antonínka 4124 px; Úvodnice z Velké). Seznam dalších kandidátů a kategorií podle obcí je v `ZDROJE.txt` | https://commons.wikimedia.org/wiki/Category:Traditional_clothing_of_Moravské_Slovácko | Uprka = volné dílo; Atillak = CC BY-SA 3.0 | ilustrace; **CC BY-SA znamená sdílet plakát pod stejnou licencí** |

**Použité zdroje (URL):**

- https://www.lidovakultura.cz/lidova-kultura/lidova-kultura-v-cr/etnograficke-regiony/
- https://www.lidovakultura.cz/lidove-tance/slovacko-2-cast/kyjovsko/ (a sousední stránky sekce Lidové tance)
- https://www.lidovakultura.cz/wp-content/uploads/2026/02/kyjovsko.pdf (a 5 dalších dílů)
- https://mapy.jmk.cz/geoportal/JMKStranky/files/documents/tematicky_atlas_jmk_3_vydani.pdf
- https://www.digitalniknihovna.cz/kfbz/uuid/uuid:ceaef91b-ebe0-4a77-bddb-1a97ce9398e7 (Moravské Slovensko II/2)
- https://archive.org/details/dialektologiemor01bartuoft
- https://archive.org/details/moravske_ornamenty-I
- https://eknihy.slovackemuzeum.cz/slovacko/slovacko-2020-01.pdf
- https://sreview.soc.cas.cz/pdfs/csr/2007/05/09.pdf
- https://geografie.cz/media/pdf/geo_2013118040392.pdf
- https://dspace.cuni.cz/bitstream/20.500.11956/172939/1/130328021.pdf
- https://commons.wikimedia.org/wiki/Category:Traditional_clothing_of_Moravské_Slovácko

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
- `doplnky_seznamy_obci.csv`, `doplnky/` – druhé kolo: seznamy obcí z brožur NÚLK o verbuňku (2000–2003), z webu NÚLK
  Lidové tance (Jelínková), hranice podle Boháče 1922 a nářeční skupiny podle Bartoše 1886. Už jsou připojené
  k `zdrojove_seznamy_obci.csv` (993 řádků, 9 zdrojů).
- `navrh_prirazeni_KU.csv` – **pracovní návrh: KÚ → podregion**, s podoblastí (krojový typ), důvodem a poznámkou u sporných.
- `navrh_regionu_rucni_opravy.csv` – ruční opravy návrhu (KOD;region;podoblast;poznamka;sporne). Sem zapisovat rozhodnutí o sporných obcích.
- `wikipedie/` – wikitext článků cs/en/de Wikipedie (Slovácko, Dolňácko, Horňácko, Podluží, Kopanice,
  Hanácké Slovácko s hraniční linií podle Jelínkové 1984, Luhačovské Zálesí se seznamem obcí podle Václavíka …).

### `skripty/` – celý postup od pramenů po web
Spouští se z kořene projektu přes `.venv/bin/python -I skripty/<jméno>.py` (prostředí má geopandas, rasterio, scipy, matplotlib):
1. `sparuj_obce.py` – spáruje `zdrojove_seznamy_obci.csv` s KÚ → matice KÚ × zdroje a `gis/slovacko_KU_zdroje.gpkg`.
2. `navrh_regionu.py` – pravidla přiřazení KÚ → podregion; ruční rozhodnutí (region, šrafa přechodu `prechod`, popisek `okrsek`)
   čte z `seznamy_obci/navrh_regionu_rucni_opravy.csv`. Dále: (pořadí: NÚLK verbuňk 2000–2003, NÚLK web, Niederle 1923,
   wiki a Jaborník), doplnění podle sousedů, ruční opravy → `gis/slovacko_regiony_navrh.gpkg`.
3. `priprav_podklad.py` – podklad v lokálním TM (řeky, silnice, sídla, státy, reliéf). Data kromě RÚIAN předtím
   stáhne `stahni_podklady.py`.
4. `koncepty.py [A B …]` – vykreslí koncepty (společné funkce v `koncepty_spolecne.py`), asi 2 minuty.
5. `web.py` – vygeneruje `web/`; pak rsync na server.

Pomocné skripty ke sporným bodům:
- `seznamy_obci/doplnky/mkcsv_klvana1899.py` – doplní do seznamu pramenů Klvaňu 1899 a nominaci verbuňku 2004 (pak spustit krok 1).
- `cti_mapy.py` – strojově přečte georeferencované mapy po katastrech → `seznamy_obci/cteni_map_KU_vse.csv`
  (plné čtení, jen místně; georeference je v `gis/georeference_zdrojovych_map.json`, přesnost 150–400 m).
  Z něj `sporne_prehled.py` zapíše zúženou `cteni_map_KU.csv` (jen katastry, které ukazuje web).
- `sporne_mapy.py [bod …]` – detailní mapy a překryvy do `sporne_body/mapy/`.
- `sporne_prehled.py` – souhrn `sporne_body/PREHLED.md` a `index.html`.

Ornamenty:
- `obtahni_vysivky.py [klíč …]` – vektorové obtahy předloh (slovník `PREDLOHY`: zdroj, výřez, počet barev) do
  `ornamenty_a_fotky/obtazene/`; potřebuje stažené předlohy a výřezy z `predlohy_motivu.py`.
- `vysivky.py` – kreslení ornamentů z obtahů, vzorník `koncepty/vzornik_vysivek.*` a soupis `ornamenty_a_fotky/VZORY_VYSIVEK.md`.
- `predlohy_motivu.py` – výřezy předloh ze stažených volných děl do `ornamenty_a_fotky/predlohy_motivu/` (potřebuje `pdftoppm`).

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

Historické názvy (určeno 2026-12-11, viz i sporný bod 11): Derfla = Sady, Spytinov = Spytihněv,
Zvolenov = část Petrova, Těšice = část Mikulčic, Roketnice = Rokytnice u Slavičína, Olšovec = osada u Březové,
Znorovy = Vnorovy, Březovice = Vřesovice u Kyjova, Cerony = část Babic, Keprník = nejspíš Lopeník (úsudek z pořadí
v seznamu), Mladotice = osada u Slavičína. Nejasné zůstávají Němčice a Kostelany na Kyjovsku.

### Co přineslo druhé kolo

**Dělení Dolňácka (NÚLK, verbuňk I, IV, V; vymezení autorů J. M. Krista a K. Pavlištíka s odkazy na Klvaňu a Jelínkovou):**
- **Kyjovsko – jižní:** Dubňany, Milotice, Svatobořice-Mistřín, Ratíškovice, Vacenovice.
  **Severní:** Bukovany, Čeložnice, Hýsly, Ježov, Kelčany, Kostelec, Labuty, Moravany, Skalka, Skoronice, Sobůlky, Vlkoš,
  Vřesovice, Žádovice, Kyjov (s Bohuslavicemi, Boršovem, Nětčicemi). Sousedé podle mapky: A jižní Haná, B Bzenecko–Moravskopísecko,
  C Veselsko–Ostrožsko, D Strážnicko, E Mutěnsko-Hovoransko, F Hanácké Slovácko sever. „Širší Kyjovsko“ zahrnuje i Bzenecko,
  Moravskopísecko, Hodonínsko a Ždánsko, ale ty národopisně patří jinam. Web NÚLK přidává Šardice (jihozápad).
- **Strážnicko:** Strážnice, Petrov (se Zvolenovem), Sudoměřice, Radějov; Rohatec „má nejblíže ke Strážnicku“.
- **Veselsko:** Veselí n. M. (s Milokoští a Zarazicemi), Hroznová Lhota, Kozojídky, Žeraviny, Tasov, Vnorovy (s Lidéřovicemi),
  Tvarožná Lhota, Kněždub, Moravský Písek (zčásti); Jelínková spojuje Veselsko s Moravskopíseckem a Bzeneckem (Těmice, Bzenec).
- **Uherskoostrožsko:** Uherský Ostroh (s Kvačicemi), Ostrožská Nová Ves (s Chylicemi), Ostrožská Lhota, Blatnice, Blatnička, Hluk.
  Krojem samostatné, verbuňkem tíhne k Veselsku/Strážnicku (kromě Hluku → UH); Jelínková je tancem řadí k Uherskohradišťsku.
  → Na plakátu je to rozhodnutí: buď samostatná ploška „Veselsko a Ostrožsko“, nebo rozdělit mezi Strážnicko a UH (Plocek má jen Strážnicko a UH).
- **Uherskohradišťsko:** 48 obcí od Napajedel a Halenkovic po Osvětimany, Hluk a Nedachlebice, včetně krojů buchlovského a
  osvětimansko-domanínského. **Uherskobrodsko:** 19 obcí (Bánov, Boršice u Bl., Bystřice p. L., Dolní a Horní Němčí, Drslavice,
  Hradčovice, Korytná, Nivnice, Pašovice, Prakšice, Rudice, Slavkov, Suchá Loz, Šumice, Uh. Brod, Újezdec, Veletiny, Vlčnov).
  **Strání a Březová do Uherskobrodska výslovně nepatří** („ve shodě s převládajícím současným pojetím“).

**Ostatní podregiony:**
- **Podluží (díl II):** jižní – Hlohovec, Hrušky, Charvátská Nová Ves, Ladná, Lanžhot, Kostice, Mor. Nová Ves, Poštorná,
  Stará Břeclav, Tvrdonice, Týnec; severní – Dolní Bojanovice, Josefov, Lužice, Mikulčice (s Těšicemi), Prušánky, Starý Poddvorov.
  Podlužácký kroj nově i v Mutěnicích, Novém Poddvorově a Podivíně (přechod).
- **Hanácké Slovácko (díl III, podle Jeřábka):** Ždánicko 16 obcí, Kloboucko 9 obcí, jih 12 obcí (Kobylí, Vrbice, Bořetice, Němčičky,
  Velké Pavlovice, **Velké Bílovice, Moravský Žižkov, Čejkovice, Nový Poddvorov**, Šakvice, Starovičky, Rakvice). Podivín dříve
  sem, dnes kroj Podluží; Hustopeče se hlásí nově. → sporné obce z prvního kola tím mají odborné zařazení k Hanáckému Slovácku.
- **Horňácko:** potvrzeno 9 obcí (Vápenky jsou součást Nové Lhoty).
- **Kopanice:** jádro Starý Hrozenkov, Žítková, Vápenice, Vyškovec; Lopeník se tancem i krojem blíží Březové.
- **Luhačovské Zálesí (Jelínková):** od vlárské trati (Újezdec u Luhačovic – Bojkovice) na sever po trať Otrokovice–Vizovice,
  na východě ke Slavičínu, na západě k Uh. Brodu.
- **Vnější hranice (Boháč 1922):** krajní obce Ladná, Podivín, Rakvice – Šakvice, Velké Pavlovice, Vrbice, Němčičky, Kobylí –
  Morkůvky, Brumovice, Krumvíř – Karlín, Nenkovice, Želetice, Ostrovánky – Bukovany, Bohuslavice, Jestřabice, Koryčany, Blišice,
  Lískovec, Stupava – Staré Hutě, Salaš, Jankovice – Košíky, Halenkovice, Žlutava, Napajedla, Komárov, Šarovy – Doubravy, Březůvky,
  Pradlisko, Řetechov, Podhradí, Pozlovice, Petrůvka – Nevšová, Lipová, Haluzice, Vlachova Lhota, Slopné – Křekov, Vlachovice,
  Vrbětice, Bohuslavice n. Vl., Divnice, Rokytnice, Šanov. Starovičky a Bořetice v r. 1922 *mimo*. To je **užší západní hranice**
  než u Jeřábka (ten Ždánicko a Kloboucko zahrnuje).

**Shrnutí:** brožury NÚLK o verbuňku dávají seznamy obcí pro
Kyjovsko (severní/jižní), Strážnicko, Veselsko, Uherskoostrožsko, Uherskohradišťsko (48 obcí, včetně Buchlovska
a podhůří Chřibů), Uherskobrodsko (19 obcí, bez Strání a Březové), Podluží (jižní/severní) a Hanácké Slovácko
(Ždánicko, Kloboucko, jih včetně Velkých Bílovic, Moravského Žižkova, Čejkovic a Nového Poddvorova).
Pracovní návrh se jimi řídí: 281 KÚ, 241 obcí, asi 3 200 km², 78 KÚ označených jako sporné nebo k ověření.
V návrhu je Veselsko u Strážnicka, Ostrožsko u Uherskohradišťska, Strání a Březová u Kopanic (širší pojetí),
Bojkovsko u Uherskobrodska a Slavičínsko jako přechod Zálesí/Valašsko – to vše je k rozhodnutí.
Od 11. 12. 2026 jsou Strání a Březová podle Plockovy mapy (Gnosis Brno 2002) u Uherskobrodska, se šrafou
a dál označené jako sporné (bod 2); stav ostatních bodů je v `sporne_body/PREHLED.md`.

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
1. **Vybrat koncept vzhledu** (A–I) nebo kombinaci, formát (A1–B0, na šířku/na výšku) a míru podrobnosti
   (jen města, nebo všechny dědiny; jen 9 podregionů, nebo i krojové okrsky).
2. **Rozhodnout sporné body** podle `sporne_body/index.html` (rozhodovací list nahoře); rozhodnutí a opravy
   z oddílu „Opravy, které doporučuji bez ohledu na rozhodnutí“ zapsat do `navrh_regionu_rucni_opravy.csv`,
   spustit skripty 2–5 a opravit texty v `web.py`.
3. Porovnání s mapami je hotové (`sporne_body/mapy/`, `seznamy_obci/cteni_map_KU_vse.csv`, mimo git). V knihovně zbývá ověřit
   Jeřábka 2000, Národopisnou encyklopedii 2007, Klvaňu 1918 a Tarcalové Mapu krojů (seznam v `PREHLED.md`).
4. Dotáhnout vybraný koncept do tiskové kvality: ruční doladění popisků a ornamentů (`skripty/vysivky.py`),
   legenda, tiráž; export PDF pro tiskárnu (CMYK).

Licence repozitáře je v `LICENSE`: programový kód MIT, mapy, texty a tabulky CC BY-NC 4.0.
Odvozená mapa musí uvést zdroje v podobě, kterou předepisují licence: „ČÚZK, 2026“ (RÚIAN a ZABAGED®,
CC BY 4.0, s popisem úprav), Copernicus (doslovná věta a vyloučení odpovědnosti) a OpenStreetMap (ODbL s vypsanou
adresou openstreetmap.org/copyright). Všechna podkladová data od 12. 12. 2026 dovolují i komerční užití (GISCO
a DIBAVOD byly nahrazeny). Jednotný
text je `ZDROJE` v `skripty/koncepty_spolecne.py`. U převzatých
obrázků z Commons viz `ZDROJE_licence.txt`. Mapa J. Plocka (Gnosis) je chráněná autorským právem; byla podnětem k projektu a slouží k porovnání hranic, převzaté je z ní
jen zařazení Strání a Březové (bod 2). Kresbu, rozvržení, titul ani barvy z ní nepřebírat.
Sloupce se čtením cizích map v `seznamy_obci/cteni_map_KU.csv` (Plocek 2002, Jeřábek, Malach–Válka 2015) jsou orientační strojové čtení, ne údaje autorů map, a licence projektu se na ně nevztahuje.

---

## 6. Verzování (git)
V gitu je vlastní práce: skripty, tabulky obcí a katastrů (`seznamy_obci/`), doklady a přehledy ke sporným bodům
(`sporne_body/*.csv`, `*.md`), georeference zdrojových map, poznámky a `requirements.txt` (balíčky prostředí `.venv`).
Textové výstupy skriptů (CSV, přehledy) v gitu jsou také, aby bylo v rozdílech vidět, co se změnilo
(např. které katastry přešly do jiného podregionu v `navrh_prirazeni_KU.csv`).

Mimo git (viz `.gitignore`):
- **stažené podklady** – `literatura/`, `mapy_hranic/`, surová data v `gis/*/`, sbírky v `ornamenty_a_fotky/*/`,
  texty stránek a Wikipedie v `seznamy_obci/`; z nich je v gitu jen záznam,
  odkud jsou (`ZDROJ*.txt`, `ZDROJE*`, dotazy Overpass `dotaz_overpass.txt`);
- **vykreslené výstupy** – `koncepty/`, `web/`, `sporne_body/mapy/`, `sporne_body/index.html`,
  výřezy `ornamenty_a_fotky/predlohy_motivu/*.jpg`, obtahy výšivek `ornamenty_a_fotky/obtazene/` (JSON, jdou
  znovu vytvořit ze stažených předloh nebo stáhnout hotové z webu);
- **odvozená binární GIS data** – `gis/*.gpkg`, `gis/relief_TM.npz`;
- **plné strojové čtení chráněných map** – `seznamy_obci/cteni_map_KU_vse.csv`; v gitu je jen zúžená `cteni_map_KU.csv` s katastry, které ukazuje web.

Repozitář se zveřejňuje jen přes `git push` nebo z čistého klonu, nikdy kopií složky: ve složce leží i skeny map, plné čtení map a další místní soubory. Před zveřejněním projít `git ls-files`.

Obnova na novém stroji: stáhnout podklady podle záznamů o zdrojích, `python3 -m venv .venv &&
.venv/bin/pip install -r requirements.txt`, pak skripty v pořadí podle oddílu `skripty/` výše
(`sparuj_obce.py` → `navrh_regionu.py` → `stahni_podklady.py` → `priprav_podklad.py` → `sporne_mapy.py` → `sporne_prehled.py` →
`predlohy_motivu.py` → `obtahni_vysivky.py` → `koncepty.py` → `vysivky.py` → `web.py`). `web.py` potřebuje ImageMagick (`magick`).
Místo `predlohy_motivu.py` → `obtahni_vysivky.py` lze obtahy výšivek stáhnout hotové:
```
curl -fLO https://etnomapa.kosarky.cz/data/obtahy_vysivek.zip
unzip -o obtahy_vysivek.zip -d ornamenty_a_fotky/obtazene/
```
