#!/usr/bin/env python3
"""Souhrn podkladů ke sporným bodům: sporne_body/PREHLED.md a sporne_body/index.html.

Texty (otázka, varianty, hlavní důkazy, doporučení) jsou psané ručně níže; tabulky po katastrech
se skládají z matice pramenů (seznamy_obci/matice_KU_x_zdroje.csv), z pracovního návrhu
(seznamy_obci/navrh_prirazeni_KU.csv) a ze strojového čtení map: z plné seznamy_obci/cteni_map_KU_vse.csv, je-li po ruce (má ji jen autor),
jinak ze zúžené cteni_map_KU.csv. Zúženou (jen katastry, které ukazuje přehled a web) skript zapisuje.
Zároveň sloučí čtyři tabulky důkazů do sporne_body/dukazy_vse.csv a vypíše je po obcích
do sporne_body/dukazy_po_obcich.md.

index.html obsahuje výřezy chráněných map: jen pro vlastní studium, NEPATŘÍ na web.

Spuštění z kořene projektu:  .venv/bin/python -I skripty/sporne_prehled.py
"""
import glob
import html
import importlib.util
import pathlib
import re
import warnings

import pandas as pd

warnings.filterwarnings("ignore")
ROOT = pathlib.Path(__file__).resolve().parent.parent
SB = ROOT / "sporne_body"
sp = importlib.util.spec_from_file_location("sporne_mapy", ROOT / "skripty/sporne_mapy.py")
SM = importlib.util.module_from_spec(sp)
sp.loader.exec_module(SM)

DATUM = "13. 12. 2026"
CTENI_VSE = ROOT / "seznamy_obci/cteni_map_KU_vse.csv"  # plne cteni map z cti_mapy.py, jen mistne (mimo git)
CTENI = ROOT / "seznamy_obci/cteni_map_KU.csv"  # jen katastry, ktere ukazuje prehled a web (v gitu)
CTENI_SLOUPCE = ["KOD", "NAZEV", "OBEC", "OKRES", "Plocek2002", "Plocek2002_podil", "Jerabek", "Jerabek_podil",
                 "MalachValka2015", "MalachValka2015_podil"]
CTENI_HLAVICKA = [
    "# Strojové čtení tří cizích map po katastrech (skripty/cti_mapy.py): J. Plocek, Folklorní mapa Moravy (Gnosis Brno 2002);",
    "# R. Jeřábek, K. Zpěvák, Národopisné oblasti Moravy a Slezska (NÚLK); R. Malach, M. Válka, Etnografická rajonizace",
    "# Moravy a Slezska (MU 2015). Jen katastry, které přehled a web ukazují u sporných bodů; plné čtení zůstává u autora.",
    "# Orientační: přesnost překryvu 150–400 m, sloupce *_podil = podíl převažující barvy v katastru.",
    "# Nejsou to údaje autorů map; licence projektu se na tyto sloupce nevztahuje.",
]

