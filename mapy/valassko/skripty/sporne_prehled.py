#!/usr/bin/env python3
"""Sporná území Valašska: texty (názory pramenů a doklady), detailní mapy a sporne_body/PREHLED.md.

Formát seznamu BODY a pravidla pro texty popisuje skripty/sporna_uzemi.py.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/valassko/skripty/sporne_prehled.py [kód území ...]
Bez kódu nakreslí detaily všech území do sporne_body/mapy/; přehled se zapíše vždy.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "skripty"))
import katalog
import sporna_uzemi

MAPA = katalog.mapa_skriptu(__file__)

CTENI_HLAVICKA = [
    "# Strojové čtení mapy R. Malacha a M. Války, Etnografická rajonizace Moravy a Slezska (MU 2015), po katastrech",
    "# (mapy/morava/skripty/cti_mapy.py). Jen katastry, které přehled a web ukazují u sporných území; plné čtení zůstává u autora.",
    "# Orientační: mapa je v měřítku 1 : 900 000, sloupec *_podil = podíl převažující barvy v katastru.",
    "# Nejsou to údaje autorů mapy; licence projektu se na tyto sloupce nevztahuje.",
]

BODY = [
    dict(
        kod="01_rozsah", cislo="1", nazev="Rozsah Valašska: jádro, okraje a přechod",
        uvod="Jméno Valašsko původně označovalo jen horský kraj, kde se chovaly ovce valašským způsobem, a postupně se rozšířilo na velkou část "
             "východní Moravy. Prameny se shodnou na jádru kolem obou Bečev, na Vsetínsku, Rožnovsku, Valašskokloboucku a Brumovsku. "
             "Liší se v tom, podle čeho vést okraj a zda ho vůbec vést jednou čarou. Jednotlivé okraje popisují další území.",
        nazory=[
            ("Podle čeho Valašsko vymezit", [
                ("Podle vědomí obyvatel",
                 ["J. Štika (1973) se ptal, za koho se lidé sami pokládají a za koho je mají sousedé. Rozlišil vlastní jádro, okrajové území "
                  "a přechodnou oblast; výsledek ověřoval na lidové kultuře.",
                  "J. Válek (Naše Valašsko 1930) vycházel ze zjišťování pro národopisnou výstavu roku 1895 s dotazy na místě. "
                  "K Valašsku počítal i Frenštátsko, Štramberk, Starojicko, Kelečsko a Zlín."]),
                ("Podle kroje",
                 ["J. Klvaňa (1916) popsal valašské kroje v osmnácti okrscích od Hranic a Hodslavic po Brumov a Malenovice. O Kelečsku, "
                  "Hranicku, Starojicku a Hodslavsku píše, že je připojil, protože nejsou hanácké ani lašské.",
                  "B. Dudík (1873) vedl hranici valašského kroje přes Fryšták, Rusavu, Branky, Hodslavice a Štramberk k Palkovicím, na jihu přes "
                  "Šanov, Nevšovou, Provodov a Želechovice.",
                  "A. Jeřábková (sborník Slovácko 1968–69) kladla na počátek 19. století hranici valašského typu oděvu až za Luhačovice "
                  "a Bojkovice."]),
                ("Podle nářečí",
                 ["F. Bartoš (Dialektologie moravská 1886) vyjmenoval pohraniční farnosti valašského nářečí: Štítná, Vlachovice, Újezd, Zádveřice, "
                  "Hvozdná, Štípa, Fryšták, Rusava, Rajnochovice, Loučka, Branky, Choryně a Lešná. Proti slovenskému nářečí tu hranici "
                  "vedl podle kroje (haleny).",
                  "Štika (1973) upozorňuje, že se hranice jednotlivých nářečních znaků většinou nekryjí."]),
                ("Podle panství a správy",
                 ["Popisy panství z 18. a 19. století (F. J. Schwoy, G. Wolny) mluví o Valaších hlavně na panstvích Rožnov a Meziříčí, Vsetín, "
                  "Brumov a Hukvaldy."])]),
            ("Dá se vést přesná hranice", [
                ("Přechodná pásma místo čáry",
                 ["R. Jeřábek (Národopisná encyklopedie 2007) soudí, že pokusy o přesnou hranici po katastrech nedávají přijatelné výsledky.",
                  "Štika (1973) má na západě široké přechodné území: Zlínsko, Malenovicko, Fryštácko, hostýnské Záhoří a Kelečsko."]),
                ("Soupis obcí",
                 ["M. Václavek (Adresář a popis Valašska, 1898) vypsal kolem 190 obcí „dle starého rozdělení Valašska“.",
                  "Válek (1929, podle R. Jeřábka 2000) napočítal 203 obcí."])]),
            ("Jak se rozsah měnil", [
                ("Menší Valašsko před 19. stoletím",
                 ["K. J. Jurende (1815) má Valachy u pramenů Bečvy, u Rožnova a Meziříčí; Valachy kolem Vsetína, Klobouk a Brumova nazývá "
                  "podle E. Axmana Zálesáky.",
                  "K. Kadlec (1916) podle J. V. Práska uvádí jako západní mez na konci 18. století čáru Valašské Meziříčí – Valašské Klobouky; "
                  "Kelč, Fryšták, Vizovice a Zlín se podle něj počítají k Valašsku až později.",
                  "Podle Štiky (1973) se jádro během 19. století rozšířilo z panství hukvaldského, rožnovského a vsetínského na západ a na jih."]),
                ("Ústup na severu",
                 ["Štika (1973): Hukvaldsko s Frenštátem patřilo do poloviny 19. století k základnímu území Valašska; salaše a kroj tam zanikly "
                  "a víc se zdůraznilo odlišné nářečí."])]),
        ],
        mapy=["**Malach–Válka 2015:** ze 180 katastrů této mapy je ve Valašsku 171. Lešná a Perná jsou v Záhoří, Frenštátsko s Hodslavskem "
              "v přechodném pásu mezi Lašskem a Valašskem.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** souvislá plocha Valašska nechává bez barvy Slavičínsko, jih Brumovska, "
              "okolí Malenovic, Lešensko a část Podhoří.",
              "**J. Štika 1973:** mapa odlišuje okrajové a přechodné území od jádra; jako okraj má mimo jiné Slavičínsko, Lešensko, Hodslavsko "
              "a Frenštátsko, jako přechod Zlínsko a Fryštácko."],
        vyrez=([f"@{r}" for r in MAPA.REGIONY], 4)),
    dict(
        kod="02_slavicinsko", cislo="2", nazev="Slavičínsko a Vlachovsko",
        podklady=[("../slovacko/sporne_body/podklady_B.md", "oddíl Bojkovsko a Slavičínsko")],
        uvod="Jihozápadní cíp mapy mezi Slavičínem, Vlárou a Bojkovicemi. Kroj tu měl valašské i slovácké prvky a zanikl už v 19. století. "
             "Prameny se liší v tom, zda tudy vede okraj Valašska, okraj Slovácka, nebo luhačovské Zálesí. Pohled ze strany Slovácka "
             "popisuje sporné území 4 u mapy Slovácka.",
        nazory=[
            ("Slavičín, Hrádek, Divnice, Nevšová, Lipová, Rudimov, Rokytnice", [
                ("Mimo Valašsko, ke Slovákům",
                 ["F. Bartoš (1886): slavičínská farnost patří podle nářečí i bývalého kroje ke Slovákům.",
                  "F. V. Peřinka (Val.-Klobucký okres, 1905) to přejímá; kroj označuje za poloslovácký až polovalašský.",
                  "M. Václavek (1898) Slavičínsko mezi obcemi Valašska nemá; J. Válek ho vynechal na mapě z roku 1910 i ve stati z roku 1930.",
                  "K. Pavlištík (Zlínsko, 1995) kreslí Slavičín a Rokytnici na Slovácku."]),
                ("K luhačovskému Zálesí",
                 ["A. Václavík (1930) a K. Pavlištík (1995) k němu počítají Nevšovou, Lipovou, Rudimov a Petrůvku.",
                  "O. Floriánová a kol. (Lidové stavby známé neznámé, 2009) vedou podle staveb k Zálesí většinu Slavičínska a Vrbětice; Rokytnice "
                  "je u nich na rozhraní."]),
                ("Krojem k Valašsku",
                 ["B. Dudík (1873) vede hranici valašského kroje přes Šanov, Rokytnici, Bohuslavice nad Vláří a Nevšovou; Slavičín zůstává uvnitř.",
                  "A. Jeřábková (1968–69) počítá slavičínsko-bojkovský kroj počátku 19. století k valašskému typu."]),
                ("Okraj Valašska",
                 ["J. Štika (1973): Valaši z jádra obyvatele Slavičínska za Valachy nemají, cizí sousedé ano; vlastní povědomí je nevýrazné, "
                  "ale spíš valašské. Na obrázku s jeho hranicí z roku 2009 leží Slavičínsko vně.",
                  "J. Klvaňa (1918) popisuje kroj jako valašsko-slovenský: severní obce tíhly k Valachům, jižní k Bánovu.",
                  "Č. Kramoliš (1925): na Slavičínsku byl kroj „poloslovácký i polovalašský“."]),
                ("Dnešní vědomí obyvatel",
                 ["M. Šerý a P. Šimáček (Geografie 2013): většina dotázaných na Valašskokloboucku kreslila Slavičín do Valašska.",
                  "Š. Hýblová (diplomová práce UP 2020): na mapách dotázaných ze Slavičínska leží Slavičín v pásmu, které k Valašsku zahrnula "
                  "polovina až tři čtvrtiny z nich."])]),
            ("Bohuslavice nad Vláří a Šanov", [
                ("Mimo Valašsko",
                 ["Válek (1930): Bohuslavice nad Vláří vyloučil z Valašska už brumovský výbor pro výstavu roku 1895.",
                  "Štika (1973) má Šanov v přechodném území mezi Valašskem a Kopanicemi."]),
                ("K Valašsku",
                 ["Obě obce jsou na Dudíkově hranici valašského kroje (1873) a mezi krajními obcemi valašského typu u Jeřábkové (1968–69).",
                  "Bohuslavice nad Vláří zahrnuly do Valašska nejméně tři čtvrtiny dotázaných u Hýblové (2020)."])]),
            ("Vlachovice, Vrbětice, Vlachova Lhota, Křekov a Haluzice", [
                ("K Valašsku",
                 ["Bartoš (1886): Vlachovice jsou pohraniční valašská farnost.",
                  "Václavek (1898) řadí Vlachovice, Vrbětice a Vlachovu Lhotu k Brumovsku, Křekov ke Klobucku a Haluzice k Záhorsku.",
                  "Štika (1973) je má v jádru; Vlachovice a Haluzice jsou jeho krajní obce."]),
                ("Krojem na rozhraní",
                 ["Klvaňa (1918) je kromě Haluzic, které nejmenuje, počítá ke slavičínsko-bojkovskému okrsku. V soupisu valašských krojů z roku "
                  "1916 chybějí.",
                  "Václavík (1930, s. 10) uvádí podle Klvani jako čistě valašské obce až Jestřabí, Popov, Lipinu, Mirošov, Újezd a Loučku."])]),
        ],
        mapy=["**Malach–Válka 2015:** celé Slavičínsko i Vlachovsko je ve Valašsku, které pokračuje až k Bojkovicím a Pitínu.",
              "**Plocek 2002:** Slavičínsko a Vlachovsko jsou v barvě Valašska, Rokytnice a Rudimov na rozhraní, Šanov většinou na Uherskobrodsku.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Slavičínsko i Vlachovsko zůstávají bez barvy.",
              "**J. Válek 1910:** Slavičínsko, Rokytnice a Bohuslavice nad Vláří leží vně čáry, Vlachovsko uvnitř."],
        vyrez=(["@Slavičínsko", "Vlachovice", "k:Haluzice", "Křekov", "k:Bojkovice", "k:Petrůvka u Slavičína"], 2.5),
        ku=[(["k:Slavičín", "k:Hrádek na Vlárské dráze", "k:Divnice"], "slavičínská farnost: ke Slovákům (Bartoš, Peřinka); okraj Valašska (Štika 1973)"),
            (["k:Nevšová", "k:Lipová u Slavičína", "k:Rudimov"], "k luhačovskému Zálesí (Václavík, Pavlištík); okraj Valašska (Štika 1973)"),
            (["k:Rokytnice u Slavičína"], "Slovácko (Pavlištík 1995); hranice valašského kroje (Dudík, Jeřábková); okraj Valašska (Štika 1973)"),
            (["k:Bohuslavice nad Vláří"], "vyloučeny z Valašska roku 1895 (Válek 1930); valašský typ kroje (Jeřábková)"),
            (["k:Šanov"], "krajní obec valašského kroje (Dudík, Jeřábková); přechod ke Kopanicím (Štika 1973)"),
            (["k:Vlachovice", "k:Vrbětice", "k:Vlachova Lhota"], "pohraniční valašská farnost (Bartoš); jádro (Štika 1973)"),
            (["k:Křekov"], "slavičínsko-bojkovský kroj (Klvaňa 1918); jádro (Štika 1973)"),
            (["k:Haluzice"], "krajní obec jádra (Štika 1973); „někdy“ k Zálesí (Václavík)"),
            (["k:Petrůvka u Slavičína"], "Zálesí (Václavík); přechod (Štika 1973)"),
            (["k:Bojkovice", "k:Pitín", "k:Hostětín", "k:Krhov u Bojkovic"], "v přechodném území Valašska, Bojkovice a Krhov jen zčásti (Štika 1973); valašský typ kroje počátku "
                                                                "19. století (Jeřábková)")]),
    dict(
        kod="03_zlinsko", cislo="3", nazev="Zlínsko a Malenovsko",
        uvod="Dolní část údolí Dřevnice od Želechovic po Malenovice s vesnicemi na jih od Zlína. Bývalá panství zlínské a malenovické leží "
             "na styku Valašska, Slovácka a Hané a prameny je řadí ke všem třem, nebo je mají za přechodné území.",
        nazory=[
            ("Zlín a východní část údolí (Příluky, Lužkovice, Želechovice, Lípa, Jaroslavice, Kudlov, Prštné, Mladcová)", [
                ("K Valašsku",
                 ["J. Klvaňa (1916) má valašský krojový okrsek Zlínsko: Zlín, Prštné, Mladcová, Příluky, Lužkovice, Klečůvka, Želechovice, "
                  "Lípa, Jaroslavice a Kudlov.",
                  "F. Bartoš už roku 1886 poznamenal, že podle kroje by Zlínsko patřilo k Valašsku; v druhém dílu Dialektologie (1895) to "
                  "potvrzuje a zlínské nářečí vede mezi valašskými.",
                  "L. Rutte (Naše Valašsko 1941) má Zlínsko i Malenovsko za nejzápadnější výspu Valašska, zároveň za uzel tří oblastí.",
                  "J. Válek (1930) počítá k Valašsku Zlín s Březnicí; V. Kovářů (Zlínsko, 1995) řadí kroj Zlína a okolí k valašským.",
                  "F. V. Peřinka (Vizovský okres, 1907) počítá skoro celé zlínské panství k Valašsku, na jiném místě ale píše, že Zlínsko samo je "
                  "ryze slovenské."]),
                ("Mimo Valašsko, ke Slovákům",
                 ["Bartoš (1886) řadil zlínské nářečí ke slovenskému; lid panství se podle něj nehlásil k žádnému kmeni a jeho kroj se lišil "
                  "od všech sousedů.",
                  "Mapa L. Klabusaye (1892) má Příluky, Lužkovice, Želechovice, Lípu, Jaroslavice a Kudlov na Slovensku, tedy na Slovácku.",
                  "M. Václavek (1898) Zlín ani obce kolem něj k Valašsku nepočítá."]),
                ("Přechodné území",
                 ["J. Štika (1973) má bývalé zlínské panství v přechodném území, Lípu a Klečůvku na okraji Valašska. Valašský vliv se "
                  "podle něj v novější době spíš upevnil.",
                  "K. Pavlištík (Zlínsko, 1995) spojuje bývalá panství malenovické, zlínské, lukovské a vizovické do přechodové oblasti Podřevnicko.",
                  "A. Jeřábková (2000, 2007) řadí okolí Zlína ke smíšenému typu kroje jihozápadního Valašska."])]),
            ("Malenovsko (Malenovice, Louky, Lhotka, Karlovice, Lhota, Salaš, Březnice)", [
                ("K Valašsku",
                 ["Klvaňa (1916) má Malenovsko jako samostatný valašský okrsek; kroj tu podle něj přecházel do slováckého.",
                  "A. Jeřábková (1968–69) uvádí Lhotku, Louky, Malenovice, Karlovice a Salaš jako krajní obce valašského typu oděvu na počátku "
                  "19. století."]),
                ("Mimo Valašsko",
                 ["Válek na mapě z roku 1910 i ve stati z roku 1930 malenovické panství k Valašsku nepočítá.",
                  "Louky, Malenovice, Salaš, Lhotka, Lhota a Karlovice mají podle J. Běliče dolské nářečí. J. Kolařík (Zlínsko, 1995) dodává, "
                  "že se mluvčí dolských nářečí pokládají za Moravské Slováky, ale u Salaše a případně Malenovic má tuto hranici "
                  "za posunutou příliš na východ."]),
                ("Přechodné území",
                 ["Štika (1973) má Malenovice, Louky, Lhotku, Karlovice, Lhotu a Salaš v přechodné oblasti.",
                  "Březnici řadí A. Václavík (1930) mezi obce, které se počítají k Zálesí jen někdy."])]),
        ],
        mapy=["**Malach–Válka 2015:** celé Zlínsko i Malenovsko je ve Valašsku, okolí Zlína a Vizovic v něm má vyznačené Podřevnicko; na západě "
              "sousedí s Hanou, u Karlovic se Slováckem.",
              "**Plocek 2002:** Zlín, Malenovice, Želechovice, Březnice a Salaš jsou v barvě luhačovského Zálesí, Lužkovice a Klečůvka ve Valašsku, "
              "západní okraj zůstává bílý.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Zlín je v ploše Valašska, Malenovice, Louky, Karlovice, Lhota a Salaš zůstávají "
              "bez barvy.",
              "**J. Válek 1910:** Zlín leží přímo na čáře, Příluky, Lužkovice, Želechovice a Kudlov uvnitř, Prštné, Mladcová a Malenovsko vně."],
        vyrez=(["@Zlínsko", "k:Otrokovice", "k:Tečovice"], 3),
        ku=[(["k:Zlín"], "valašský kroj (Klvaňa, Rutte); mimo Valašsko (Bartoš 1886, Václavek); přechod (Štika 1973, Pavlištík)"),
            (["k:Prštné", "k:Mladcová"], "valašský kroj (Klvaňa, Rutte); vně čáry (Válek 1910)"),
            (["k:Příluky u Zlína", "k:Lužkovice", "k:Želechovice nad Dřevnicí", "k:Jaroslavice u Zlína", "k:Kudlov"],
             "valašský kroj (Klvaňa, Rutte); Slovensko (Klabusay 1892); přechod (Štika 1973)"),
            (["k:Lípa nad Dřevnicí", "k:Klečůvka"], "okraj Valašska (Štika 1973); Lípa na Slovensku, Klečůvka na čáře (Klabusay 1892)"),
            (["k:Malenovice u Zlína", "k:Louky nad Dřevnicí", "k:Lhotka u Zlína", "k:Karlovice u Zlína", "k:Salaš u Zlína", "k:Lhota u Zlína"],
             "valašské Malenovsko (Klvaňa); dolské nářečí (Bělič); přechod (Štika 1973)"),
            (["k:Březnice u Zlína"], "ke Zlínsku (Bartoš 1886); valašské Malenovsko (Klvaňa); „někdy“ k Zálesí (Václavík)"),
            (["k:Tečovice"], "kroj hanácký (Klvaňa); dolské nářečí (Kolařík 1995 podle Běliče)"),
            (["k:Pohořelice u Napajedel", "k:Oldřichovice u Napajedel", "k:Bohuslavice u Zlína"],
             "valašské Malenovsko (Klvaňa) a valašský typ kroje (Jeřábková); Oldřichovice a Bohuslavice mimo Valašsko (Štika 1973)")]),
    dict(
        kod="04_frystacko", cislo="4", nazev="Fryštácko a Lukovsko",
        uvod="Bývalé panství Lukov na západním okraji Hostýnských vrchů. Směrem k Holešovu začíná Haná a prameny se liší v tom, kde přesně. "
             "Fryštácký kroj měl hanácké prvky a obyvatelé Fryštáku neměli vyhraněné vědomí příslušnosti.",
        nazory=[
            ("Fryšták, Dolní a Horní Ves, Vítová, Lukov, Lukoveček, Štípa, Kostelec", [
                ("K Valašsku",
                 ["F. Bartoš (1886) počítá farnosti Fryšták a Štípa k pohraničním valašským.",
                  "Mapa L. Klabusaye (1892), výčet M. Václavka (1898) i J. Válek (1910 a 1930) mají bývalé lukovské panství ve Valašsku.",
                  "J. Klvaňa (1916) má Fryštácko mezi valašskými okrsky, krojem poněkud hanácké.",
                  "P. Kvasnička (Holešovský okres, 1929): v Lukovečku a dál na východ je kroj valašský, Fryšták má vlastní zvláštní kroj.",
                  "B. Dudík (1873) má Fryšták jako nejzazší hranici Valachů a zároveň rozhraní Hanáků, Slováků a Valachů."]),
                ("Okraj a přechod k Hané",
                 ["J. Štika (1973): Lukoveček, Lukov, Vítová a Štípa se k Valachům hlásí, ale Kašava a Vlčková je za ně nemají; Fryšták je "
                  "nevyhraněný a jeho kultura přechodná. Na obrázku s jeho hranicí z roku 2009 leží všechny vně.",
                  "K. Pavlištík (Zlínsko, 1995) kreslí Fryšták, Lukov i Držkovou v přechodovém Podřevnicku."]),
                ("K Hané",
                 ["G. Wolny (1838) řadí celé lukovské panství k Hanákům a Valachy tu neuvádí.",
                  "V. Kovářů (Zlínsko, 1995) uvádí na Fryštácku kroj východní Hané."])]),
            ("Kde začíná Haná (Racková, Přílepy, Žopy)", [
                ("Za Fryštákem a Lukovečkem",
                 ["Bartoš (1895) jmenuje jako pohraniční hanácké osady Rackovou, Přílepy, Žopy, Dobrotice a Brusné; stejně je má Klabusay (1892)."]),
                ("Neostré rozhraní",
                 ["Štika (1973): v Přílepích, Žopách a Dobroticích se nemají za pravé Hanáky; Rackovou počítají Přílepští kvůli nářečí k Valachům.",
                  "Racková se sama představuje jako poslední hanácká osada."])]),
            ("Rusava", [
                ("K Valašsku",
                 ["Bartoš (1886), Klabusay (1892), Václavek (1898), Válek i Štika (1973); u Štiky je to nejzápadnější obec jádra.",
                  "Klvaňa (1916) jí dává samostatný okrsek valašského kroje, A. Jeřábková (2007) zvláštní podobu severního typu."]),
                ("Enkláva mimo souvislé Valašsko",
                 ["Valašské muzeum v přírodě (2015) ji uvádí mezi valašskými enklávami, které vznikly osídlením v 17. století.",
                  "Dotázaní na Valašskokloboucku roku 2011 kladli Rusavu a Hostýnské vrchy většinou mimo Valašsko (Šerý a Šimáček 2013)."])]),
        ],
        mapy=["**Malach–Válka 2015:** celé Fryštácko i Rusava jsou ve Valašsku.",
              "**Plocek 2002:** Fryštácko je v barvě Valašska, Dolní Ves a Kostelec zůstávají bílé.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Fryštácko i Rusava jsou v ploše Valašska.",
              "**L. Klabusay 1892:** hranici Valašska kreslí západně od Fryštáku a Lukovečka."],
        vyrez=(["Fryšták", "Lukov", "k:Lukoveček", "k:Rusava", "k:Racková", "k:Přílepy u Holešova", "k:Štípa"], 3),
        ku=[(["k:Fryšták", "k:Dolní Ves", "k:Horní Ves u Fryštáku"], "pohraniční valašská farnost (Bartoš 1886); přechod (Štika 1973)"),
            (["k:Vítová", "k:Lukov u Zlína", "k:Štípa"], "hlásí se k Valachům, okraj (Štika 1973); lukovské panství (Válek 1930)"),
            (["k:Lukoveček"], "valašský kroj (Kvasnička 1929); hlásí se k Valachům (Štika 1973)"),
            (["k:Kostelec u Zlína"], "Štika (1973) v textu okraj, na mapě přechod"),
            (["k:Velíková", "k:Hvozdná", "k:Ostrata"], "jádro (Štika 1973); valašské osady s nářečím blízkým zlínskému (Bartoš 1886)"),
            (["k:Držková", "k:Kašava", "k:Vlčková", "k:Podkopná Lhota"], "jádro (Štika 1973); Držková v Podřevnicku (Pavlištík 1995)"),
            (["k:Rusava"], "samostatný okrsek kroje (Klvaňa); enkláva (Valašské muzeum 2015); jádro (Štika 1973)"),
            (["k:Racková", "k:Přílepy u Holešova", "k:Žopy"], "pohraniční hanácké osady (Bartoš 1895, Klabusay 1892)")]),
    dict(
        kod="05_vizovicko", cislo="5", nazev="Vizovicko, Slušovsko a pojem Podřevnicko",
        uvod="Horní povodí Dřevnice a Lutoninky. Většina pramenů je počítá k Valašsku, novější literatura ale zavedla název Podřevnicko "
             "a část autorů ho má za samostatné přechodové území. Samostatně se řeší Zádveřice, Raková a Veselá na rozhraní se Zlínskem.",
        nazory=[
            ("Vizovice, Slušovice a obce na sever a východ od nich", [
                ("K Valašsku",
                 ["M. Václavek (1898) tu má dvě podoblasti, Vyzovsko a Slušovsko; J. Klvaňa (1916) krojový okrsek Vizovsko.",
                  "Mapa L. Klabusaye (1892) řadí k Valašsku Slušovsko i Vizovicko.",
                  "J. Štika (1973) má Vizovice, Slušovice a vše na sever a východ od nich v jádru.",
                  "J. Válek (1929, podle R. Jeřábka 2000) počítá Vizovice k jižnímu Valašsku, Z. Jelínková (1994) podle tanců ke střednímu."]),
                ("Přechodové Podřevnicko",
                 ["K. Pavlištík (Zlínsko, 1995) kreslí Vizovice i s okolím v přechodové oblasti; otázku přitom nepokládá za dořešenou.",
                  "A. Jeřábková (2000, 2007) řadí Vizovicko ke smíšenému typu kroje; mužský oděv je bližší severnímu, ženský jižnímu typu."]),
                ("Valaši i Slováci",
                 ["E. Peck (Holešovské hejtmanství, 1892) píše, že na Vizovicku sídlí Valaši a Slováci.",
                  "F. V. Peřinka (Vizovský okres, 1907): okres se čítá k valašskému kmeni, ale ne celý."])]),
            ("Zádveřice, Raková a Veselá", [
                ("K Valašsku",
                 ["F. Bartoš (1886) má Zádveřice mezi pohraničními valašskými farnostmi; Václavek (1898) řadí všechny tři ke Slušovsku.",
                  "Klvaňa (1916) popisuje Zádveřice jako samostatný okrsek valašského kroje."]),
                ("Okraj Valašska",
                 ["Štika (1973) má Zádveřice, Rakovou a Veselou na mapě v okrajovém území."]),
                ("Mimo Valašsko",
                 ["Klabusay (1892) má Zádveřice na Slovensku, tedy na Slovácku.",
                  "A. Václavík (1930) uvádí Zádveřice mezi obcemi, které se někdy počítají k luhačovskému Zálesí."])]),
            ("Pojem Podřevnicko", [
                ("Užitečný název přechodového kraje",
                 ["Jméno zavedl J. Žíla-Lipjan, podle R. Jeřábka (2000) po roce 1920, podle A. Prudké (2017) počátkem 30. let; Pavlištík (1995) ho používá pro bývalá panství Malenovice, Zlín, Lukov, Vizovice "
                  "a statek Klečůvka.",
                  "A. Prudká (Acta musealia 2017): etnografové s tímto pojmem stále pracují."]),
                ("Umělý název",
                 ["R. Jeřábek (2000, 2007): název je nelidový a vyčleňování Podřevnicka bezdůvodné."])]),
        ],
        mapy=["**Malach–Válka 2015:** Vizovicko je ve Valašsku, část kolem Vizovic a Zlína má vyznačenou podoblast Podřevnicko.",
              "**Plocek 2002:** celé Vizovicko i Zádveřice jsou v barvě Valašska.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Podřevnicko je jen jméno uvnitř plochy Valašska."],
        vyrez=(["@Vizovicko"], 3),
        ku=[(["k:Vizovice", "k:Chrastěšov", "k:Lhotsko", "k:Bratřejov u Vizovic", "k:Lutonina", "k:Ublo", "k:Jasenná na Moravě"],
             "jádro (Štika 1973); Vizovice v Podřevnicku (Pavlištík 1995)"),
            (["k:Slušovice", "k:Všemina", "k:Dešná u Zlína", "k:Březová u Zlína", "k:Hrobice na Moravě", "k:Neubuz"],
             "jádro (Štika 1973); bývalé panství Lukov"),
            (["k:Trnava u Zlína"], "jádro (Štika 1973); Václavek ji má na Fryštácku, Klvaňa na Vizovsku"),
            (["k:Zádveřice"], "pohraniční valašská farnost (Bartoš); Slovensko (Klabusay 1892); okraj (Štika 1973)"),
            (["k:Raková"], "okraj (Štika 1973); vně hranice z roku 2009"),
            (["k:Veselá u Zlína"], "na rozhraní dvou krojových okrsků (Klvaňa); okraj (Štika 1973)")]),
    dict(
        kod="06_hostynske_vrchy", cislo="6", nazev="Hostýnské vrchy: Chvalčov a Rajnochovice",
        podklady=[("../cesko/okraje.md", "oddíly Přechodová šrafa a Kontrola podle Bečvy")],
        uvod="Severní úbočí Hostýnských vrchů nad Bystřicí pod Hostýnem. Lesnaté údolí Juhyně osídlili pasekáři, obce blíž Bystřici patří "
             "k jejímu spádu. Prameny je kladou na okraj Valašska, na Záhoří nebo k Hané.",
        nazory=[
            ("Chvalčov a Chvalčova Lhota", [
                ("K Valašsku",
                 ["Mapa L. Klabusaye (1892) má obě obce ve Valašsku."]),
                ("K Hané nebo Záhoří",
                 ["F. Bartoš (1895) jmenuje Chvalčov mezi pohraničními hanáckými osadami.",
                  "M. Václavek (1898) je mezi valašskými obcemi nemá. J. Válek (1930): dříve byly valašské, dnes tíhnou k Bystřici."]),
                ("Okraj, nebo přechod",
                 ["J. Štika (1973) je v textu počítá k okraji Valašska, na mapě k přechodnému hostýnskému Záhoří."]),
                ("Vlastní krojový okrsek",
                 ["A. Kubeša (Naše Valašsko 1947) doplnil ke Klvaňovým okrskům Bystřicko."])]),
            ("Rajnochovice a Podhradní Lhota", [
                ("K Valašsku",
                 ["Bartoš (1886): Rajnochovice jsou pohraniční valašská farnost; B. Dudík (1873) tudy vede hranici valašského kroje.",
                  "Klabusay (1892) i Válek (1910) je mají uvnitř, Václavek (1898) v podoblasti Kelecko."]),
                ("Okraj Valašska",
                 ["Štika (1973) u Rajnochovic nerozhoduje, zda patří k jádru, nebo k okraji; na mapě jsou stejně jako Podhradní Lhota na okraji."]),
                ("Kelečsko jako přilehlé území",
                 ["Valašské muzeum v přírodě (2015) řadí Rajnochovice ke Kelečsku, které uvádí jako území přilehlé k Valašsku."])]),
            ("Bystřice pod Hostýnem", [
                ("K Záhoří",
                 ["Klabusay (1892) i F. Přikryl (1891) ji mají na okraji Záhoří."]),
                ("K Valašsku",
                 ["M. Hnilicová (sborník Muzeum a identita, 2016): dotázaní přiklánějí město spíš k Valašsku a starší z nich jméno Záhoří téměř "
                  "neužívají. Autorka to vysvětluje mimo jiné souborem Rusava, folklorním hnutím a polohou pod horami."])]),
        ],
        mapy=["**Malach–Válka 2015:** Rajnochovice a Podhradní Lhota jsou ve Valašsku, Chvalčov a Chvalčova Lhota na jeho rozhraní "
              "se Záhořím.",
              "**Plocek 2002:** Chvalčov, Chvalčova Lhota, Rajnochovice i Podhradní Lhota jsou v barvě Valašska.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Rajnochovice jsou v ploše Valašska, Chvalčov na jejím okraji, Chvalčova Lhota a "
              "Podhradní Lhota mimo ni.",
              "**J. Válek 1910:** Chvalčov a Chvalčova Lhota leží vně čáry."],
        vyrez=(["Chvalčov", "k:Rajnochovice", "k:Podhradní Lhota", "k:Bystřice pod Hostýnem"], 4),
        ku=[(["k:Chvalčov"], "Valašsko (Klabusay 1892); pohraniční hanácká osada (Bartoš 1895); okraj, na mapě přechod (Štika 1973)"),
            (["k:Chvalčova Lhota"], "Valašsko (Klabusay 1892); vně (Válek 1910 a 1930); okraj, na mapě přechod (Štika 1973)"),
            (["k:Rajnochovice"], "pohraniční valašská farnost (Bartoš 1886); jádro, nebo okraj (Štika 1973); Kelečsko (Valašské muzeum 2015)"),
            (["k:Podhradní Lhota"], "hranice valašského kroje (Dudík); okraj (Štika 1973)"),
            (["k:Bystřice pod Hostýnem"], "okraj Záhoří (Přikryl, Klabusay); dotázaní ji dnes přiklánějí k Valašsku (Hnilicová)"),
            (["k:Osíčko"], "kelecké nářečí (Bartoš 1886), hanácká osada (Bartoš 1895); Kelecko (Václavek)")]),
    dict(
        kod="07_kelecsko", cislo="7", nazev="Kelečsko a Podhoří",
        podklady=[("../cesko/okraje.md", "oddíl Kontrola podle Bečvy")],
        uvod="Kraj mezi Kelčí, Brankami a Hostýnskými vrchy. Obce pod horami se blíží Valašsku, okolí Kelče má vlastní nářečí a kroj "
             "s hanáckými prvky. Hranice mezi Valašskem a Záhořím se tu proto kreslí na různých místech.",
        nazory=[
            ("Kelč, Babice, Lhota, Komárovice, Kladeruby, Němetice", [
                ("K Valašsku",
                 ["M. Václavek (1898) má samostatnou podoblast Kelecko s dvaceti obcemi od Rajnochovic po Těšice; J. Válek (1910 a 1930) počítá "
                  "Kelečsko k Valašsku.",
                  "J. Klvaňa (1916) připojil Kelecko k valašským krojům, protože není hanácké ani lašské.",
                  "Přetisk Dudíkovy práce O národních krojích moravských (1893, s. 10) počítá v dodatku Kelč mezi hlavnější města valašská. F. Bartoš (1885) ji s okolím počítá ještě k Valašsku, řečí se podle něj "
                  "ale liší."]),
                ("K Záhoří",
                 ["E. Domluvil (Val.-Meziříčský okres, 1914): obyvatelé Kladerub, Komárovic a Němetic se od Valachů lišili krojem i nářečím."]),
                ("Přechodné nebo přilehlé území",
                 ["F. Bartoš (1886) má kelecké jako zvláštní různořečí v kapitole o valašském nářečí.",
                  "J. Štika (1973) vede Kelečsko v přechodném území.",
                  "Valašské muzeum v přírodě (2015) ho zpracovává s Valašskem jako přilehlé území.",
                  "L. Uhlíková a kol. (Zlínský kraj v lidové písni, 2021) počítají Kelečsko k okrajovým oblastem Valašska."])]),
            ("Kunovice, Police a Komárno", [
                ("K Valašsku",
                 ["B. Dudík (1873) má Police jako hraniční obec Valachů; podle Bartoše (1886) jsou valašským sousedstvím keleckého nářečí.",
                  "Václavek (1898) řadí Kunovice a Komárno ke Kelecku, Police k Meziříčsku; všechny jsou u něj ve Valašsku."]),
                ("K Záhoří",
                 ["Domluvil (1914): Kunovice a Police se od Valachů lišily krojem i nářečím; kunovický kroj byl zčásti valašský a zčásti hanácký.",
                  "L. Klabusay (1892) má Komárno na Záhoří a obec se k němu hlásí i sama."]),
                ("Okraj a přechod",
                 ["Štika (1973) má Police na okraji Valašska a Kunovice s Komárnem v přechodném území."])]),
            ("Branky, Loučka, Podolí a Lázy", [
                ("K Valašsku",
                 ["Bartoš (1886): Branky a Loučka jsou pohraniční valašské farnosti. Václavek (1898) je řadí k Meziříčsku.",
                  "Klvaňa (1916) je má v části okrsku nazvané Podhoří, která je možná samostatným okrskem."]),
                ("Okraj Valašska",
                 ["Štika (1973) má na mapě všechny čtyři na okraji; v textu jmenuje Branky ještě jako krajní obec jádra.",
                  "Domluvil (1914): kroj ve farnosti Loučka býval zčásti valašský a zčásti hanácký; vzhledem je Loučka podobná záhorským dědinám."]),
                ("Kelečsko",
                 ["Valašské muzeum v přírodě (2015) je počítá ke Kelečsku."])]),
            ("Choryně", [
                ("K Valašsku",
                 ["Bartoš (1886): pohraniční valašská farnost; Václavek (1898) ji řadí k Meziříčsku, Štika (1973) na okraj Valašska."]),
                ("K Záhoří a Hané",
                 ["Domluvil (1914): zástavbou se podobá záhorským osadám. A. Jeřábková (2000) píše, že se v Choryni údajně nosil i hanácký kroj, možná ojediněle."])]),
        ],
        mapy=["**Malach–Válka 2015:** Kunovice, Police, Branky a Loučka jsou ve Valašsku; Kelč, Babice a Němetice v regionu Kelečsko, Pobečví "
              "a Záhoří. Choryně, Kladeruby a Komárno leží na rozhraní.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Branky, Loučka, Podolí a Lázy jsou v ploše Valašska, Kunovice, Komárno a Kelečsko "
              "bez barvy, Police na okraji.",
              "**J. Válek 1910:** celé Kelečsko je uvnitř čáry Valašska."],
        vyrez=(["Kelč", "k:Komárno", "k:Kunovice", "Branky", "Choryně", "k:Němetice", "k:Kladeruby|Vsetín", "k:Lázy u Valašského Meziříčí"], 2.5),
        ku=[(["k:Kelč-Nové Město", "k:Kelč-Staré Město", "k:Babice u Kelče", "k:Lhota u Kelče"], "Kelecko ve Valašsku (Václavek, Klvaňa, Válek); vlastní různořečí (Bartoš 1886); přechod (Štika 1973)"),
            (["k:Kladeruby|Vsetín", "k:Komárovice", "k:Němetice"], "kroj a nářečí jiné než valašské (Domluvil 1914); Kelečsko (Valašské muzeum 2015)"),
            (["k:Kunovice"], "kroj zčásti valašský, zčásti hanácký (Domluvil 1914); přechod (Štika 1973)"),
            (["k:Police u Valašského Meziříčí"], "hranice Valachů (Dudík); podhorácký kroj (Domluvil 1914); okraj (Štika 1973)"),
            (["k:Komárno"], "Záhoří (Klabusay 1892 i obec sama); Kelecko ve Valašsku (Václavek)"),
            (["k:Branky"], "pohraniční valašská farnost (Bartoš); v textu jádro, na mapě okraj (Štika 1973)"),
            (["k:Loučka u Valašského Meziříčí", "k:Podolí u Valašského Meziříčí", "k:Lázy u Valašského Meziříčí"],
             "Podhoří (Klvaňa); okraj (Štika 1973); Kelečsko (Valašské muzeum 2015)"),
            (["k:Choryně"], "pohraniční valašská farnost (Bartoš); snad i hanácký kroj (Jeřábková 2000); okraj (Štika 1973)"),
            (["k:Lhota u Choryně"], "Meziříčsko (Václavek); Kelečsko (Valašské muzeum 2015); jádro (Štika 1973)")]),
    dict(
        kod="08_lesensko_starojicko", cislo="8", nazev="Lešensko, Hustopečsko a Starojicko",
        podklady=[("../morava/kravarsko_a_lassko.md", "vymezení Kravařska")],
        uvod="Obce v Moravské bráně severně od Valašského Meziříčí, na předělu Bečvy a Odry. Vedle valašských prvků tu byly kroje a čepce "
             "z Kravařska a nářečí s lašskými rysy. Prameny proto posouvají okraj Valašska od Valašského Meziříčí až za Starý Jičín.",
        nazory=[
            ("Lešná, Lhotka, Perná, Příluky, Vysoká, Jasenice, Mštěnovice a Bynina", [
                ("K Valašsku",
                 ["F. Bartoš (1886) má Lešnou mezi pohraničními valašskými farnostmi; M. Václavek (1898) řadí Lešensko k Meziříčsku.",
                  "J. Klvaňa (1916) má Lešnou, Lhotku, Pernou, Příluky a Vysokou v okrsku Hustopečsko a Jasenici, Mštěnovice a Byninu "
                  "na Valašskomeziříčsku; obojí mezi valašskými kroji.",
                  "G. Wolny (1835) uvádí na panství Lešná valašské nářečí."]),
                ("Přechod ke Kravařsku",
                 ["E. Domluvil (Val.-Meziříčský okres, 1914): Lešná, Lhotka, Perná, Příluky a Vysoká tvoří přechod ke Kravařsku a nosily se "
                  "tu kravařské čepce. Byninu má krojem i stavbami za valašskou."]),
                ("Okraj Valašska",
                 ["J. Štika (1973) klade všechny do okrajového území, Vysokou jen na mapě."])]),
            ("Hustopečsko a Pobečví", [
                ("K Valašsku",
                 ["Klvaňa (1916) má Hustopečsko mezi valašskými okrsky, Václavek (1898) je připojuje k podoblasti Jicko.",
                  "Hranický okres (Vlastivěda moravská, 1909) uvádí valašské prvky kroje v Hustopečích a Miloticích."]),
                ("Přechod",
                 ["Štika (1973) má Pobečví až po Špičky v přechodném území.",
                  "Hranicko podle Klvani (1916) krojem i nářečím tíhlo k Hané."])]),
            ("Starojicko", [
                ("K Valašsku",
                 ["J. Válek (1910 a 1930) i Václavek (1898, Jicko) je počítají k Valašsku. Bartoš (1886) má starojické různořečí mezi valašskými.",
                  "Štika (1973): asi deset obcí se kloní spíš k Valachům a označení Lach odmítá; na mapě je má v přechodném území."]),
                ("Ke Kravařsku",
                 ["R. Malach a M. Válka (2015) je mají v Kravařsku, R. Jeřábek (mapa v Národopisné encyklopedii, 2007) v ploše Kravařska a Lašska. Štika takové zařazení "
                  "pokládá podle A. Turka "
                  "za umělé."])]),
        ],
        mapy=["**Malach–Válka 2015:** Lešná a Perná jsou v regionu Kelečsko, Pobečví a Záhoří, Lhotka na jeho rozhraní s Valašskem; Jasenice, "
              "Vysoká a Bynina v pásu k Lašsku. Starojicko je v Kravařsku.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Lešná, Lhotka, Perná a Vysoká zůstávají bez barvy, Jasenice je na okraji, Příluky, "
              "Mštěnovice a Bynina jsou "
              "ve Valašsku, Starý Jičín v Kravařsku.",
              "**J. Válek 1910:** uvnitř čáry Valašska je Lešensko, Hustopečsko i Starojicko."],
        vyrez=(["Lešná", "k:Bynina", "k:Hustopeče nad Bečvou", "k:Starý Jičín", "k:Milotice nad Bečvou"], 3),
        ku=[(["k:Lešná"], "pohraniční valašská farnost (Bartoš); přechod ke Kravařsku (Domluvil 1914); okraj (Štika 1973)"),
            (["k:Lhotka nad Bečvou", "k:Perná u Valašského Meziříčí", "k:Příluky"], "kravařské čepce, přechod ke Kravařsku (Domluvil 1914); okraj (Štika 1973)"),
            (["k:Vysoká u Valašského Meziříčí"], "kravařské čepce, ještě se zelenými valašskými župicemi (Domluvil 1914)"),
            (["k:Jasenice u Valašského Meziříčí", "k:Mštěnovice"], "Valašskomeziříčsko (Klvaňa); okraj (Štika 1973)"),
            (["k:Bynina"], "krojem i stavbami valašská (Domluvil 1914); okraj (Štika 1973)"),
            (["k:Hustopeče nad Bečvou", "k:Milotice nad Bečvou"], "valašské prvky kroje (Vlastivěda 1909); přechod (Štika 1973)"),
            (["k:Starý Jičín", "k:Jičina"], "k Valašsku (Václavek, Válek); přechod (Štika 1973)")]),
    dict(
        kod="09_frenstatsko_hodslavsko", cislo="9", nazev="Frenštátsko a Hodslavsko",
        podklady=[("../morava/kravarsko_a_lassko.md", "oddíl Frenštátsko a Ondřejník")],
        uvod="Severní úpatí Beskyd od Hostašovic po Trojanovice. Valašský kroj a pastevectví se tu setkávají s lašským nářečím. "
             "Prameny posuzují různě i jednotlivé části tohoto pásu.",
        nazory=[
            ("Frenštát, Trojanovice a Bordovice", [
                ("K Valašsku",
                 ["J. Felix (Frenštátský okres, 1908): obyvatelé Frenštátu si říkají Valaši. V celém okrese jsou zvyky stejné a kroj býval stejný "
                  "jako na Rožnovsku, Meziříčsku a Vsetínsku, jen nářečí se poněkud liší.",
                  "M. Václavek (1898) má samostatnou podoblast Frenštátsko; J. Válek (1930) počítá k Valašsku celý frenštátský okres.",
                  "Z. Jelínková (Valašsko, 1994) má Frenštátsko mezi podoblastmi severního Valašska.",
                  "F. Bartoš (1885) počítá k Valašsku i Frenštát s okolím."]),
                ("K Lašsku",
                 ["F. Bartoš (1886) má okolí Frenštátu v lašském nářečí, i když si tam lidé Laši neříkali; k Lašsku je podle Štiky (1973) "
                  "výslovně zařadil až později.",
                  "J. Klvaňa (1916) kladl Frenštátsko k Lašsku a do soupisu valašských krojů ho nepojal; okrsek Frenštátsko doplnil "
                  "A. Kubeša (1947).",
                  "Přednáška O lidu lašském (Moravská orlice 1903) počítá velkou část okresu k Lachům, ale přiznává, že Lach se spíš prohlásí za Valacha."]),
                ("Pomezí a okraj",
                 ["Z. Jelínková (Lašsko, 1996) vymezuje valašsko-lašské pomezí od Frenštátu a Trojanovic ke Kunčicím, Kozlovicím a Hukvaldům.",
                  "Štika (1973): do poloviny 19. století patřilo k základnímu území Valašska; v době výzkumu bylo valašské povědomí nejvýraznější "
                  "v Trojanovicích, zřejmé v Bordovicích a Frenštátě.",
                  "Valašské muzeum v přírodě (2015) má Frenštátsko jako přilehlé území.",
                  "D. Stránská (Naše Valašsko 1948) popisuje frenštátský kroj jako vlastní typ s vazbami na Kravařsko."])]),
            ("Hodslavice, Hostašovice, Mořkov a Veřovice", [
                ("K Valašsku",
                 ["Bartoš (1886) řadí starojické různořečí Hodslavic, Mořkova a Veřovic k valašskému nářečí. B. Dudík (1873) vede hranici "
                  "valašského kroje přes "
                  "Hodslavice a Mořkov.",
                  "Klvaňa (1916) má mezi valašskými okrsky Hodslavsko; kroj podle něj u Hodslavic přecházel do lašského.",
                  "A. Jeřábková (2007) vede přes Hodslavice, Veřovice a Mořkov severní hranici valašského kroje."]),
                ("Okraj Valašska",
                 ["Štika (1973) má všechny čtyři obce v okrajovém území.",
                  "Hodslavice se samy představují na rozhraní Kravařska a Valašska, Hostašovice jako kout Kravařska i vstupní brána na Valašsko."]),
                ("Hranice Lašska",
                 ["Jelínková (1996) vede přes Hodslavice a Veřovice hranici Lašska."])]),
        ],
        mapy=["**Malach–Válka 2015:** celý pás od Hostašovic po Trojanovice je v přechodné šrafě mezi Lašskem a Valašskem.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Valašsko a Lašsko odděluje úzký nevybarvený pás; Frenštát je na jeho valašské straně, "
              "Hodslavice zůstávají bez barvy.",
              "**J. Válek 1910:** Frenštátsko i Hodslavsko jsou uvnitř čáry Valašska."],
        vyrez=(["@Frenštátsko a Hodslavsko", "k:Lichnov u Nového Jičína", "k:Tichá na Moravě"], 2.5),
        ku=[(["k:Frenštát pod Radhoštěm"], "obyvatelé si říkají Valaši (Felix 1908); nářečím k Lachům (Bartoš); okraj (Štika 1973)"),
            (["k:Trojanovice"], "kroj býval jako na Rožnovsku (Felix 1908); nejvýraznější valašské povědomí (Štika 1973)"),
            (["k:Bordovice"], "Frenštátsko (Václavek); zřejmé valašské povědomí (Štika 1973)"),
            (["k:Hodslavice"], "hranice kroje (Dudík, Jeřábková); starojické různořečí (Bartoš); okraj (Štika 1973)"),
            (["k:Mořkov", "k:Veřovice"], "starojické různořečí (Bartoš); severní hranice kroje (Jeřábková); okraj (Štika 1973)"),
            (["k:Hostašovice"], "Jicko (Václavek); okraj (Štika 1973)"),
            (["k:Lichnov u Nového Jičína", "k:Tichá na Moravě"], "Frenštátsko ve Valašsku (Václavek); valašsko-lašské pomezí (Jelínková: Tichá)")]),
    dict(
        kod="10_kozlovicko_ostravice", cislo="10", nazev="Kozlovicko, horní Ostravice a Štramberk",
        podklady=[("../morava/kravarsko_a_lassko.md", "oddíl Frenštátsko a Ondřejník")],
        uvod="Vesnice bývalého hukvaldského panství pod Ondřejníkem a Lysou horou. Na mapě leží mimo Valašsko, v Lašsku. Starší prameny je "
             "ale k Valašsku počítaly a část obyvatel se k němu hlásí dodnes.",
        nazory=[
            ("Kozlovice, Měrkovice, Kunčice, Pstruží, Lhotka", [
                ("K Valašsku",
                 ["V. Plotěný (Český lid 1903) popsal kroj „moravských Valachů v Kozlovicích a okolí“. Podle Frenštátského okresu (1908) se "
                  "Kozlovičtí k Valachům hlásili; obec se tak představuje i dnes.",
                  "M. Václavek (1898) má Kozlovice a Kunčice na Frenštátsku, J. Válek (1910) i Pstruží uvnitř čáry Valašska.",
                  "G. Wolny (1835) uvádí Valachy v horských obcích hukvaldského panství, mimo jiné v Kozlovicích, Měrkovicích, Kunčicích, Pstruží "
                  "a Lhotce."]),
                ("Okraj a přechod",
                 ["J. Štika (1973) má Kozlovice, Měrkovice, Kunčice a Pstruží na okraji Valašska jako obce, které dříve patřily k vlastnímu "
                  "Valašsku; Lhotku klade do přechodného území."]),
                ("K Lašsku",
                 ["R. Malach a M. Válka (2015) i R. Jeřábek (mapa v Národopisné encyklopedii, 2007) je mají v Lašsku.",
                  "Z. Jelínková (1996) tu má valašsko-lašské pomezí uvnitř Lašska."])]),
            ("Čeladná, Ostravice a Staré Hamry", [
                ("K Valašsku",
                 ["Václavek (1898) řadí Čeladnou a Ostravici k Frenštátsku. Válek (1910) má všechny tři uvnitř čáry Valašska, Ostravici a Staré "
                  "Hamry i ve Valašsku v užším smyslu.",
                  "G. Wolny (1835) uvádí v Čeladné a Ostravici Valachy."]),
                ("Okraj Valašska",
                 ["J. Štika (1973): Čeladná a Ostravice patřily k nejsilnější oblasti salašnictví a dříve k vlastnímu Valašsku. Valašské povědomí tu "
                  "bylo ještě v době výzkumu zřejmé, kolem Frýdlantu žádné, odmítavé nebo mlhavé."]),
                ("K Lašsku",
                 ["Jelínková (1996) počítá Ostravici a Staré Hamry k horskému Lašsku."])]),
            ("Štramberk a Příborsko", [
                ("K Valašsku",
                 ["Dudík (1873) vedl hranici valašského kroje přes Štramberk a Kopřivnici; Válek (1930) má Štramberk ve Valašsku, Kopřivnici jen "
                  "kvůli tvaru mapy.",
                  "A. Jeřábková (2000): Štramberk byl severní výspou valašského kroje.",
                  "Příborský okres (1917): ve Větřkovicích, Mniší, Drnholci, Kopřivnici a Závišicích bylo asi před padesáti lety znát valašské "
                  "nářečí."]),
                ("K Lašsku",
                 ["F. Bartoš (1906, podle Z. Jelínkové 1996) a sama Jelínková je mají v Lašsku."]),
                ("Přechod",
                 ["Štika (1973) má území od Štramberka po Frýdlant v přechodné oblasti valašsko-lašské."])]),
        ],
        mapy=["**Malach–Válka 2015:** Kozlovice, Kunčice, Čeladná, Ostravice i Štramberk jsou v Lašsku, Staré Hamry v Těšínském Slezsku.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Štramberk a Kozlovice jsou na lašské straně nevybarveného pásu.",
              "**J. Válek 1910:** čára Valašska zahrnuje Kozlovice, Pstruží, Čeladnou, Ostravici, Staré Hamry i Morávku; Štramberk s okolím má "
              "jako oddělenou plochu."],
        vyrez=(["Kozlovice", "k:Kunčice pod Ondřejníkem", "k:Čeladná", "k:Ostravice 1", "k:Štramberk", "k:Mniší"], 3),
        ku=[(["Kozlovice"], "Kozlovice se hlásí k Valachům (Vlastivěda 1908 i dnes), Měrkovice jsou jejich částí; pomezí (Jelínková)"),
            (["k:Kunčice pod Ondřejníkem", "k:Pstruží"], "valašsko-lašské pomezí (Jelínková); vyspělé salašnictví (Štika 1973)"),
            (["k:Lhotka u Frýdku-Místku"], "valašsko-lašské pomezí (Jelínková)"),
            (["k:Čeladná", "k:Ostravice 1"], "nejsilnější salašnictví, zřejmé valašské povědomí (Štika 1973); horské Lašsko (Jelínková: Ostravice)"),
            (["k:Staré Hamry 1"], "Valašsko v užším smyslu (Válek 1910); horské Lašsko (Jelínková)"),
            (["k:Štramberk"], "severní výspa valašského kroje (Jeřábková); Lašsko (Bartoš 1906, Jelínková)"),
            (["k:Mniší", "k:Kopřivnice"], "dříve znatelné valašské nářečí (Vlastivěda 1917)")]),
    dict(
        kod="11_slopne_luhacovicko", cislo="11", nazev="Slopné, Lhoty a Luhačovicko",
        podklady=[("../slovacko/sporne_body/podklady_B.md", "oddíl Luhačovské Zálesí")],
        uvod="Pás mezi Vizovicemi, Újezdem a Luhačovicemi. Na mapě patří k luhačovskému Zálesí na Slovácku. Prameny se rozcházejí hlavně "
             "u Slopného a u staršího kroje celého Luhačovicka, který měl valašské znaky.",
        nazory=[
            ("Slopné", [
                ("K Valašsku",
                 ["M. Václavek (1898) ho řadí k podoblasti Záhorsko spolu s Loučkou a Újezdem; J. Válek (1910 a 1930) ho má ve Valašsku.",
                  "J. Štika (1973) ho má na okraji Valašska; nářečím je k němu podle Štikova přehledu počítal i A. Vašek (1967)."]),
                ("K luhačovskému Zálesí",
                 ["J. Klvaňa (1916): Slopné má kroj pozlovský, který řadil ke slováckým.",
                  "A. Václavík (1930) i K. Pavlištík (Zlínsko, 1995) ho mají v Zálesí; stejně O. Floriánová a kol. (2009) podle staveb.",
                  "Mapa L. Klabusaye (1892) ho klade na Slovensko, tedy na Slovácko."])]),
            ("Sehradice, Horní a Dolní Lhota", [
                ("K Valašsku",
                 ["B. Dudík (1873) vede přes Sehradice hranici valašského kroje.",
                  "A. Vašek (1967) počítal podle Štikova přehledu Sehradice i obě Lhoty nářečím k Valašsku."]),
                ("Mimo Valašsko",
                 ["Klabusay (1892) i Válek (1910) je mají vně; Václavík (1930) je počítá k jádru Zálesí."]),
                ("Přechodné území",
                 ["Štika (1973) je klade do přechodné oblasti."])]),
            ("Luhačovice a okolí", [
                ("Valašský typ kroje na počátku 19. století",
                 ["A. Jeřábková (1968–69) počítá luhačovický okrsek ke starému valašskému typu oděvu; slovácké součásti sem podle ní pronikaly "
                  "během 19. století. Výsledek označuje za jedno z možných řešení, ne za hranici obou oblastí.",
                  "Klvaňa podle ní názor měnil: Luhačovicko připojoval jednou k valašským, nakonec k moravskoslovenským krojům."]),
                ("Slovácko nebo samostatné Zálesí",
                 ["Podrobně to popisuje sporné území 5 u mapy Slovácka. Václavík (1930) zařazení nepokládal za vyřešené."])]),
        ],
        mapy=["**Malach–Válka 2015:** Slopné leží na rozhraní Slovácka a Valašska, Sehradice, Lhoty a Luhačovice jsou ve Slovácku.",
              "**Plocek 2002:** Slopné je v barvě Valašska, Sehradice na hranici barev, Lhoty a Luhačovice v luhačovském Zálesí.",
              "**J. Válek 1910:** Slopné je uvnitř čáry, Sehradice, Lhoty a Provodov vně."],
        vyrez=(["k:Slopné", "k:Sehradice", "k:Horní Lhota u Luhačovic", "k:Dolní Lhota u Luhačovic", "k:Provodov na Moravě", "k:Luhačovice",
                "@Újezdsko"], 2.5),
        ku=[(["k:Slopné"], "okraj Valašska (Štika 1973); Zálesí (Václavík, Pavlištík); Slovensko (Klabusay 1892)"),
            (["k:Sehradice", "k:Horní Lhota u Luhačovic", "k:Dolní Lhota u Luhačovic"], "Zálesí (Václavík); přechod (Štika 1973)"),
            (["k:Provodov na Moravě"], "hranice valašského kroje (Dudík); první obec Zálesí (Pavlištík podle Bartoše)"),
            (["k:Luhačovice"], "smíšený typ kroje (Jeřábková 2000); Zálesí (Václavík)"),
            (["k:Loučka I", "k:Loučka II"], "jádro (Štika 1973); vědomí odlišnosti od obcí na Kloboucku (Václavík)")]),
    dict(
        kod="12_enklavy", cislo="12", nazev="Valašské enklávy v Chřibech",
        uvod="Několik vesnic na svazích Chřibů, daleko od souvislého Valašska, založili nebo dosídlili v 17. století osadníci z valašských "
             "panství. Prameny se liší v tom, zda původ osadníků stačí k tomu, aby se obce počítaly k Valašsku.",
        nazory=[("", [
            ("Valašské enklávy",
             ["Valašské muzeum v přírodě (E. Románková 2015) uvádí Halenkovice, Žlutavu, Jankovice, Košíky, Kudlovice, Novou Dědinu a Rusavu "
              "jako valašské enklávy vzniklé osídlením hraběte z Rottalu.",
              "J. Štika (1973) má Jankovice a Novou Dědinu mezi místy, kde se salašnictví ujalo jen krátkodobě.",
              "Zdounecký okres (Vlastivěda moravská, 1910) uvádí Novou Dědinu jako obec osadníků z Valašska."]),
            ("Podle pozdějšího kroje a nářečí ke Slovácku nebo Hané",
             ["J. Klvaňa (1918) má Jankovice, Košíky, Kudlovice a Halenkovice v krojových okrscích Slovácka; Halenkovice byly podle něj (1899) "
              "osídleny "
              "z Kopanic.",
              "F. Bartoš (1886) má Žlutavu, Halenkovice a Novou Dědinu ve slovenském nářečí.",
              "Žlutava uvádí osídlení Valachy, ale dnešní nářečí má dolské; J. Kolařík (Zlínsko, 1995) ji řadí k dolským nářečím také.",
              "Štikovo okrajové ani přechodné území k Chřibům nesahá."])])],
        mapy=["**Malach–Válka 2015:** Halenkovice, Žlutava, Košíky, Jankovice a Kudlovice jsou ve Slovácku, Nová Dědina na Hané.",
              "**Plocek 2002:** Halenkovice, Žlutava, Košíky, Jankovice a Nová Dědina jsou v barvě Hané, Kudlovice na Uherskohradišťsku."],
        vyrez=(["k:Halenkovice", "k:Žlutava", "k:Košíky", "k:Jankovice u Uherského Hradiště", "k:Kudlovice", "k:Nová Dědina"], 3),
        ku=[(["k:Halenkovice", "k:Kudlovice", "k:Košíky"], "valašská enkláva podle původu osadníků (Valašské muzeum 2015)"),
            (["k:Jankovice u Uherského Hradiště"], "enkláva (Valašské muzeum 2015); krátkodobé salašnictví (Štika 1973)"),
            (["k:Žlutava"], "enkláva (Valašské muzeum 2015); dolské nářečí (Kolařík 1995)"),
            (["k:Nová Dědina"], "enkláva (Valašské muzeum 2015); osadníci z Valašska (Vlastivěda 1910)")]),
    dict(
        kod="13_vnitrni_cleneni", cislo="13", nazev="Vnitřní členění Valašska",
        uvod="Ustálené dělení Valašska na podoblasti neexistuje. Podle kroje a tance vycházejí dva nebo tři velké celky, soupisy obcí mají "
             "podoblastí třináct až osmnáct. Hranice mezi nimi se nejvíc rozcházejí na horní Vsetínské Bečvě, v údolí Senice "
             "a mezi Rožnovem a Valašským Meziříčím.",
        nazory=[
            ("Kolik má Valašsko částí", [
                ("Sever a jih",
                 ["J. Válek (1929, podle R. Jeřábka 2000) počítá k severu Valašské Meziříčí, Rožnov, Frenštát, Štramberk, Starý Jičín a Kelč, k jihu Vsetín, Vizovice, "
                  "Zlín, Klobouky a Brumov."]),
                ("Tři části",
                 ["Z. Jelínková (1994) podle tanců: sever (Frenštátsko, Rožnovsko, Valašskomeziříčsko), střed (Vsetínsko s Vizovickem "
                  "a Zlínskem, zvlášť Rusava) a jih (Valašskokloboucko).",
                  "A. Jeřábková (2007) podle kroje: severní typ (Vsetínsko, Rožnovsko, Valašskomeziříčsko), jižní typ (Valašskokloboucko, Závrší) "
                  "a smíšený typ na jihozápadě.",
                  "Č. Kramoliš (1925) rozeznává kroj rožnovský, vsacký a valašskokloboucký."]),
                ("Drobnější podoblasti po obcích",
                 ["M. Václavek (1898) má třináct podoblastí, podle čeho je vedl, neuvádí. J. Klvaňa (1916) popsal osmnáct krojových okrsků, "
                  "A. Kubeša (1947) přidal čtyři. D. Stránská (1948) upozorňuje, že Klvaňovy okrsky sledují farnosti.",
                  "Valašské muzeum v přírodě (2015) dělí region na Rožnovsko, Vsetínsko, Valašskomeziříčsko, Senicko a přilehlé Kelečsko; "
                  "jih nerozepisuje."])]),
            ("Velké a Malé Karlovice", [
                ("K Rožnovsku",
                 ["Václavek (1898), Klvaňa (1916) i Valašské muzeum v přírodě (2015); obec patřila k rožnovskému panství."]),
                ("Ke Vsetínsku",
                 ["Dnes se počítají k Hornímu Vsacku: leží v údolí Vsetínské Bečvy a tak je uvádí i průvodce po Valašsku."])]),
            ("Zašová, Střítež, Veselá, obě Lhoty, Brňov, Malá a Valašská Bystřice", [
                ("K Valašskomeziříčsku",
                 ["Václavek (1898) má všechny kromě Valašské Bystřice na Meziříčsku; Klvaňa (1916) kromě Zašové a Stříteže také."]),
                ("K Rožnovsku",
                 ["Valašské muzeum v přírodě (2015) řadí k Rožnovsku všechny, Klvaňa (1916) jen Zašovou a Střítež.",
                  "E. Domluvil (1914): Veselá a Střítež se nářečím kloní k Rožnovsku."]),
                ("Kroj Valašské Bystřice",
                 ["Václavek (1898) i Valašské muzeum (2015) ji mají na Rožnovsku, Klvaňa (1916) krojem na Valašskomeziříčsku."])]),
            ("Údolí Senice a Hornolidečsko", [
                ("Samostatná podoblast",
                 ["Václavek (1898) má podoblast Údolí Senice od Lužné po Střelnou a Lačnov; Valašské muzeum (2015) Senicko bez Lačnova, "
                  "ale s Leskovcem, Valašskou Polankou, Prlovem a Pozděchovem.",
                  "Název Hornolidečsko je novější, užívá ho sdružení obcí založené roku 1994."]),
                ("Součást Vsetínska",
                 ["Klvaňa (1916) má obce od Leskovce a Polanky po Střelnou jako jednu ze skupin okrsku Vsacko.",
                  "Leskovec a Valašskou Polanku řadí ke Vsacku i Václavek, Prlov a Pozděchov k Vizovicku."]),
                ("K jihu",
                 ["J. Štika (1973): horské obce od Valašské Senice po Brumov mají hospodářstvím, nářečím i kulturou blízko k Púchovské dolině. "
                  "Hornatým východním částem Kloboucka a Brumovska říkali sousedé od Vizovic a Luhačovic Horňáci."])]),
            ("Skupiny s vlastním krojem", [
                ("Závrší (Nedašov, Nedašova Lhota, Návojná)",
                 ["Jako samostatnou skupinu ho uvádějí Štika (1973), R. Jeřábek (2000) i Jeřábková (2007). F. Bartoš (1886) má zvláštní nářeční "
                  "tvar v Nedašově, Nedašově Lhotě a Bylnici, Návojná se drží Klobouk."]),
                ("Nový Hrozenkov a okolí",
                 ["Klvaňa (1916) uvádí hrozenkovskou skupinu Vsacka a zvláštní orsácký kroj; Jeřábková (2007) má Nový Hrozenkov za zvláštní podobu "
                  "severního typu."]),
                ("Pržensko (Jablůnka, Pržno, Mikulůvka, Ratiboř, Kateřinice)",
                 ["Klvaňa (1916) je připojil k Valašskomeziříčsku s tím, že je to snad část Vsacka. Václavek (1898) i Valašské muzeum (2015) je mají "
                  "na Vsetínsku."])]),
        ],
        mapy=["**Malach–Válka 2015:** uvnitř Valašska vyznačuje jen Podřevnicko.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Valašsko je jedna plocha se jmény Podřevnicko a (kloboucké) Závrší a se čtyřmi tmavšími plochami.",
              "**K. Kuča (Krojové oblasti České republiky, 2021):** tři oblasti – Rožnovsko-Meziříčská, Vsetínská a Jihovalašská i se Zlínem."],
        vyrez=(["@Rožnovsko", "@Vsetínsko", "@Údolí Senice", "@Valašskokloboucko", "@Brumovsko", "Valašské Meziříčí"], 2),
        ku=[(["Velké Karlovice"], "rožnovské panství; dnes Horní Vsacko"),
            (["k:Zašová"], "Rožnovsko (Klvaňa, Valašské muzeum 2015)"),
            (["k:Střítež nad Bečvou"], "Rožnovsko (Klvaňa, Valašské muzeum 2015); nářečím se kloní k Rožnovsku (Domluvil 1914)"),
            (["k:Veselá u Valašského Meziříčí"], "Rožnovsko (Valašské muzeum 2015); nářečím se kloní k Rožnovsku (Domluvil 1914)"),
            (["k:Brňov", "Velká Lhota", "k:Malá Bystřice"], "Rožnovsko (Valašské muzeum 2015); rožnovský kroj v těchto obcích nosila jen Malá Lhota (Domluvil 1914)"),
            (["k:Valašská Bystřice"], "Rožnovsko (Valašské muzeum 2015)"),
            (["k:Leskovec", "k:Valašská Polanka", "k:Prlov", "k:Pozděchov"], "Senicko (Valašské muzeum 2015)"),
            (["k:Lačnov"], "Údolí Senice (Václavek, Klvaňa); v Senicku Valašského muzea chybí"),
            (["k:Lužná u Vsetína", "k:Lidečko", "Francova Lhota", "k:Valašská Senice", "k:Střelná na Moravě", "k:Horní Lideč"], "Senicko (Valašské muzeum 2015)"),
            (["k:Nedašov", "k:Nedašova Lhota", "k:Návojná"], "Závrší s vlastním krojem (Jeřábková, Jeřábek)"),
            (["k:Nový Hrozenkov", "k:Halenkov"], "hrozenkovská skupina Vsacka (Klvaňa); zvláštní kroj Nového Hrozenkova (Jeřábková)"),
            (["k:Jablůnka", "k:Pržno u Vsetína", "k:Mikulůvka", "k:Ratiboř u Vsetína", "k:Kateřinice u Vsetína"], "Pržensko (Klvaňa); Vsetínsko (Valašské muzeum 2015)")]),
    dict(
        kod="", cislo="14", nazev="Slovenská strana Javorníků a Bílých Karpat",
        uvod="Valašská kolonizace i salašnictví zasáhly obě strany hor. Mapa končí na zemské hranici. Prameny se liší v tom, nakolik patří "
             "slovenské podhůří k témuž kulturnímu celku.",
        nazory=[("", [
            ("Hranice Valašska je na zemské hranici",
             ["F. Bartoš (1886) vede valašské nářečí po zemské hranici až k Brumovu a Štítné.",
              "J. Válek (podle Vlastivědy moravské 1914): pasekáři z obou svahů Javorníků se stýkají, ale oba kraje jsou vedle sebe skoro jako dva různé světy.",
              "Mapy regionů Slovenska tu mají Považí, Púchovskou dolinu a Kysuce."]),
            ("Společné znaky na obou stranách",
             ["J. Štika (1973): horské obce mezi Valašskou Senicí a Brumovem mají blízko k Púchovské dolině.",
              "A. Jeřábková (2000): leknice (plátěné sukně s živůtkem) jihovalašského typu pokračují do Púchovské doliny a po Váhu na Trenčínsko.",
              "M. Šimša (Slovenský národopis 2021): sukně s živůtkem je souvisle rozšířená po obou stranách Bílých Karpat, Javorníků a Beskyd."]),
            ("Valaši na slovenské straně",
             ["V. Davídek (1968) podle urbářů uvádí valašské vojvody v Nesluši, Dlhém Poli, Papradně, Terchové, Lednici a Marikové; Povina je roku "
              "1625 označená jako valašská dědina. Zdůrazňuje přitom, že Valaši nikde netvořili většinu."])])],
        mapy=["**Malach–Válka 2015 a R. Jeřábek 2007:** obě mapy ukazují jen Moravu a Slezsko.",
              "Dnešní dělení slovenské strany ukazuje mapa Slovenska v tomto projektu."]),
]

SU = sporna_uzemi.Sporna(
    MAPA, BODY, matice=[("Vaclavek1898", "Václavek 1898"), ("Klvana", "Klvaňa 1916")],
    matice_pozn="Sloupce „Václavek 1898“ a „Klvaňa 1916“ převádějí na dnešní katastry výčty obcí obou autorů (podoblast, krojový okrsek); "
                "pomlčka znamená, že pramen obec nejmenuje. Údaje s letopočtem 1918 jsou z Klvaňovy pozdější práce o krojích Slovácka, "
                "s rokem 1947 z doplňku A. Kubeši.",
    cteni=[("MalachValka2015", "Malach–Válka")], cteni_hlavicka=CTENI_HLAVICKA,
    cteni_pozn="; malý podíl často znamená přechodný pás, který mapa kreslí šrafou",
    uvod="Území, u kterých se prameny neshodnou, zda a kam na Valašsku patří. U každého jsou jednotlivé názory: kdo je zastává a o co se "
         "opírají, a co ukazují mapy jiných autorů. Pořadí názorů nevyjadřuje jejich váhu. Mapa musí každý katastr zařadit jen jednou; "
         "jak je nakreslený, uvádí detail a sloupec „v mapě“.")

if __name__ == "__main__":
    SU.hlavni(sys.argv[1:])
