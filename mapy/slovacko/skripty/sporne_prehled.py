#!/usr/bin/env python3
"""Sporná území – různé názory na jejich zařazení: sporne_body/PREHLED.md a sporne_body/index.html.
Cesty jsou od složky mapy (mapy/slovacko/).

Texty (úvod, názory s doklady, co ukazují mapy) jsou psané ručně níže a jen popisují, jak území dělí prameny;
tabulky po katastrech se skládají z matice pramenů (seznamy_obci/matice_KU_x_zdroje.csv), ze zařazení v mapě
(seznamy_obci/navrh_prirazeni_KU.csv) a ze strojového čtení map: z plné seznamy_obci/cteni_map_KU_vse.csv, je-li po ruce (má ji jen autor),
jinak ze zúžené cteni_map_KU.csv. Zúženou (jen katastry, které ukazuje přehled a web) skript zapisuje.
Zároveň sloučí čtyři tabulky důkazů do sporne_body/dukazy_vse.csv a vypíše je po obcích
do sporne_body/dukazy_po_obcich.md.

index.html obsahuje výřezy chráněných map: jen pro vlastní studium, NEPATŘÍ na web.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/slovacko/skripty/sporne_prehled.py
"""
import glob
import html
import pathlib
import re
import sys
import warnings

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "skripty"))
import katalog

warnings.filterwarnings("ignore")
MAPA = katalog.mapa_skriptu(__file__)
SB = MAPA.SPORNE
SM = katalog.modul(MAPA.SKRIPTY / "sporne_mapy.py")

DATUM = MAPA.DATUM
CTENI_VSE = MAPA.SEZNAMY / "cteni_map_KU_vse.csv"  # plne cteni map z cti_mapy.py, jen mistne (mimo git)
CTENI = MAPA.SEZNAMY / "cteni_map_KU.csv"  # jen katastry, ktere ukazuje prehled a web (v gitu)
CTENI_SLOUPCE = ["KOD", "NAZEV", "OBEC", "OKRES", "Plocek2002", "Plocek2002_podil", "Jerabek", "Jerabek_podil",
                 "MalachValka2015", "MalachValka2015_podil"]
CTENI_HLAVICKA = [
    "# Strojové čtení tří cizích map po katastrech (skripty/cti_mapy.py): J. Plocek, Folklorní mapa Moravy (Gnosis Brno 2002);",
    "# R. Jeřábek, K. Zpěvák, Národopisné oblasti Moravy a Slezska (NÚLK); R. Malach, M. Válka, Etnografická rajonizace",
    "# Moravy a Slezska (MU 2015). Jen katastry, které přehled a web ukazují u sporných území; plné čtení zůstává u autora.",
    "# Orientační: přesnost překryvu 150–400 m, sloupce *_podil = podíl převažující barvy v katastru.",
    "# Nejsou to údaje autorů map; licence projektu se na tyto sloupce nevztahuje.",
]

