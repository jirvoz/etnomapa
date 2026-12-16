# Slovensko – podklady

Mapa regionů Slovenska (kód `slovensko`) ve dvou členěních téhož území:

- **B – dnešní kultúrne regióny** z roku 2025 (31 regionů): na webu https://etnomapa.kosarky.cz/slovensko/;
- **A – tradiční etnografické regiony** první poloviny 20. století (22 regionů): rozpracovaná, na web zatím nepatří ani jako zmínka.

Hotové je zařazení všech obcí v obou členěních a první podoba obou map. Postup od podkladů k mapě je v `AGENTS.md`, oddíl 4.

## 1. Co je připravené

| co | kde |
|---|---|
| nastavení mapy | `mapa.py` (regiony a barvy B), texty stránky `web_obsah.py`; regiony a barvy A: `TRADICNI`, `BARVY_TRADICNI` ve `skripty/koncepty.py` |
| území: 3 559 katastrů, 49 021 km² | `skripty/navrh_regionu.py` → `gis/regiony_navrh.gpkg` |
| zařazení A (sloupec `region`) | **`seznamy_obci/pravidla_zarazeni.csv`** po okresech a obcích, výjimky po katastrech `zarazeni_KU.csv` |
| zařazení B (sloupec `region_2025`) podle soupisu obcí z roku 2025; bez regionu je jen vojenský obvod Valaškovce (3 katastry) | výsledek obou členění `seznamy_obci/navrh_prirazeni_KU.csv` (mimo git) |
| podklad pro kresbu ve stejných vrstvách jako u map v ČR | `skripty/priprav_podklad.py` → `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| obě mapy „přehledné“ (A3, 1 : 1 080 000), texty slovensky | `skripty/koncepty.py [A B]` → `koncepty/` |

Data místo českých zdrojů: hranice ZBGIS® (`gis/ugkk_usj_sk/`, CC BY 4.0), obyvatelé obcí 2022 (`gis/ugkk_geonazvy_sk/`,
CC BY 4.0; mezi katastry obce rozdělení podle plochy), vodstvo z OpenStreetMap (`gis/osm_vodstvo/`, ODbL).

## 2. Prameny k regionům

- ***Kultúrne regióny Slovenska*** (Štatistický úrad SR, 2025; `literatura/kulturne_regiony_slovenska_2025/`). Regiony
  vymezil Ústav etnológie a sociálnej antropológie SAV podle místní a regionální identity a podle terénu, povodí a cest; historické
  stolice a župy nebral v úvahu. Je to jediný pramen se zařazením každé obce. Bratislava a Košice jsou samostatné regiony.
- ***Kulinárna kultúra regiónov Slovenska*** (R. Stoličná-Mikolajová, K. Nováková, Ústav etnológie SAV 2012;
  `literatura/kulinarna_kultura_regionov_slovenska_2012/`): 22 tradičních etnografických regionů první poloviny 20. století,
  vymezených slovně podle bývalých žup, pohoří a řek, bez soupisu obcí.
- M. Benža: *Regionalizácia Slovenska* (Kontexty 2/2011, s. 13–19, https://kmkt.sk/kontexty/regionalizacia-slovenska/): přehled
  dřívějších členění (Podolák 1957: 27 oblastí; *Etnografický atlas* 1990: šest oblastí); většina vychází z bývalých žup.
- J. Majo: *Historicko-demografický lexikón obcí Slovenska 1880–1910* (Štatistický úrad SR, 2012;
  `literatura/historicko_demograficky_lexikon_1880_1910/`): obce podle žup a okresů při sčítáních, s převodem na dnešní obce.
- Á. Ravasz a kol.: *Atlas rozmanitosti Zamaguria* (2022; `literatura/atlas_rozmanitosti_zamaguria_2022/`): obce užšího Zamaguří, s. 12–13.
- Zatím nezpracované: Z. Beňušková a kol.: *Tradičná kultúra regiónov Slovenska* (2005), V. Nosáľová: *Slovenský ľudový odev* (1983).

Kde se obě členění liší (regiony 2012 → regiony 2025):

| tradiční region (2012) | dnešní regiony (2025) |
|---|---|
| Zvolensko a severní Tekov (Kremnica, Nová Baňa) | Stredné Pohronie, Podpoľanie; Tekov zůstává jen na jihu |
| Trenčiansky, Žilinsko-kysucký | Stredné Považie, Horné Považie, Kysuce |
| Nitriansky | Horná Nitra, Stredné Ponitrie, Dolná Nitra, část Podunajska |
| Trnavský | Dolné Považie, část Malokarpatska, Žitný ostrov |
| Gemer, Abov, Malokarpatsko | navíc samostatně Malohont, Košice, Bratislava |

V prvních čtyřech řádcích se mění hranice, zhruba na třetině Slovenska. Jinde se obě členění v hlavních rysech kryjí.

## 3. Rozhodnutí

Rozhodnuto:

- **Obě členění** se zpracují jako dvě mapy téhož území.
- **Mapa B** je na webu s uvedením zdroje: na mapě, v pramenech i v licencích. Z publikace přebírá jen údaje (do kterého regionu obec patří);
  ty tiráž dovoluje použít s uvedením zdroje, celé podmínky jsou v jejím `ZDROJ.txt`. Úplný soupis obcí v gitu ani v datech ke stažení není,
  skript ho čte z místní kopie publikace.
- **Jazyk:** mapy celé slovensky (názvy, legenda, tiráž); texty ještě přečte rodilý mluvčí.

Před zveřejněním mapy A:

1. **Okraje tradičních regionů** jsou ověřené (tabulky níže). Nejméně jistý zůstává Žitný ostrov: kniha říká jen, že na něj
   Trnavský region zasahuje.
2. **Stránka.** Do `web_obsah.py` přidat mapu A, tabulku jejích regionů a v čem se obě členění liší (tabulka v oddílu 2).

Jak jsou vedené hranice v mapě A (doklad ke každé obci je ve sloupci `opora`):

- Kniha z roku 2012 vymezuje regiony slovně, většinou bývalou župou. Obce na okrajích se proto řadí podle župy při sčítání 1910;
  obce v knize jmenované mají region podle ní. Nitriansko a Trnavsko dělí Váh. Zamaguří je užší území podle *Atlasu rozmanitosti Zamaguria* (s. 13).
- Od župy se mapa záměrně liší tam, kde to říká kniha: Horehronie (gemerské obce od Polomky na východ, s. 89), Turniansko u Gemera (s. 11),
  Nové Mesto nad Váhom, Čachtice a 16 obcí v okolí u Trenčianska (Považí a Čachtický hrad, s. 316). Obce bývalé Ostrihomské župy
  vlastní region nemají a patří k Nitriansku a Tekovu.
- Večelkov, Studená a Slovenské Ďarmoty jsou oddělené části Novohradu: s jeho zbytkem souvisely přes území dnešního Maďarska.
- Obec patří celá do jednoho regionu, i když její části byly v různých župách (rozhoduje větší část). Výjimkou je Vladiča:
  Horný Zemplín, jen k. ú. Suchá Šariš.
- 122 obcí a městských částí nemá za rok 1910 samostatné údaje (mladší obce, části Bratislavy a Košic); řadí se podle okresu.

Obce, u kterých prameny nerozhodují nebo se rozcházejí:

| obce | v mapě A | co říkají prameny |
|---|---|---|
| Bzince pod Javorinou, Hrachovište, Lubina, Vaďovce | Myjavsko | župa Nitrianska jako u Myjavy i Nového Mesta nad Váhom; kniha jmenuje jen Starou Turú (s. 175) |
| Ruský Hrabovec | Horný Zemplín | župa Zemplínska, horní a dolní část nerozlišuje; kniha jmenuje sousední Ruskou Bystrou (s. 105) |
| Kysak | Šariš (podle župy) | kniha ho jmenuje v kapitole o Abovu (s. 12) |
| Horné a Stredné Plachtince, Veľká Čalomija | Hont (podle župy) | kniha odtud čerpá pro Novohrad (s. 235) |
| Matiašovce | Zamagurie (podle *Atlasu*) | kniha odtud čerpá pro Spiš (s. 273) |

## 4. Co je jinak než u map v ČR

Místo ČÚZK se uvádí GKÚ Bratislava: v tiráži (`ZDROJE` ve `skripty/koncepty.py` této mapy) i na webu (`LIC_GKU`). K datům z OpenStreetMap
na webu patří i vodstvo a vlastní `priprav_podklad.py`.
