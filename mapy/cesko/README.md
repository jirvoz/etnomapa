# Česko – podklady

Rozpracovaná mapa národopisných regionů celé České republiky (kód `cesko`). Hotové je zařazení katastrů a první podoba mapy.
Postup od podkladů k mapě je v `AGENTS.md`, oddíl 4.

## 1. Co je připravené

| co | kde |
|---|---|
| nastavení mapy | `mapa.py` (`NA_WEB = False`) |
| území: 13 073 katastrů, 78 867 km²; u každého země (Čechy, Morava, České Slezsko) | `skripty/navrh_regionu.py` → `gis/regiony_navrh.gpkg` |
| zařazení Čech: deset širších oblastí a v nich oblasti podle J. Vařeky, vedené po správních obvodech | **`seznamy_obci/pravidla_zarazeni.csv`** (tady se zařazení mění), výjimky po katastrech `zarazeni_KU.csv` |
| zařazení Moravy a Slezska | přebírá se z mapy `morava` |
| podklad pro kresbu | `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| podoba A „přehledná“ (A3, 1 : 1 240 000) | `skripty/koncepty.py` → `koncepty/` |
| čtení Vařekovy mapy Čech po katastrech spojené se čtením map Moravy, jen k porovnání a jen místně | `skripty/cti_mapy.py` → `seznamy_obci/cteni_map_KU_vse.csv` |

Hranice katastrů jsou zjednodušené o 40 m (`ZJEDNODUSENI`), vodstvo o 25 m. Nejdřív se spouští `navrh_regionu.py` mapy
`morava`, potom této mapy, `skripty/priprav_podklad.py cesko` a `mapy/cesko/skripty/koncepty.py`.

## 2. Jak prameny Čechy dělí

| pramen | dělení | podoba |
|---|---|---|
| J. Vařeka, *Národopisná encyklopedie* 2007 (`mapy_hranic/nulk_lidovakultura_cz/mapa_regiony_cechy_2.jpg`) | osm národopisných oblastí: Chebsko, Chodsko, Plzeňsko, Podkrkonoší, Blata, Kozácko, Doudlebsko, České Horácko; bez plochy jen jménem Podkrušnohoří, Podještědí, Pojizeří, Podřipsko, Polabí, Podorlicko, Podbrdsko, Podblanicko, Prácheňsko, Pošumaví a další | mapa; oblasti s jádrem |
| *Atlas krajiny ČR* 2009, mapa 122 (R. Jeřábek, J. Vařeka, J. Woitsch; `mapy_hranic/atlas_krajiny_CR/`) | stejné oblasti pro celou ČR na jedné mapě | mapa 1 : 1 500 000 |
| *Česko – národopisné oblasti*, Kartografie Praha (`mapy_hranic/nulk_lidovakultura_cz/Cesko_EtnoOblasti.cz_.jpg`) | širší oblasti s plochou: Západní Čechy s Podkrušnohořím, Pošumaví, Povltaví, Kraj pražský, Posázaví, Horácko, Polabí, Pojizeří, Podkrkonoší s Podorlickem; uvnitř jmény podoblasti (Chodsko, Prácheňsko, Blata, Kozácko, Doudlebsko, Podblanicko, Podřipsko a další) | přehledná schematická mapa bez uvedeného autora; pokrývá asi 30 000 z 52 000 km² Čech |
| *Lidové tance z Čech, Moravy a Slezska* I–IV (H. Laudová, NÚLK 1994–1997; `literatura/nulk_lidove_tance_web/`) | dělí podle krajů z let 1749–1849 a v nich podle vžitých oblastí, například Chodsko, Plzeňsko, Klatovsko; Doudlebsko, Blata, Táborsko, Milevsko, Prácheňsko; Podkrkonoší, Jičínsko a Hořicko, Podorlicko, Hlinecko | slovní popis a obce, kde byly tance zapsané |

Osm vybarvených oblastí na Vařekově mapě pokrývá podle strojového čtení asi 8 400 km² z 52 070 km² Čech, tedy šestinu
(Plzeňsko 2 640, České Horácko 1 490, Blata 1 220, Chebsko 880, Podkrkonoší 860, Doudlebsko 540, Chodsko 480, Kozácko 330).

## 3. Rozhodnutí

Rozhodnuto:

- **Horácko:** dva regiony, České a Moravské Horácko, v příbuzných barvách.
- **Chebsko a další oblasti s původním německým obyvatelstvem:** stejně jako na mapě Moravy.
- **Pokrytí Čech (prozatím):** širší oblasti podle přehledné mapy Kartografie Praha a uvnitř nich oblasti podle J. Vařeky;
  asi 17 000 km², které prameny k žádné oblasti neřadí, zůstává bez barvy („nezařazeno“).

Co je potřeba vědět o přesnosti:

- Přehledná mapa je schematická a bez uvedeného autora, usazení do souřadnic má odchylku několik kilometrů. Hranice proto vedou
  po správních obvodech obcí s pověřeným úřadem a jsou přibližné.
- Několik obvodů je doplněných, aby oblast souvisela (Český Brod, Úvaly, Odolena Voda, Městec Králové, Čelákovice, Opočno); ve sloupci
  `opora` to mají napsané.
- Blata, Kozácko a Doudlebsko přesahují u Vařeky okraj Povltaví; tady jsou celé v něm.
- Česká část Hřebečska (Lanškrounsko, Svitavsko) zatím zařazená není, použité mapy ji k žádné oblasti Čech neřadí.

## 4. Co zbývá z pramenů

Soupisy obcí pro osm českých oblastí. Začít hesly v *Národopisné encyklopedii* (2007) a literaturou, kterou
uvádějí.