# ---------------------------------------------------------------------------------------------
# Ruční texty. Každý bod: kod (= předpona souborů map), nazev, podklady (soubor, kotva), otazka,
# varianty [(označení, popis, [pro], [proti])], mapy [co ukazují mapy], navrh, jistota, zmena.
# ---------------------------------------------------------------------------------------------
BODY = [
    dict(
        kod="01_veselsko_ostrozsko", cislo="1", nazev="Veselsko a Ostrožsko: vlastní oblast, nebo rozdělit?",
        podklady=("podklady_A.md", "bod 1"),
        otazka="Mezi Strážnicí a Uherským Hradištěm leží dvě skupiny obcí s vlastním krojem: Veselsko (Veselí nad Moravou, "
               "Vnorovy, Kněždub, obě Lhoty, Kozojídky, Žeraviny, Tasov) a Ostrožsko (Uherský Ostroh, Ostrožská Nová Ves, "
               "Ostrožská Lhota, Blatnice, Blatnička, Hluk). Kam je zakreslit?",
        varianty=[
            ("a", "Veselsko ke Strážnicku, Ostrožsko k Uherskohradišťsku (původní pracovní stav)",
             ["Nářečí: F. Bartoš (1886) vede čáru právě mezi Ostrohem a Veselím.",
              "Kroj: podle J. Klvani (1899) se Veselan od Strážničana skoro nedá rozeznat; Vlastivěda moravská (1914) píše, že "
              "Žeraviny, Hroznová Lhota a Kozojídky měly kroj strážnický s odchylkami a Kněždub s Tvarožnou Lhotou se mu "
              "přizpůsobovaly.",
              "Slovácké muzeum (Tarcalová, Kondrová) i M. Šimša počítají Ostrožsko k uherskohradišťskému Dolňácku, Z. Jelínková "
              "ho tam řadí tancem.",
              "Východ Veselska je dnes v Mikroregionu i MAS Strážnicko.",
              "Stejně kreslí Plockova mapa a čtyřdílné členění Dolňácka je nejběžnější."],
             ["Čára rozdělí souvislé území Veselí – Uherský Ostroh; město Veselí je členem Mikroregionu Ostrožsko–Veselsko.",
              "J. M. Krist (NÚLK 2002) Ostrožsko z Uherskohradišťska výslovně vyřazuje.",
              "J. Pajer (1973): hranice mezi kulturou Dolňácka a slovenského Záhoří probíhá právě obcemi Veselska (Vnorovy, "
              "Kozojídky, Žeraviny, Hroznová Lhota, Tvarožná Lhota, Kněždub); k Záhoří se kloní jen Strážnice, Petrov, "
              "Sudoměřice a Radějov. Veselsko je tedy přechod, ne součást vlastního Strážnicka."]),
            ("b", "Samostatná desátá oblast „Veselsko a Ostrožsko“",
             ["L. Tarcalová (2014, 2016) uvádí „uherskoostrožské a veselské Dolňácko“ jako jednu z devíti oblastí Slovácka.",
              "Klvaňa popisuje oba kroje jako samostatné a příbuzné typy; O. Kondrová (2004) je vede mimo Uherskohradišťsko.",
              "NÚLK je jmenuje jako subregiony a na mapce k dílu o Kyjovsku kreslí souseda „Veselsko-Ostrožsko“ zvlášť.",
              "O. Maňák (diplomová práce): Ostrožsko je „uhersko-ostrožský krojový okrsek“ dolňáckých krojů, Veselí "
              "„veselské Dolňácko“."],
             ["Vlastní typ verbuňku nemá: soutěž verbířů má šest regionálních kol (Horňácko, strážnické Dolňácko, "
              "Uherskohradišťsko s Uherskobrodskem, kyjovské Dolňácko, hanácké Slovácko, Podluží). V přehledových členěních "
              "chybí a nářečně není jednotná.",
              "Okraj je neostrý: východ Veselska se hlásí ke Strážnicku, Hluk tíhne k Hradišti."]),
            ("c", "Obojí ke Strážnicku, jen Hluk k Uherskohradišťsku",
             ["Krist (2002): verbuňkem jde o jednu oblast kromě Hluku.",
              "Mapa subregionů v nominaci verbuňku (2004) vede „typ strážnický“ až po Uherský Ostroh a Blatnici.",
              "V. Jagošová (2018): tři subregiony se nejčastěji sdružují pod jméno Strážnicko."],
             ["Opírá se jen o verbuňk; kroj, nářečí, hody s právem i správní vazby táhnou Ostrožsko k Hradišti."]),
        ],
        mapy=["**Plocek 2002:** žlutá barva Uherskohradišťska pokrývá Ostrožsko, Hluk, Blatnici, Blatničku, Moravský "
              "Písek, Milokošť a město Veselí; v barvě Strážnicka jsou Zarazice, Veselí-Předměstí, Vnorovy, Lidéřovice, Kozojídky, "
              "Žeraviny, Hroznová Lhota, Kněždub a Tvarožná Lhota. Tasov padá do barvy Horňácka, Rohatec na rozhraní s Kyjovskem.",
              "**Malach–Válka 2015, Jeřábek, atlas JMK 2017:** Dolňácko uvnitř nedělí.",
              "**Mapka NÚLK (díl IV, 2002):** Strážnicko, Veselsko a Uherskoostrožsko jako tři plošky "
              "(`mapy_hranic/nulk_verbunk_2000-2003/`)."],
        navrh="Plochy nechat podle varianty a) a Veselsko s Ostrožskem odlišit odstínem a popiskem "
              "(viz bod 10). Tím se ukáže i varianta b), aniž by přibyl desátý region. Dvě opravy po obcích: **Moravský Písek** "
              "u Strážnicka nemá oporu v žádném prameni (Klvaňa: muži veselský, ženy hradišťský kroj; NÚLK: Bzenecko-"
              "Moravskopísecko; Plockova mapa: Uherskohradišťsko) – patří k Bzenecku, tedy ke Kyjovsku, nebo podle Plockovy mapy "
              "k Uherskohradišťsku. **Milokošť** má u Klvani 1899 kroj ostrožský; dnes je částí Veselí, takže ji lze nechat "
              "s městem.",
        jistota="střední – záleží na tom, zda má plakát sledovat nářečí a zvyklost map (a), kroj (b), nebo verbuňk (c)",
        zmena="a) beze změny (jen Moravský Písek); b) 22 katastrů do nové oblasti; c) 8 katastrů Ostrožska ke Strážnicku."),
    dict(
        kod="02_strani_brezova_kopanice", cislo="2", nazev="Strání, Březová a Lopeník: Kopanice, nebo Uherskobrodsko?",
        podklady=("podklady_B.md", "první bod"),
        otazka="Jádro Moravských Kopanic (Starý Hrozenkov, Žítková, Vápenice, Vyškovec) nikdo nezpochybňuje. Sporné je, "
               "kam zakreslit Strání, Březovou a Lopeník. Prameny se neliší v popisu, ale v tom, podle čeho třídí.",
        varianty=[
            ("a", "Kopanice v širším smyslu až po Strání (původní pracovní stav)",
             ["Kroj: Klvaňa (1899) řadí okrsky straňanský, březovský a starohrozenkovský spolu s veleckým mezi kroje "
              "„horňácké čili kopaničářské“, odděleně od uherskobrodských.",
              "Nářečí: Bartoš, Folprecht, Trávníček i Bělič řadí Strání a Březovou ke kopaničářským nářečím.",
              "Tanec: Jelínková je popisuje v jednom oddíle s Kopanicemi; NÚLK (2002) uvádí, že podle převládajícího pojetí "
              "k Uherskobrodsku nepatří.",
              "J. Chloupek a A. Studnička (1955): jádro kopaničářských nářečí tvoří Nová Lhota, Březová s Olšovcem a Starý "
              "Hrozenkov s osadami; Březovsko a Hrozenkovsko jsou nejsvéráznější.",
              "Dnes tvoří se Starým Hrozenkovem jeden Mikroregion Bílé Karpaty."],
             ["Novější vymezení Kopanic (Floriánová 2007, Gabrhelová 2021, nominace verbuňku 2004) se zužují na okolí Starého "
              "Hrozenkova.",
              "Kopaničářská nářečí zahrnují i Horňácko a Bystřici pod Lopeníkem, sama tedy Kopanice nevymezí."]),
            ("b", "Strání a Březová k Uherskobrodsku",
             ["Klvaňa v monografii Moravské Slovensko (1918) oba typy přeřadil do skupiny uherskobrodské; z ní vychází i Niederle.",
              "Slovácké muzeum (Kondrová 2004) píše „Březová na Uherskobrodsku“, Zlínský kraj (2021) zapsal straňanský tanec "
              "Pod šable jako tanec „z Uherskobrodska“, Šimša ukazuje Strání v přednášce o Uherskobrodsku.",
              "Tak je kreslí Plockova mapa."],
             ["Stojí proti tomu Klvaňovo vlastní třídění z roku 1899, nářečí a tanec.",
              "J. Beneš (sborník Slovácko 1968–69) vymezuje Uherskobrodsko pěti krojovými okrsky s 20 obcemi (brodský, "
              "hradčovský, vlčnovský, nivnický, bánovský); Strání a Březovou kreslí mimo ně."]),
            ("c", "Kopanice jen 4–5 obcí, Strání a Březová jako vlastní horský okrsek",
             ["Prameny mluví o „Kopanicích, Březové a Strání“ jako o třech věcech vedle sebe: tři Klvaňovy okrsky (č. 22–24), "
              "tři centra, tři kroje.",
              "Klvaňa vysvětluje proč: Strání je od Březové i od Brodu odděleno hřbety.",
              "Chloupek a Studnička (1955): Strání jde nářečně s územím na západ od něj, Březová s Hrozenkovskem; za "
              "kopaničářské osady se podle nich považují jen Žítková, Vápenice, Vyškovec a Lopeník.",
              "R. Jeřábek (2000): etnografický okrsek Kopanice zahrnuje jen čtyři vesnice, s nimiž kulturně souvisejí další "
              "čtyři obce.",
              "T. Gabrhelová (diplomová práce MU): Kopanice tvoří pět obcí (Starý Hrozenkov, Žítková, Lopeník, Vyškovec, "
              "Vápenice); Strání a Bystřici pod Lopeníkem k nim připisují jen někteří badatelé.",
              "Lopeník je přechod: osídlením kopanice, krojem a tancem Březová.",
              "Straňanský soubor Javorina (web souboru, 2026) se nehlásí ke Kopanicím ani k Uherskobrodsku; k vlastním tancům "
              "přibírá tance z Hrozenkova, Korytné, Dolního Němčí a Myjavy."],
             ["Vyžaduje šrafu nebo odstín navíc."]),
        ],
        mapy=["**Plocek 2002:** Strání a Březová jsou v barvě Uherskobrodska, Lopeník a zčásti Bystřice pod "
              "Lopeníkem v barvě Kopanic.",
              "**Malach–Válka 2015:** vzor Kopanic mají jen Starý Hrozenkov, Žítková, Vápenice a Vyškovec; Strání, Březová "
              "a Lopeník jsou ve Slovácku bez podoblasti.",
              "**Jeřábek:** nápis Kopanice se táhne od Starého Hrozenkova ke Strání, bez hranice.",
              "**Mapa v nominaci verbuňku (2004):** Strání leží mimo vybarvené subregiony, Kopanice jsou vyznačeny zvlášť."],
        navrh="Varianta c): plnou barvou Kopanic Starý Hrozenkov, Žítková, Vápenice, Vyškovec (a Lopeník); Strání a Březová "
              "jako vlastní okrsek – barva Kopanic se šrafou Uherskobrodska nebo světlejší odstín, s popiskem. Žádný pramen je "
              "neřadí k Uherskobrodsku beze zbytku a žádný novější odborný text je nenazývá přímo Kopanicemi. Nářečně má "
              "ke Kopanicím blíž Březová než Strání. Bez šraf bych se držel Plockovy mapy a Klvani 1918, tedy b).",
        jistota="střední",
        zmena="b) Strání a Březová (2 katastry) k Uherskobrodsku; c) mění se jen způsob kresby."),
    dict(
        kod="03_podluzi_hanacke_slovacko", cislo="3", nazev="Hranice Podluží a Hanáckého Slovácka",
        podklady=("podklady_C.md", "bod 1"),
        otazka="Kam patří pás obcí mezi Podivínem a Čejkovicemi: Velké Bílovice, Moravský Žižkov, Čejkovice, Nový Poddvorov, "
               "Rakvice a Podivín?",
        varianty=[
            ("A", "Podle odborné literatury (původní pracovní stav): k Hanáckému Slovácku všechny kromě Podivína",
             ["Velké Bílovice, Čejkovice a Rakvice řadí k Hanáckému Slovácku všechny odborné prameny od Klvani (1899) po "
              "Moravské zemské muzeum (2024) a také atlas JMK. Žádný odborný text je neklade do Podluží.",
              "Živá praxe: v Bílovicích se tančí zavádka, tanečníci z Bílovic a Rakvic soutěží ve verbuňku za Hanácké Slovácko.",
              "Z. Jelínková (1984, s. 7) vede hranici Hanáckého Slovácka po silnici „Velké Němčice – Šakvice – Starovičky – "
              "Rakvice – Podivín“ a dál „na Velké Bílovice, Moravský Žižkov, Nový Podvorov, Čejkovice“; zavádky z Velkých "
              "Bílovic, Moravského Žižkova a Čejkovic má ve sbírce.",
              "R. Jeřábek (2000) jmenuje jako hraniční obce Hanáckého Slovácka Podivín, Žižkov, Velké Bílovice, Nový "
              "i Starý Poddvorov a Čejkovice.",
              "Žádná z těchto tří obcí není členem svazku Region Podluží."],
             ["U Moravského Žižkova a Nového Poddvorova stojí proti dnešní kroj, svazek i mapy."]),
            ("B", "Podle dnešního kroje a svazku obcí: Nový Poddvorov a Moravský Žižkov k Podluží",
             ["Nový Poddvorov: podlužácký kroj od poloviny 20. století (NÚLK, Matuszková 2014), člen Regionu Podluží.",
              "Moravský Žižkov: dvojí kroj už u Klvani 1899 (obec osadili zčásti hanáčtí Slováci, zčásti Podlužáci), člen "
              "Regionu Podluží, obyvatelé se k Podluží hlásí.",
              "Podivín má důvody pro obojí: Klvaňa, Jeřábek (1996) a Jelínková ho mají v Hanáckém Slovácku; pro Podluží mluví "
              "dnešní kroj, hody od roku 1976 a atlas JMK. K. Zigáčková (diplomová práce MU): v Podivíně dnes převažují "
              "podlužácké kroje, historicky ale do Podluží nespadá."],
             ["Chasa v Moravském Žižkově nosí kroj Hanáckého Slovácka a tančí zavádku; dětský soubor Žižkovjánek se učí "
              "tance „z velké části z Hanáckého Slovácka“ (program festivalu Kraj beze stínu 2023)."]),
            ("C", "Jádra barvou, tři přechodné obce šrafou",
             ["Skutečně rozporné důkazy mají jen Moravský Žižkov, Nový Poddvorov a Podivín; NÚLK píše, že oba procesy "
              "(příklon k Podluží i k Hanáckému Slovácku) pokračují."],
             []),
        ],
        mapy=["**Plocek 2002:** Velké Bílovice, Čejkovice, Rakvice a Nový Poddvorov v barvě Hanáckého Slovácka; "
              "Moravský Žižkov, Starý Poddvorov a Podivín v barvě Podluží.",
              "**Malach–Válka 2015:** vzor Podluží mají Moravský Žižkov, Nový i Starý Poddvorov; Velké Bílovice, Čejkovice, Rakvice "
              "a Podivín leží v mezeře mezi vzory obou podoblastí.",
              "**Atlas JMK 2017:** šrafa Hanáckého Slovácka pokrývá Velké Bílovice, Čejkovice, Rakvice a zasahuje přes oba "
              "Poddvorovy; Moravský Žižkov a Podivín jsou v Podluží."],
        navrh="Velké Bílovice, Čejkovice a Rakvice nechat v Hanáckém Slovácku bez šrafy. **Moravský Žižkov** přesunout k Podluží "
              "(všechny tři mapy, svazek obcí, Klvaňovo „z části“), se šrafou Hanáckého Slovácka. **Nový Poddvorov** šrafou obou "
              "barev (odborně Hanácké Slovácko, krojem a svazkem Podluží). **Podivín** nechat u Podluží se šrafou Hanáckého Slovácka.",
        jistota="vysoká u tří obcí Hanáckého Slovácka, střední u tří přechodných",
        zmena="Moravský Žižkov z Hanáckého Slovácka k Podluží (1 katastr); jinak jen šrafy."),
    dict(
        kod="04_bojkovsko_slavicinsko", cislo="4", nazev="Bojkovsko a Slavičínsko",
        podklady=("podklady_B.md", "druhý bod"),
        otazka="Klvaňův zaniklý krojový typ „slavicko-bojkovský“ leží mezi Uherskobrodskem, Zálesím, Kopanicemi a Valašskem. "
               "Podklady ukazují, že se rozpadá na tři části: Bojkovsko, západní Slavičínsko a Vlachovsko s Povlářím.",
        varianty=[
            ("1", "Bojkovsko k Uherskobrodsku (původní pracovní stav)",
             ["Bartoš (1886): farnosti Bojkovice, Pitín a Komňa patří k Záhoří, tedy k uherskobrodským Slovákům. Klvaňa (1899): "
              "řečí se od sousedních Slováků neliší.",
              "Seznam obcí Slovácka v nominaci verbuňku (2004) uvádí Bojkovice, Hostětín, Komňu, Pitín, Nezdenice i Záhorovice.",
              "Správně a spádově jde o Uherskobrodsko.",
              "Klvaňa (1918): kroj komenský (Komňa, Bzová, Krhov) se ze slavicko-bojkovských nejvíc chýlil ke slovenskému, "
              "bánovsko-bystřickému; kroj bojkovský (Bojkovice, Pitín) byl „jedním z městských krojů slovenských“."],
             ["R. Jeřábek (2000) řadí část Luhačovicka, Slavičínska a Bojkovicka k přechodnému pásmu na okraji Valašska.",
              "NÚLK (2002) i Zlínský kraj říkají, že Bojkovsko leží mimo vlastní Uherskobrodsko; Klvaňa ho klade za hranici "
              "slováckého kroje a ke Slovácku jen „přidružuje“.",
              "Mapa Malach–Válka kreslí Bojkovice, Pitín, Krhov, Hostětín a Bzovou už do Valašska.",
              "A. Václavík (1930, s. 620): Luhačovsko a Bojkovsko se Bzovou, Krhovem, Záhorovicemi, Nezdenicemi a Komňou "
              "„patřily jistě k této oblasti valašského charakteru“.",
              "A. Jeřábková (sborník Slovácko 1968–69, s. 21): na počátku 19. století patřily krojem k valašskému typu ještě "
              "Bojkovice, Komňa, Bzová, Krhov, Pitín a Hostětín; podle její mapky leží Záhorovice ještě uvnitř, Nezdenice "
              "na hranici a Šumice už mimo.",
              "Bojkovický soubor Světlovan (web souboru, 2026) jmenuje jako oblasti svého regionu Kopanice a Zálesí, "
              "Uherskobrodsko jen na jedné ze dvou stránek. Bojkovský a komenský kroj nosí jako rekonstrukce z let 1975 a 1954."]),
            ("2", "Západní Slavičínsko jako přechod Zálesí / Valašsko (původní pracovní stav: šrafa)",
             ["A. Václavík (1930, s. 8–9) řadí k Zálesí Nevšovou, Lipovou, Rudimov a Petrůvku; Slavičín je sídlem MAS "
              "Luhačovské Zálesí.",
              "Bartoš (1886) i F. V. Peřinka (1905): slavičínská farnost patří ke Slovákům, i bývalým krojem.",
              "Slavičínská cimbálová muzika Slavičan (web muziky, 2026) hraje folklor „jihovýchodního Valašska a Luhačovského "
              "Zálesí“, hlásí se tedy k oběma stranám přechodu; ke Slovácku ne."],
             ["Slavičín je zároveň členem Jižního Valašska, na seznamu z roku 2004 chybí a Plockova mapa i mapa Malach–Válka ho "
              "kladou k Valašsku.",
              "Klvaňa (1899): slavičínský kroj zanikl kolem roku 1870 a nejsevernější osady se nosily po valašsku. Zánik "
              "přičítá zvěroklestičům („miškářům“); Peřinka (1905) k jejich osadám počítá i Slavičín a Hrádek.",
              "Václavík (1930, s. 9) ostatní Slavičínsko ze Zálesí výslovně vyjímá: obce na Slavičínsku a Bojkovsku "
              "„nepříslušejí do obvodu luhačovského Zálesí“. Slavičín, Hrádek, Divnice, Rokytnice ani Šanov v jeho výčtu nejsou.",
              "Jeřábková (1968–69) řadí kroj slavičínsko-bojkovický jako celek k valašskému typu; mezi hraničními obcemi "
              "jmenuje Šanov a Rokytnici."]),
            ("3", "Vlachovsko a Povláří (Vlachovice, Vrbětice, Vlachova Lhota, Křekov, Haluzice, Bohuslavice nad Vláří) k Valašsku",
             ["Bartoš (1886) výslovně: Vlachovice jsou pohraniční valašská farnost; Peřinka (1905) to přebírá.",
              "Obce jsou členy jen valašských svazků (Jižní Valašsko, Ploština) a hlásí se k jižnímu Valašsku včetně "
              "rekonstruovaného kroje.",
              "Jeřábková (1968–69) jmenuje Vlachovice, Vrbětice a Bohuslavice nad Vláří mezi obcemi valašského typu kroje; "
              "Václavík (1930) uvádí Vlachovice, Haluzice a Loučku jen mezi obcemi, které se k Zálesí řadí „někdy“."],
             ["Klvaňa (1899 i 1918) řadí Vlachovice a Vrbětice ke slavičínskému kroji a A. Boháč (1922) celé Vlachovsko "
              "k Moravskému Slovensku."]),
        ],
        mapy=["**Plocek 2002:** Bojkovice, Krhov, Hostětín, Komňa, Pitín, Nezdenice a Záhorovice v barvě "
              "Uherskobrodska (Bzová na rozhraní s Kopanicemi); celé Slavičínsko a Vlachovsko v barvě Valašska; Šanov a Rudimov "
              "na rozhraní, Petrůvka v Zálesí.",
              "**Malach–Válka 2015:** Valašsko začíná už u Bojkovic; Komňa, Nezdenice a Záhorovice zůstávají ve Slovácku.",
              "**Jeřábek:** většina oblasti leží mimo vybarvení."],
        navrh="Odstupňovat. **Bojkovsko** (Bojkovice, Bzová, Krhov, Hostětín, Komňa, Pitín, Nezdenice, Záhorovice) nechat "
              "u Uherskobrodska s vlastním odstínem nebo šrafou. **Západní Slavičínsko** (Slavičín, Hrádek, Divnice, Nevšová, "
              "Lipová, Rudimov, Petrůvka, Rokytnice, Šanov) nechat šrafou jako přechod. **Vlachovsko a Povláří** se Loučkou "
              "vypustit. Kdo se chce držet Plockovy mapy, vypustí celé Slavičínsko. Z devíti katastrů západního Slavičínska "
              "mají oporu ve Václavíkově vymezení Zálesí jen Nevšová, Lipová, Rudimov a Petrůvka; u Slavičína, Hrádku, Divnice, "
              "Rokytnice a Šanova se šrafa opírá jen o dnešní mikroregion a o starší zprávy o nářečí a kroji.",
        jistota="vysoká pro vypuštění Vlachovska, střední pro zbytek",
        zmena="vypuštění Vlachovska a Loučky: −7 katastrů; celé Slavičínsko: −17 katastrů."),
    dict(
        kod="05_luhacovske_zalesi", cislo="5", nazev="Patří Luhačovské Zálesí ke Slovácku celé?",
        podklady=("podklady_B.md", "třetí bod"),
        otazka="Je Zálesí podregion Slovácka jako ostatní, přechodná oblast, nebo samostatný region mimo Slovácko? A které "
               "okrajové obce k němu patří?",
        varianty=[
            ("a", "Podregion Slovácka jako ostatní (původní pracovní stav)",
             ["L. Niederle a Klvaňa (1918) ho do Moravského Slovenska zahrnuli; nářečí je slovácké (Trávníček, Bělič).",
              "NÚLK ho vydává a vystavuje jako součást Slovácka; D. Drápala a M. Pavlicová (2014): dnes ke Slovácku tíhne čím dál víc.",
              "Plockova mapa pro něj má vlastní barvu."],
             []),
            ("b", "Přechodná oblast, odlišně vyznačená, ale u Slovácka",
             ["Shodují se na tom skoro všichni: Václavík (podtitul knihy z roku 1930), Jelínková, Tarcalová, mikroregion i MAS.",
              "A. Václavík (1930, s. 614–620): území se přiděluje „buď moravskému Slovensku nebo moravskému Valašsku“; znaků, "
              "jimiž se blíží Valašsku, je nejvíc, hanáckých nejméně, a přesto je Zálesí „v podstatě vlastním celkem“. Slovácké "
              "vlivy sílí od jihozápadu: Zlámanec přešel ke kroji dolskému, Velkoořechovsko se přizpůsobuje Dolákům.",
              "Klvaňa (1896, 1899, 1918): kroj je „valašsko-slovácký“ a oblast se ke Slovácku jen „přidružuje“.",
              "R. Jeřábek (2000): po Václavíkově monografii se pojem Zálesí zúžil na okolí Luhačovic, přechodné pásmo "
              "na rozhraní Hané, Valašska a Slovácka; jeho mapa ho nechává mimo vybarvené jádro Slovácka.",
              "Atlas krajiny ČR (2009; Jeřábek, Vařeka, Woitsch) píše Luhačovické Zálesí kurzívou, tedy jako „region vymezený "
              "pouze vlastivědným výzkumem“; Dolňácko, Horňácko, Podluží, Hanácké Slovácko a Kopanice tučně jako etnografické "
              "regiony."],
             []),
            ("c", "Samostatný region mimo Slovácko",
             ["Nominace verbuňku (2004) jádro Zálesí mezi obce Slovácka nezařadila (ze seznamu je tu jen Zlámanec).",
              "Turisticky patří ke Zlínsku a Luhačovicku; v mentálních mapách (Sečková 2007) leží většinou vně.",
              "A. Jeřábková (sborník Slovácko 1968–69): na počátku 19. století patřil luhačovický kroj k valašskému typu; "
              "hraničními obcemi proti slováckému kroji byly Zlámanec, Kelníky, Velký Ořechov, Kaňovice a Biskupice. Slovácké "
              "prvky sem pronikly až během 19. století."],
             ["Odporuje Plockově mapě i Niederlovi."]),
        ],
        mapy=["**Plocek 2002:** vlastní barva; z 38 katastrů návrhu jich do ní padá 21, navíc Želechovice nad "
              "Dřevnicí, Polichno a Zlámanec. Sehradice a Slopné už jsou v barvě Valašska.",
              "**Malach–Válka 2015:** vzor Luhačovického Zálesí uvnitř Slovácka má 19 katastrů (jádro od Kelníků po Slopné); "
              "Bohuslavice u Zlína a Březnice jsou už Valašsko.",
              "**Jeřábek:** 32 z 38 katastrů leží mimo vybarvení, nápis „(luhačovické) Zálesí“ je v bílém.",
              "**Atlas krajiny ČR 2009:** Luhačovické Zálesí kurzívou vedle Závrší a Podřevnicka "
              "(`mapy_hranic/atlas_krajiny_CR/`)."],
        navrh="Varianta b): nechat Zálesí na plakátu jako devátý podregion, ale kresbou i legendou přiznat „přechodná oblast mezi "
              "Slováckem, Valašskem a Hanou“ (jiný rám, šrafovaný okraj). K rozsahu: **Březnici u Zlína** vypustit (Bartoš: "
              "Zlínsko, automaticky doplněná); Bohuslavice u Zlína jen pokud se držíte Plockovy mapy; Polichno nechat "
              "u Uherskobrodska (Klvaňa, NÚLK). Václavík (1930, s. 8–9) vymezuje užší Zálesí výčtem 28 obcí, Polichno k němu "
              "počítá jen „zčásti“ a Březnici i Bohuslavice u Zlína uvádí jen mezi obcemi, které se k Zálesí řadí „někdy“.",
        jistota="střední",
        zmena="b) jen způsob kresby; rozsah: −1 až −2 katastry na severu."),
    dict(
        kod="06_podchribi", cislo="6", nazev="Podhůří Chřibů: Uherskohradišťsko, nebo Kyjovsko?",
        podklady=("podklady_D.md", "bod 1"),
        otazka="Pás obcí pod jižním svahem Chřibů dělí okresní a krajská hranice: Osvětimany, Medlovice, Hostějov, Újezdec, "
               "Stříbrnice, Vážany, Ořechov a Buchlovsko jsou v okrese Uherské Hradiště, Domanín, Syrovín, Těmice, Žeravice "
               "a Ježov v okrese Hodonín.",
        varianty=[
            ("A", "Hranice po okresech (původní pracovní stav, kromě Újezdce)",
             ["NÚLK (2002) jmenuje obce uherskohradišťské části výslovně mezi 48 obcemi Uherskohradišťska.",
              "Klvaňa (1899) popisuje domanínsko-osvětimanský kroj jako podobný hradišťskému; Bartoš (1886) dává Domanín, "
              "Syrovín, Osvětimany a Buchlovice do jedné třídy s Velehradem a Polešovicemi.",
              "Domanín, Syrovín, Těmice a Žeravice jsou správně i svazkově na kyjovské straně.",
              "M. Náplavová (sborník Slovácko 1968–69): ženský osvětimanský kroj je třeba řadit ke kroji buchlovskému; "
              "Osvětimany patřily k buchlovskému panství.",
              "L. Tarcalová (sborník Slovácko 2019): chasa z Medlovic, Buchlovic, Ořechova a Polešovic chodí v kroji v průvodu "
              "Slováckých slavností vína v Uherském Hradišti; Osvětimany jsou v jejím přehledu obcí Uherskohradišťska u masopustu."],
             []),
            ("C", "Celé Podchřibí ke Kyjovsku",
             ["Klvaňa (1918) typ přeřadil mezi „podhorácké“ kroje vedle severokyjovského; Šimša má „Chřibské Podhorácko“ "
              "v přednášce o Kyjovsku.",
              "Plockova mapa kreslí Osvětimany, Medlovice, Hostějov, Újezdec a Ořechov v barvě Kyjovska.",
              "R. Jeřábek (2000): obcím Kyjovska na jižních svazích Chřibů se v 19. století říkalo Podhoráci; oblast je "
              "plynulým přechodem k jižní Hané a k Hanáckému Slovácku.",
              "F. Babík a F. Viktorín (1936) vedou Osvětimany, Medlovice, Hostějov, Újezdec a Syrovín mezi skupinami kroje "
              "na Kyjovsku; podle M. Náplavové (1968–69) se v Osvětimanech po zániku původního kroje nosí při slavnostech "
              "kroj kyjovský."],
             ["Proti stojí výčet NÚLK a dnešní praxe (obce vystupují v Uherském Hradišti)."]),
            ("D", "Bzenecko zvlášť (Bzenec, Domanín, Syrovín, Těmice, Žeravice, Moravský Písek)",
             ["NÚLK (2000) vede Bzenecko-Moravskopísecko jako sousední oblast, ne jako Kyjovsko; Jelínková řadí Těmice "
              "k Veselsku.",
              "Dnešní Mikroregion Bzenecko má přesně tyto obce."],
             ["Je to okrsek, ne region; hodí se spíš odstín."]),
        ],
        mapy=["**Plocek 2002:** Osvětimany, Medlovice, Hostějov, Újezdec a Ořechov v barvě Kyjovska; Vážany, "
              "Stříbrnice a Polešovice v barvě Uherskohradišťska. Stupava a Staré Hutě už padají do barvy Hané (hrubá kresba "
              "v lesích Chřibů), Buchlovice na okraj.",
              "**Malach–Válka, Jeřábek, atlas JMK:** Dolňácko uvnitř nedělí."],
        navrh="Varianta A a jedna oprava: **Újezdec u Osvětiman** přeřadit k Uherskohradišťsku (v původním stavu byl omylem ostrůvkem "
              "Kyjovska; všichni sousedé v okrese jsou u Uherskohradišťska a výčet NÚLK ho jen vynechal). Osvětimansko je "
              "sporné doopravdy, takže by mu slušel odstín „osvětimansko-domanínský“; Bzenecko může dostat odstín v rámci Kyjovska.",
        jistota="střední",
        zmena="A) Újezdec u Osvětiman k Uherskohradišťsku (1 katastr); C) 7 katastrů ke Kyjovsku."),
    dict(
        kod="07_zapad_podluzi", cislo="7", nazev="Západ Podluží: Valtice, Lednice, Hlohovec, Poštorná, Charvátská Nová Ves",
        podklady=("podklady_C.md", "bod 2"),
        otazka="Valticko patřilo do roku 1920 k Dolním Rakousům. Tři obce byly charvátské a splynuly s Podlužím, Valtice "
               "a Lednice byly převážně německé a po roce 1945 dosídlené.",
        varianty=[
            ("A", "Celé k Podluží včetně Valtic a Lednice (původní pracovní stav)",
             ["Atlas JMK, Jaborníkova syntéza map, Jelínková („až k Lednici a Valticím“); dnes se ve Valticích hoduje "
              "v podlužáckém kroji.",
              "Plockova mapa kreslí Valtice, Lednici i Hlohovec v barvě Podluží."],
             ["U Valtic jde o tradici přenesenou po roce 1989 (folklor od roku 1999), ne o národopisné vymezení."]),
            ("B", "Jen někdejší charvátské obce se Starou Břeclaví",
             ["NÚLK (2001) jmenuje k jižnímu Podluží jen Hlohovec, Poštornou, Charvátskou Novou Ves a Starou Břeclav; "
              "Valtice a Lednici vynechává.",
              "R. Jeřábek (2000): Podluží leží mezi Břeclaví a Hodonínem a přičítají se k němu bývalé charvátské obce "
              "Poštorná, Charvátská Nová Ves a Hlohovec; celkem 18 obcí. Valtice ani Lednici nejmenuje.",
              "Tradice je tu nepřetržitá od roku 1811 dodnes a obyvatelstvo se roku 1945 neměnilo.",
              "Klvaňa (1899): „týž kroj nosí dosud dolnorakouské osady blízké (české) Hlohovec, Charvatská Nová Ves, Poštorná“."],
             []),
            ("C", "Lednice ano, Valtice ne",
             ["Lednice má doloženou starou slováckou vrstvu: Zeman (1811), Dudík (1873), Klvaňa (1899) ji má v seznamu "
              "podlužáckého kroje s poznámkou „skorém úplně poněmčilé“.",
              "Valtice žádnou takovou vrstvu nemají.",
              "Zigáčková (diplomová práce MU): Lednice se do poloviny 19. století řadila k Podluží; Valtice, Bulhary a Mikulov "
              "patří k obcím, které se k Podluží hlásí, ač do něj historicky nespadají."],
             ["Roku 1910 žilo v Lednici jen 99 Čechů; mapy Jeřábka i Malacha a Války ji nechávají mimo.",
              "A. Káňová (web Lednický kroj): po roce 1945 lednický kroj „bez pravidel“ přebírá součásti z celého Podluží "
              "i ze sousedních regionů; původní kroj se v obci teprve obnovuje."]),
            ("D", "Vlastní značka „moravští Charváti“",
             ["Jeřábkova mapa i mapa Malach–Válka tu Charváty vyznačují; Atlas krajiny ČR (2009) píše „Moravští Charváti“ "
              "kurzívou jako region vymezený jen vlastivědným výzkumem."],
             ["Charváti u Břeclavi splynuli s Podlužím už v 18.–19. století; skutečně charvátské obce ležely u Mikulova."]),
        ],
        mapy=["**Plocek 2002:** Valtice, Lednice, Hlohovec, Poštorná a Charvátská Nová Ves v barvě Podluží; "
              "Úvaly, Nejdek, Bulhary a Přítluky bíle.",
              "**Malach–Válka 2015:** Valticko a Lednice jsou „bývalá německá oblast“ se vzorem Charvátů; Podluží začíná "
              "u Poštorné a Břeclavi.",
              "**Atlas JMK 2017:** šrafa Podluží sahá přes Poštornou a Charvátskou Novou Ves k Valticím a k Lednici; Hlohovec "
              "zčásti; Úvaly, Sedlec, Bulhary, Nejdek a Přítluky mimo.",
              "**Jeřábek:** Valtice, Lednice a Hlohovec mimo vybarvení, s nápisem Charváti."],
        navrh="Hlohovec, Poštorná, Charvátská Nová Ves a Břeclav plně v Podluží (shodnou se všichni). **Lednice** v Podluží "
              "se šrafou (stará vrstva je doložená, ale přerušená). **Valtice** šrafou „nově po roce 1945“, nebo mimo – záleží, "
              "zda má plakát ukazovat národopisné vymezení, nebo dnešní praxi. Místo vlastní barvy malý popisek „moravští "
              "Charváti“ u Hlohovce a Poštorné. Úvaly, Nejdek, Bulhary a Přítluky posuzovat stejně jako Valtice.",
        jistota="vysoká pro tři charvátské obce, střední pro Lednici, nízká pro Valtice",
        zmena="Valtice případně ven (1 katastr); jinak šrafy."),
    dict(
        kod="08_hodonin_mutensko", cislo="8", nazev="Hodonín, Bzenec, Koryčany a přechod Kyjovsko / Podluží",
        podklady=("podklady_D.md", "body 2 a 3"),
        otazka="Města bez vlastního krojového typu (Hodonín, Bzenec, Koryčany) a mutěnsko-hovoranský okrsek (Mutěnice, "
               "Hovorany, Čejč, Terezín, Karlín, Šardice) mezi Kyjovskem, Podlužím a Hanáckým Slováckem.",
        varianty=[
            ("Hodonín", "u Podluží (původní pracovní stav), u Kyjovska, nebo vlastní „Hodonínsko“",
             ["Pro Podluží: Klvaňa nazval podlužácký kroj „břeclavsko-hodonský“; Jelínková začíná Podluží u Hodonína; "
              "Plockova mapa i atlas JMK kreslí Hodonín do Podluží."],
             ["Ani Klvaňa (1899), ani NÚLK (2001) Hodonín mezi obcemi podlužáckého kroje nejmenují; NÚLK mluví o „Hodonínsku“ "
              "a „hodonínském Dolňácku“. Sousedé na sever (Rohatec, Dubňany, Ratíškovice) podlužáčtí nejsou."]),
            ("Koryčany", "Koryčany, Blišice, Lískovec, Jestřabice u Kyjovska (původní pracovní stav), nebo mimo",
             ["Uvnitř: Klvaňa (1918) a Boháč (1922) je jmenují jako krajní obce Moravského Slovenska; Bartoš dokládá "
              "slovenský kroj a kyjovské nářečí; do roku 1960 okres Kyjov; mapa Malach–Válka je má ve Slovácku."],
             ["Mimo: Klvaňa (1899) do hranice zahrnul jen Jestřabice; NÚLK (2000) má sever od Kyjovska jako „jižní Hanou“; "
              "seznam z roku 2004 je neuvádí; Plockova mapa je kreslí do Hané."]),
            ("Mutěnsko", "Mutěnsko-Hovoransko u Kyjovska (původní pracovní stav), u Podluží, nebo jako přechod",
             ["Ke Kyjovsku: mužský kroj je podle Klvani blízký dubňansko-milotskému; Hovorany, Čejč, Karlín a Šardice jsou "
              "svazkově na Kyjovsku."],
             ["K Podluží nebo jako přechod: Klvaňa (1918) ho dal do skupiny s podlužáckým krojem, ženský kroj se už 1899 "
              "klonil k Podluží; NÚLK vede Mutěnsko-Hovoransko mimo národopisné Kyjovsko.",
              "R. Jeřábek (2000) popisuje šíření podlužáckého kroje do obcí na severní hranici Podluží, hlavně na Kyjovsku.",
              "Zigáčková (diplomová práce MU): v Mutěnicích se od meziválečného období nosí severopodlužácký kroj, dnes ve "
              "všech generacích; v Čejči, Hovoranech, Karlíně a Šardicích nosí svobodní podlužácké červenice, dívky variantu "
              "kyjovského kroje.",
              "Mutěnice samy píší o folklorních tradicích „umocněných podlužáckými kroji“ (text obce na portálu Kudy z nudy)."]),
        ],
        mapy=["**Plocek 2002:** Hodonín na okraji barvy Podluží; Mutěnice, Hovorany, Šardice, Dubňany "
              "a Ratíškovice v Kyjovsku; **Čejč, Terezín a Karlín v barvě Hanáckého Slovácka**; Koryčansko v barvě Hané; "
              "Rohatec na rozhraní Kyjovska a Strážnicka.",
              "**Atlas JMK 2017:** Hodonín v šrafě Podluží; Mutěnice, Šardice a Dubňany v Dolňácku; Čejč, Terezín a Karlín "
              "v Hanáckém Slovácku; Koryčany mimo.",
              "**Malach–Válka 2015:** vzor Podluží začíná až jižně od Hodonína; Terezín a Karlín ve vzoru Hanáckého Slovácka; "
              "Koryčany uvnitř Slovácka."],
        navrh="**Hodonín** nechat u Podluží (obě mapy, které Slovácko dělí), v textu přiznat pojem Hodonínsko. **Bzenec** "
              "u Kyjovska, s odstínem Bzenecka. **Koryčansko** šrafou jako zaniklý okraj; kdo se drží Plockovy mapy, vypustí ho. "
              "**Hovorany a Šardice** u Kyjovska s vlastním odstínem; **Mutěnice** navíc šrafou Podluží (kroj je tam dnes "
              "podlužácký). U **Čejče, Terezína "
              "a Karlína** stojí kroj (Klvaňa: mutěnsko-hovoranský) proti třem mapám, které je kladou k Hanáckému Slovácku – "
              "šrafa, nebo přesun. **Rohatec** u Strážnicka (Klvaňa, Krist, Tarcalová, mapa 2004).",
        jistota="střední; u Koryčanska a u Čejče nízká",
        zmena="Koryčansko ven: −4 katastry; Čejč, Terezín, Karlín k Hanáckému Slovácku: 3 katastry."),
    dict(
        kod="09a_zapadni_okraj", cislo="9a", nazev="Západní a severozápadní okraj: Hustopečsko, Kloboucko, Ždánicko",
        podklady=("podklady_C.md", "bod 3"),
        otazka="Kde končí Hanácké Slovácko: u obcí se slováckým nářečím, u hranice kroje, nebo až u obcí dosídlených po roce "
               "1945, které se k němu přihlásily?",
        varianty=[
            ("úzká", "Jen obce slováckého nářečí (Klvaňa 1899, Boháč 1922)",
             ["Klvaňa, Vlastivěda moravská (1909) i Boháč se shodnou: na Kloboucku jsou slovácké jen Brumovice, Krumvíř "
              "a Morkůvky; od Klobouk po Ždánice se mluví hanácky.",
              "Klvaňa (1899) vede hranici Podivín – Rakvice – Němčičky – Brumovice – Morkůvky – Krumvíř – Stavěšice – "
              "Strážovice – Sobůlky."],
             ["Vypadlo by celé Kloboucko a Ždánicko, které k Hanáckému Slovácku řadí všechny novější prameny."]),
            ("široká", "Celé Kloboucko a Ždánicko (Jeřábek, NÚLK; původní pracovní stav)",
             ["Jeřábek (1996), NÚLK (2001), Seifertová (2009) a všechny tři novější mapy.",
              "Jeřábek (2000): severozápadní hranice proti Brněnsku je nezřetelná; počítá s Boleradicemi, Diváky, Borkovany "
              "a s obcemi na jižních svazích Ždánického lesa (Dambořice, Uhřice, Žarošice, Archlebov, Ždánice).",
              "Jednotí kroj a zvyk, ne nářečí: zavádka žije i v obcích hanáckého nářečí (Klobouky, Boleradice, Archlebov, "
              "Dražůvky, Lovčice). Už Klvaňa (1899) píše, že obce na Kloboucku a Ždánsku nosí týž kroj.",
              "Chasa ze Ždánic se představuje jako „soubor zpracovávající písně a tance z Hanáckého Slovácka“ a vystupuje "
              "na jeho přehlídce (program festivalu Kraj beze stínu 2023)."],
             ["Jelínková (1984, s. 7) vede západní hranici přes Žarošice, Uhřice, Dambořice, Borkovany, Těšany, Šitbořice "
              "a Křepice. Otnice, Bošovice a Lovčičky v tom výčtu nejsou (v Lovčičkách zná jen „skládku“, zbytek zavádky); "
              "do návrhu se dostaly přes seznam na Wikipedii a oporu mají jen v mapě Malach–Válka a v seznamu Moravského "
              "zemského muzea (2024)."]),
            ("nejširší", "I obce dosídlené po roce 1945 (Hustopeče, Popice, Starovice, Kurdějov, Přítluky, Zaječí)",
             ["Hustopeče a Popice dnes patří mezi obce se zavádkou; NÚLK i MZM mluví o příklonu k Hanáckému Slovácku."],
             ["Do roku 1945 německé obce, tradice je přejatá; pro Kurdějov a Starovice se doklad o dnešním folkloru nenašel.",
              "Jeřábek (2000): na Valticku, Mikulovsku a jihu Hustopečska neměl český živel do poloviny 20. století podmínky "
              "pro vlastní kulturu.",
              "Dnešní kroj v dosídlené obci o příslušnosti nevypovídá: v Klentnici si dosídlenci „zvolili kyjovský kroj“ "
              "(web obce) a mikulovské soubory Pálava a Palavánek zpracovávají tradice všech krajů, odkud dosídlenci přišli.",
              "Původní stav byl nedůsledný: Popice, Starovice a Kurdějov v něm byly, Přítluky a Zaječí ne."]),
        ],
        mapy=["**Plocek 2002:** barva Hanáckého Slovácka sahá po Hustopeče, Kurdějov, Nikolčice, Křepice, "
              "Šitbořice a Klobouky; Otnice, Bošovice a Lovčičky jsou už Brněnsko; Starovice a Popice bíle; město Ždánice "
              "na hranici s Hanou.",
              "**Malach–Válka 2015:** Hustopeče, Starovice a Popice jsou „bývalá německá oblast“; Otnice Brněnsko; jinak vzor "
              "Hanáckého Slovácka.",
              "**Atlas JMK 2017:** šrafa sahá po Hustopeče, Kurdějov, Nikolčice, Křepice a Šitbořice, u Těšan a Moutnic se "
              "překrývá s Brněnskem; Popice, Strachotín a Uherčice mimo.",
              "**Jeřábek:** 14 ze 49 katastrů návrhu leží mimo vybarvení (Hustopeče, Starovice, Kurdějov, Šakvice, Popice, "
              "Ždánice, Bošovice, Otnice, Lovčičky a další)."],
        navrh="Držet širokou hranici (původní pracovní stav). Vypustit **Otnice** (tři mapy ze čtyř je mají mimo) a nejspíš i Lovčičky "
              "a Bošovice (Jelínkové výčet na s. 7 knihy Zavádka a skočná je neuvádí). Obce dosídlené po roce 1945 posuzovat jednotně: ty, kde se dnes folklor doloženě pěstuje "
              "(Hustopeče, Popice, případně Přítluky a Zaječí), šrafou „nově po roce 1945“; Starovice a Kurdějov bez dokladu "
              "vypustit. Mikulovsko a Pálavu nechat mimo barvy podregionů.",
        jistota="střední",
        zmena="−1 až −5 katastrů na severozápadě; šrafa u dosídlených obcí."),
    dict(
        kod="09b_severni_okraj", cislo="9b", nazev="Severní okraj: Napajedelsko",
        podklady=("podklady_D.md", "bod 4"),
        otazka="Patří Napajedla, Halenkovice, Žlutava, Spytihněv, Komárov a Šarovy ještě ke Slovácku?",
        varianty=[
            ("uvnitř", "Napajedla, Halenkovice, Spytihněv, Komárov, Šarovy, Košíky uvnitř (původní pracovní stav)",
             ["Shodují se všechny prameny z let 1886–2004: nářečí, kroj, hranice Klvaňova i Boháčova, výčet NÚLK, seznam "
              "z nominace verbuňku, hody s právem. Žádný pramen je neklade k Hané."],
             ["Plockova mapa kreslí Halenkovice a Žlutavu už v barvě Hané, je to ale hrubá kresba okraje."]),
            ("drobnosti", "Žlutava, Pohořelice, Oldřichovice, Otrokovice",
             ["Žlutava je uvnitř podle Bartoše, Klvani (částečně), Boháče a Jelínkové; ve výčtu NÚLK a v seznamu 2004 chybí, "
              "nejspíš opomenutím.",
              "Pohořelice (původně uvnitř) a Oldřichovice (původně mimo) nejmenuje žádný pramen; leží mezi Napajedly a Komárovem a jsou "
              "na tom stejně.",
              "Otrokovice, Kvasice a Tlumačov zůstávají mimo (Boháč, NÚLK, Malach–Válka)."],
             []),
        ],
        mapy=["**Plocek 2002:** Napajedla, Spytihněv, Komárov a Topolná v barvě Uherskohradišťska; Halenkovice "
              "a Žlutava v barvě Hané; Pohořelice a Oldřichovice bíle.",
              "**Malach–Válka 2015:** vše včetně Oldřichovic ve Slovácku; Otrokovice už Haná."],
        navrh="Tohle místo sporné není. Nechat, jak je, a kvůli souvislosti doplnit **Oldřichovice** (nebo vypustit i Pohořelice).",
        jistota="vysoká",
        zmena="+1 katastr (Oldřichovice)."),
]

