# Morava a Slezsko

Mapa 21 národopisných regionů Moravy a Českého Slezska (kód `morava`, https://etnomapy.kosarky.cz/morava/). Okraje regionů jsou
zčásti přibližné (oddíl 3). Postup od podkladů k mapě je v `AGENTS.md`, oddíl 4.

## 1. Co je připravené

| co | kde |
|---|---|
| nastavení mapy | `mapa.py`, texty stránky `web_obsah.py` |
| území: 3 556 katastrů, 26 784 km²; Morava 22 325 km² a České Slezsko 4 459 km² podle hranic do roku 1928 | `skripty/navrh_regionu.py` → `gis/regiony_navrh.gpkg` |
| zařazení: 21 regionů; Slovácko se přebírá z mapy Slovácka, ostatní určují pravidla po správních obvodech, obcích a katastrech | **`seznamy_obci/pravidla_zarazeni.csv`** (tady se zařazení mění), výjimky po katastrech `zarazeni_KU.csv`, výsledek `navrh_prirazeni_KU.csv` |
| podklad pro kresbu | `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| podoba A „přehledná“ (A3) | `skripty/koncepty.py` → `koncepty/` |
| sporná území: názory pramenů, detailní mapy a tabulky po katastrech | `skripty/sporne_prehled.py` → `sporne_body/PREHLED.md`, `sporne_body/mapy/`; zúžené čtení map `seznamy_obci/cteni_map_KU.csv` |
| čtení dvou přehledných map po katastrech, jen k porovnání a jen místně | `skripty/cti_mapy.py` → `seznamy_obci/cteni_map_KU_vse.csv` |

Po změně pravidel: `mapy/morava/skripty/navrh_regionu.py`, `skripty/priprav_podklad.py morava`, `mapy/morava/skripty/koncepty.py`
a potom totéž pro mapu `cesko`, která Moravu přebírá; nakonec `skripty/web.py`.

## 2. Jak prameny Moravu dělí

| pramen | dělení | podoba |
|---|---|---|
| R. Malach, M. Válka 2015 (`mapy_hranic/malach_valka_2015/`) | 22 regionů, pokrývají celé území včetně dřívějších německých oblastí | mapa 1 : 900 000; stav druhé poloviny 19. a začátku 20. století |
| R. Jeřábek, *Národopisná encyklopedie* 2007 (`mapy_hranic/nulk_lidovakultura_cz/mapa_regiony_morava.jpg`) | vybarvené Horácko, Haná s Horní Hanou, Valašsko, Lašsko, Slovácko s podoblastmi, Hřebečsko, Kravařsko a Goralé na Jablunkovsku, dohromady asi polovina území; jen jménem Podhorácko, Malá Haná, Záhoří, luhačovické Zálesí, Brněnsko, opavské a těšínské Slezsko | mapa, oblasti bez ostrých hranic |
| *Lidové tance z Čech, Moravy a Slezska* (Z. Jelínková, NÚLK 1994–1997; `literatura/nulk_lidove_tance_web/`) | Horácko a Podhorácko, Malá Haná, Záhoří, Haná, Brněnsko, Valašsko, Lašsko, Slezsko | slovní vymezení a obce, kde byly tance zapsané |
| J. Plocek 2002 | jen k porovnání hranic | mapa |
| F. Bartoš, *Dialektologie moravská I* 1886 (`literatura/stare_tisky_volna_dila/`) | nářečí slovenské, dolské, valašské a lašské | výčty obcí; volné dílo |

Plochy podle Malacha a Války (strojové čtení, orientační): Horácko 3 310 km², Slovácko 3 020, Jesenicko 3 010, Haná 2 870, Podhorácko
2 310, Valašsko 1 960, Podyjí 1 790, Těšínské Slezsko 1 280, ostatní pod 1 000. Ze 262 katastrů, které mapa Slovácka
řadí ke Slovácku, jich tam má 244 i tato mapa.

Slovní vymezení ve svazcích *Lidových tanců*:

| oblast | vymezení | svazek, strana |
|---|---|---|
| Moravské Horácko | podél česko-moravské hranice od Svitav k rakouské hranici; podoblasti Jihlavsko, Velkomeziříčsko s Velkobítešskem, Nedvědicko s Tišnovskem, Třebíčsko s Moravskobudějovickem, Hrotovickem a Náměšťskem (poslední části se označují i jako Podhorácko) | Horácko, s. 3 |
| Malá Haná | rovina pod západními svahy Drahanské vrchoviny od Boskovic a Letovic k Jevíčku a Trnávce | Malá Haná a Záhoří, s. 8 |
| Záhoří | po obou stranách Bečvy mezi Kelčí, Bystřicí pod Hostýnem, Holešovem, Hranicemi a Lipníkem téměř k Přerovu; Lipenské a Hostýnské | tamtéž, s. 87–88 |
| Haná | rozsah se podle pramenů od 16. století rozšiřoval z povodí řeky Hané k Olomouci, Litovli a Zábřehu; O. Pisch (90. léta 19. století, s doplňky J. Klvani) ji dělí podle kroje na šest okrsků | Haná, s. 4–6 |
| Brněnsko | území mezi Hanou, Horáckem a Slováckem; užší kolem Brna, širší k okraji Drahanské vrchoviny, Vyškovu, Slavkovu, Kloboukám, Rosicím, Oslavanům a Ivančicím; podle kroje, písní, tanců a zvyků osobitá oblast, „kraj brněnských Hanáků“ | Brno a Brněnsko, úvod |
| Drahanská vrchovina | popsaná jako horská oblast Malé Hané s vlastním tanečním stylem; obyvatelé si říkají Horáci; jižní okraj k Adamovu a Křtinám se řadí k Brněnsku | Malá Haná a Záhoří, oddíl B |
| Valašsko | kolem Vsetína, Valašského Meziříčí, Rožnova, Frenštátu, Zlína, Vizovic a Valašských Klobouk; severní, střední a jižní | Valašsko, s. 3 |
| Lašsko | mezi Ostravou a Frenštátem; Kopřivnice, Štramberk, Příbor, Nový Jičín, Hukvaldy, Frýdlant, Ostravice, Frýdek-Místek; u Nového Jičína a Příboru se překrývá s Kravařskem | Lašsko, s. 3–4 |
| Opavsko | státní hranice od Antošovic po Holasovice, hranice nového osídlení k Polance nad Odrou a Odra; užší Opavsko, Hlučínsko, Klimkovsko | Slezsko, s. 9 |

## 3. Rozhodnutí

Rozhodnuto:

- **Území:** Morava i České Slezsko podle hranic zemí do roku 1928.
- **Oblasti osídlené po roce 1945** (Jesenicko, Podyjí, Šumpersko, Hřebečsko, Kravařsko, Krnovsko, Javornicko): vlastní
  regiony se jménem a hranicí, odlišené tlumenou barvou nebo šrafou a vysvětlené v legendě.
- **Slovácko:** jedna plocha a jedna položka legendy, podregiony jen tenkou čarou a malým popiskem.
- **Pokrytí:** celé území, 21 regionů v plných barvách (německé oblasti odlišené, viz výše). Základ je členění Malacha
  a Války, ale bez Posvitaví: okolí Letovic k Malé Hané, Blanensko po obcích k Drahansku, Brněnsku a Podhorácku.
  Brněnsko a Drahansko jsou samostatné regiony. Hranice se určují vlastním zařazením katastrů z více pramenů.
- **Frenštátsko:** Frenštát a Trojanovice k Valašsku; Kunčice pod Ondřejníkem, Tichá a Kozlovice k Lašsku; pás mezi
  nimi přechodný (šrafa).
- **Lašsko na východě:** přes Ostravici až k Frýdku, Sedlištím, Dobré, Pražmu a Morávce; Těšínské Slezsko začíná
  východně od nich.
- **Záhoří:** samostatný region s tímto krátkým jménem; okraj u Lipníku, Dřevohostic a Bystřice pod Hostýnem přechodný k Hané.
- **Hřebečsko:** i německé obce Chornice, Březina, Pacov, Přední a Zadní Arnoštov mezi Jevíčkem a Moravskou Třebovou
  (M. Gehre 1886, F. Held 1888).
- **Uničov, Šternberk, Babice a Želechovice:** Jesenicko s přechodem k Hané (B. Dudík 1873, A. V. Šembera 1864, K. J. Jurende 1815).
- **Vyšní Lhoty, Studénka a Pustějov:** přechod k Těšínsku a k Opavsku podle Lidových tanců.
- **Podhorácko:** včetně Třebíčska, Moravskobudějovicka, Hrotovicka a Náměšťska; hranice s Horáckem přibližně přes Velké
  Meziříčí a západně od Třebíče a Moravských Budějovic.

Okraje regionů se dají dál zpřesňovat. Řádky pravidel, které se opírají jen o přehledné mapy v měřítku 1 : 900 000 a menším, mají ve
sloupci `opora` „přehledné mapy“, u jednotlivých obcí i poznámku „okraj orientačně“; jde hlavně o Podyjí, Jesenicko, Šumpersko, Kravařsko, hranici Horácka
s Podhoráckem a okraje Drahanska.

Na hranici Horní Hané a Hřebečska se oba místopisné soupisy shodují na pěti sídlech v obcích Líšnice a Pavlov.
Mapa k Hřebečsku řadí právě těchto [pět katastrů](../cesko/hrebecsko.md#mohelnicko), vlastní Pavlov zůstává v Horní Hané.
Na Drahansku prameny samostatně popisují šest vsí [brodeckého jazykového ostrova](../cesko/hrebecsko.md#konicko).
Počet se mění podle období, zejména kvůli jazykovému vývoji v Labuticích.

[Kravařsko, Lašsko a Valašsko](kravarsko_a_lassko.md) se překrývají v popisech Příborska,
Štramberska a Frenštátska. Na západě mapa bere Odry podle Jurendeho (1809), Schuliga (1908)
a Jeřábka (2002) a okolní vsi podle místopisu Oderska.
Jedenáct katastrů až po Heřmánky přechází z Jesenicka do Kravařska s přechodnou šrafou.
Výběr podle místopisu Oderska je přibližný, správní příslušnost sama národopisnou hranici neurčuje.
Lipná a Vítkov zůstávají na Jesenicku. Na východě se šrafa v Příboře a Štramberku vztahuje
ke Kravařsku, ve Lhotce a Pstruží k Valašsku podle tanečních dokladů z pomezí u Jelínkové.

## 4. Co zbývá z pramenů

Soupisy obcí po celých regionech zatím jsou jen pro Slovácko. Pro ostatní hledat nejdřív tyto tituly:

- J. Štika: *Etnografický region Moravské Valašsko* (Ostrava 1973);
- pro Kravařsko pramen k rozšíření Beckova vymezení (1854) u J. Mňuka; v publikaci *Moravské Kravařsko* (1898) není;
- O. Pisch: studie o hanáckém kroji a jeho druzích (1909) s mapou okrsků, uložená v Moravském zemském muzeu;
- *Lidová kultura. Národopisná encyklopedie Čech, Moravy a Slezska* (2007), hesla jednotlivých oblastí;
- R. Jeřábek v *Lidové kultuře na Moravě* (2000), s. 9–29 (`literatura/nulk_digitalni_knihovna/`).