# ---------------------------------------------------------------------------------------------
# Ruční texty. Každé území: kod (= předpona souborů map, prázdný = bez mapy), cislo, nazev,
# podklady (soubor, oddíl), uvod, nazory [(část území nebo "", [(názor, [kdo ho zastává a o co se opírá])])],
# mapy [co ukazují mapy]. Texty jen popisují, jak území dělí prameny: bez doporučení, hodnocení a rozhodnutí.
# ---------------------------------------------------------------------------------------------
BODY = [
    dict(
        kod="01_veselsko_ostrozsko", cislo="1", nazev="Veselsko a Ostrožsko",
        podklady=("podklady_A.md", "oddíl 1"),
        uvod="Mezi Strážnicí a Uherským Hradištěm leží dvě skupiny obcí s vlastním krojem: Veselsko (Veselí nad Moravou, "
             "Vnorovy, Kněždub, Hroznová a Tvarožná Lhota, Kozojídky, Žeraviny, Tasov) a Ostrožsko (Uherský Ostroh, Ostrožská "
             "Nová Ves, Ostrožská Lhota, Blatnice, Blatnička, Hluk). Prameny se liší v tom, ke které větší oblasti je počítají "
             "a zda je vedou samostatně. Ani rozhraní mezi nimi není ostré: Milokošť, dnes část Veselí, má u Klvani (1899) kroj "
             "ostrožský a Blatnici s Blatničkou řadí novější práce (J. M. Krist 2002, Vlastivěda moravská 1999) k Veselsku.",
        nazory=[("", [
            ("Veselsko ke Strážnicku, Ostrožsko k Uherskohradišťsku",
             ["Nářečí: F. Bartoš (1886) vede čáru právě mezi Ostrohem a Veselím.",
              "Kroj: podle J. Klvani (1899) se Veselan od Strážničana skoro nedá rozeznat; Vlastivěda moravská (1914) píše, že "
              "Žeraviny, Hroznová Lhota a Kozojídky měly kroj strážnický s odchylkami a Kněždub s Tvarožnou Lhotou se mu "
              "přizpůsobovaly.",
              "Slovácké muzeum (L. Tarcalová, M. Kondrová 2022) i M. Šimša počítají Ostrožsko k uherskohradišťskému Dolňácku, "
              "Z. Jelínková ho tam řadí tancem.",
              "Východ Veselska je dnes v Mikroregionu i MAS Strážnicko.",
              "Odpovídá to členění Dolňácka na čtyři oblasti, které používá většina přehledových prací."]),
            ("Veselsko a Ostrožsko jako vlastní oblast",
             ["L. Tarcalová (2014, 2016) uvádí „uherskoostrožské a veselské Dolňácko“ jako jednu z devíti oblastí Slovácka.",
              "Klvaňa popisuje oba kroje jako samostatné a příbuzné typy; M. Kondrová (2004) je vede mimo Uherskohradišťsko.",
              "J. M. Krist (NÚLK 2002) Ostrožsko z Uherskohradišťska výslovně vyřazuje. NÚLK jmenuje Veselsko i Ostrožsko jako "
              "subregiony a na mapce k dílu o Kyjovsku kreslí souseda „Veselsko-Ostrožsko“ zvlášť.",
              "O. Maňák (diplomová práce): Ostrožsko je „uhersko-ostrožský krojový okrsek“ dolňáckých krojů, Veselí "
              "„veselské Dolňácko“.",
              "Veselí a Uherský Ostroh tvoří souvislé území; město Veselí je členem Mikroregionu Ostrožsko–Veselsko."]),
            ("Obojí ke Strážnicku, jen Hluk k Uherskohradišťsku",
             ["Krist (2002): verbuňkem jde o jednu oblast kromě Hluku.",
              "Mapa subregionů v nominaci verbuňku (2004) vede „typ strážnický“ až po Uherský Ostroh a Blatnici.",
              "A. Jagošová (2018): tři subregiony se nejčastěji sdružují pod jméno Strážnicko.",
              "Soutěž verbířů má šest regionálních kol (Horňácko, strážnické Dolňácko, Uherskohradišťsko s Uherskobrodskem, "
              "kyjovské Dolňácko, hanácké Slovácko, Podluží); Veselsko ani Ostrožsko vlastní kolo nemají."]),
            ("Veselsko jako přechodné pásmo",
             ["J. Pajer (1973): hranice mezi kulturou Dolňácka a slovenského Záhoří probíhá právě obcemi Veselska (Vnorovy, "
              "Kozojídky, Žeraviny, Hroznová Lhota, Tvarožná Lhota, Kněždub); k Záhoří se kloní jen Strážnice, Petrov, "
              "Sudoměřice a Radějov.",
              "Už Klvaňa (1899) popisuje Veselsko jako místo, kde se střetá ostrožský a strážnický vliv."]),
        ])],
        mapy=["**Plocek 2002:** žlutá barva Uherskohradišťska pokrývá Ostrožsko, Hluk, Blatnici, Blatničku, Moravský "
              "Písek, Milokošť a město Veselí; v barvě Strážnicka jsou Zarazice, Veselí-Předměstí, Vnorovy, Lidéřovice, Kozojídky, "
              "Žeraviny, Hroznová Lhota, Kněždub a Tvarožná Lhota. Tasov padá do barvy Horňácka, Rohatec na rozhraní s Kyjovskem.",
              "**Malach–Válka 2015, Jeřábek, atlas JMK 2017:** Dolňácko uvnitř nedělí.",
              "**Mapka NÚLK (díl IV, 2002):** Strážnicko, Veselsko a Uherskoostrožsko jako tři plošky "
              "(`mapy_hranic/nulk_verbunk_2000-2003/`)."]),
    dict(
        kod="02_strani_brezova_kopanice", cislo="2", nazev="Strání, Březová a Lopeník",
        podklady=("podklady_B.md", "oddíl Strání, Březová a Lopeník"),
        uvod="Jádro Moravských Kopanic (Starý Hrozenkov, Žítková, Vápenice, Vyškovec) vymezují prameny stejně. Rozcházejí se "
             "u Strání, Březové a Lopeníku: ne v popisu, ale v tom, podle čeho třídí – podle kroje, nářečí, tance, nebo "
             "osídlení. Lopeník je přitom osídlením kopanice, krojem a tancem patří k Březové.",
        nazory=[("", [
            ("Kopanice v širším smyslu, až po Strání",
             ["Kroj: J. Klvaňa (1899) řadí okrsky straňanský, březovský a starohrozenkovský spolu s veleckým mezi kroje "
              "„horňácké čili kopaničářské“, odděleně od uherskobrodských.",
              "Nářečí: Bartoš, Folprecht, Trávníček i Bělič řadí Strání a Březovou ke kopaničářským nářečím.",
              "J. Chloupek a A. Studnička (1955): jádro kopaničářských nářečí tvoří Nová Lhota, Březová s Olšovcem a Starý "
              "Hrozenkov s osadami; Březovsko a Hrozenkovsko jsou nejsvéráznější.",
              "Tanec: Z. Jelínková je popisuje v jednom oddíle s Kopanicemi; NÚLK (2002) uvádí, že podle převládajícího pojetí "
              "k Uherskobrodsku nepatří.",
              "Dnes tvoří se Starým Hrozenkovem jeden Mikroregion Bílé Karpaty."]),
            ("Strání a Březová k Uherskobrodsku",
             ["Klvaňa v monografii Moravské Slovensko (1918) oba typy přeřadil do skupiny uherskobrodské; z ní vychází i Niederle.",
              "M. Kondrová ze Slováckého muzea (2004) píše „Březová na Uherskobrodsku“, Zlínský kraj (2021) zapsal straňanský "
              "tanec Pod šable jako tanec „z Uherskobrodska“, M. Šimša ukazuje Strání v přednášce o Uherskobrodsku.",
              "Tak je kreslí Plockova mapa."]),
            ("Kopanice jen 4–5 obcí, Strání a Březová samostatně",
             ["Část pramenů mluví o „Kopanicích, Březové a Strání“ jako o třech věcech vedle sebe: tři Klvaňovy okrsky "
              "(č. 22–24), tři centra, tři kroje. Klvaňa to vysvětluje tím, že Strání je od Březové i od Brodu odděleno hřbety.",
              "R. Jeřábek (2000): etnografický okrsek Kopanice zahrnuje jen čtyři vesnice, s nimiž kulturně souvisejí další "
              "čtyři obce.",
              "T. Gabrhelová (diplomová práce MU): Kopanice tvoří pět obcí (Starý Hrozenkov, Žítková, Lopeník, Vyškovec, "
              "Vápenice); Strání a Bystřici pod Lopeníkem k nim připisují jen někteří badatelé. Na okolí Starého Hrozenkova se "
              "omezuje i Floriánová (2007) a nominace verbuňku (2004).",
              "Chloupek a Studnička (1955): Strání jde nářečně s územím na západ od něj, Březová s Hrozenkovskem; za "
              "kopaničářské osady se podle nich považují jen Žítková, Vápenice, Vyškovec a Lopeník.",
              "J. Beneš (sborník Slovácko 1968–69) vymezuje Uherskobrodsko pěti krojovými okrsky s 20 obcemi (brodský, "
              "hradčovský, vlčnovský, nivnický, bánovský); Strání a Březovou kreslí mimo ně.",
              "Straňanský soubor Javorina (web souboru, 2026) se nehlásí ke Kopanicím ani k Uherskobrodsku; k vlastním tancům "
              "přibírá tance z Hrozenkova, Korytné, Dolního Němčí a Myjavy."]),
        ])],
        mapy=["**Plocek 2002:** Strání a Březová jsou v barvě Uherskobrodska, Lopeník a zčásti Bystřice pod "
              "Lopeníkem v barvě Kopanic.",
              "**Malach–Válka 2015:** vzor Kopanic mají jen Starý Hrozenkov, Žítková, Vápenice a Vyškovec; Strání, Březová "
              "a Lopeník jsou ve Slovácku bez podoblasti.",
              "**Jeřábek:** nápis Kopanice se táhne od Starého Hrozenkova ke Strání, bez hranice.",
              "**Mapa v nominaci verbuňku (2004):** Strání leží mimo vybarvené subregiony, Kopanice jsou vyznačeny zvlášť."]),
    dict(
        kod="03_podluzi_hanacke_slovacko", cislo="3", nazev="Rozhraní Podluží a Hanáckého Slovácka",
        podklady=("podklady_C.md", "oddíl 1"),
        uvod="Mezi Podivínem a Čejkovicemi leží pás obcí (Velké Bílovice, Moravský Žižkov, Čejkovice, Nový Poddvorov, Rakvice "
             "a Podivín), který odborné práce většinou počítají k Hanáckému Slovácku. Dnešní kroj, svazky obcí a některé mapy "
             "ukazují u části z nich k Podluží.",
        nazory=[("", [
            ("Celý pás k Hanáckému Slovácku",
             ["Velké Bílovice, Čejkovice a Rakvice tam řadí odborné prameny od J. Klvani (1899) po Moravské zemské muzeum (2024) "
              "a také atlas JMK. Členy svazku Region Podluží tyto tři obce nejsou.",
              "Z. Jelínková (1984, s. 7) vede hranici Hanáckého Slovácka po silnici „Velké Němčice – Šakvice – Starovičky – "
              "Rakvice – Podivín“ a dál „na Velké Bílovice, Moravský Žižkov, Nový Podvorov, Čejkovice“; zavádky z Velkých "
              "Bílovic, Moravského Žižkova a Čejkovic má ve sbírce.",
              "R. Jeřábek (2000) jmenuje jako hraniční obce Hanáckého Slovácka Podivín, Žižkov, Velké Bílovice, Nový "
              "i Starý Poddvorov a Čejkovice. Podivín tam počítá i Klvaňa a Jeřábek v práci z roku 1996.",
              "Živá praxe: v Bílovicích se tančí zavádka, tanečníci z Bílovic a Rakvic soutěží ve verbuňku za Hanácké Slovácko. "
              "Chasa v Moravském Žižkově nosí kroj Hanáckého Slovácka a tančí zavádku; dětský soubor Žižkovjánek se učí tance "
              "„z velké části z Hanáckého Slovácka“ (program festivalu Kraj beze stínu 2023)."]),
            ("Moravský Žižkov, Nový Poddvorov a Podivín k Podluží",
             ["Nový Poddvorov: podlužácký kroj od poloviny 20. století (NÚLK, J. Matuszková 2014), člen Regionu Podluží.",
              "Moravský Žižkov: dvojí kroj už u Klvani (1899), protože obec osadili zčásti hanáčtí Slováci, zčásti Podlužáci; "
              "dnes je členem Regionu Podluží a obyvatelé se k Podluží hlásí.",
              "Podivín: dnešní kroj, hody od roku 1976 a atlas JMK. K. Zigáčková (diplomová práce MU): v Podivíně dnes "
              "převažují podlužácké kroje, historicky ale do Podluží nespadá."]),
            ("Přechodné pásmo",
             ["NÚLK píše, že oba procesy, příklon k Podluží i k Hanáckému Slovácku, pokračují.",
              "Doklady pro obě strany mají hlavně Moravský Žižkov, Nový Poddvorov a Podivín."]),
        ])],
        mapy=["**Plocek 2002:** Velké Bílovice, Čejkovice, Rakvice a Nový Poddvorov v barvě Hanáckého Slovácka; "
              "Moravský Žižkov, Starý Poddvorov a Podivín v barvě Podluží.",
              "**Malach–Válka 2015:** vzor Podluží mají Moravský Žižkov, Nový i Starý Poddvorov; Velké Bílovice, Čejkovice, Rakvice "
              "a Podivín leží v mezeře mezi vzory obou podoblastí.",
              "**Atlas JMK 2017:** šrafa Hanáckého Slovácka pokrývá Velké Bílovice, Čejkovice, Rakvice a zasahuje přes oba "
              "Poddvorovy; Moravský Žižkov a Podivín jsou v Podluží."]),
    dict(
        kod="04_bojkovsko_slavicinsko", cislo="4", nazev="Bojkovsko, Slavičínsko a Vlachovsko",
        podklady=("podklady_B.md", "oddíl Bojkovsko a Slavičínsko"),
        uvod="Klvaňův zaniklý krojový typ „slavicko-bojkovský“ leží mezi Uherskobrodskem, Zálesím, Kopanicemi a Valašskem. "
             "Prameny se neshodnou, zda ho počítat ke Slovácku, nebo k Valašsku, a každou ze tří jeho částí hodnotí jinak.",
        nazory=[
            ("Bojkovsko (Bojkovice, Bzová, Krhov, Hostětín, Komňa, Pitín, Nezdenice, Záhorovice)", [
                ("Ke Slovácku, k Uherskobrodsku",
                 ["F. Bartoš (1886): farnosti Bojkovice, Pitín a Komňa patří k Záhoří, tedy k uherskobrodským Slovákům. "
                  "J. Klvaňa (1899): řečí se od sousedních Slováků neliší.",
                  "Klvaňa (1918): kroj komenský (Komňa, Bzová, Krhov) se ze slavicko-bojkovských nejvíc chýlil ke slovenskému, "
                  "bánovsko-bystřickému; kroj bojkovský (Bojkovice, Pitín) byl „jedním z městských krojů slovenských“.",
                  "Seznam obcí Slovácka v nominaci verbuňku (2004) uvádí Bojkovice, Hostětín, Komňu, Pitín, Nezdenice i Záhorovice.",
                  "Správně a spádově jde o Uherskobrodsko."]),
                ("Samostatný přechodný okrsek",
                 ["NÚLK (2002) i Zlínský kraj uvádějí, že Bojkovsko leží mimo vlastní Uherskobrodsko.",
                  "Klvaňa (1899, 1918) mu dává vlastní okrsek ve skupině valašsko-slováckých krojů; klade ho za hranici slováckého "
                  "kroje a ke Slovácku ho jen „přidružuje“. M. Kondrová (2004) vede „Slavičínsko-Bojkovicko“ jako samostatný "
                  "krojový okrsek.",
                  "R. Jeřábek (2000) řadí část Luhačovicka, Slavičínska a Bojkovicka k přechodnému pásmu na okraji Valašska."]),
                ("K Valašsku",
                 ["A. Václavík (1930, s. 620): Luhačovsko a Bojkovsko se Bzovou, Krhovem, Záhorovicemi, Nezdenicemi a Komňou "
                  "„patřily jistě k této oblasti valašského charakteru“.",
                  "A. Jeřábková (sborník Slovácko 1968–69, s. 21): na počátku 19. století patřily krojem k valašskému typu ještě "
                  "Bojkovice, Komňa, Bzová, Krhov, Pitín a Hostětín; podle její mapky leží Záhorovice ještě uvnitř, Nezdenice "
                  "na hranici a Šumice už mimo.",
                  "Mapa Malach–Válka kreslí Bojkovice, Pitín, Krhov, Hostětín a Bzovou už do Valašska."]),
                ("Ke Kopanicím a Zálesí",
                 ["Bojkovický soubor Světlovan (web souboru, 2026) jmenuje jako oblasti svého regionu Kopanice a Zálesí, "
                  "Uherskobrodsko jen na jedné ze dvou stránek. Bojkovský a komenský kroj nosí jako rekonstrukce z let 1975 "
                  "a 1954."])]),
            ("Západní Slavičínsko (Slavičín, Hrádek, Divnice, Nevšová, Lipová, Rudimov, Petrůvka, Rokytnice, Šanov)", [
                ("K Luhačovskému Zálesí, nebo obecně ke Slovácku",
                 ["Václavík (1930, s. 8–9) řadí k Zálesí Nevšovou, Lipovou, Rudimov a Petrůvku; Slavičín je dnes sídlem MAS "
                  "Luhačovské Zálesí.",
                  "Bartoš (1886) i F. V. Peřinka (1905): slavičínská farnost patří ke Slovákům, i bývalým krojem."]),
                ("K Valašsku",
                 ["Václavík (1930, s. 9) ostatní Slavičínsko ze Zálesí výslovně vyjímá: obce na Slavičínsku a Bojkovsku "
                  "„nepříslušejí do obvodu luhačovského Zálesí“. Slavičín, Hrádek, Divnice, Rokytnice ani Šanov v jeho výčtu nejsou.",
                  "Jeřábková (1968–69) řadí kroj slavičínsko-bojkovický jako celek k valašskému typu; mezi hraničními obcemi "
                  "jmenuje Šanov a Rokytnici.",
                  "Klvaňa (1899): slavičínský kroj zanikl kolem roku 1870 a nejsevernější osady se nosily po valašsku.",
                  "Slavičín je členem Jižního Valašska a v seznamu obcí Slovácka z roku 2004 není; k Valašsku ho kladou mapy "
                  "Plockova i Malach–Válka."]),
                ("Přechod mezi oběma",
                 ["Slavičínská cimbálová muzika Slavičan (web muziky, 2026) hraje folklor „jihovýchodního Valašska a Luhačovského "
                  "Zálesí“."])]),
            ("Vlachovsko a Povláří (Vlachovice, Vrbětice, Vlachova Lhota, Křekov, Haluzice, Bohuslavice nad Vláří)", [
                ("K Valašsku",
                 ["Bartoš (1886) výslovně: Vlachovice jsou pohraniční valašská farnost; Peřinka (1905) to přebírá.",
                  "Jeřábková (1968–69) jmenuje Vlachovice, Vrbětice a Bohuslavice nad Vláří mezi obcemi valašského typu kroje; "
                  "Václavík (1930) uvádí Vlachovice, Haluzice a Loučku jen mezi obcemi, které se k Zálesí řadí „někdy“.",
                  "Obce jsou většinou jen ve valašských svazcích (Jižní Valašsko, Ploština) a hlásí se k jižnímu Valašsku včetně "
                  "rekonstruovaného kroje."]),
                ("K Moravskému Slovensku",
                 ["Klvaňa (1899 i 1918) řadí Vlachovice a Vrbětice ke slavičínskému kroji, A. Boháč (1922) celé Vlachovsko "
                  "k Moravskému Slovensku."])]),
        ],
        mapy=["**Plocek 2002:** Bojkovice, Krhov, Hostětín, Komňa, Pitín, Nezdenice a Záhorovice v barvě "
              "Uherskobrodska (Bzová na rozhraní s Kopanicemi); celé Slavičínsko a Vlachovsko v barvě Valašska; Šanov a Rudimov "
              "na rozhraní, Petrůvka v Zálesí.",
              "**Malach–Válka 2015:** Valašsko začíná už u Bojkovic (i Pitín, Krhov, Hostětín a Bzová); Komňa, Nezdenice "
              "a Záhorovice zůstávají ve Slovácku.",
              "**Jeřábek:** většina oblasti leží mimo vybarvení."]),
    dict(
        kod="05_luhacovske_zalesi", cislo="5", nazev="Luhačovské Zálesí",
        podklady=("podklady_B.md", "oddíl Luhačovské Zálesí"),
        uvod="Prameny se liší v tom, zda je Zálesí podregion Slovácka jako ostatní, přechodná oblast, nebo samostatné území "
             "mimo Slovácko, a také v tom, které okrajové obce k němu patří.",
        nazory=[
            ("Příslušnost ke Slovácku", [
                ("Podregion Slovácka",
                 ["L. Niederle a J. Klvaňa (1918) ho do Moravského Slovenska zahrnuli; nářečí je slovácké (Trávníček, Bělič).",
                  "NÚLK ho vydává a vystavuje jako součást Slovácka; D. Drápala a M. Pavlicová (2014): dnes ke Slovácku tíhne "
                  "čím dál víc.",
                  "Plockova mapa pro něj má vlastní barvu vedle ostatních podregionů."]),
                ("Přechodná oblast, která se ke Slovácku přidružuje",
                 ["Mluví o ní většina autorů: A. Václavík (podtitul knihy z roku 1930), Z. Jelínková, L. Tarcalová i dnešní "
                  "mikroregion a MAS.",
                  "Václavík (1930, s. 614–620): území se přiděluje „buď moravskému Slovensku nebo moravskému Valašsku“; znaků, "
                  "jimiž se blíží Valašsku, je nejvíc, hanáckých nejméně, a přesto je Zálesí „v podstatě vlastním celkem“. Slovácké "
                  "vlivy sílí od jihozápadu: Zlámanec přešel ke kroji dolskému, Velkoořechovsko se přizpůsobuje Dolákům.",
                  "Klvaňa (1896, 1899, 1918): kroj je „valašsko-slovácký“ a oblast se ke Slovácku jen „přidružuje“.",
                  "A. Jeřábková (sborník Slovácko 1968–69): na počátku 19. století patřil luhačovický kroj k valašskému typu; "
                  "hraničními obcemi proti slováckému kroji byly Zlámanec, Kelníky, Velký Ořechov, Kaňovice a Biskupice. Slovácké "
                  "prvky sem pronikly až během 19. století.",
                  "R. Jeřábek (2000): po Václavíkově monografii se pojem Zálesí zúžil na okolí Luhačovic, přechodné pásmo "
                  "na rozhraní Hané, Valašska a Slovácka.",
                  "Atlas krajiny ČR (2009; Jeřábek, Vařeka, Woitsch) píše Luhačovické Zálesí kurzívou, tedy jako „region vymezený "
                  "pouze vlastivědným výzkumem“; Dolňácko, Horňácko, Podluží, Hanácké Slovácko a Kopanice tučně jako etnografické "
                  "regiony."]),
                ("Samostatné území mimo Slovácko",
                 ["Doležálek (2006) a Škubal (1995) ho ke Slovácku nepočítají; je podle nich svébytný region.",
                  "Nominace verbuňku (2004) jádro Zálesí mezi obce Slovácka nezařadila; v seznamu jsou jen některé krajní obce, "
                  "například Zlámanec.",
                  "Turisticky patří ke Zlínsku a Luhačovicku; v mentálních mapách (L. Sečková 2007) leží většinou vně."])]),
            ("Rozsah", [
                ("Užší vymezení",
                 ["Václavík (1930, s. 8–9) vyjmenovává 28 obcí. Polichno k nim počítá jen „zčásti“; Březnici a Bohuslavice u Zlína "
                  "uvádí jen mezi obcemi, které se k Zálesí řadí „někdy“.",
                  "F. Bartoš (1886) řadí Březnici ke Zlínsku; Polichno má Klvaňa u uherskobrodského kroje."]),
                ("Širší vymezení",
                 ["Dnešní mikroregion zahrnuje i Březnici a Bohuslavice u Zlína a Želechovice nad Dřevnicí; stejně je "
                  "i s Polichnem a Zlámancem kreslí Plockova mapa."])]),
        ],
        mapy=["**Plocek 2002:** vlastní barva; patří do ní i Březnice a Bohuslavice u Zlína, Želechovice nad Dřevnicí, Polichno "
              "a Zlámanec. Sehradice a Slopné už jsou v barvě Valašska.",
              "**Malach–Válka 2015:** vzor Luhačovického Zálesí uvnitř Slovácka má 19 katastrů (jádro od Kelníků po Slopné); "
              "Bohuslavice u Zlína a Březnice jsou už Valašsko.",
              "**Jeřábek:** většina Zálesí leží mimo vybarvení, nápis „(luhačovické) Zálesí“ je v bílém.",
              "**Atlas krajiny ČR 2009:** Luhačovické Zálesí kurzívou vedle Závrší a Podřevnicka "
              "(`mapy_hranic/atlas_krajiny_CR/`)."]),
    dict(
        kod="06_podchribi", cislo="6", nazev="Podhůří Chřibů a Bzenecko",
        podklady=("podklady_D.md", "oddíly 1 a 2"),
        uvod="Pás obcí pod jižním svahem Chřibů dělí okresní a krajská hranice: Osvětimany, Medlovice, Hostějov, Újezdec, "
             "Stříbrnice, Vážany, Ořechov a Buchlovsko jsou v okrese Uherské Hradiště, Domanín, Syrovín, Těmice, Žeravice "
             "a Ježov v okrese Hodonín. Klvaňův osvětimansko-domanínský kroj leží na obou stranách a prameny ho přiřazují různě.",
        nazory=[
            ("Osvětimansko (Osvětimany, Medlovice, Hostějov, Újezdec)", [
                ("K Uherskohradišťsku",
                 ["NÚLK (2002) jmenuje Osvětimany, Medlovice a Hostějov mezi 48 obcemi Uherskohradišťska (Újezdec v jeho výčtu "
                  "chybí).",
                  "J. Klvaňa (1899) popisuje domanínsko-osvětimanský kroj jako podobný hradišťskému; F. Bartoš (1886) dává Domanín, "
                  "Syrovín, Osvětimany a Buchlovice do jedné třídy s Velehradem a Polešovicemi.",
                  "M. Náplavová (sborník Slovácko 1968–69): ženský osvětimanský kroj je třeba řadit ke kroji buchlovskému; "
                  "Osvětimany patřily k buchlovskému panství.",
                  "L. Tarcalová (sborník Slovácko 2019): chasa z Medlovic, Buchlovic, Ořechova a Polešovic chodí v kroji v průvodu "
                  "Slováckých slavností vína v Uherském Hradišti; Osvětimany jsou v jejím přehledu obcí Uherskohradišťska "
                  "u masopustu."]),
                ("Ke Kyjovsku",
                 ["Klvaňa (1918) typ přeřadil mezi „podhorácké“ kroje vedle severokyjovského; M. Šimša má „Chřibské Podhorácko“ "
                  "v přednášce o Kyjovsku.",
                  "F. Babík a F. Viktorín (1936) vedou Osvětimany, Medlovice, Hostějov, Újezdec a Syrovín mezi skupinami kroje "
                  "na Kyjovsku; podle Náplavové (1968–69) se v Osvětimanech po zániku původního kroje nosí při slavnostech "
                  "kroj kyjovský.",
                  "R. Jeřábek (2000): obcím Kyjovska na jižních svazích Chřibů se v 19. století říkalo Podhoráci; oblast je "
                  "plynulým přechodem k jižní Hané a k Hanáckému Slovácku.",
                  "Plockova mapa kreslí Osvětimany, Medlovice, Hostějov, Újezdec a Ořechov v barvě Kyjovska."])]),
            ("Bzenecko (Bzenec, Domanín, Syrovín, Těmice, Žeravice, Moravský Písek)", [
                ("Ke Kyjovsku",
                 ["Bartoš (1886) řadí nářečí Bzence ke kyjovskému typu.",
                  "Domanín, Syrovín, Těmice a Žeravice jsou správně i svazkově na kyjovské straně; Bzenec je členem MAS Kyjovské "
                  "Slovácko v pohybu."]),
                ("K Veselsku",
                 ["Z. Jelínková řadí Bzenecko, Moravskopísecko i Těmice tanečně k Veselsku.",
                  "Klvaňa: v Moravském Písku nosili muži veselský kroj, ženy hradišťský."]),
                ("K Uherskohradišťsku",
                 ["Plockova mapa tam kreslí Moravský Písek; Bartoš (1886) má Domanín a Syrovín v jedné třídě s Velehradem "
                  "a Polešovicemi."]),
                ("Samostatné Bzenecko",
                 ["NÚLK (2000) vede Bzenecko-Moravskopísecko jako sousední oblast, ne jako Kyjovsko.",
                  "Dnešní Mikroregion Bzenecko má přesně těchto šest obcí."])]),
        ],
        mapy=["**Plocek 2002:** Osvětimany, Medlovice, Hostějov, Újezdec a Ořechov v barvě Kyjovska; Vážany, "
              "Stříbrnice, Polešovice a Moravský Písek v barvě Uherskohradišťska. Stupava a Staré Hutě už padají do barvy Hané "
              "(hrubá kresba v lesích Chřibů), Buchlovice na okraj.",
              "**Malach–Válka, Jeřábek, atlas JMK:** Dolňácko uvnitř nedělí."]),
    dict(
        kod="07_zapad_podluzi", cislo="7", nazev="Západ Podluží: Valticko, Lednice a charvátské obce",
        podklady=("podklady_C.md", "oddíl 2"),
        uvod="Valticko patřilo do roku 1920 k Dolním Rakousům. Hlohovec, Poštorná a Charvátská Nová Ves byly charvátské obce, "
             "které splynuly s Podlužím; Valtice a Lednice byly převážně německé a po roce 1945 dosídlené. Prameny se liší podle "
             "toho, zda popisují starší národopisný stav, nebo dnešní folklorní praxi.",
        nazory=[("", [
            ("K Podluží celé, včetně Valtic a Lednice",
             ["Atlas JMK, Jaborníkova syntéza map, Z. Jelínková („až k Lednici a Valticím“) a Plockova mapa.",
              "Ve Valticích se dnes hoduje v podlužáckém kroji; folklor je tu doložený od roku 1999."]),
            ("Jen někdejší charvátské obce se Starou Břeclaví",
             ["NÚLK (2001) jmenuje k jižnímu Podluží jen Hlohovec, Poštornou, Charvátskou Novou Ves a Starou Břeclav; "
              "Valtice a Lednici vynechává.",
              "R. Jeřábek (2000): Podluží leží mezi Břeclaví a Hodonínem a přičítají se k němu bývalé charvátské obce "
              "Poštorná, Charvátská Nová Ves a Hlohovec; celkem 18 obcí. Valtice ani Lednici nejmenuje.",
              "J. Klvaňa (1899): „týž kroj nosí dosud dolnorakouské osady blízké (české) Hlohovec, Charvatská Nová Ves, "
              "Poštorná“. Tradice je v nich doložená od roku 1811 dodnes a obyvatelstvo se roku 1945 neměnilo.",
              "V Lednici žilo roku 1910 jen 99 Čechů a mapy Jeřábka i Malacha a Války ji nechávají mimo Podluží."]),
            ("Lednice ano, Valtice ne",
             ["Lednice má doloženou starou slováckou vrstvu: J. A. Zeman (1811), B. Dudík (1873); Klvaňa (1899) ji má v seznamu "
              "podlužáckého kroje s poznámkou „skorém úplně poněmčilé“. Pro Valtice takový doklad není.",
              "A. Káňová (web Lednický kroj) počítá Lednici k západní části Podluží: podlužácký kroj tu podle ní ustoupil tak, že ji "
              "badatelé přestali k Podluží řadit. Dnešní kroj přebírá součásti z celého Podluží i ze sousedních regionů, původní "
              "se teprve obnovuje.",
              "K. Zigáčková (diplomová práce MU): Lednice se do poloviny 19. století řadila k Podluží; Valtice, Bulhary a Mikulov "
              "patří k obcím, které se k Podluží hlásí, ač do něj historicky nespadají."]),
            ("Moravští Charváti jako zvláštní skupina",
             ["Jeřábkova mapa i mapa Malach–Válka tu Charváty vyznačují; Atlas krajiny ČR (2009) píše „Moravští Charváti“ "
              "kurzívou jako region vymezený jen vlastivědným výzkumem.",
              "Jiné texty uvádějí, že Charváti u Břeclavi splynuli s Podlužím už v 18.–19. století a že charvátské obce v užším "
              "smyslu ležely u Mikulova."]),
        ])],
        mapy=["**Plocek 2002:** Valtice, Lednice, Hlohovec, Poštorná a Charvátská Nová Ves v barvě Podluží; "
              "Úvaly, Nejdek, Bulhary a Přítluky bíle.",
              "**Malach–Válka 2015:** Valticko a Lednice jsou „bývalá německá oblast“ se vzorem Charvátů; Podluží začíná "
              "u Poštorné a Břeclavi.",
              "**Atlas JMK 2017:** šrafa Podluží sahá přes Poštornou a Charvátskou Novou Ves k Valticím a k Lednici; Hlohovec "
              "zčásti; Úvaly, Sedlec, Bulhary, Nejdek a Přítluky mimo.",
              "**Jeřábek:** Valtice, Lednice a Hlohovec mimo vybarvení, s nápisem Charváti."]),
    dict(
        kod="08_hodonin_mutensko", cislo="8", nazev="Hodonín, Rohatec a Mutěnsko-Hovoransko",
        podklady=("podklady_D.md", "oddíly 2 a 3"),
        uvod="Na rozhraní Kyjovska, Podluží, Strážnicka a Hanáckého Slovácka leží Hodonín, pro který prameny neuvádějí vlastní "
             "krojový typ, Rohatec s vlastním přechodným krojem a mutěnsko-hovoranský okrsek (Mutěnice, Hovorany, Čejč, Terezín, "
             "Karlín, Šardice).",
        nazory=[
            ("Hodonín", [
                ("K Podluží",
                 ["J. Klvaňa nazval podlužácký kroj „břeclavsko-hodonský“; Z. Jelínková začíná Podluží u Hodonína.",
                  "Plockova mapa i atlas JMK kreslí Hodonín do Podluží."]),
                ("Mimo Podluží, jako Hodonínsko",
                 ["Mezi obcemi podlužáckého kroje Hodonín nejmenuje Klvaňa (1899) ani NÚLK (2001); NÚLK mluví o „Hodonínsku“ "
                  "a „hodonínském Dolňácku“.",
                  "Sousední obce na sever (Rohatec, Dubňany, Ratíškovice) podlužácký kroj nemají."])]),
            ("Rohatec", [
                ("Ke Strážnicku",
                 ["NÚLK (J. M. Krist 2002): „má nejblíže ke Strážnicku“; stejně L. Tarcalová (2014) a mapa v nominaci verbuňku (2004).",
                  "Klvaňa (1899) popisuje jeho kroj jako přechod od jižního Kyjovska ke Strážnicku."]),
                ("K Podluží",
                 ["J. Vencálek (1999) vede Podluží „k Hodonínu a Rohatci“; k Podluží ukazuje i název tance u Jelínkové."]),
                ("Samostatně",
                 ["L. Tarcalová a M. Kondrová ze Slováckého muzea (2022) ho vedou mezi samostatnými krojovými ostrůvky."])]),
            ("Mutěnsko-Hovoransko", [
                ("Ke Kyjovsku",
                 ["Mužský kroj je podle Klvani blízký dubňansko-milotskému.",
                  "Hovorany, Čejč, Karlín a Šardice jsou svazkově na Kyjovsku."]),
                ("K Podluží, nebo jako přechod k němu",
                 ["Klvaňa (1918) dal okrsek do skupiny s podlužáckým krojem, ženský kroj se už v roce 1899 klonil k Podluží; "
                  "NÚLK vede Mutěnsko-Hovoransko mimo národopisné Kyjovsko.",
                  "R. Jeřábek (2000) popisuje šíření podlužáckého kroje do obcí na severní hranici Podluží, hlavně na Kyjovsku.",
                  "K. Zigáčková (diplomová práce MU): v Mutěnicích se od meziválečného období nosí severopodlužácký kroj, dnes ve "
                  "všech generacích; v Čejči, Hovoranech, Karlíně a Šardicích nosí svobodní podlužácké červenice, dívky variantu "
                  "kyjovského kroje.",
                  "Mutěnice samy píší o folklorních tradicích „umocněných podlužáckými kroji“ (text obce na portálu Kudy z nudy)."]),
                ("Čejč, Terezín a Karlín k Hanáckému Slovácku",
                 ["Kreslí je tam Plockova mapa a atlas JMK, Terezín a Karlín také mapa Malach–Válka."])]),
        ],
        mapy=["**Plocek 2002:** Hodonín na okraji barvy Podluží; Mutěnice, Hovorany, Šardice, Dubňany "
              "a Ratíškovice v Kyjovsku; Čejč, Terezín a Karlín v barvě Hanáckého Slovácka; Rohatec na rozhraní Kyjovska "
              "a Strážnicka.",
              "**Atlas JMK 2017:** Hodonín v šrafě Podluží; Mutěnice, Šardice a Dubňany v Dolňácku; Čejč, Terezín a Karlín "
              "v Hanáckém Slovácku.",
              "**Malach–Válka 2015:** vzor Podluží začíná až jižně od Hodonína; Terezín a Karlín ve vzoru Hanáckého Slovácka."]),
    dict(
        kod="09_korycansko", cislo="9", nazev="Koryčansko",
        podklady=("podklady_D.md", "oddíl 2"),
        uvod="Koryčany s dnešními částmi Blišice, Lískovec a Jestřabice leží v okrese Kroměříž, na rozhraní Slovácka a Hané. Kroj tu "
             "byl poměštěný už v roce 1886 a podle Klvani zanikl; prameny se liší v tom, zda sem Slovácko ještě sahá.",
        nazory=[("", [
            ("Krajní obce Slovácka, u Kyjovska",
             ["J. Klvaňa (1918) a A. Boháč (1922) je jmenují jako krajní obce Moravského Slovenska.",
              "F. Bartoš (1886) dokládá slovenský kroj a kyjovské nářečí.",
              "Do roku 1960 patřily k okresu Kyjov.",
              "Mapa Malach–Válka je má ve Slovácku."]),
            ("Mimo Slovácko, k jižní Hané",
             ["Klvaňa (1899) do hranice zahrnul jen Jestřabice.",
              "NÚLK (2000) má sever od Kyjovska jako „jižní Hanou“; seznam obcí Slovácka z roku 2004 je neuvádí.",
              "Plockova mapa je kreslí do Hané."]),
        ])],
        mapy=["**Plocek 2002:** Koryčansko v barvě Hané.",
              "**Malach–Válka 2015:** Koryčany uvnitř Slovácka.",
              "**Atlas JMK 2017:** Koryčany mimo."]),
    dict(
        kod="10_zapadni_okraj", cislo="10", nazev="Západní okraj: Hustopečsko, Kloboucko a Ždánicko",
        podklady=("podklady_C.md", "oddíl 3"),
        uvod="Západní hranice Slovácka vychází jinak podle nářečí, jinak podle kroje a jinak podle dnešní folklorní praxe, ke které "
             "se přihlásily i obce dosídlené po roce 1945.",
        nazory=[("", [
            ("Úzká hranice: jen obce slováckého nářečí",
             ["J. Klvaňa (1899), Vlastivěda moravská (1909) i A. Boháč (1922) se shodnou: na Kloboucku jsou slovácké jen "
              "Brumovice, Krumvíř a Morkůvky; od Klobouk po Ždánice se mluví hanácky.",
              "Klvaňa (1899) vede hranici Podivín – Rakvice – Němčičky – Brumovice – Morkůvky – Krumvíř – Stavěšice – "
              "Strážovice – Sobůlky. Boháč nechává mimo i Starovičky a Bořetice."]),
            ("Široká hranice: celé Kloboucko a Ždánicko",
             ["R. Jeřábek (1996), NÚLK (2001) a Seifertová (2009); kreslí ji tak i mapa Malach–Válka a atlas JMK.",
              "Jeřábek (2000): severozápadní hranice proti Brněnsku je nezřetelná; počítá s Boleradicemi, Diváky, Borkovany "
              "a s obcemi na jižních svazích Ždánického lesa (Dambořice, Uhřice, Žarošice, Archlebov, Ždánice).",
              "Z. Jelínková (1984, s. 7) vede severozápadní hranici přes Žarošice, Uhřice, Dambořice, Borkovany, Těšany, Šitbořice "
              "a Křepice. Otnice, Bošovice a Lovčičky v tom výčtu nejsou; má je seznam Moravského zemského muzea (2024).",
              "Společným znakem je kroj a zvyk, ne nářečí: zavádka žije i v obcích hanáckého nářečí (Klobouky, Boleradice, "
              "Archlebov, Dražůvky, Lovčice). Už Klvaňa (1899) píše, že obce na Kloboucku a Ždánsku nosí týž kroj.",
              "Chasa ze Ždánic se představuje jako „soubor zpracovávající písně a tance z Hanáckého Slovácka“ a vystupuje "
              "na jeho přehlídce (program festivalu Kraj beze stínu 2023)."]),
            ("Nejširší hranice: i obce dosídlené po roce 1945",
             ["Hustopeče a Popice dnes patří mezi obce se zavádkou; NÚLK i Moravské zemské muzeum mluví o příklonu k Hanáckému "
              "Slovácku. V kroji Hanáckého Slovácka se hoduje i v Přítlukách.",
              "Pro Kurdějov a Starovice se doklad o dnešním folkloru nenašel; Starovice uvádí jen seznam Moravského zemského muzea."]),
            ("Dosídlené obce mimo národopisné oblasti",
             ["Jeřábek (2000): na Valticku, Mikulovsku a jihu Hustopečska neměl český živel do poloviny 20. století podmínky "
              "pro vlastní kulturu.",
              "Dnešní kroj bývá v dosídlených obcích přejatý: v Klentnici si dosídlenci „zvolili kyjovský kroj“ (web obce) "
              "a mikulovské soubory Pálava a Palavánek zpracovávají tradice všech krajů, odkud dosídlenci přišli."]),
        ])],
        mapy=["**Plocek 2002:** barva Hanáckého Slovácka sahá po Hustopeče, Kurdějov, Nikolčice, Křepice, "
              "Šitbořice a Klobouky; Otnice, Bošovice a Lovčičky jsou už Brněnsko; Starovice a Popice bíle; město Ždánice "
              "na hranici s Hanou.",
              "**Malach–Válka 2015:** Hustopeče, Starovice a Popice jsou „bývalá německá oblast“; Otnice Brněnsko; jinak vzor "
              "Hanáckého Slovácka.",
              "**Atlas JMK 2017:** šrafa sahá po Hustopeče, Kurdějov, Nikolčice, Křepice a Šitbořice, u Těšan a Moutnic se "
              "překrývá s Brněnskem; Popice, Strachotín a Uherčice mimo.",
              "**Jeřábek:** mimo vybarvení leží mimo jiné Hustopeče, Starovice, Kurdějov, Šakvice, Popice, Ždánice, Bošovice, "
              "Otnice a Lovčičky."]),
    dict(
        kod="11_severni_okraj", cislo="11", nazev="Severní okraj: Napajedelsko",
        podklady=("podklady_D.md", "oddíl 4"),
        uvod="Napajedla, Spytihněv, Komárov a Šarovy počítají ke Slovácku všechny prameny. Rozdíly jsou jen u krajních obcí na "
             "styku s Hanou a Zlínskem.",
        nazory=[
            ("Halenkovice a Žlutava", [
                ("Ke Slovácku",
                 ["Nářečí (F. Bartoš 1886), kroj (J. Klvaňa 1899, Žlutava jen částečně), hranice u Klvani i u A. Boháče (1922) "
                  "a Z. Jelínková.",
                  "Halenkovice uvádí i výčet NÚLK (2002) a seznam z nominace verbuňku (2004); Žlutava v obou chybí.",
                  "Podle Jelínkové byly obě obce osídleny z Valašska a tanečně se přizpůsobily okolí."]),
                ("K Hané",
                 ["Tak je kreslí jen Plockova mapa."])]),
            ("Pohořelice a Oldřichovice", [
                ("Bez výslovného zařazení",
                 ["Starší prameny ani seznamy NÚLK je nejmenují. Leží mezi Napajedly a Komárovem; mapa Malach–Válka má "
                  "Oldřichovice ve Slovácku."])]),
            ("Otrokovice, Kvasice a Tlumačov", [
                ("Mimo Slovácko",
                 ["Boháč (1922) končí hranici u ústí Dřevnice do Moravy a výčet NÚLK (2002) je neuvádí; mapa Malach–Válka řadí "
                  "Otrokovice k Hané."])]),
        ],
        mapy=["**Plocek 2002:** Napajedla, Spytihněv, Komárov a Topolná v barvě Uherskohradišťska; Halenkovice "
              "a Žlutava v barvě Hané; Pohořelice a Oldřichovice bíle.",
              "**Malach–Válka 2015:** vše včetně Oldřichovic ve Slovácku; Otrokovice už Haná."]),
    dict(
        kod="", cislo="12", nazev="Vnitřní členění Dolňácka",
        podklady=("podklady_A.md", "oddíl 2"),
        uvod="Dolňácko je největší část Slovácka a prameny ho dělí různě podrobně. R. Jeřábek (2000) připomíná, že sám název "
             "Dolňácko je umělý a vžil se až mezi válkami.",
        nazory=[("", [
            ("Čtyři velké oblasti",
             ["Uherskohradišťsko, Uherskobrodsko, Strážnicko a Kyjovsko rozlišuje většina přehledových prací, text nominace "
              "verbuňku (2004) i Plockova mapa.",
              "Jeřábek (2000) mluví o uherskohradišťském, strážnickém a „popřípadě i kyjovském“ Dolňácku; Uherskobrodsko se podle "
              "něj dřív počítalo k Záhoří."]),
            ("Pět a více oblastí",
             ["Z. Jelínková rozlišuje pět tanečních oblastí: Uherskobrodsko, Uherskohradišťsko s Napajedelskem "
              "a Uherskoostrožskem, Veselsko s Moravskopíseckem a Bzeneckem, Strážnicko a Kyjovsko.",
              "L. Tarcalová (2014, 2016) vede zvlášť uherskoostrožské a veselské Dolňácko a Mutěnicko-Hovoransko, v Kyjovsku "
              "rozlišuje jih, sever a Vracov.",
              "NÚLK (2000–2002) jmenuje jako subregiony i Veselsko a Uherskoostrožsko a dělí Kyjovsko na severní a jižní."]),
            ("Krojové okrsky",
             ["J. Klvaňa (1899) popsal na Slovácku 28 krojových okrsků a v roce 1918 je sdružil do osmi skupin. Je to jediné "
              "členění se seznamem obcí pro celé Slovácko.",
              "Slovácké muzeum s okrsky pracuje dodnes (M. Kondrová 2004). Část z nich je historická, například žeravský "
              "a bohuslavský kroj už zanikly."]),
        ])],
        mapy=["**Plocek 2002:** čtyři oblasti (Uherskohradišťsko, Uherskobrodsko, Strážnicko, Kyjovsko).",
              "**Malach–Válka 2015, Jeřábek, atlas JMK 2017:** Dolňácko uvnitř nedělí."]),
]