OSTATNI = [
    ("10", "Jak podrobně dělit Dolňácko", ("podklady_A.md", "bod 2"),
     "Přehledové práce i Plockova mapa znají čtyři velké oblasti (Uherskohradišťsko, Uherskobrodsko, Strážnicko, Kyjovsko). "
     "Odborníci na kroj a tanec ze Slováckého muzea a NÚLK pracují i s Veselskem, Ostrožskem, severním a jižním Kyjovskem, "
     "Vracovem a Mutěnsko-Hovoranskem. Jediné členění se seznamem obcí pro celé Slovácko je Klvaňových 28 krojových okrsků "
     "(1899, přeskupeno 1918); Slovácké muzeum ho používá dodnes. Okrsek „Hlucko“ se nenašel v žádném prameni. "
     "R. Jeřábek (2000) připomíná, že název Dolňácko je umělý a vžil se až mezi válkami; mluví o uherskohradišťském, "
     "strážnickém a „popřípadě i kyjovském“ Dolňácku, kdežto Uherskobrodsko se dřív počítalo k Záhoří.",
     "Čtyři velké oblasti barvou a okrsky odstínem nebo popiskem (jako v konceptu B). Odstín umožní ukázat Veselsko, "
     "Ostrožsko, Bzenecko, Osvětimansko, Buchlovsko, Kunovsko, Vracov, severní a jižní Kyjovsko, Mutěnsko-Hovoransko "
     "a Bojkovsko, aniž by se muselo rozhodovat, ke které velké oblasti každý okrsek „doopravdy“ patří. Klvaňovy okrsky "
     "z roku 1899 jsou teď v matici pramenů jako sloupec `Klvana1899_kroje`."),
    ("11", "Neztotožněné historické názvy", None,
     "Všechna čtyři zbývající jména jsou určena. **Březovice** = Vřesovice u Kyjova (starší jméno obce; Vřesovice "
     "v Niederlově seznamu jinak chybějí). **Cerony** = osada založená roku 1786, od roku 1919 část Babic (Klvaňa 1899: "
     "„v Babicích, Ceronech a Huštěnovicích“). **Keprník** = nejspíš Lopeník (chyba přepisu: v abecední řadě stojí mezi "
     "Lhotkou a Ludkovicemi a Lopeník v seznamu jinak chybí). **Mladotice** = osada u Slavičína (Klvaňa 1899, Peřinka 1905).",
     "Opraveno v `seznamy_obci/zdrojove_seznamy_obci.csv`; u Keprníku je to můj úsudek, ne doklad."),
    ("12", "Obce doplněné automaticky", None,
     "Katastry, které žádný pramen nezařazoval, byly doplněny podle sousedů. Nové prameny část z nich pokryly – viz tabulka.",
     "Vypustit Březnici u Zlína (bod 5) a rozhodnout Starovice, Kurdějov a Nikolčice spolu s bodem 9a. Ostatní mohou zůstat."),
]

