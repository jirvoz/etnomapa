# Česko

Mapa národopisných oblastí celé České republiky (kód `cesko`, https://etnomapa.kosarky.cz/cesko/).
Postup od podkladů k mapě je v `AGENTS.md`, oddíl 4.

## 1. Co je připravené

| co | kde |
|---|---|
| nastavení mapy | `mapa.py`, texty stránky `web_obsah.py` |
| území: 13 073 katastrů, 78 867 km²; u každého země (Čechy, Morava, České Slezsko) | `skripty/navrh_regionu.py` → `gis/regiony_navrh.gpkg` |
| zařazení Čech: deset širších oblastí s oblastmi podle J. Vařeky a česká část Hřebečska | **`seznamy_obci/pravidla_zarazeni.csv`** (včetně pravidel pro jednotlivé katastry), výjimky `zarazeni_KU.csv` |
| zařazení Moravy a Slezska | přebírá se z mapy `morava` |
| podklad pro kresbu | `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| podoba A „přehledná“ (A3, 1 : 1 240 000) | `skripty/koncepty.py` → `koncepty/` |
| sporná území: názory pramenů, detailní mapy a tabulky po katastrech | `skripty/sporne_prehled.py` → `sporne_body/PREHLED.md`, `sporne_body/mapy/`; zúžené čtení map `seznamy_obci/cteni_map_KU.csv` |
| čtení Vařekovy mapy Čech po katastrech spojené se čtením map Moravy, jen k porovnání a jen místně | `skripty/cti_mapy.py` → `seznamy_obci/cteni_map_KU_vse.csv` |

Hranice katastrů jsou zjednodušené o 40 m (`ZJEDNODUSENI`), vodstvo o 25 m. Nejdřív se spouští `navrh_regionu.py` mapy
`morava`, potom této mapy, `skripty/priprav_podklad.py cesko`, `mapy/cesko/skripty/koncepty.py` a `skripty/web.py`.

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
- **Pokrytí Čech:** širší oblasti podle Kartografie Praha, uvnitř nich oblasti podle J. Vařeky
  a na obou stranách zemské hranice Hřebečsko. Bez barvy zůstává 2 962 katastrů
  (asi 16 480 km² v S-JTSK, na webu 16 488 km² v zobrazení mapy).
  U některých známe místní tradici, ale chybí vymezení oblasti.

Co je potřeba vědět o přesnosti:

- Přehledná mapa je schematická a bez uvedeného autora, usazení do souřadnic má odchylku několik kilometrů. Hranice proto vedou
  většinou po správních obvodech obcí s pověřeným úřadem a jsou přibližné.
- Několik obvodů je doplněných, aby oblast souvisela (Český Brod, Úvaly, Odolena Voda, Městec Králové, Čelákovice, Opočno); ve sloupci
  `opora` to mají napsané.
- Blata, Kozácko a Doudlebsko přesahují u Vařeky okraj Povltaví; tady jsou celé v něm.
- [Jižní Čechy](jizni_cechy.md) mají 22 úprav podle krojů a soupisů vsí. Kozácko zahrnuje
  Třebiště a Budislav, Blata sousední Skalici a Záluží u Budislavě. Bílá šrafa vyznačuje
  přechod ve Vyhnanicích, Skalici, Roudné a Klenovicích. Vyhnanice patří v mapě k Blatům
  mezi Bechyňskou Smolčí a Svinkami, Lego tudy vede okraj kozáckého kroje. K Blatům přibyly
  také Březina u Deštné, Hodětín a tři katastry Zbudovských blat, k Doudlebsku Brloh pod Kletí.
- [Hřebečsko](hrebecsko.md) má v Čechách 55 katastrů. K 49 dříve nezařazeným z tabulek
  přibyla Květná u Lukové z hesla Luková a pět katastrů Poličska dříve v Českém Horácku.
  Rozsah vychází z místopisů historického jazykového ostrova. Na webu se česká a moravská
  část počítají odděleně podle země každého katastru.
- [Chodsko](chodsko.md) zahrnuje všech jedenáct původních vsí. Na Tachovsku a Přimdsku jsou
  doloženi také Chodové, ale samotná strážní služba neurčuje rozsah národopisného Chodska.
- Ve [východních Čechách](vychodni_cechy.md) jsou podle Laudové v Polabí i Kopidlno a Nechanice.
  Samostatná ploška Nechanic je záměrná. Pramen nejmenuje okolní vsi. Na Chrudimsku a Nasavrcku
  dokládají zápisy původ tanců, hranice z nich zatím nevyvozujeme.

## 4. Podklady k nejistým územím

Rešerše vychází ze zařazení k 17. 12. 2026. Hranice se při ní neměnily.

- [Bílá místa v Čechách](bila_mista.md) pokrývají všech 99 obvodů s nezařazenými katastry.
  Tabulky odlišují záznamy z jednotlivých míst od širšího územního srovnání.
  Na konci je rozpis 15 názvů z historického Vitorazska podle dnešních katastrů.
- [Orientační hranice a přechody](okraje.md) porovnávají prameny pro 698 KÚ na orientačních
  okrajích, 126 doplněných kvůli souvislosti a 57 s přechodovou šrafou v celé ČR.
  Zahrnují také kontrolu jader podle Národopisné encyklopedie a obou břehů Bečvy na Záhoří.

Přímo pojmenovaná místa zahrnují Pořešín u Doudlebska a Paseky nad Jizerou u Podkrkonoší.
Užší a širší vymezení se rozcházejí například u Chebska. Otevřený zůstává rozsah Chodska
na Staňkovsku a Horšovskotýnsku, totožnost Radimovic a Mirovic v Legově popisu Kozácka
i průběh přechodu mezi Blaty a Doudlebskem na Českobudějovicku.