# sporný katastr → číslo území, u kterého jsou názory na jeho zařazení popsané
BOD_KU = {"707856": "3", "778672": "3", "619001": "3", "699250": "3", "723835": "3", "736333": "10",
          "606383": "10", "704555": "10", "606570": "5", "704415": "4", "789836": "4", "724882": "11"}
BOD_PODLE_TEXTU = [("Veselsko:", "1"), ("Ostrožsko:", "1"), ("Kopanic", "2"), ("přechod Zálesí / Valašsko", "4"),
                   ("Bzenec", "6"), ("Podchřibí", "6"), ("Osvětimansko", "6"),
                   ("tradice přenesená po roce 1945", "7"), ("přechod Kyjovsko / Podluží", "8"),
                   ("má nejblíže ke Strážnicku", "8"), ("Boháč 1922: mimo", "10"), ("hlásí nově", "10"),
                   ("dosídlená", "10"), ("bez pramene", "11")]


def bod_ku(kod, sporne):
    """Číslo území, do kterého sporný katastr patří, jinak prázdný řetězec."""
    if kod in BOD_KU:
        return BOD_KU[kod]
    return next((b for vzor, b in BOD_PODLE_TEXTU if vzor in sporne), "")


def nazory_kratce(b):
    """Názory na území do přehledové tabulky: [(část území bez závorky, „názor · názor · …“)]."""
    return [(re.sub(r"\s*\(.*\)$", "", cast), " · ".join(n for n, _ in nazory)) for cast, nazory in b["nazory"]]