# co je zapracováno v mapě (seznamy_obci/navrh_regionu_rucni_opravy.csv)
HOTOVO = {
    "1": "Plochy beze změny; Veselsko a Ostrožsko mají popisek okrsku (v konceptu B i vlastní odstín). Moravský Písek je "
         "přeřazen ke Kyjovsku (Bzenecko).",
    "2": "Strání a Březová jsou podle Plockovy mapy (Folklorní mapa Moravy, Gnosis Brno 2002) přeřazeny "
         "k Uherskobrodsku a mají šrafu přechodného pásma ke Kopanicím; Lopeník je u Kopanic.",
    "3": "Moravský Žižkov, Nový Poddvorov a Podivín jsou v Podluží bez šrafy; Velké Bílovice, Čejkovice a Rakvice "
         "v Hanáckém Slovácku.",
    "4": "Slavičínsko (Slavičín, Divnice, Hrádek, Nevšová, Lipová, Rudimov, Rokytnice a Šanov) je vypuštěno, stejně jako "
         "Vlachovice, Vrbětice, Vlachova Lhota, Křekov, Haluzice, Bohuslavice nad Vláří a Loučka. Petrůvka (kroj "
         "luhačovsko-pozlovský) zůstává v Luhačovském Zálesí. Bojkovsko je u Uherskobrodska s popiskem okrsku.",
    "5": "Březnice u Zlína je vypuštěna, Bohuslavice u Zlína zůstaly. Legendy konceptů označují Luhačovské Zálesí "
         "jako přechodnou oblast (mezi Slováckem, Valašskem a Hanou); kresba plochy je stejná jako u ostatních podregionů.",
    "6": "Osvětimany, Medlovice, Hostějov a Újezdec u Osvětiman jsou přeřazeny ke Kyjovsku s popiskem Osvětimansko; "
         "Ořechov, Stříbrnice, Vážany a Buchlovsko zůstávají u Uherskohradišťska. Bzenecko má popisek okrsku.",
    "7": "Lednice a Valtice mají šrafu „po roce 1945“; stejně jsou zařazeny Nejdek, Úvaly a Bulhary. Hlohovec, "
         "Charvátská Nová Ves a Poštorná mají ve všech konceptech popisek „moravští Charváti“.",
    "8": "Koryčany, Blišice, Lískovec a Jestřabice jsou vypuštěny. Mutěnice mají šrafu (přechod k Podluží); Čejč, Terezín "
         "a Karlín jsou u Kyjovska bez šrafy. Hodonín, Bzenec a Rohatec jsou beze změny.",
    "9a": "Otnice, Lovčičky, Bošovice a Starovice jsou vypuštěny. Hustopeče, Popice a Přítluky mají šrafu „po roce 1945“. "
          "Kurdějov má tutéž šrafu; leží uvnitř území a doklad o dnešním folkloru pro něj chybí. Zaječí zůstalo mimo.",
    "9b": "Oldřichovice jsou doplněny k Uherskohradišťsku.",
    "10": "Koncept B rozlišuje krojové okrsky odstínem; koncepty B, E, G a I mají navíc popisky okrsků (Veselsko, Ostrožsko, "
          "Bzenecko, Osvětimansko, Buchlovsko, Mutěnsko-Hovoransko, Bojkovsko, Kloboucko, Ždánicko).",
    "11": "Opraveno v seznamu pramenů.",
    "12": "Březnice u Zlína, Divnice a Starovice jsou vypuštěny, Kurdějov má šrafu; ostatní automaticky doplněné katastry zůstaly.",
}

