# Maďarsko – podklady

Mapa národopisných regionů Maďarska (kód `madarsko`): 12 středních regionů ve čtyřech velkých oblastech a uvnitř nich
23 pojmenovaných skupin a malých krajů. Texty na mapě jsou česky, jména regionů, skupin a sídel maďarsky.
Je na stránce https://etnomapy.kosarky.cz/madarsko/.

Postup od podkladů k mapě je v `AGENTS.md`, oddíl 4.

## 1. Co je připravené

| co | kde |
|---|---|
| nastavení mapy | `mapa.py` (velké oblasti `VELKE`, barvy `BARVY`), texty stránky `web_obsah.py` |
| hranice obcí z OSM (výřez Geofabrik) | `skripty/stahni_hranice.py` → `gis/osm_hranice_obci/osm_hranice_obci.gpkg` |
| území: 3 155 obcí, 93 070 km² | `skripty/navrh_regionu.py` → `gis/regiony_navrh.gpkg` |
| zařazení obcí | **`seznamy_obci/pravidla_zarazeni.csv`** po okresech (járás) a obcích; výjimky lze psát do `zarazeni_KU.csv` |
| soupisy obcí národopisných skupin s prameny | `seznamy_obci/soupisy_skupin.csv`, popis `skupiny_zadunaji.md` a `skupiny_sever_a_alfold.md` |
| odborný rámec členění | `cleneni.md` |
| strojové čtení mapy B. Borsose po obcích (jen místně) | `skripty/cti_mapy.py` → `seznamy_obci/cteni_map_KU_vse.csv` |
| podklad pro kresbu ve stejných vrstvách jako u map v ČR | `skripty/priprav_podklad.py` → `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| sporná území: názory pramenů, detailní mapy a tabulky po obcích | `skripty/sporne_prehled.py` → `sporne_body/PREHLED.md`, `sporne_body/mapy/` |
| mapa „přehledná“ (A3, 1 : 1 400 000) | `skripty/koncepty.py` → `koncepty/` |

Data místo českých zdrojů: hranice obcí a státu, vodstvo, sídla a silnice z OpenStreetMap (ODbL), názvy obcí, župy, okresy,
právní postavení a počty obyvatel z helységnévtáru KSH k 1. 1. 2026 (`gis/ksh_helysegnevtar_hu/` v kořeni projektu,
CC BY 4.0, uvádět „Forrás: KSH“). Maďarsko nemá katastry v českém smyslu: vrstva katastrů obsahuje obce, sloupec `OKRES`
župu (vármegye) a `OBVOD` okres (járás). Celostátní hranice obcí od Lechner Tudásközpont jsou placené, proto OSM.

## 2. Prameny k regionům

- **B. Borsos: A hagyományos magyar népi kultúra történeti-térbeli tagolódása** (Magyarország Nemzeti Atlasza – Állam és nemzet,
  2024, s. 94–101; `literatura/madarsko_borsos_regiony/`). Pět velkých, 18 středních a 103 malých regionů maďarské lidové kultury
  kolem roku 1900, syntéza prací L. Kósy a shlukové analýzy dat Magyar Néprajzi Atlasz. Mapa na s. 100 vybarvuje jen obce, kde
  v letech 1880–1910 mluvilo maďarsky trvale přes 20 % obyvatel; střední regiony rozlišuje jen odstínem barvy a barva
  k okraji regionu bledne. Jména středních regionů mapa neuvádí, na etnomapě jsou podle textu kapitoly, Kósových
  středních krajů a malých regionů, které do nich patří.
- **L. Kósa** (1990/1998; v přehledu B. Borsose 2009, `literatura/madarsko_borsos_regiony/`): 4 velké, 26 středních a 90
  malých krajů. Od Borsose se liší hlavně tím, že okolí Pešti a předhůří Mátry a Bükku řadí k Alföldu.
- **Magyar Néprajzi Lexikon** (1977–1982, https://mek.oszk.hu/02100/02115/html/): hesla jednotlivých krajů a skupin, většinou
  slovně, se jmény jen některých obcí. Palócföld považuje za pojem vzniklý v literatuře.
- Soupisy obcí skupin: maďarská Wikipedie (většinou zeměpisné vymezení malých krajů), G. Kiss (Ormánság, 1937), F. Gönczi
  (Hetés, 1914) a další; ke každé obci pramen ve `soupisy_skupin.csv`.

Podrobný přehled pojmů, úrovní a pramenů je v [cleneni.md](cleneni.md).

## 3. Jak jsou vedené hranice

- **Střední regiony** podle strojového čtení Borsosovy mapy (`skripty/cti_mapy.py`): mapa je georeferencovaná podle 23 měst
  a zpřesněná podle hranic obcí. Každý region je na ní uprostřed sytý a k okraji bledne, hranice vede po hranicích obcí tam, kde
  je barva nejbledší. Region se proto hledá od sytého středu k okraji, ne podle odstínu, a obec dostane region, který v ní převažuje.
- Tabulka: okres podle převažujícího regionu, obce s jiným čtením jako výjimky. Obce, u kterých čtení nedává jasnou většinu
  (pod 55 %), zůstávají v regionu okolí. Mohács a Szekszárd hranice půlí; jsou v regionu Dél-Dunántúl.
- Skupina leží celá v jednom regionu, v tom, kam patří většina jejích obcí (například celý Tokaj-Hegyalja v Kelet-Felföld,
  Taktaköz a Rétköz v Nyírség és környéke), i když jí hranice na Borsosově mapě prochází.
- **Nevybarvené obce** (hlavně německé v Baranyi a Tolně, dále slovinské u Szentgotthárdu, chorvatské a slovenské) mají region
  podle okresu a sousedů. Národopisné regiony
  jsou podle Paládiho-Kovácse společné více národům; národnosti mapa nevyznačuje.
- **Budapešť** je jedna obec a patří k regionu Észak-alföldi peremvidék (Kósa řadí okolí Pešti k severnímu okraji Alföldu).
- **Szatmár a Bereg**: Szamos–Tisza vidék má na Borsosově mapě stejný odstín jako Kárpátalja, čte se jako Szatmár és Bereg. Érmellék
  a Szilágyság leží téměř celé v Rumunsku; Ömböly u hranice převzalo region sousedů.
- **Bácska a Bánság**: v Maďarsku jen čtyři obce u jižní hranice (Tompa, Kelebia, Csikéria, Kiszombor); na mapě patří k sousedním regionům.
- **Skupiny a malé kraje** (sloupec `podoblast`) jen tam, kde pramen vyjmenovává obce: Őrség, Hetés, Vendvidék, Göcsej,
  Kemenesalja, Rábaköz, Szigetköz, Sokoróalja, Ormánság, Sárköz, Zselic, Völgység, Jászság, Matyóföld, Nagykunság, Hajdúság,
  Tiszazug, Kalocsai Sárköz, Tokaj-Hegyalja, Hegyköz, Bodrogköz, Taktaköz, Rétköz. Obec ve dvou soupisech patří ke skupině
  uvedené v tomto výčtu dřív. Kde soupis vychází ze zeměpisného vymezení (Göcsej, Zselic, Sokoróalja, Rétköz, Bodrogköz),
  je to v poznámce tabulky. Mimo skupiny zůstaly obce, které samostatné studie řadí jinam: šest obcí na východě Zselicu a Kisvejke
  (J. Zentai 1978), Tiszadob (I. Páll 1989) a Kunsziget (A. Pozsgai, G. Baranyai).

## 4. Rozhodnutí

- **Jazyk mapy**: česky, jména regionů, skupin a sídel maďarsky (u Slovenska je mapa celá slovensky). Maďarská verze by
  potřebovala korekturu rodilého mluvčího.
- **Členění**: střední regiony podle Borsose (2024), ne Kósy; jména středních regionů jsou vlastní, složená z Kósových středních
  krajů a Borsosových malých regionů.
- **Budapešť** k okraji Alföldu pod Mátrou.
- **Které skupiny vyznačit**: jen se soupisem obcí. Palóci, Barkó, Hortobágy, Sárrét, Kiskunság a další zůstávají bez čáry.
- **Menšiny**: mapa je nevyznačuje; obce, které Borsos nevybarvuje (méně než 20 % maďarsky mluvících v letech 1880–1910), patří
  k regionu, ve kterém leží.

## 5. Co je jinak než u map v ČR a na Slovensku

Hranice obcí jsou z OSM: v tiráži (`ZDROJE` v `skripty/koncepty.py` této mapy) i na webu (`lic_osm`, `LIC_KSH`) se uvádí
OpenStreetMap a KSH místo katastrálního úřadu. Data odvozená z OSM na webu obsahují i vrstvu obcí se zařazením do regionů.