PRAMENY_STAV = [
    "**Volně online, už staženo** (digitální knihovna NÚLK): R. Jeřábek, Etnické a etnografické skupiny a oblasti, in Lidová "
    "kultura na Moravě (Vlastivěda moravská 10, 2000), s. 9–29; J. Pajer, Zvláštnosti lidové kultury strážnického Dolňácka "
    "(Národopisné aktuality 1973). Oba texty jsou v `literatura/nulk_digitalni_knihovna/`.",
    "**Přečteno 13. 12. 2026** (díla nedostupná na trhu, online po přihlášení čtenáře, jen ke čtení; výpisky s čísly stran "
    "jsou v `literatura/sporne_body/`): A. Václavík, Luhačovské Zálesí (1930); Z. Jelínková, Zavádka a skočná 1 (1984); "
    "J. Klvaňa, Lidové kroje na moravském Slovensku (Moravské Slovensko I, 1918; přehled typů na s. 107–109 a kroje "
    "valašsko-slovenské na s. 229–238); ze sborníku Slovácko, svazek 1968–1969: A. Jeřábková, Delimitace regionálních typů "
    "lidového oděvu na rozhraní Valašska a Moravského Slovenska (s. 5–26), M. Náplavová, Lidový oděv v Osvětimanech "
    "(s. 137–148) a úvod článku J. Beneše, Lidové kroje v okolí Uherského Brodu (s. 43–45).",
    "**Online po přihlášení čtenáře, zatím nečteno** (díla nedostupná na trhu; stačí platná registrace v zapojené knihovně, "
    "např. MZK Brno, Národní knihovna nebo krajská knihovna ve Zlíně; čte se v prohlížeči, bez stahování): zbylé kapitoly "
    "Klvani v Moravském Slovensku I (1918); Vlastivěda moravská 66 – Veselsko (1999); Jeřábek, Frolec, Holý: Podluží (1962); "
    "R. Jeřábek (ed.), Moravští Charváti (1991).",
    "**Jen v budově knihovny** (digitalizováno, ale přístupné pouze na místě; jinak tištěné): Národopisná encyklopedie Čech, "
    "Moravy a Slezska (2007), hesla Dolňácko, Strážnicko, Moravské Kopanice, Luhačovské Zálesí, Podluží, Hanácké Slovácko; "
    "L. Tarcalová, Kroj na Uherskohradišťsku (2013).",
    "**Jen tištěné, ale v katalogu MZK Brno** (ověřeno 11. 12. 2026): L. Tarcalová, Mapa krojů na Slovácku (Slovácké muzeum, "
    "asi 2006; v MZK vedena jako mapa); P. Hrbáčová a M. Vašulková, "
    "Lidový oděv na Kyjovsku (2021); katalog Zavádka na Hanáckém Slovácku (2024). Do Slováckého muzea by bylo nutné jen pro "
    "nedatovaný text R. Habartové Národopisné vymezení uherskohradišťského Dolňácka, který v katalogu MZK není.",
]