# stav bodů: rozhodnuto (autor mapy), vyřešeno (jednoznačné podle pramenů), jinak otevřené
STAV = {
    "1": ("rozhodnuto", "Rozhodnuto 11. 12. 2026: zůstává, jak je v mapě zapracováno (Veselsko u Strážnicka, Ostrožsko "
          "u Uherskohradišťska, obě s popiskem okrsku; Moravský Písek u Kyjovska)."),
    "2": ("rozhodnuto", "Rozhodnuto 11. 12. 2026 podle Folklorní mapy Moravy J. Plocka (Gnosis Brno 2002): Strání "
          "a Březová jsou zakresleny u Uherskobrodska, jako na této mapě. Protože je Klvaňovo třídění z roku 1899, nářečí "
          "i tanec řadí spíš ke Kopanicím, mají v mapě šrafu přechodného pásma. Uzavřeno 13. 12. 2026."),
    "3": ("rozhodnuto", "Rozhodnuto 13. 12. 2026 podle dnešní praxe: Moravský Žižkov, Nový Poddvorov a Podivín jsou "
          "v Podluží bez šrafy (dnešní podlužácký kroj, členství v Regionu Podluží). Velké Bílovice, Čejkovice a Rakvice "
          "zůstávají v Hanáckém Slovácku. Doklady pro Hanácké Slovácko zůstávají popsané níže."),
    "4": ("rozhodnuto", "Rozhodnuto 13. 12. 2026: celé Slavičínsko je mimo Slovácko (Václavík 1930 je ze Zálesí vyjímá, "
          "Jeřábková 1968–69 řadí slavičínský kroj k valašskému typu, mapa Malach–Válka je kreslí do Valašska), stejně "
          "jako Vlachovsko a Povláří s Loučkou. Bojkovsko zůstává u Uherskobrodska s popiskem okrsku."),
    "5": ("rozhodnuto", "Rozhodnuto 13. 12. 2026: Luhačovské Zálesí zůstává devátým podregionem, v legendě označeným "
          "jako přechodná oblast mezi Slováckem, Valašskem a Hanou; kreslí se stejně jako ostatní. Bohuslavice u Zlína "
          "zůstávají, Březnice u Zlína je mimo."),
    "6": ("rozhodnuto", "Rozhodnuto 13. 12. 2026: Osvětimansko (Osvětimany, Medlovice, Hostějov, Újezdec) patří ke Kyjovsku "
          "podle Klvani (1918, podhorácké kroje), Babíka a Viktorína (1936) a Jeřábka (2000, Podhoráci). Ostatní obce "
          "Podchřibí zůstávají po okresech."),
    "7": ("rozhodnuto", "Rozhodnuto 13. 12. 2026: Hlohovec, Charvátská Nová Ves a Poštorná patří plně k Podluží; Lednice, "
          "Valtice, Nejdek, Úvaly a Bulhary jsou v Podluží se šrafou „po roce 1945“, takže mapa ukazuje i dnešní praxi."),
    "8": ("rozhodnuto", "Rozhodnuto 13. 12. 2026: Koryčansko je mimo Slovácko (Klvaňa 1899, NÚLK 2000, seznam z roku 2004). "
          "Čejč, Terezín a Karlín jsou podle kroje u Kyjovska bez šrafy, Mutěnice u Kyjovska se šrafou Podluží. Hodonín "
          "zůstává v Podluží, Bzenec u Kyjovska."),
    "9a": ("rozhodnuto", "Rozhodnuto 13. 12. 2026: široká hranice bez Otnic, Lovčiček, Bošovic a Starovic; Hustopeče, "
           "Popice, Přítluky a Kurdějov se šrafou „po roce 1945“."),
    "9b": ("vyřešeno", "Vyřešeno pro vysokou jistotu: severní okraj zůstává, jak je, Oldřichovice jsou doplněné."),
    "10": ("rozhodnuto", "Rozhodnuto 13. 12. 2026: čtyři velké oblasti barvou, krojové okrsky odstínem a popiskem."),
    "11": ("vyřešeno", "Vyřešeno opravou v seznamu pramenů."),
    "12": ("rozhodnuto", "Rozhodnuto 13. 12. 2026: ostatní automaticky doplněné katastry zůstávají."),
}

