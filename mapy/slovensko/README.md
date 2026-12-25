# Slovensko – podklady

Mapa regionů Slovenska (kód `slovensko`) ve dvou členěních téhož území:

- **A – tradiční etnografické regiony** první poloviny 20. století (22 regionů);
- **B – dnešní kultúrne regióny** z roku 2025 (31 regionů).

Obě jsou na stránce https://etnomapy.kosarky.cz/slovensko/.

Postup od podkladů k mapě je v `AGENTS.md`, oddíl 4.

## 1. Co je připravené

| co | kde |
|---|---|
| nastavení mapy | `mapa.py` (regiony a barvy B: `REGIONY`, `BARVY`; A: `TRADICNI`, `BARVY_TRADICNI`), texty stránky `web_obsah.py` |
| území: 3 559 katastrů, 49 021 km² | `skripty/navrh_regionu.py` → `gis/regiony_navrh.gpkg` |
| zařazení A (sloupec `region`) | **`seznamy_obci/pravidla_zarazeni.csv`** po okresech a obcích, výjimky po katastrech `zarazeni_KU.csv` |
| zařazení B (sloupec `region_2025`) podle soupisu obcí z roku 2025; bez regionu je jen vojenský obvod Valaškovce (3 katastry) | výsledek obou členění `seznamy_obci/navrh_prirazeni_KU.csv` (mimo git) |
| podklad pro kresbu ve stejných vrstvách jako u map v ČR | `skripty/priprav_podklad.py` → `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| sporná území: názory pramenů, detailní mapy a tabulky po katastrech | `skripty/sporne_prehled.py` → `sporne_body/PREHLED.md`, `sporne_body/mapy/` |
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
| Zvolensko | Stredné Pohronie a Podpoľanie |
| Tekov | jih je Tekov, sever Stredné Pohronie; západní okraj patří k Dolné a Horné Nitře a Strednému Ponitrí |
| Trenčiansko | Stredné a Horné Považie, okolí Bánovců Stredné Ponitrie |
| Žilinsko a Kysuce | Kysuce a část Horného Považí |
| Nitriansko | Horná Nitra, Stredné Ponitrie, Dolná Nitra, Podunajsko a část Dolného Považí |
| Trnavsko | Žitný ostrov, Dolné Považie, část Malokarpatska a Stredného Považí |
| Gemer, Abov, Malokarpatsko | navíc samostatně Malohont, Košice a Bratislava |
| Myjavsko | stejné území pod jménem Kopanice |

Jinde se obě členění v hlavních rysech kryjí.

## 3. Rozhodnutí

Rozhodnuto:

- **Obě členění** jsou dvě mapy téhož území.
- **Mapa B** uvádí zdroj: na mapě, v pramenech i v licencích. Z publikace přebírá jen údaje (do kterého regionu obec patří);
  ty tiráž dovoluje použít s uvedením zdroje, celé podmínky jsou v jejím `ZDROJ.txt`. Úplný soupis obcí v gitu ani v datech ke stažení není,
  skript ho čte z místní kopie publikace.
- **Jazyk:** mapy celé slovensky (názvy, legenda, tiráž).

Jak jsou vedené hranice v mapě A (doklad ke každé obci s vlastním řádkem tabulky je ve sloupci `opora`; u části řádků jen obecný odkaz na knihu z roku 2012):

- Kniha z roku 2012 vymezuje regiony slovně, většinou bývalou župou. Obce na okrajích se proto řadí podle župy při sčítání 1910;
  kde kniha vymezuje region jinak než župou, platí kniha (další bod); kde se prameny o obci rozcházejí, je v tabulce níže. Nitriansko a Trnavsko dělí převážně Váh; levobřežní obce u Piešťan jsou v Trnavsku. Zamaguří je užší území podle *Atlasu rozmanitosti Zamaguria* (s. 13).
- Od župy se mapa záměrně liší tam, kde to říká kniha: Horehronie (gemerské obce od Polomky na východ, s. 88; Vernár s. 89), Turniansko u Gemera (s. 11),
  Nové Mesto nad Váhom, Čachtice a 16 obcí v okolí u Trenčianska (Považí a Čachtický hrad, s. 316). Obce bývalé Ostrihomské župy
  vlastní region nemají a patří k Nitriansku a Tekovu.
- Večelkov, Studená a Slovenské Ďarmoty jsou oddělené části Novohradu: s jeho zbytkem souvisely přes území dnešního Maďarska.
- Obec patří celá do jednoho regionu, i když její části byly v různých župách (rozhoduje větší část). Výjimkou je Vladiča:
  Horný Zemplín, jen k. ú. Suchá Šariš.
- U mladších obcí a městských částí se při rekonstrukci používal také dnešní okres. V přepočtu sčítání na novější obce
  je [99 řádků označených x](obce_1910.md), z nich 30 leží na hranici regionů A.
- Nejméně jistý je Žitný ostrov: kniha ho popisuje v kapitole o Trnavsku (s. 341–345), okolí Komárna ale u Nitrianska (s. 193, 197–198).

Obce, u kterých prameny nerozhodují nebo se rozcházejí:

| obce | v mapě A | co říkají prameny |
|---|---|---|
| Bzince pod Javorinou, Hrachovište, Lubina, Vaďovce | Myjavsko | župa Nitrianska jako u Myjavy i Nového Mesta nad Váhom; kniha jmenuje Starou Turou (s. 175) a kopanice staroturanské a lubinské (s. 176) |
| Ruský Hrabovec | Horný Zemplín | župa Zemplínska, horní a dolní část nerozlišuje; kniha jmenuje sousední Ruskou Bystrou (s. 105) |
| okolí Sobranců | Dolný Zemplín (podle soupisu z roku 2025) | kniha řadí Užskou župu k Hornímu Zemplínu (s. 105) a jmenuje u něj Remetské Hámre (s. 106) |
| Kysak | Šariš (podle župy) | kniha ho jmenuje v kapitole o Abovu (s. 12) |
| Horné a Stredné Plachtince, Veľká Čalomija | Hont (podle župy) | kniha odtud čerpá pro Novohrad (s. 235) |
| Matiašovce | Zamagurie (podle *Atlasu*) | kniha odtud čerpá pro Spiš (s. 273) |

K Vaďovcům (KÚ 866687) uvádí [historie obce](https://www.vadovce.sk/old/historia.html), že starší místní kroj
byl příbuzný myjavskému. Počátkem 20. století začaly dívky a mladé ženy nosit lubinský kroj. Obec tak dokládá
vazby k oběma místům v různých obdobích. Změna ženského oděvu sama hranici Myjavska neurčuje.

### Rešerše hranic k 17. 12. 2026

- [Srovnání obou map](srovnani.md) zahrnuje všech 3 559 KÚ. Pro každou z 57 kombinací regionů
  uvádí kapitolu knihy z roku 2012 a příklad sídla ve sčítání z roku 1910.
- [Pomezí regionů](pomezi.md) rozebírá všechny případy z tabulky výše, Žitný ostrov a další
  rozdíly včetně všech 64 KÚ z kombinací o méně než deseti katastrech. Hnilec i Kostoľany pod
  Tribečom měly historickou hranici uvnitř dnešního katastru. V Šuňavě zůstaly dva katastry.
- [Obce bez samostatného údaje](obce_1910.md) obsahují místní prameny pro všech 30 obcí
  s označením x na rozhraní regionů. Chvojnica a Vrbová nad Váhom vznikly z částí obcí,
  které dnes mapa A řadí do různých regionů.

## 4. Co je jinak než u map v ČR

Místo ČÚZK se uvádí GKÚ Bratislava: v tiráži (`ZDROJE` ve `skripty/koncepty.py` této mapy) i na webu (`LIC_GKU`). K datům z OpenStreetMap
na webu patří i vodstvo a vlastní `priprav_podklad.py`.