SLOUPCE = [("NAZEV", "katastr"), ("region", "v mapě"), ("Klvana1899_kroje", "Klvaňa 1899"), ("Niederle1923_kroje", "Klvaňa/Niederle 1918–23"),
           ("NULK_verbunk_2000-2003", "NÚLK 2000–03"), ("Verbunk_nominace_2004", "nominace 2004"),
           ("Plocek2002", "Plocek 2002"), ("MalachValka2015", "Malach–Válka"), ("Jerabek", "Jeřábek")]


def tabulka_ku(kody, data):
    d = data[data["KOD"].isin(kody)].sort_values(["region", "NAZEV"])
    radky = []
    for r in d.to_dict("records"):
        pl = r["Plocek2002"] + (f" ({r['Plocek2002_podil']})" if r["Plocek2002"] and r["Plocek2002_podil"] and float(r["Plocek2002_podil"]) < 0.6 else "")
        radky.append([r["NAZEV"], r["region"] or "—", kratce(r["Klvana1899_kroje"]), kratce(r["Niederle1923_kroje"]),
                      kratce(r["NULK_verbunk_2000-2003"]), {"": "—"}.get(r["Verbunk_nominace_2004"], "ano"),
                      pl or "—", r["MalachValka2015"].replace("Slovácko – ", "").replace("Slovácko (bez podoblasti)", "Slovácko") or "—",
                      r["Jerabek"] or "—"])
    return [s[1] for s in SLOUPCE], radky