# rozhodnutí stručně, pro rozhodovací list
ROZHODNUTI = {
    "1": "Plochy beze změny, Veselsko a Ostrožsko s popiskem; Moravský Písek ke Kyjovsku.",
    "2": "Strání a Březová u Uherskobrodska se šrafou ke Kopanicím.",
    "3": "Moravský Žižkov, Nový Poddvorov a Podivín v Podluží bez šrafy; Velké Bílovice, Čejkovice a Rakvice v Hanáckém Slovácku.",
    "4": "Bojkovsko u Uherskobrodska s popiskem; Slavičínsko, Vlachovsko a Povláří mimo Slovácko.",
    "5": "Devátý podregion, v legendě přechodná oblast; bez Březnice u Zlína.",
    "6": "Osvětimansko ke Kyjovsku, ostatní po okresech.",
    "7": "Charvátské obce plně v Podluží; Lednice, Valtice, Nejdek, Úvaly a Bulhary šrafou „po roce 1945“.",
    "8": "Koryčansko mimo; Čejč, Terezín a Karlín u Kyjovska bez šrafy; Mutěnice šrafou Podluží; Hodonín v Podluží.",
    "9a": "Široká hranice bez Otnic, Lovčiček, Bošovic a Starovic; dosídlené obce šrafou „po roce 1945“.",
    "9b": "Beze změny, doplněny Oldřichovice.",
    "10": "Čtyři oblasti barvou, okrsky odstínem a popiskem.",
    "11": "Vřesovice, Babice, Lopeník, Slavičín.",
    "12": "Ostatní automaticky doplněné katastry zůstávají.",
}


def stav(c):
    return STAV.get(c, ("otevřené", ""))


def rozhodnuti(c):
    """Stav bodu a stručné rozhodnutí do rozhodovacího listu."""
    s = stav(c)[0]
    return f"{s}: {ROZHODNUTI[c]}" if c in ROZHODNUTI else s


# sporný katastr → bod, který o něm rozhoduje (popis a doklady zůstávají v seznamech, jen s označením stavu)
BOD_KU = {"707856": "3", "778672": "3", "619001": "3", "699250": "3", "723835": "3", "617270": "8", "736333": "9a",
          "606570": "5", "724882": "9b"}
BOD_PODLE_TEXTU = [("Veselsko:", "1"), ("Ostrožsko:", "1"), ("Bzenecko:", "1"), ("Kopanic", "2"),
                   ("přechod Zálesí / Valašsko", "4"), ("Podchřibí", "6"), ("Osvětimansko", "6"),
                   ("tradice přenesená po roce 1945", "7"), ("přechod Kyjovsko / Podluží", "8"),
                   ("má nejblíže ke Strážnicku", "8"), ("Boháč 1922: mimo", "9a"), ("hlásí nově", "9a"),
                   ("dosídlená", "9a"), ("bez pramene", "9b"), ("automaticky doplněno", "12")]


def bod_ku(kod, sporne):
    """Číslo bodu, který o sporném katastru rozhoduje, jinak prázdný řetězec."""
    if kod in BOD_KU:
        return BOD_KU[kod]
    return next((b for vzor, b in BOD_PODLE_TEXTU if vzor in sporne), "")


def bod_vyreseneho_ku(kod, sporne):
    """Číslo bodu, kterým je sporný katastr rozhodnut nebo vyřešen, jinak prázdný řetězec."""
    b = bod_ku(kod, sporne)
    return b if stav(b)[0] in ("rozhodnuto", "vyřešeno") else ""


TRIDA_STAVU = {"rozhodnuto": "ok", "vyřešeno": "ok", "otevřené": "otevrene"}


OPRAVY = [
    "**Rozhodnutí jsou zapsaná** jako ruční opravy v `seznamy_obci/navrh_regionu_rucni_opravy.csv`; každý řádek jde "
    "změnit nebo smazat a mapy překreslit.",
    "**Kurdějov** je v Hanáckém Slovácku se šrafou „po roce 1945“, i když doklad o dnešním folkloru chybí; leží uvnitř území.",
    "**Podivín** má v datech krojový typ „hanáckoslovácký jižní“ (Klvaňa), i když je kreslen u Podluží; v tabulce krojových "
    "typů proto Podluží uvádí dva typy. Totéž platí pro Nový Poddvorov.",
    "**Keprník = Lopeník** je úsudek z pořadí v seznamu, ne doklad.",
    "**Strany u Bartoše** v seznamu pramenů (s. 46 a 48) nesouhlasí se značkami v OCR, výčet je nejspíš na s. 51; ověřit ve skenu.",
]

CHYBI_KNIHOVNA = [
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
    "asi 2006; v MZK vedena jako mapa); J. Matuszková, Kroje na Podluží a Hodonínsku (2015); P. Hrbáčová a M. Vašulková, "
    "Lidový oděv na Kyjovsku (2021); katalog Zavádka na Hanáckém Slovácku (2024). Do Slováckého muzea by bylo nutné jen pro "
    "nedatovaný text R. Habartové Národopisné vymezení uherskohradišťského Dolňácka, který v katalogu MZK není.",
]

KRATCE = {
    "1": "Plochy jako dnes (Veselsko ke Strážnicku, Ostrožsko k Uherskohradišťsku), obě odlišit odstínem; Moravský Písek přeřadit.",
    "2": "Kopanice plnou barvou jen 4–5 obcí; Strání a Březová jako vlastní okrsek se šrafou.",
    "3": "Velké Bílovice, Čejkovice a Rakvice v Hanáckém Slovácku; Moravský Žižkov k Podluží; Nový Poddvorov a Podivín šrafou.",
    "4": "Bojkovsko u Uherskobrodska s odstínem, západní Slavičínsko šrafou, Vlachovsko vypustit.",
    "5": "Nechat jako devátý podregion, ale označit jako přechodnou oblast; vypustit Březnici u Zlína.",
    "6": "Hranice po okresech; Újezdec u Osvětiman opravit na Uherskohradišťsko; Osvětimansko a Bzenecko odstínem.",
    "7": "Tři charvátské obce a Břeclav plně; Lednice šrafou; Valtice šrafou „po roce 1945“, nebo mimo.",
    "8": "Hodonín u Podluží, Bzenec u Kyjovska, Koryčansko šrafou, Mutěnsko odstínem; Čejč, Terezín a Karlín rozhodnout.",
    "9a": "Široká hranice; vypustit Otnice; obce dosídlené po roce 1945 jednotně šrafou, nebo ven.",
    "9b": "Není sporné; doplnit Oldřichovice.",
    "10": "Čtyři velké oblasti barvou, okrsky odstínem nebo popiskem.",
    "11": "Vyřešeno: Vřesovice, Babice, Lopeník, Slavičín.",
    "12": "Vypustit Březnici u Zlína; Starovice, Kurdějov a Nikolčice rozhodnout s bodem 9a.",
}