def kratce(s):
    s = re.sub(r"\s*\|\s*", "; ", str(s))
    return (s[:58] + "…") if len(s) > 60 else (s or "—")


def md2html(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t


def kody_na_webu():
    """Katastry, u kterych prehled a web ukazuji cteni map: okna spornych uzemi."""
    kody = set()
    for b in BODY:
        if b["kod"]:
            _, obce, okraj = SM.BODY[b["kod"]]
            kody |= SM.okno(obce, okraj)[1]
    return kody


def cteni_map():
    """Cteni map jen pro katastry z kody_na_webu(). Plnou tabulku ma jen autor (cte skeny map);
    bez ni se pouzije zuzena z gitu. Chybejici katastry vypise."""
    kody = kody_na_webu()
    zdroj = CTENI_VSE if CTENI_VSE.exists() else CTENI
    cm = pd.read_csv(zdroj, dtype=str, comment="#").fillna("")
    cm = cm[cm["KOD"].isin(kody)]
    chybi = sorted(kody - set(cm["KOD"]))
    if chybi:
        kde = ("spusťte znovu skripty/cti_mapy.py" if zdroj == CTENI_VSE else
               "plné čtení map (cteni_map_KU_vse.csv) je jen místně, v gitu není")
        print(f"   ! čtení map chybí u {len(chybi)} katastrů ({', '.join(chybi[:5])}{' …' if len(chybi) > 5 else ''}); "
              f"sloupce map budou prázdné – {kde}")
    return cm


def zapis_cteni_map(cm):
    """Zuzena tabulka cteni map pro git: jen katastry z kody_na_webu(), s hlavickou o puvodu."""
    with open(CTENI, "w", encoding="utf-8", newline="") as f:
        f.write("".join(r + "\n" for r in CTENI_HLAVICKA))
        cm[CTENI_SLOUPCE].sort_values("KOD").to_csv(f, index=False, lineterminator="\n")


def main():
    # ---------- data ----------
    nav = pd.read_csv(MAPA.SEZNAMY / "navrh_prirazeni_KU.csv", dtype=str).fillna("")
    mat = pd.read_csv(MAPA.SEZNAMY / "matice_KU_x_zdroje.csv", dtype=str).fillna("")
    cm = cteni_map()
    if CTENI_VSE.exists():
        zapis_cteni_map(cm)
    data = mat.merge(nav[["KOD", "region", "podoblast", "sporne"]], on="KOD", how="left").merge(
        cm[["KOD", "Plocek2002", "Plocek2002_podil", "MalachValka2015", "Jerabek"]], on="KOD", how="left").fillna("")

    # ---------- sloučené důkazy ----------
    fr = []
    for f in sorted(glob.glob(str(SB / "dukazy_?.csv"))):
        d = pd.read_csv(f, sep=";", dtype=str).fillna("")
        d.insert(0, "reserse", pathlib.Path(f).stem[-1])
        fr.append(d)
    duk = pd.concat(fr, ignore_index=True)
    duk["bod"] = duk["bod"].str.replace(r"^\d\s+", "", regex=True)
    duk.to_csv(SB / "dukazy_vse.csv", sep=";", index=False)
    with open(SB / "dukazy_po_obcich.md", "w", encoding="utf-8") as f:
        f.write(f"# Důkazy po obcích\n\nSloučeno ze čtyř rešerší ({len(duk)} řádků, {duk['obec'].nunique()} obcí, "
                f"{duk['pramen'].nunique()} pramenů). Strojově čitelná verze: `dukazy_vse.csv`.\n")
        for obec, g in sorted(duk.groupby("obec"), key=lambda x: x[0]):
            f.write(f"\n## {obec}\n\n")
            for r in g.sort_values(["typ", "rok"]).itertuples():
                kde = r.url or r.soubor
                f.write(f"- *{r.typ}* · {r.pramen} ({r.rok}): {r.tvrzeni}" + (f" — {r.poznamka}" if r.poznamka else "") +
                        (f" [{kde}]" if kde else "") + "\n")

    # ---------- skládání ----------
    md, ht = [], []
    uvod = (f"Území, na jejichž zařazení se prameny o národopisném členění Slovácka neshodnou, stav k {DATUM}. U každého "
            "jsou jednotlivé názory: kdo je zastává a o co se opírají (kroj, nářečí, tanec, správa, dnešní praxe), a co ukazují "
            "čtyři mapy jiných autorů. Pořadí názorů nevyjadřuje jejich váhu. Mapa musí každý katastr zařadit jen jednou; "
            "jak je nakreslený, uvádí u každého území detail a sloupec „v mapě“. Podrobné tabulky pramenů se stranami "
            "a odkazy jsou v souborech `podklady_A.md` až `podklady_D.md`, jednotlivé důkazy po obcích "
            f"v `dukazy_po_obcich.md` ({len(duk)} řádků ze {duk['pramen'].nunique()} pramenů).")
    md += ["# Sporná území: různé názory na rozdělení Slovácka", "", uvod, "",
           "## Přehled", "", "| č. | území | názory v pramenech |", "|---|---|---|"]
    ht.append(f"<h1>Sporná území: různé názory na rozdělení Slovácka</h1><p class='lead'>{md2html(uvod)}</p>"
              "<p class='pozn'>Výřezy zdrojových map jsou chráněná díla a slouží jen k vlastnímu studiu; tato stránka nepatří na web.</p>"
              "<h2 id='list'>Přehled</h2><table class='list'><tr><th>č.</th><th>území</th><th>názory v pramenech</th></tr>")
    for b in BODY:
        kr = nazory_kratce(b)
        md.append(f"| {b['cislo']} | {b['nazev']} | " + "<br>".join((f"**{c}:** " if c else "") + n for c, n in kr) + " |")
        ht.append(f"<tr><td><a href='#b{b['cislo']}'>{b['cislo']}</a></td><td>{html.escape(b['nazev'])}</td><td>" +
                  "<br>".join((f"<strong>{html.escape(c)}:</strong> " if c else "") + html.escape(n) for c, n in kr) + "</td></tr>")
    md.append("")
    ht.append("</table>")

    for b in BODY:
        soub, kot = b["podklady"]
        md += [f"## {b['cislo']}. {b['nazev']}", "", b["uvod"], ""]
        ht.append(f"<section id='b{b['cislo']}'><h2>{b['cislo']}. {html.escape(b['nazev'])}</h2><p>{md2html(b['uvod'])}</p>")
        for cast, nazory in b["nazory"]:
            if cast:
                md += [f"### {cast}", ""]
                ht.append(f"<h3 class='cast'>{html.escape(cast)}</h3>")
            ht.append("<div class='nazory'>")
            for nazor, doklady in nazory:
                md += [f"**{nazor}**", ""] + [f"- {x}" for x in doklady] + [""]
                ht.append(f"<div class='nazor'><h4>{html.escape(nazor)}</h4><ul>" +
                          "".join(f"<li>{md2html(x)}</li>" for x in doklady) + "</ul></div>")
            ht.append("</div>")
        md += ["### Co ukazují mapy", ""] + [f"- {x}" for x in b["mapy"]] + [""]
        ht.append("<h3>Co ukazují mapy</h3><ul>" + "".join(f"<li>{md2html(x)}</li>" for x in b["mapy"]) + "</ul>")
        if b["kod"]:
            _, obce, okraj = SM.BODY[b["kod"]]
            _, kody = SM.okno(obce, okraj)
            hl, radky = tabulka_ku(kody, data)
            obr = sorted(p.name for p in (SB / "mapy").glob(b["kod"] + "_*.png"))
            ht.append("<div class='obr'>" + "".join(
                f"<a href='mapy/{o}'><img loading='lazy' src='mapy/{o}' alt=''><span>{html.escape(popis_obr(o))}</span></a>"
                for o in obr) + "</div>")
            md += ["Výřezy: " + ", ".join(f"[{popis_obr(o)}](mapy/{o})" for o in obr), ""]
            md += ["### Po katastrech", "", "Strojové čtení map je orientační; číslo v závorce = podíl barvy, pokud je pod 0,6.", "",
                   "| " + " | ".join(hl) + " |", "|" + "---|" * len(hl)] + ["| " + " | ".join(r) + " |" for r in radky] + [""]
            ht.append("<details><summary>Po katastrech: zařazení v mapě, krojové typy, NÚLK a čtení map</summary><table class='ku'><tr>" +
                      "".join(f"<th>{html.escape(h)}</th>" for h in hl) + "</tr>" +
                      "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in radky) +
                      "</table><p class='pozn'>Strojové čtení map je orientační; číslo v závorce je podíl převažující barvy, pokud je pod 0,6 "
                      "(katastr leží na hranici barev). Mapa Malach–Válka a Jeřábkova mapa jsou generalizované.</p></details>")
        md += [f"Podrobné prameny: [{soub}]({soub}), {kot}.", ""]
        ht.append(f"<p class='pozn'>Podrobné prameny se stranami a odkazy: <a href='{soub}'>{soub}</a>, {html.escape(kot)}.</p></section>")

    dalsi = (SB / "dalsi_prameny.md").read_text(encoding="utf-8") if (SB / "dalsi_prameny.md").exists() else ""
    md += ["## Prameny: co je přečtené a co zatím ne", ""] + [f"- {x}" for x in PRAMENY_STAV] + [""]
    if dalsi:
        md += [dalsi, ""]
    ht.append("<section id='prameny'><h2>Prameny: co je přečtené a co zatím ne</h2><ul>" +
              "".join(f"<li>{md2html(x)}</li>" for x in PRAMENY_STAV) + "</ul>" + md_blok(dalsi) + "</section>")
    md += ["## Soubory", "",
           "- `podklady_A.md` – Veselsko a Ostrožsko, dělení Dolňácka", "- `podklady_B.md` – Strání a Březová, Bojkovsko a Slavičínsko, Luhačovské Zálesí",
           "- `podklady_C.md` – Podluží a Hanácké Slovácko, západ Podluží, západní okraj",
           "- `podklady_D.md` – Podchřibí, města bez krojového typu, Kyjovsko / Podluží, severní okraj",
           "- `dukazy_vse.csv`, `dukazy_po_obcich.md` – všechny důkazy po obcích",
           "- `mapy/` – detail zařazení v mapě a překryvy čtyř zdrojových map pro každé sporné území (jen pro vlastní studium)",
           "- `../seznamy_obci/cteni_map_KU.csv` – strojové čtení tří map u katastrů z tohoto přehledu (plné čtení jen u autora)",
           "- `../seznamy_obci/matice_KU_x_zdroje.csv` – matice katastrů a 12 pramenů (nově Klvaňa 1899 a nominace verbuňku 2004)",
           "- `../../../literatura/sporne_body/` – stažené prameny k jednotlivým územím (`dalsi/` = další prameny); "
           "`../../../literatura/stare_tisky_volna_dila/Klvana_kroje/` – Klvaňa 1899",
           "- `../../../mapy_hranic/atlas_krajiny_CR/` – mapa Národopisné regiony z Atlasu krajiny ČR (2009)", ""]
    (SB / "PREHLED.md").write_text("\n".join(md), encoding="utf-8")
    (SB / "index.html").write_text(HLAVA + "\n".join(ht) + "</main></body></html>", encoding="utf-8")
    print("zapsáno:", SB / "PREHLED.md", len(md), "řádků;", SB / "index.html")


def md_blok(t):
    """Jednoduchý převod krátkého Markdownu (nadpis ###, odrážky, odstavce) do HTML."""
    out, seznam = [], False
    for r in t.splitlines():
        if r.startswith("- "):
            if not seznam:
                out.append("<ul>"); seznam = True
            out.append(f"<li>{md2html(r[2:])}</li>")
            continue
        if seznam:
            out.append("</ul>"); seznam = False
        if r.startswith("### "):
            out.append(f"<h3>{md2html(r[4:])}</h3>")
        elif r.strip():
            out.append(f"<p>{md2html(r)}</p>")
    if seznam:
        out.append("</ul>")
    return "".join(out)


def popis_obr(o):
    for k, v in (("_0_navrh", "zařazení v mapě"), ("_1_plocek", "Plocek 2002"), ("_2_malach_valka", "Malach–Válka 2015"),
                 ("_3_jmk", "atlas JMK 2017"), ("_4_jerabek", "Jeřábek")):
        if k in o:
            return v
    return o


HLAVA = """<!DOCTYPE html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Sporná území – různé názory na rozdělení Slovácka</title>
<style>
:root{--ink:#22201c;--muted:#6b665d;--line:#ddd6c8;--bg:#faf8f3;--card:#fff;--acc:#8a3b2e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Open Sans","Noto Sans",system-ui,sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 22px 80px}
h1{font:700 30px/1.2 "Noto Serif",Georgia,serif;margin:0 0 10px}
h2{font:700 23px/1.25 "Noto Serif",Georgia,serif;margin:46px 0 10px;padding-top:14px;border-top:2px solid var(--line)}
h3{font-size:16px;margin:18px 0 6px}
.lead{font-size:17px;max-width:900px}.pozn{color:var(--muted);font-size:14px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:10px 0}th,td{border:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
th{background:#f0ebe0}table.ku{font-size:12.5px}table.list td:first-child{white-space:nowrap}
.nazory{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px;margin:12px 0}
.nazor{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.nazor h4{margin:0 0 6px;font-size:15px}.cast{color:var(--acc)}
.nazor ul{margin:6px 0 0;padding-left:18px;font-size:14px}.nazor li{margin-bottom:4px}
.obr{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin:12px 0}
.obr a{display:block;background:var(--card);border:1px solid var(--line);border-radius:6px;overflow:hidden;text-decoration:none;color:var(--ink);font-size:13px}
.obr img{width:100%;height:170px;object-fit:cover;display:block}.obr span{display:block;padding:5px 8px}
details{margin:12px 0}summary{cursor:pointer;font-weight:600}code{background:#efe9dc;padding:0 4px;border-radius:3px;font-size:.92em}
a{color:var(--acc)}
</style></head><body><main>
"""

if __name__ == "__main__":
    main()