SLOUPCE = [("NAZEV", "katastr"), ("region", "návrh"), ("Klvana1899_kroje", "Klvaňa 1899"), ("Niederle1923_kroje", "Klvaňa/Niederle 1918–23"),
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


def kody_na_webu(nav):
    """Katastry, u kterych prehled a web ukazuji cteni map: okna spornych bodu a automaticky doplnene."""
    kody = set(nav.loc[nav["sporne"].str.contains("automaticky"), "KOD"])
    for b in BODY:
        _, obce, okraj = SM.BODY[b["kod"]]
        kody |= SM.okno(obce, okraj)[1]
    return kody


def cteni_map(nav):
    """Cteni map jen pro katastry z kody_na_webu(). Plnou tabulku ma jen autor (cte skeny map);
    bez ni se pouzije zuzena z gitu. Chybejici katastry vypise."""
    kody = kody_na_webu(nav)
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
    nav = pd.read_csv(ROOT / "seznamy_obci/navrh_prirazeni_KU.csv", dtype=str).fillna("")
    mat = pd.read_csv(ROOT / "seznamy_obci/matice_KU_x_zdroje.csv", dtype=str).fillna("")
    cm = cteni_map(nav)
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
    uvod = (f"Podklady ke sporným bodům mapy národopisných regionů Slovácka, stav k {DATUM}. Ke každému bodu: otázka, varianty "
            "s nejsilnějšími důkazy pro a proti, co ukazují čtyři zdrojové mapy, návrh a co je z něj v mapě zapracováno "
            "(návrhy jsou od 11. 12. 2026 zapsané do dat, 13. 12. 2026 byly rozhodnuty všechny body; „původní pracovní stav“ znamená stav před 11. 12.). Podrobné "
            "tabulky pramenů se stranami a odkazy jsou v souborech `podklady_A.md` až `podklady_D.md`, jednotlivé důkazy po obcích "
            f"v `dukazy_po_obcich.md` ({len(duk)} řádků ze {duk['pramen'].nunique()} pramenů).")
    md += ["# Sporné body: přehled podkladů k rozhodnutí", "", uvod, ""]
    md += ["## Rozhodovací list", "", "| bod | otázka | návrh | jistota | rozhodnutí |", "|---|---|---|---|---|"]
    for b in BODY:
        md.append(f"| {b['cislo']} | {b['nazev']} | {KRATCE[b['cislo']]} | {b['jistota'].split(' –')[0]} | {rozhodnuti(b['cislo'])} |")
    for c, n, _, _, nv in OSTATNI:
        md.append(f"| {c} | {n} | {KRATCE[c]} | — | {rozhodnuti(c)} |")
    md.append("")

    ht.append(f"<h1>Sporné body: přehled podkladů k rozhodnutí</h1><p class='lead'>{md2html(uvod)}</p>"
              "<p class='pozn'>Výřezy zdrojových map jsou chráněná díla a slouží jen k vlastnímu studiu; tato stránka nepatří na web.</p>")
    ht.append("<h2 id='list'>Rozhodovací list</h2><table class='list'><tr><th>bod</th><th>otázka</th><th>návrh</th><th>jistota</th>"
              "<th>rozhodnutí</th></tr>")
    for b in BODY:
        ht.append(f"<tr><td><a href='#b{b['cislo']}'>{b['cislo']}</a></td><td>{html.escape(b['nazev'])}</td>"
                  f"<td>{html.escape(KRATCE[b['cislo']])}</td><td>{html.escape(b['jistota'].split(' –')[0])}</td>"
                  f"<td>{html.escape(rozhodnuti(b['cislo']))}</td></tr>")
    for c, n, _, _, nv in OSTATNI:
        ht.append(f"<tr><td><a href='#b{c}'>{c}</a></td><td>{html.escape(n)}</td><td>{html.escape(KRATCE[c])}</td><td>—</td>"
                  f"<td>{html.escape(rozhodnuti(c))}</td></tr>")
    ht.append("</table>")

    for b in BODY:
        _, obce, okraj = SM.BODY[b["kod"]]
        _, kody = SM.okno(obce, okraj)
        hl, radky = tabulka_ku(kody, data)
        soub, kot = b["podklady"]
        obr = sorted(p.name for p in (SB / "mapy").glob(b["kod"] + "_*.png"))
        md += [f"## {b['cislo']}. {b['nazev']}", "", stav_md(b["cislo"]), "", b["otazka"], ""]
        ht.append(f"<section id='b{b['cislo']}'><h2>{b['cislo']}. {html.escape(b['nazev'])}</h2>{stav_html(b['cislo'])}"
                  f"<p>{md2html(b['otazka'])}</p>")
        ht.append("<div class='varianty'>")
        for oz, popis, pro, proti in b["varianty"]:
            md += [f"**Varianta {oz}: {popis}**", ""] + [f"- pro: {x}" for x in pro] + [f"- proti: {x}" for x in proti] + [""]
            ht.append(f"<div class='var'><h3><span>{html.escape(oz)}</span> {html.escape(popis)}</h3>" +
                      ("<ul class='pro'>" + "".join(f"<li>{md2html(x)}</li>" for x in pro) + "</ul>" if pro else "") +
                      ("<ul class='proti'>" + "".join(f"<li>{md2html(x)}</li>" for x in proti) + "</ul>" if proti else "") + "</div>")
        ht.append("</div>")
        md += ["**Co ukazují mapy**", ""] + [f"- {x}" for x in b["mapy"]] + [""]
        ht.append("<h3>Co ukazují mapy</h3><ul>" + "".join(f"<li>{md2html(x)}</li>" for x in b["mapy"]) + "</ul>")
        ht.append("<div class='obr'>" + "".join(
            f"<a href='mapy/{o}'><img loading='lazy' src='mapy/{o}' alt=''><span>{html.escape(popis_obr(o))}</span></a>" for o in obr) + "</div>")
        md += ["Mapy: " + ", ".join(f"[{popis_obr(o)}](mapy/{o})" for o in obr), ""]
        md += [f"**Návrh:** {b['navrh']}", "", f"**V mapě zapracováno:** {HOTOVO[b['cislo']]}", "",
               f"**Jistota:** {b['jistota']}", "", f"**Co by která varianta změnila proti původnímu stavu:** {b['zmena']}", ""]
        ht.append(f"<div class='navrh'><p><strong>Návrh:</strong> {md2html(b['navrh'])}</p>"
                  f"<p><strong>V mapě zapracováno:</strong> {md2html(HOTOVO[b['cislo']])}</p>"
                  f"<p><strong>Jistota:</strong> {html.escape(b['jistota'])}</p>"
                  f"<p><strong>Co by která varianta změnila proti původnímu stavu:</strong> {html.escape(b['zmena'])}</p></div>")
        md += ["**Po katastrech** (strojové čtení map je orientační; číslo v závorce = podíl barvy, pokud je pod 0,6)", "",
               "| " + " | ".join(hl) + " |", "|" + "---|" * len(hl)] + ["| " + " | ".join(r) + " |" for r in radky] + [""]
        ht.append("<details><summary>Po katastrech: návrh, krojové typy, NÚLK a čtení map</summary><table class='ku'><tr>" +
                  "".join(f"<th>{html.escape(h)}</th>" for h in hl) + "</tr>" +
                  "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in radky) +
                  "</table><p class='pozn'>Strojové čtení map je orientační; číslo v závorce je podíl převažující barvy, pokud je pod 0,6 "
                  "(katastr leží na hranici barev). Mapa Malach–Válka a Jeřábkova mapa jsou generalizované.</p></details>")
        md += [f"Podrobné prameny: [{soub}]({soub}), {kot}.", ""]
        ht.append(f"<p class='pozn'>Podrobné prameny se stranami a odkazy: <a href='{soub}'>{soub}</a>, {html.escape(kot)}.</p></section>")

    for c, n, pod, text, nv in OSTATNI:
        md += [f"## {c}. {n}", "", stav_md(c), "", text, "", f"**Návrh:** {nv}", "", f"**V mapě zapracováno:** {HOTOVO[c]}", ""]
        ht.append(f"<section id='b{c}'><h2>{c}. {html.escape(n)}</h2>{stav_html(c)}<p>{md2html(text)}</p>"
                  f"<div class='navrh'><p><strong>Návrh:</strong> {md2html(nv)}</p>"
                  f"<p><strong>V mapě zapracováno:</strong> {md2html(HOTOVO[c])}</p></div>")
        if c == "12":
            auto = data[data["sporne"].str.contains("automaticky")]
            hl, radky = tabulka_ku(set(auto["KOD"]), data)
            md += ["| " + " | ".join(hl) + " |", "|" + "---|" * len(hl)] + ["| " + " | ".join(r) + " |" for r in radky] + [""]
            ht.append("<table class='ku'><tr>" + "".join(f"<th>{html.escape(h)}</th>" for h in hl) + "</tr>" +
                      "".join("<tr>" + "".join(f"<td>{html.escape(x)}</td>" for x in r) + "</tr>" for r in radky) + "</table>")
        if pod:
            md += [f"Podrobné prameny: [{pod[0]}]({pod[0]}), {pod[1]}.", ""]
            ht.append(f"<p class='pozn'>Podrobné prameny: <a href='{pod[0]}'>{pod[0]}</a>, {html.escape(pod[1])}.</p>")
        ht.append("</section>")

    md += ["## Co zbývá ověřit nebo doladit", ""] + [f"{i}. {x}" for i, x in enumerate(OPRAVY, 1)] + [""]
    ht.append("<section id='opravy'><h2>Co zbývá ověřit nebo doladit</h2><ol>" +
              "".join(f"<li>{md2html(x)}</li>" for x in OPRAVY) + "</ol></section>")
    dalsi = (SB / "dalsi_prameny.md").read_text(encoding="utf-8") if (SB / "dalsi_prameny.md").exists() else ""
    md += ["## Co ještě chybí a jak se k tomu dostat", ""] + \
          [f"- {x}" for x in CHYBI_KNIHOVNA] + [""]
    if dalsi:
        md += [dalsi, ""]
    ht.append("<section id='chybi'><h2>Co ještě chybí a jak se k tomu dostat</h2><ul>" +
              "".join(f"<li>{md2html(x)}</li>" for x in CHYBI_KNIHOVNA) + "</ul>" + md_blok(dalsi) + "</section>")
    md += ["## Soubory", "",
           "- `podklady_A.md` – Veselsko a Ostrožsko, dělení Dolňácka", "- `podklady_B.md` – Strání a Březová, Bojkovsko a Slavičínsko, Luhačovské Zálesí",
           "- `podklady_C.md` – Podluží a Hanácké Slovácko, západ Podluží, západní okraj",
           "- `podklady_D.md` – Podchřibí, města bez krojového typu, Kyjovsko / Podluží, severní okraj",
           "- `dukazy_vse.csv`, `dukazy_po_obcich.md` – všechny důkazy po obcích",
           "- `mapy/` – detail návrhu a překryvy čtyř zdrojových map pro každé sporné místo (jen pro vlastní studium)",
           "- `../seznamy_obci/cteni_map_KU.csv` – strojové čtení tří map u katastrů z tohoto přehledu (plné čtení jen u autora)",
           "- `../seznamy_obci/matice_KU_x_zdroje.csv` – matice katastrů a 12 pramenů (nově Klvaňa 1899 a nominace verbuňku 2004)",
           "- `../literatura/sporne_body/` – stažené prameny k jednotlivým bodům (`dalsi/` = další prameny); "
           "`../literatura/stare_tisky_volna_dila/Klvana_kroje/` – Klvaňa 1899",
           "- `../mapy_hranic/atlas_krajiny_CR/` – mapa Národopisné regiony z Atlasu krajiny ČR (2009)", ""]
    (SB / "PREHLED.md").write_text("\n".join(md), encoding="utf-8")
    (SB / "index.html").write_text(HLAVA + "\n".join(ht) + "</main></body></html>", encoding="utf-8")
    print("zapsáno:", SB / "PREHLED.md", len(md), "řádků;", SB / "index.html")


def stav_md(c):
    s, t = stav(c)
    return f"**Stav: {s}.** {t}".strip()


def stav_html(c):
    s, t = stav(c)
    return f"<p class='stav {TRIDA_STAVU[s]}'><strong>Stav: {html.escape(s)}.</strong> {md2html(t)}</p>"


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
    for k, v in (("_0_navrh", "pracovní návrh"), ("_1_plocek", "Plocek 2002"), ("_2_malach_valka", "Malach–Válka 2015"),
                 ("_3_jmk", "atlas JMK 2017"), ("_4_jerabek", "Jeřábek")):
        if k in o:
            return v
    return o


HLAVA = """<!DOCTYPE html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Sporné body – podklady k rozhodnutí</title>
<style>
:root{--ink:#22201c;--muted:#6b665d;--line:#ddd6c8;--bg:#faf8f3;--card:#fff;--acc:#8a3b2e;--pro:#2f6b3a;--proti:#9a3324}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Open Sans","Noto Sans",system-ui,sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 22px 80px}
h1{font:700 30px/1.2 "Noto Serif",Georgia,serif;margin:0 0 10px}
h2{font:700 23px/1.25 "Noto Serif",Georgia,serif;margin:46px 0 10px;padding-top:14px;border-top:2px solid var(--line)}
h3{font-size:16px;margin:18px 0 6px}
.lead{font-size:17px;max-width:900px}.pozn{color:var(--muted);font-size:14px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:10px 0}th,td{border:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
th{background:#f0ebe0}table.ku{font-size:12.5px}table.list td:first-child{white-space:nowrap}
.varianty{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px;margin:12px 0}
.var{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.var h3{margin:0 0 6px;font-size:15px}.var h3 span{display:inline-block;background:var(--acc);color:#fff;border-radius:4px;padding:0 7px;margin-right:4px;font-size:13px}
.var ul{margin:6px 0 0;padding-left:18px;font-size:14px}.var li{margin-bottom:4px}
ul.pro li::marker{content:"+ ";color:var(--pro);font-weight:700}ul.proti li::marker{content:"− ";color:var(--proti);font-weight:700}
.obr{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin:12px 0}
.obr a{display:block;background:var(--card);border:1px solid var(--line);border-radius:6px;overflow:hidden;text-decoration:none;color:var(--ink);font-size:13px}
.obr img{width:100%;height:170px;object-fit:cover;display:block}.obr span{display:block;padding:5px 8px}
.stav{padding:6px 12px;border-radius:6px;background:#eee;display:inline-block;margin:4px 0 8px}
.stav.ok{background:#e3f1e5}.stav.cast{background:#eef3dc}.stav.otevrene{background:#f6ece9}
.navrh{background:#fff7e6;border-left:4px solid #d9a441;padding:8px 14px;margin:14px 0;border-radius:0 6px 6px 0}.navrh p{margin:6px 0}
details{margin:12px 0}summary{cursor:pointer;font-weight:600}code{background:#efe9dc;padding:0 4px;border-radius:3px;font-size:.92em}
a{color:var(--acc)}
</style></head><body><main>
"""

if __name__ == "__main__":
    main()
