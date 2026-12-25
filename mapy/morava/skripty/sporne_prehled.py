#!/usr/bin/env python3
"""Sporná území Moravy a Slezska: texty (názory pramenů a doklady), detailní mapy a sporne_body/PREHLED.md.

Formát seznamu BODY a pravidla pro texty popisuje skripty/sporna_uzemi.py.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/morava/skripty/sporne_prehled.py [kód území ...]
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
    "# (skripty/cti_mapy.py). Jen katastry, které přehled a web ukazují u sporných území; plné čtení zůstává u autora.",
    "# Orientační: mapa je v měřítku 1 : 900 000, sloupec *_podil = podíl převažující barvy v katastru.",
    "# Nejsou to údaje autorů mapy; licence projektu se na tyto sloupce nevztahuje.",
]

BODY = [
    dict(
        kod="01_horacko_podhoracko", cislo="1", nazev="Horácko a Podhorácko",
        podklady=[("../cesko/okraje.md", "oddíl Morava a Slezsko")],
        uvod="Jihozápad Moravy od Kunštátu a Tišnova přes Velké Meziříčí a Třebíč po Moravské Budějovice. Prameny se liší v tom, zda "
             "je Podhorácko samostatná oblast, východní část Horácka, nebo přechod k Hané, a kudy mezi nimi vést hranici.",
        nazory=[("Samostatnost Podhorácka", [
            ("Podhorácko zvlášť, s hranicí vůči Horácku",
             ["J. F. Svoboda (mapka V. Urbánka v knize Moravské Horácko, 1940, podle R. Jeřábka) vede hranici od Olešnice přes Křižanov, Velké Meziříčí "
              "a Moravské Budějovice k Novému Bítovu. Lid na východ od Náměště, Velké Bíteše, Tišnova "
              "a Kunštátu se podle něj nepovažoval za Horáky, ale za Podhoráky.",
              "R. Jeřábek (Vlastivěda moravská 2000, s. 14) mezi nimi uvádí nářeční rozdíl: Horácko mluví moravskočeským dialektem, Podhorácko "
              "spíš hanácky.",
              "R. Malach a M. Válka (2015) mají na mapě obě oblasti."]),
            ("Horácko s Podhoráckem dohromady",
             ["Z. Jelínková (NÚLK, Horácko, s. 3) popisuje moravské Horácko jako jednu velkou oblast, která však není jednotná. Poslední jmenované části, Velkomeziříčsko "
              "s Velkobítešskem, Nedvědicko s Tišnovskem a Třebíčsko s Moravskobudějovickem, Hrotovickem a Náměšťskem, se podle ní "
              "v literatuře označují i jako Podhorácko.",
              "R. Jeřábek popisuje Horácko s Podhoráckem společně a Svobodovu hranici označuje za umělou; upozorňuje, že sám Svoboda "
              "v monografii o Horácku zpracoval i doklady z Podhorácka.",
              "K. J. Jurende (1815) uvádí Horáky a Podhoráky společně a připisuje jim víc než třetinu země."]),
            ("Podhorácko jako přechod k Hané",
             ["A. Maniak (1838) popisuje Podhoráky jako přechod od Horáků k Hanákům.",
              "R. Jeřábek připomíná, že vliv hanáckého nářečí i kultury sahal v 17. a 18. století dál na západ."])]),
            ("Vnitřní členění", [
                ("Třebíčsko, Náměšťsko a Velkobítešsko jako jeden celek, jih jako druhý",
                 ["Z. Jelínková podle tanců, písní a kroje spojuje Třebíčsko s Velkobítešskem a Náměšťskem. Rosicko s Oslavanskem "
                  "a Ivančickem, Moravskokrumlovsko a Moravskobudějovicko jsou podle ní druhý celek, spřízněný s českými obcemi "
                  "na Znojemsku.",
                  "Na jihu tato čára probíhá jinudy než Svobodova hranice, která Moravské Budějovice klade na rozhraní Horácka."]),
                ("Jihlavsko jako zvláštní část Horácka",
                 ["Z. Jelínková ho popisuje jako „kraj skřipáků“, který přesahuje do Čech ke Štokům a Havlíčkovu Brodu.",
                  "Na mapce z roku 1940 je Jihlavsko z Horácka vyčleněné jako německý jazykový ostrov."])])],
        mapy=["**Malach–Válka 2015:** hranice vede východněji než na této mapě. 70 katastrů západně od Třebíče a Moravských Budějovic, "
              "které jsou tady v Podhorácku, má v Horácku.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** plochu má jen Horácko a sahá v ní na východ přes Třebíč "
              "a Velkou Bíteš; Podhorácko je napsané jménem bez vymezení."],
        vyrez=(["@Podhorácko", "Jihlava", "k:Bítov"], 6),
        ku=[(["k:Olešnice na Moravě", "k:Křižanov", "k:Velké Meziříčí", "k:Moravské Budějovice", "k:Bítov"],
             "bod Svobodovy hranice Horácka a Podhorácka"),
            (["k:Náměšť nad Oslavou", "k:Velká Bíteš", "k:Tišnov", "k:Kunštát na Moravě"], "podle Svobody začátek pásma Podhoráků"),
            (["k:Třebíč", "k:Hrotovice", "k:Nedvědice pod Pernštejnem"], "u Jelínkové část moravského Horácka zvaná i Podhorácko"),
            (["k:Rosice u Brna", "k:Oslavany", "k:Ivančice", "k:Moravský Krumlov"],
             "u Jelínkové celek s Moravskobudějovickem; Rosice, Oslavany a Ivančice i v širším Brněnsku"),
            (["k:Jihlava"], "„kraj skřipáků“; na mapce z roku 1940 německý jazykový ostrov")]),
    dict(
        kod="02_brnensko", cislo="2", nazev="Brněnsko",
        podklady=[("../cesko/okraje.md", "oddíl Morava a Slezsko")],
        uvod="Okolí Brna leží mezi Hanou, Podhoráckem a Slováckem. Prameny se neshodnou, zda jde o svébytnou oblast, ani na jejím rozsahu: "
             "někdy je to jen město s předměstími, jindy celý kruh od Rosic po Vyškov a Klobouky.",
        nazory=[("Ráz Brněnska", [
            ("Osobitá oblast, „kraj brněnských Hanáků“",
             ["Z. Jelínková (NÚLK, Brno a Brněnsko) píše, že užší i širší Brněnsko je podle kroje, písní, tanců, hudby a zvyků zcela "
              "osobité a pro množství „hanakismů“ se mu říká i kraj brněnských Hanáků.",
              "R. Malach a M. Válka (2015) mají Brněnsko na mapě jako samostatný region."]),
            ("Umělé jméno pro přechodné pásmo",
             ["R. Jeřábek (Vlastivěda moravská 2000, s. 14–15): název je nelidový, v literatuře od začátku 20. století. Obyvatelé neměli "
              "společné pojmenování; zčásti se počítali k Podhorákům, Horákům nebo Hanákům, zčásti k nikomu.",
              "Severozápad podle něj tíhne k Horácku, jihovýchod k Hané a Hanáckému Slovácku. Z okolí Brna vyniká Líšeň."])]),
            ("Rozsah", [
                ("Užší: Brno a nejbližší okolí",
                 ["U Jelínkové je to základní význam slova, u Jeřábka jeden ze dvou."]),
                ("Širší: až k Vyškovu, Slavkovu, Kloboukám a Ivančicím",
                 ["Z. Jelínková k němu počítá okraj Drahanské vrchoviny, okolí Vyškova, Slavkova a Klobouk a na západě Rosice, Oslavany "
                  "a Ivančice.",
                  "R. Jeřábek uvádí jih Drahanské vrchoviny, části Vyškovska, Slavkovska, Kloboucka a Židlochovicka. Rosicko a Oslavansko "
                  "bere jako zvláštní okrsek, který se vyčlenil těžbou uhlí."]),
                ("Nejširší: i se Svitavskem a Moravskotřebovskem",
                 ["K. Chotek (Program soupisu národopisného) pojal do širšího Brněnska i Svitavsko a Moravskotřebovsko. R. Jeřábek to "
                  "odmítá, protože šlo o německé Hřebečsko."]),
                ("Okolí Brna jako okraj velké Hané",
                 ["Mapa Hané z počátku 19. století (Muzeum Komenského, Přerov) má kolem Ivančic Hrnčíře a od Židlochovic po Bučovice "
              "Kopáče. R. Jeřábek je čte jako součást velké Hané, podle Z. Jelínkové jsou to okolní obyvatelé mimo vlastní Hanou."])])],
        mapy=["**Malach–Válka 2015:** okolí Židlochovic a jih Slavkovska (11 katastrů z Brněnska na této mapě) leží převážně ve Slovácku, u Židlochovic "
              "v přechodném pásu mezi Slováckem a Podhoráckem; "
              "Kuřim, Čebín a Moravské Knínice jsou v Podhorácku, Adamov, Babice a Vranov v Posvitaví.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Brněnsko je na mapě jen jménem, bez plochy."],
        vyrez=(["@Brněnsko"], 9),
        ku=[(["k:Líšeň"], "výrazná obec v okolí Brna (Jeřábek 2000)"),
            (["k:Vyškov", "k:Slavkov u Brna", "k:Klobouky u Brna"], "širší Brněnsko (Jelínková, zčásti Jeřábek)"),
            (["k:Rosice u Brna", "k:Oslavany"], "širší Brněnsko (Jelínková); hornický okrsek (Jeřábek)"),
            (["k:Ivančice"], "širší Brněnsko (Jelínková); Hrnčíři na mapě Hané z počátku 19. století"),
            (["k:Židlochovice"], "širší Brněnsko (Jeřábek); Kopáči na mapě Hané z počátku 19. století"),
            (["k:Bučovice"], "Kopáči na mapě Hané z počátku 19. století"),
            (["k:Křtiny"], "Slaměnkáři na mapě Hané z počátku 19. století; jižní okraj Drahanské vrchoviny")]),
    dict(
        kod="03_mala_hana_drahansko", cislo="3", nazev="Malá Haná a Drahanská vrchovina",
        podklady=[("../cesko/okraje.md", "oddíl Morava a Slezsko")],
        uvod="Mezi Svitavou a hanáckou rovinou leží nížina od Boskovic k Jevíčku a nad ní Drahanská vrchovina s Konickem a Bouzovskem. "
             "Prameny obě části berou buď jako jeden celek, nebo jako dvě až tři oblasti a jednotlivé okraje přidávají k sousedům.",
        nazory=[("Malá Haná a vrchovina", [
            ("Jedna oblast s rovinnou a horskou částí",
             ["Z. Jelínková (NÚLK, Malá Haná a Záhoří) popisuje rovinu mezi Boskovicemi, Letovicemi, Jevíčkem a Trnávkou a k ní jako "
              "horskou oblast Drahanskou vrchovinu s Bouzovskem a Konickem.",
              "Společný je tanec zvaný štéc, protějšek hanácké cófavé, doložený v rovině i na vrchovině."]),
            ("Drahanská vrchovina zvlášť",
             ["R. Malach a M. Válka (2015) mají na mapě Malou Hanou a Drahansko jako dva regiony.",
              "Obyvatelé vrchoviny si říkají Horáci nebo Horáce, a to podle polohy; k českomoravskému Horácku se tím nehlásí "
              "(R. Jeřábek, Vlastivěda moravská 2000, s. 14).",
              "Z. Jelínková píše o vlastním tanečním stylu vrchoviny a na jejím západě o příbuznosti s horáckými tanci."]),
            ("Malá Haná k Podhorácku nebo k Hané",
             ["R. Jeřábek (s. 16): kolem Konice a Jevíčka se mluví hanácky, ale kulturou (typem sídel, domu a kroje) se Malá Haná blíží spíš "
              "Podhorácku.",
              "Týž autor ji přitom počítá k Hané v širokém pojetí (Národopisná encyklopedie 2007, s. 238)."])]),
            ("Okraje", [
                ("Letovicko a Blanensko jako Posvitaví",
                 ["R. Malach a M. Válka mají podél Svitavy samostatný region Posvitaví."]),
                ("Letovicko k Malé Hané, Adamov a Křtiny k Brněnsku",
                 ["Z. Jelínková počítá Letovice k rovinné Malé Hané a jih vrchoviny u Adamova a Křtin k Brněnsku."]),
                ("Plumlovsko k Drahanské vrchovině",
                 ["Podle R. Jeřábka ho tam řadí někteří badatelé; úzké pojetí Hané ho vynechává."]),
                ("Plumlovsko k Hané",
                 ["K. J. Jurende (1815) vede Plumlovem severní hranici Hané."])])],
        mapy=["**Malach–Válka 2015:** 31 katastrů Letovicka a okolí Boskovic, které jsou tady v Malé Hané, a 15 katastrů Blanenska má v Posvitaví.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Malá Haná je na mapě jen jménem, Jevíčko a Konice leží v ploše Hané. "
              "Drahanská vrchovina vybarvená není, je na ní nápis Horáci.",
              "**Mapa Hané z počátku 19. století:** na vrchovině rozlišuje Lopatáře u Protivanova a Kolomazníky u Plumlova, k západu "
              "až po Svitavu Slaměnkáře."],
        vyrez=(["@Malá Haná", "@Drahansko"], 4),
        ku=[(["k:Boskovice", "k:Letovice", "k:Jevíčko-město", "k:Městečko Trnávka"], "rovinná Malá Haná (Jelínková)"),
            (["k:Konice"], "horská část Malé Hané (Jelínková); kulturou spíš k Podhorácku (Jeřábek)"),
            (["k:Bouzov"], "k horské části Malé Hané (Jelínková)"),
            (["k:Drahany", "k:Rozstání pod Kojálem", "k:Benešov u Boskovic"], "horská část, Drahanská vrchovina (Jelínková)"),
            (["k:Protivanov"], "Drahanská vrchovina; Lopatáři na mapě Hané z počátku 19. století"),
            (["k:Plumlov"], "Haná, nebo Drahanská vrchovina (Jeřábek o jiných badatelích)"),
            (["k:Křtiny", "k:Adamov"], "jih vrchoviny, u Jelínkové k Brněnsku"),
            (["k:Blansko", "k:Černá Hora"], "Posvitaví na mapě Malacha a Války")]),
    dict(
        kod="04_rozsah_hane", cislo="4", nazev="Rozsah Hané a její sever",
        podklady=[("../cesko/okraje.md", "oddíl Morava a Slezsko")],
        uvod="Jméno Haná v pramenech znamená území velmi různé velikosti: od okrsku jižně od Prostějova po celou střední Moravu. Nejvíc se "
             "rozcházejí na severu, v okolí Zábřehu, Mohelnice a Šumperka.",
        nazory=[("Celá Haná", [
            ("Úzké jádro",
             ["J. A. Komenský (mapa Moravy 1627) píše jméno k okrsku jižně od Prostějova, zhruba mezi Tovačovem a Vyškovem.",
              "R. Jeřábek popisuje pojetí zúžené na Olomoucko s Litovelskem, Přerovsko, západ Kroměřížska, Kojetínsko a Prostějovsko, "
              "bez Plumlovska a Vyškovska (Vlastivěda moravská 2000, s. 16). Vzniklo podle něj z několika málo znaků, hlavně z mladší podoby "
              "kroje."]),
            ("Střední Haná s pevnými hranicemi",
             ["K. J. Jurende (1815): na východě Velká Bystřice, Lipník, Bystřice pod Hostýnem a Holešov, na jihu Napajedla, Střílky "
              "a Bučovice, na západě Slavkov, Pozořice a Vyškov, na severu Plumlov, Litovel, Uničov a Šternberk.",
              "M. Václavek (Ottův slovník, 1896, podle Z. Jelínkové) uvádí v užším smyslu rovinu mezi Vyškovem, Prostějovem, Litovlí, Šternberkem, Lipníkem, "
              "Holešovem, Napajedly a Zdounkami."]),
            ("Velká Haná",
             ["Mapu Hané z počátku 19. století čte R. Jeřábek jako velkou Hanou až po Svitavu, Ivančice a Otrokovice. Podle Z. Jelínkové "
              "má vlastní Hanou jen v povodí říčky Hané, kolem jsou další skupiny a okolní obyvatelé.",
              "Národopisná encyklopedie (2007, s. 238) k Hané počítá i Malou Hanou, Horní Hanou a Záhoří. Hanácké nářečí podle ní sahá "
              "do velké části západní Moravy a na severu až po Šumperk."])]),
            ("Sever: Zábřežsko, Mohelnicko a Šumpersko", [
                ("Součást Hané",
                 ["M. Václavek (Ottův slovník, 1896, podle Z. Jelínkové) vede Hanou v širším smyslu od Bludova po Napajedla.",
                  "NÚLK (Haná, s. 149) zahrnuje Šumpersko do severní Hané; Z. Jelínková uvádí Zábřeh a Mohelnici mezi hlavními středisky Hané.",
                  "Okolí Zábřehu, Mohelnice, Loštic a Uničova počítá k Horní Hané i Národopisná encyklopedie (s. 242): domy tu na rozdíl od vlastní "
                  "Hané zůstaly štítem k návsi."]),
                ("Horní Haná zvlášť, Šumpersko mimo ni",
                 ["R. Malach a M. Válka (2015) mají na mapě Hanou, Horní Hanou a Šumpersko jako tři regiony.",
                  "J. Pešta (Plošný průzkum lidové architektury, NPÚ 2014, s. 74) spojuje horský typ staveb na Šumpersku s Rýmařovskem a Potštátskem."])]),
            ("Uničov a Šternberk", [
                ("Na okraji Hané",
                 ["B. Dudík (1873) jmenuje mezi krajními osadami Hanáků Babice, Želechovice, Střelice a Mladeč.",
                  "Svazek Haná (NÚLK, s. 12) počítá k okraji Hané Uničovsko."]),
                ("Mimo Hanou", ["Na mapě Malacha a Války (2015) patří obě města k Jesenicku."])]),
            ("Vyškovsko", [
                ("K Hané, nebo mimo ni",
                 ["Jurende vede Vyškovem západní hranici Hané, na mapě z počátku 19. století leží uvnitř.",
                  "Podle Národopisné encyklopedie (s. 242) někteří badatelé vyškovský kroj s Hanou nespojují. Z. Jelínková uvádí Vyškov "
              "mezi středisky Hané, jeho okolí ale popisuje i v širším Brněnsku."])])],
        mapy=["**Malach–Válka 2015:** vzájemná hranice Hané a Horní Hané se od této mapy liší jen u tří katastrů (Pňovice, Tři Dvory, Strukov); okraj vrchoviny u Hamrů, Rychtářova a Javoříčka je v Drahansku. "
              "Sever Zábřežska je přechodný pás mezi Horní Hanou a Šumperskem.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Haná a Horní Haná mají společnou plochu, menší než na této mapě; "
              "ze Šumperska je vybarvený jen okraj u Bludova."],
        vyrez=(["@Haná", "@Horní Haná", "k:Šumperk"], 5),
        ku=[(["k:Prostějov", "k:Olomouc-město"], "Haná ve většině pojetí; Komenský má jen okrsek jižně od Prostějova"),
            (["k:Přerov", "k:Kojetín"], "Haná ve většině pojetí; F. J. Schwoy (1786) obyvatele u Blaty a Bečvy k Hanákům nepočítal"),
            (["k:Babice u Šternberka", "k:Želechovice u Uničova", "k:Střelice u Litovle", "k:Mladeč"], "krajní osady Hanáků (Dudík 1873)"),
            (["k:Litovel"], "úzké jádro (Jeřábek); severní mez u Jurendeho"),
            (["k:Plumlov"], "severní mez u Jurendeho; v úzkém pojetí mimo Hanou"),
            (["k:Vyškov"], "západní mez u Jurendeho; v úzkém pojetí mimo Hanou"),
            (["k:Napajedla", "k:Bučovice", "k:Holešov"], "mez Hané u Jurendeho"),
            (["k:Uničov", "k:Šternberk"], "severní mez u Jurendeho"),
            (["k:Zábřeh na Moravě", "k:Mohelnice", "k:Loštice"], "Horní Haná (Národopisná encyklopedie, s. 242)"),
            (["k:Bludov"], "severní mez Hané u Václavka (1896)"),
            (["k:Šumperk"], "severní Haná (NÚLK); mimo Hanou (Malach–Válka)")]),
    dict(
        kod="05_hrebecsko_okraje", cislo="5", nazev="Okraje Hřebečska: Mohelnicko, Jevíčsko a brodecký ostrov u Konice",
        podklady=[("../cesko/hrebecsko.md", "oddíly Mohelnicko a Konicko")],
        uvod="Hřebečsko bylo do poválečného vysídlení německý jazykový ostrov kolem Svitav, Moravské Třebové a Lanškrouna. Sporné je, které vsi u Mohelnice "
             "a Jevíčka k němu ještě patřily a zda se k němu počítá i menší ostrov šesti vsí u Konice. Hřebečsko v Čechách je popsané u mapy Česka.",
        nazory=[("Vsi u Mohelnice (Líšnice, Vyšehorky, Svinov, Vacetín, Zavadilka)", [
            ("K Hřebečsku",
             ["Místopis spolku Hřebečsko je uvádí v heslech Líšnice, Vyšehorky, Svinov se Zavadilkou a Vacetín.",
              "Soupis krajanského sdružení Schönhengstgau má v okrese Hohenstadt vsi Lexen, Allerheiligen a Schweine; k poslední "
              "počítá i Dwazetin a Vierhöfen.",
              "Na mapě J. Bayera z první poloviny 19. století sahá Hřebečsko k Líšnici a Mohelnici (Národopisná encyklopedie, s. 288–289)."]),
            ("K Horní Hané",
             ["R. Malach a M. Válka (2015) mají Svinov, Vacetín a Zavadilku v Horní Hané, Líšnici v přechodném pásu mezi ní a Hřebečskem.",
              "Národopisná encyklopedie (s. 242) počítá k Horní Hané i okolí Mohelnice."])]),
            ("Vsi mezi Jevíčkem a Moravskou Třebovou (Chornice, Březina, Pacov, Přední a Zadní Arnoštov)", [
                ("K Hřebečsku",
                 ["M. Gehre (1886, přetisk 1915, s. 35–37) vede obrys jazykového ostrova přes Šnekov (dnes část Březiny), Chornice a Zadní Arnoštov a počítá je i Přední "
                  "Arnoštov k čistě německým obcím.",
                  "F. Held (1888) má podle sčítání z roku 1880 v Březině, Pacově a obou Arnoštovech 95 až 100 % Němců."]),
                ("K Malé Hané",
                 ["B. Popelka (Jevický okres, 1912, s. 2) jmenuje Chornice mezi obcemi roviny kolem Jevíčka.",
                  "R. Malach a M. Válka (2015) mají Chornice a Zadní Arnoštov v Malé Hané, Březinu a Přední Arnoštov na rozhraní obou oblastí."])]),
            ("Brodecko u Konice (Brodek, Dešná, Lhota, Labutice, Runářov, Skřípov)", [
                ("Samostatný ostrov mezi Hanou a Hřebečskem",
                 ["L. Novotný (sborník Státního okresního archivu Prostějov, s. 38) ho od Hřebečska odlišuje.",
                  "U Labutic popisuje starší přechod k češtině, takže užší výčet má jen pět vsí."]),
                ("Část Hřebečska",
                 ["Počítá ho k němu jen část literatury, jak uvádí místopis Hřebečska."])])],
        mapy=["**Malach–Válka 2015:** Hřebečsko má na východě menší rozsah. Svinov, Vacetín a Zavadilka jsou v Horní Hané, Líšnice a Mohelnice "
              "v přechodném pásu. Brodecký ostrov leží v Drahansku a je ohraničený jen hranicí německy mluvícího obyvatelstva.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Hřebečsko je vybarvené na moravské straně, ostrov u Konice "
              "je vyznačený jen bývalou jazykovou hranicí."],
        vyrez=(["k:Líšnice u Mohelnice", "k:Zavadilka", "k:Mohelnice", "k:Labutice", "k:Runářov", "k:Moravská Třebová", "k:Jevíčko-město"], 5),
        ku=[(["652725", "789551", "614084"], "na obrysu jazykového ostrova (Gehre 1886)"),
            (["734357"], "německá obec (Gehre 1886)"),
            (["614076", "717274"], "německá obec podle sčítání 1880 (Held 1888)"),
            (["685119", "685127", "718475", "780651", "718483"], "v obou místopisných soupisech Hřebečska"),
            (["k:Pavlov u Loštic"], "v soupisech Hřebečska chybí"),
            (["612707", "612715", "612723", "743615", "748927"], "brodecký jazykový ostrov"),
            (["759112"], "brodecký jazykový ostrov, dřív přešly k češtině (Novotný)")]),
    dict(
        kod="06_zahori", cislo="6", nazev="Záhoří",
        podklady=[("../cesko/okraje.md", "oddíly Přechodová šrafa a Kontrola podle Bečvy")],
        uvod="Pásmo mezi Hanou a Valašskem kolem Lipníku nad Bečvou, Hranic, Kelče a Bystřice pod Hostýnem. Prameny ho popisují jako část "
             "Hané, jako přechod nebo jako samostatnou oblast, a různě vidí i to, zda leží na jednom, nebo na obou březích Bečvy.",
        nazory=[("Zařazení", [
            ("Část Hané",
             ["Národopisná encyklopedie (2007, s. 238–239) k Hané počítá i Záhoří a jeho obyvatele, Podhoráky, uvádí mezi hanáckými "
              "skupinami. Autorem hesla je R. Jeřábek, který zároveň mluví o přechodném pásmu.",
              "K. J. Jurende (1815) vede východní hranici Hané Lipníkem a Bystřicí pod Hostýnem.",
              "Z. Jelínková (NÚLK, Malá Haná a Záhoří) ho popisuje jako okrajovou oblast Hané s vlastním tanečním stylem."]),
            ("Přechod mezi Hanou a Valašskem",
             ["R. Jeřábek (Vlastivěda moravská 2000, s. 16 a 23) mluví o přechodném pásmu, ve kterém se setkávají jazykové i kulturní "
              "prvky obou oblastí.",
              "Podle Jelínkové tu působí tance z Hané i z Rusavy; slavnostní tanec záhorský má blíž k lašským a valašským starodávným "
              "než k hanácké cófavé."]),
            ("Východní okraj k Valašsku",
             ["B. Dudík vedl hranici Valašska od Fryštáku přes Rusavu, Podhradní Lhotu a Rajnochovice k Policím a Brankám.",
              "J. Válek počítá k severnímu Valašsku i Kelč."]),
            ("Samostatný region",
             ["R. Malach a M. Válka (2015) mají na mapě region Kelečsko, Pobečví a Záhoří.",
              "J. H. A. Gallaš (podle Z. Jelínkové) jmenuje Záhoráky jako zvláštní skupinu obyvatel; F. Přikryl vymezil Záhoří roku 1891 v Záhorské kronice "
              "(Národopisná revue 3/2014)."])]),
            ("Rozsah", [
                ("Jen levý břeh Bečvy",
                 ["Záhorský kroj vymezuje Národopisná encyklopedie (s. 1187) na levém břehu mezi Lipníkem, Hranicemi, Bystřicí pod "
                  "Hostýnem a Dřevohosticemi."]),
                ("Záhoráci a vedle nich Bečváři",
                 ["J. H. A. Gallaš (podle Z. Jelínkové) klade Záhoráky od Bystřice pod Hostýnem téměř k Valašskému Meziříčí a odlišuje od nich Bečváře "
                  "v údolí řeky u Hranic, Drahotuš a Lipníka."]),
                ("Oba břehy",
                 ["Z. Jelínková klade Záhoří po obou stranách Bečvy a dělí ho na lipenské a hostýnské; svatební tanec dokládá i z Veselíčka "
                  "na pravém břehu."])])],
        mapy=["**Malach–Válka 2015:** okolí Lipníku, Dřevohostic a Bystřice pod Hostýnem je přechodný pás mezi Hanou a Záhořím; "
              "v 11 katastrech, které jsou tady v Záhoří, převažuje Haná (Lipník, Osek, Bílavsko, Hlinsko pod Hostýnem). "
              "Lešná a Perná u Valašského Meziříčí jsou naopak v Záhoří.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Záhoří je na mapě jen jménem, bez plochy."],
        vyrez=(["@Záhoří"], 6),
        ku=[(["k:Lipník nad Bečvou"], "lipenské Záhoří (Jelínková); mez Hané u Jurendeho; Bečváři u Gallaše"),
            (["k:Veselíčko u Lipníka nad Bečvou"], "svatební tanec ze Záhoří na pravém břehu Bečvy (Jelínková)"),
            (["k:Hranice", "k:Drahotuše"], "Bečváři v údolí řeky (Gallaš)"),
            (["k:Bystřice pod Hostýnem"], "hostýnské Záhoří; mez Hané u Jurendeho"),
            (["k:Dřevohostice"], "mez záhorského kroje (Národopisná encyklopedie)"),
            (["k:Holešov"], "u Jelínkové mez hostýnského Záhoří; u Jurendeho mez Hané"),
            (["k:Kelč-Nové Město", "k:Kelč-Staré Město"], "Záhoří u Gallaše a Jelínkové; k Valašsku u J. Válka"),
            (["k:Rusava", "k:Rajnochovice", "k:Podhradní Lhota"], "na Dudíkově hranici Valašska")]),
    dict(
        kod="07_zlinsko", cislo="7", nazev="Zlínsko (Podřevnicko)",
        uvod="Okolí Zlína na horním a středním toku Dřevnice leží na styku Valašska, Hané a Slovácka. Někdy se vyčleňuje jako Podřevnicko. "
             "Rozhraní Slovácka a Valašska na Luhačovicku, Slavičínsku a Bojkovsku popisují sporná území u mapy Slovácka.",
        nazory=[("", [
            ("Součást Valašska",
             ["F. Bartoš zahrnul celé bývalé zlínské panství do Valašska podle shodných rysů kroje.",
              "J. Válek počítá Zlín a Vizovice k jižnímu Valašsku.",
              "Z. Jelínková (NÚLK, Valašsko, s. 3) uvádí Zlínsko s Vizovickem jako část středního Valašska; na téže straně ale klade Zlín a Vizovice na jih."]),
            ("Přechodná oblast Podřevnicko",
             ["Jméno zavedl J. Žíla-Lipjan po roce 1920 podle polohy na Dřevnici; R. Jeřábek (Vlastivěda moravská 2000, s. 24) ho označuje "
              "za nelidové a uznává ho jen pro místní potřebu.",
              "F. Bartoš ve starší práci uvedl, že se obyvatelé zlínského panství nehlásili k Valachům, Hanákům ani Slovákům.",
              "R. Malach a M. Válka (2015) vyznačují Podřevnicko jako podoblast Valašska."]),
            ("Nářečím ke Slovácku",
             ["F. Bartoš (Dialektologie moravská 1886) řadí zlínské různořečí k nářečí slovenskému, dnes označovanému jako slovácké."]),
            ("Západ údolí k Hané",
             ["Zábečáci, jedna z hanáckých skupin, sahali podle starších autorů od Přerova až k Otrokovicím.",
              "Mapa Hané z počátku 19. století je kreslí na stejném území."])])],
        mapy=["**Malach–Válka 2015:** Zlín, Fryšták a Vizovice jsou ve Valašsku, okolí Zlína a Vizovic v něm má vyznačenou podoblast Podřevnicko; "
              "Otrokovice jsou na Hané.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Podřevnicko je napsané jménem uvnitř plochy Valašska."],
        vyrez=(["k:Zlín", "k:Fryšták", "k:Vizovice", "k:Otrokovice", "k:Napajedla", "k:Slušovice"], 4),
        ku=[(["k:Zlín"], "Bartoš nejdřív mimo Valašsko, později k Valašsku; Podřevnicko u Žíly-Lipjana"),
            (["k:Vizovice"], "jižní Valašsko (Válek), střední Valašsko (Jelínková)"),
            (["k:Fryšták", "k:Štípa"], "na Dudíkově hranici Valašska"),
            (["k:Želechovice nad Dřevnicí", "k:Jaroslavice u Zlína", "k:Provodov na Moravě"], "na jižním úseku Dudíkovy hranice Valašska"),
            (["k:Otrokovice"], "konec území Zábečáků, hanácké skupiny"),
            (["k:Napajedla"], "jižní mez Hané u Jurendeho (1815)")]),
    dict(
        kod="08_frenstatsko", cislo="8", nazev="Frenštátsko a pomezí Valašska s Lašskem",
        podklady=[("kravarsko_a_lassko.md", "oddíl Frenštátsko a Ondřejník")],
        uvod="Mezi Hodslavicemi, Frenštátem a Hukvaldy se setkává valašský kroj a pastevectví s lašským nářečím. Prameny kladou hranici "
             "jednou severně od Štramberka, jindy jižně od Frenštátu.",
        nazory=[("Frenštát a Trojanovice", [
            ("K Valašsku",
             ["Kroj: podle R. Jeřábka (Národopisná revue 1/2002, s. 9; Vlastivěda moravská 2000, s. 26) se Frenštátsko od ostatního Lašska liší "
              "a blíží se Rožnovsku.",
              "J. Válek počítá Frenštát k severnímu Valašsku, Z. Jelínková (NÚLK, Valašsko, s. 3) uvádí Frenštátsko mezi jeho podoblastmi.",
              "K. J. Jurende vedl valašskou hranici ještě severněji, přes Frenštát a Místek."]),
            ("K Lašsku",
             ["Nářečí: F. Bartoš (1906, podle Z. Jelínkové) jmenuje Frenštát mezi městy, v jejichž okolí žijí Laši.",
              "Tatáž Jeřábkova studie z roku 2000 (s. 26) uvádí obyvatele Frenštátska mezi skupinami uvnitř Lašska."]),
            ("Valašsko-lašské pomezí",
             ["Z. Jelínková (NÚLK, Lašsko, s. 4 a 16) vyčleňuje pás od Frenštátu a Trojanovic ke Kunčicím, Tiché, Kozlovicím a Hukvaldům. "
              "Tance z Kunčic mají blízko k tancům z Trojanovic a Frenštátu, zápisy z pomezí jsou i ze Lhotky a Pstruží."])]),
            ("Štramberk, Kopřivnice a okolí", [
                ("K Lašsku",
                 ["F. Bartoš (1906, podle Z. Jelínkové) a Z. Jelínková; podle R. Jeřábka patří Štrambersko k Lašsku zčásti, na přechodu k Valašsku."]),
                ("K Valašsku",
                 ["B. Dudík vedl severní hranici Valašska přes Lichnov, Štramberk, Kopřivnici, Hájov, Rychaltice a Palkovice.",
                  "J. Válek má Štramberk i Starý Jičín v severním Valašsku."])]),
            ("Hodslavice, Mořkov a Veřovice", [
                ("Valašské nářečí s lašskými rysy",
                 ["F. Bartoš (Dialektologie moravská 1886, s. 84) je řadí ke starojickému různořečí valašského nářečí a uvádí "
              "u něj i lašskou podobu výslovnosti.",
                  "Z. Jelínková vede přes Hodslavice a Veřovice hranici Lašska."]),
                ("K Valašsku",
                 ["B. Dudík vede hranici Valašska přes Hodslavice a Mořkov a dál ke Štramberku; Veřovice nejmenuje."])])],
        mapy=["**Malach–Válka 2015:** Frenštát, Trojanovice, Bordovice, Veřovice, Mořkov, Hodslavice a Hostašovice jsou v přechodném pásu "
              "mezi Valašskem a Lašskem.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Valašsko a Lašsko dělí úzký nevybarvený pás; Frenštát je na jeho valašské straně, "
              "Štramberk na lašské."],
        vyrez=(["k:Frenštát pod Radhoštěm", "k:Hodslavice", "k:Štramberk", "k:Sklenov", "k:Pstruží", "k:Lhotka u Frýdku-Místku"], 5),
        ku=[(["634719", "768499"], "krojem k Rožnovsku (Jeřábek); začátek pomezí (Jelínková)"),
            (["677094"], "tance blízké Trojanovicím a Frenštátu (Jelínková)"),
            (["766992", "671771", "671789"], "valašsko-lašské pomezí (Jelínková)"),
            (["748293"], "Hukvaldy: konec pomezí i střed Lašska (Jelínková)"),
            (["681407", "736465"], "zápisy tanců z pomezí (Jelínková)"),
            (["764116"], "k Lašsku (Bartoš 1906, Jelínková); k Valašsku (Dudík, Válek)"),
            (["640620", "699331", "780367"], "starojické různořečí (Bartoš 1886)")]),
    dict(
        kod="09_kravarsko", cislo="9", nazev="Rozsah Kravařska",
        podklady=[("kravarsko_a_lassko.md", "oddíly Odersko a Od Oder k Příboru a Štramberku")],
        uvod="Kravařsko (Kuhländchen) byla oblast po obou stranách Moravské brány s převážně německým obyvatelstvem, které bylo po roce 1945 "
             "vysídleno. Starší autoři k ní počítali od osmnácti po sedmdesát obcí a rozcházejí se hlavně na západě u Oder a na východě "
             "u Příbora a Štramberka.",
        nazory=[("Kolik obcí", [
            ("26 obcí a 18 sporných",
             ["Tak podle R. Jeřábka (Vlastivěda moravská 2000, s. 28) uváděly práce z počátku 19. století; ze 44 obcí leželo deset ve Slezsku "
              "a sedm bylo českých."]),
            ("Až 70 obcí, nebo jen 18",
             ["Jiné práce podle téhož přehledu počítaly 70 obcí, z toho deset českých, nebo naopak 18 a případně dalších devět.",
              "R. Jeřábek připomíná, že se do počtů promítaly národnostní spory."])]),
            ("Západ: Odry a okolí", [
                ("Odersko patří ke Kravařsku",
                 ["K. J. Jurende (1809) počítá Odry mezi místa, která ke Kravařsku patří „zcela jistě“.",
                  "H. Schulig (1908) počítá ke Kravařsku Odry, Jakubčovice, Loučky a Tošovice však ne.",
                  "J. Ullrich k němu řadí většinu Oderska (L. Kučerová 2016, s. 27).",
                  "Podle Z. Vachové (1980) rozšířil o Odry s nejbližším okolím Beckovo vymezení z roku 1854 i J. Mňuk.",
                  "R. Jeřábek popisuje Kravařsko kolem Oder, Nového Jičína a Příbora.",
                  "Krajanský spolek pokládá za nejzápadnější obec Kravařska Heřmánky, podle hranice bývalého soudního okresu Odry; Lipnou řadí "
                  "jen k širšímu pojetí a Vítkov uvádí jako sousední město."]),
                ("Odersko je sporné, nebo patří k Jeseníkům",
                 ["J. G. Meinert měl podle L. Kučerové (2016) pochybnosti u Oder, Fulneku i Nového Jičína.",
                  "J. Beck (1854) Odry v soupisu obcí Kravařska nemá.",
                  "R. Malach a M. Válka (2015) řadí Odry na mapě k Jesenicku."])]),
            ("Východ: Příbor, Štramberk a Ženklava", [
                ("Ke Kravařsku",
                 ["Kniha Moravské Kravařsko (Příbor 1898, s. 30) klade Příbor do Kravařska i v užším smyslu.",
                  "J. Ullrich počítal k jeho horské části Štramberk, Ženklavu a Životice.",
                  "Bývalá jazyková hranice vedla podle databáze německých hřbitovů Cimiterium přes Mošnov, Skorotín, Sedlnici a Ženklavu."]),
                ("K Lašsku",
                 ["Z. Jelínková (NÚLK, Lašsko, s. 3–4) zahrnuje do Lašska okolí Kopřivnice, Štramberka, Příbora, Nového i Starého Jičína "
                  "a píše, že se u Nového Jičína a Příbora v některých případech překrývá s Kravařskem.",
                  "R. Jeřábek uvádí Příbor u obou oblastí."])])],
        mapy=["**Malach–Válka 2015:** Odry, Heřmánky a dalších osm katastrů Oderska a Hranicka je v Jesenicku, okolí Příbora a Štramberka v Lašsku.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** plocha Kravařska přechází v Lašsko, dělí je bývalá jazyková hranice. Odry leží mimo ni, "
              "Příbor a Štramberk na straně Lašska.",
              "**J. Bayer (první polovina 19. století):** Kravařsko kreslí jako smíšené území vedle Vasrpoláků na severu."],
        vyrez=(["@Kravařsko", "k:Štramberk", "k:Příbor", "k:Lipná|Přerov"], 5),
        ku=[(["709085"], "Kravařsko (Jurende 1809, Schulig 1908, Jeřábek); chybí u Becka 1854, u Meinerta sporné"),
            (["656500"], "nejzápadnější obec podle krajanského spolku"),
            (["626872", "638552", "638544", "662682", "724815", "709158"], "v soupisu Oderska krajanského spolku"),
            (["656518", "656534", "767786"], "v soupisu Oderska krajanského spolku; podle H. Schuliga (1908) ke Kravařsku nepatří"),
            (["684112"], "jen v širším pojetí (krajanský spolek)"),
            (["782998"], "sousední město (krajanský spolek)"),
            (["635448", "707414"], "u Meinerta sporné"),
            (["735329"], "Kravařsko (Moravské Kravařsko 1898); u Jeřábka v obou oblastech"),
            (["764116"], "horská část Kravařska (Ullrich); Lašsko (Jelínková)"),
            (["796409"], "horská část Kravařska (Ullrich), bod jazykové hranice"),
            (["699934", "748561", "747009"], "bod bývalé jazykové hranice"),
            (["755036"], "okolí i u Jelínkové v Lašsku; u Válka ve Valašsku")]),
    dict(
        kod="10_lassko_tesinsko", cislo="10", nazev="Lašsko a Těšínsko: Frýdecko",
        uvod="Řeka Ostravice byla hranicí Moravy a Slezska. Frýdek a horní povodí Morávky leží na slezské straně, národopisné práce je ale "
             "často počítají k Lašsku. Sporné je i samo Lašsko: zda jde o svébytnou oblast a jak daleko sahá.",
        nazory=[("Frýdek, Dobrá, Morávka a okolí", [
            ("K Lašsku",
             ["Z. Jelínková (NÚLK, Lašsko, s. 3–4) vede hranici Lašska kolem Morávky, Pražma a Dobré k Frýdku-Místku a Sedlištím.",
              "R. Jeřábek (Vlastivěda moravská 2000, s. 25–26) k Lašsku počítá Frýdecko-Místecko a přilehlou část těšínského Slezska."]),
            ("K Těšínskému Slezsku",
             ["Tance těšínského Slezska popisuje NÚLK (Slezsko) na území mezi Odrou, Ostravicí a státní hranicí, tedy včetně pravého "
              "břehu Ostravice.",
              "R. Malach a M. Válka (2015) vedou hranici regionů po zemské hranici na Ostravici."])]),
            ("Co je Lašsko", [
                ("Menší oblast mezi Ostravou a Frenštátem",
                 ["Z. Jelínková ho dělí na valašsko-lašské pomezí, horské Lašsko a nížinné Lašsko.",
                  "R. Jeřábek uvádí okolí Kopřivnice, Příbora, Frýdku a Místku, Ostravy a Frýdlantu, zčásti Štrambersko a Frenštátsko."]),
                ("Umělé jméno z literatury",
                 ["Podle R. Jeřábka se název oblasti objevuje až na přelomu 19. a 20. století a místní lidé si Laši běžně neříkali; slovo "
                  "bylo spíš posměšné.",
                  "Jméno Laši je doložené už v těšínském urbáři z 18. století, tam ale jde o obyvatele nížin na Těšínsku."]),
                ("Rozsáhlé Lachy až k horní Visle",
                 ["J. Vochala v meziválečné a poválečné době ztotožňoval Lachy s celým územím východně od Sudet až po horní Povislí. "
                  "R. Jeřábek to odmítá."]),
                ("Území lašského nářečí",
                 ["F. Bartoš (Dialektologie moravská 1886) k lašskému nářečí počítá Opavsko, část Těšínska, pruské Slezsko a okolí Frenštátu, "
                  "Štramberka, Příbora, Ostravy, Místku a Frýdlantu."])]),
            ("Vasrpoláci na severu", [
                ("Smíšené obyvatelstvo na česko-polsko-německém pomezí",
                 ["Mapa J. Bayera z první poloviny 19. století je kreslí od podhůří Jeseníků za Ostravici.",
                  "R. Jeřábek je pokládá spíš za jazykovou skupinu, která z národopisné mapy zmizela."])])],
        mapy=["**Malach–Válka 2015:** 25 katastrů, které jsou tady v Lašsku, má v Těšínském Slezsku: Frýdek, Dobrou, Sedliště, Morávku, "
              "Pražmo a Raškovice, ale i Bašku, Pržno a Staré Hamry. Mezi obyvateli Těšínského Slezska jmenuje legenda i Lachy a Vodopoláky.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Lašsko má plochu po obou stranách Ostravice, těšínské Slezsko je jen jménem."],
        vyrez=(["k:Frýdek", "k:Morávka", "k:Staré Hamry 1", "k:Vratimov", "k:Sedliště ve Slezsku", "k:Příbor", "k:Horní Těrlicko"], 4),
        ku=[(["k:Frýdek", "k:Sedliště ve Slezsku", "k:Dobrá u Frýdku-Místku", "k:Morávka", "k:Pražmo"], "na hranici Lašska u Jelínkové; "
             "pravý břeh Ostravice, NÚLK i u těšínského Slezska"),
            (["k:Raškovice", "k:Nošovice", "k:Krásná pod Lysou Horou"], "podle polohy uvnitř přibližné hranice Jelínkové"),
            (["k:Vyšní Lhoty"], "uvnitř hranice Lašska jen podle polohy; zápis tance v užším Těšínsku (NÚLK, Slezsko, s. 76)"),
            (["k:Místek", "k:Příbor", "k:Frýdlant nad Ostravicí"], "Lašsko (Bartoš, Jeřábek, Jelínková)"),
            (["k:Vratimov"], "pravý břeh Ostravice")]),
    dict(
        kod="11_opavsko", cislo="11", nazev="Opavsko, Hlučínsko a Klimkovsko",
        podklady=[("../cesko/okraje.md", "oddíl Morava a Slezsko")],
        uvod="Opavské Slezsko prameny berou jako jednu oblast se třemi částmi, nebo z něj vyčleňují Hlučínsko. Různě vidí i okraje: české obce "
             "u Studénky a Spálova a Krnovsko a Vítkovsko, kde se po roce 1945 vyměnilo obyvatelstvo.",
        nazory=[("Vnitřní dělení", [
            ("Jedna oblast se třemi částmi",
             ["H. Podešvová (podle NÚLK, Slezsko, s. 9) dělí Opavsko na užší Opavsko, Hlučínsko na levém břehu Opavy a Klimkovsko. Rozdíly "
              "jsou podle ní malé a hlavně v kroji, oblast je v tanci, písni a zvycích neobyčejně jednotná.",
              "Jméno Opavsko se podle ní jako národopisný pojem užívá až po roce 1945."]),
            ("Hlučínsko zvlášť",
             ["R. Malach a M. Válka (2015) mají Hlučínsko na mapě jako samostatný region.",
              "Území bylo v letech 1742–1920 součástí Pruska, zatímco Opavsko zůstalo u Rakouska."])]),
            ("Okraje", [
                ("Studénka a Pustějov k Opavsku",
                 ["Podle H. Podešvové mají opavskou lidovou kulturu, i když je od Opavska dělí pruh nově osídleného území kolem Bílovce.",
                  "R. Malach a M. Válka (2015) mají obě obce v Kravařsku, H. Schulig (1908, s. 335) k němu počítá Studénku."]),
                ("Spálovsko k severní Hané",
                 ["H. Podešvová píše, že ostrov českých obcí kolem Spálova se blíží severohanácké kultuře."]),
                ("Krnovsko a Vítkovsko bez zařazení",
                 ["Bývalé okresy Krnov a Vítkov označuje H. Podešvová za etnograficky neidentifikovatelné. Po válce "
                  "byly nově osídlené.",
                  "Na mapě Malacha a Války patří Krnovsko k regionu Krnovsko – Osoblažsko a Vítkovsko k Jesenicku."])])],
        mapy=["**Malach–Válka 2015:** Hlučínsko má stejný rozsah jako na této mapě, Opavské Slezsko se liší u osmi okrajových katastrů.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** opavské Slezsko je na mapě jen jménem, bez plochy."],
        vyrez=(["@Opavské Slezsko", "@Hlučínsko", "k:Studénka nad Odrou", "k:Spálov"], 4),
        ku=[(["k:Klimkovice"], "Klimkovsko (Podešvová)"),
            (["k:Hlučín", "k:Bolatice"], "Hlučínsko (Podešvová; Malach–Válka)"),
            (["k:Studénka nad Odrou", "k:Pustějov"], "opavská lidová kultura (Podešvová)"),
            (["k:Spálov"], "blíží se severohanácké kultuře (Podešvová)"),
            (["k:Vítkov", "k:Krnov-Horní Předměstí"], "etnograficky neidentifikovatelné okresy (Podešvová)"),
            (["k:Holasovice", "k:Polanka nad Odrou"], "krajní body Opavska (Podešvová)")]),
    dict(
        kod="12_jablunkovsko", cislo="12", nazev="Jablunkovsko a Goralé",
        uvod="Horské obce kolem Jablunkova na pomezí Slezska, Polska a Slovenska obývají Goralé. Prameny je popisují buď jako samostatnou "
             "skupinu, nebo jako horskou část Těšínska.",
        nazory=[("", [
            ("Samostatná goralská oblast",
             ["R. Jeřábek má na mapě (Národopisná encyklopedie 2007) na Jablunkovsku vlastní plochu Goralů.",
              "Z. Jelínková (NÚLK, Slezsko) popisuje goralskou oblast zvlášť podle tance ověnžok, který se tančil v Hrčavě, v dalších "
              "obcích na Jablunkovsku a u polských Goralů."]),
            ("Část Těšínského Slezska",
             ["Tatáž práce zahrnuje Jablunkovsko do tanců těšínského Slezska jako jeho horskou část, vedle užšího Těšínska, Třinecka "
              "a Orlovska.",
              "R. Malach a M. Válka (2015) mají na mapě jen region Těšínské Slezsko, Goraly ale v legendě jmenují mezi jeho obyvateli."])])],
        mapy=["**Malach–Válka 2015:** celé Jablunkovsko má v Těšínském Slezsku.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** kolem Jablunkova je plocha Goralů, ostatní Těšínsko je jen jménem."],
        vyrez=(["Jablunkov", "Hrčava", "Mosty u Jablunkova", ("Bukovec", "Frýdek-Místek"), "Třinec"], 3),
        ku=[(["k:Hrčava"], "ověnžok, tanec Goralů (Jelínková)"),
            (["k:Jablunkov"], "horská část Těšínska (Jelínková); vlastní měšťanský kroj odlišný od goralského (Národopisná encyklopedie, s. 916)"),
            (["k:Mosty u Jablunkova"], "goralská oblast (Jelínková); horská část Těšínska")]),
    dict(
        kod="13_podyji_dacicko", cislo="13", nazev="Podyjí a Dačicko",
        podklady=[("../cesko/okraje.md", "oddíl Morava a Slezsko")],
        uvod="Pás podél rakouské hranice od Slavonic přes Znojmo po Mikulov měl do roku 1945 převážně německé obyvatelstvo. Prameny se liší "
             "v tom, zda ho vůbec popisují jako oblast, kam patří české obce mezi ním a kde začíná Horácko a Slovácko.",
        nazory=[("Celé Podyjí", [
            ("Samostatný region",
             ["R. Malach a M. Válka (2015) mají na mapě region Podyjí.",
              "J. Pešta (Plošný průzkum lidové architektury, NPÚ 2014, s. 79) popisuje Podyjí jako celek ze Znojemska, Vranovska a Mikulovska."]),
            ("Území bez vlastního jména",
             ["R. Jeřábek (Vlastivěda moravská 2000, s. 15) píše o německém osídlení v úzkém pruhu od Slavonic ke Znojmu a v širším pásu "
              "v Dyjskosvrateckém úvalu téměř k Brnu a Břeclavi; jako národopisnou oblast ho nepojmenovává."])]),
            ("Dačicko a Jemnicko", [
                ("K Horácku",
                 ["Z. Jelínková (NÚLK, Horácko, s. 4) spojuje Telečsko, Dačicko a Jemnicko do jednoho celku se silnými jihočeskými vlivy.",
                  "J. Pešta (s. 77) jmenuje Dačicko u jižního Horácka.",
                  "Muzeum v Dačicích dokládá horácký ženský oděv ještě kolem roku 1920 v Chlumci."]),
                ("Pohraniční obce k německému pásu",
                 ["Slavonicko a obce v okolí Cizkrajova, Peče, Starého Hobzí a Českého Rudolce leží na mapě Malacha a Války "
                  "za hranicí německy mluvícího obyvatelstva; souvislé německé osídlení od Slavonic ke Znojmu popisuje i R. Jeřábek."])]),
            ("České obce u Znojma (Přímětice, Plaveč, Hluboké Mašůvky)", [
                ("Ke skupině s Moravskokrumlovskem a Moravskobudějovickem",
                 ["Z. Jelínková je spojuje zvyky, krojem a tancem s jižní částí Podhorácka.",
                  "R. Malach a M. Válka (2015) mají Přímětice, dnes část Znojma, v Podhorácku; na této mapě jsou v Podyjí."])])],
        mapy=["**Malach–Válka 2015:** Valticko, Lednice, Hustopeče a Popice (10 katastrů, které jsou tady ve Slovácku) jsou v Podyjí. Velké Němčice, "
              "Vranovice, Přibice a Smolín leží v přechodném pásu mezi Slováckem a Podhoráckem, čtyři katastry u Dačic v Horácku.",
              "**R. Jeřábek (Národopisná encyklopedie 2007):** Podyjí na mapě plochu nemá, jsou v něm jen německá jména obyvatel (Thayaner, Südmährer). "
              "Horácko sahá přes Dačicko a Jemnicko až ke Slavonicím."],
        vyrez=(["@Podyjí"], 6),
        ku=[(["k:Dačice", "k:Jemnice"], "s Telečskem jeden celek (Jelínková)"),
            (["k:Chlumec u Dačic"], "horácký oděv kolem roku 1920 (muzeum v Dačicích)"),
            (["k:Slavonice", "k:Cizkrajov", "k:Peč", "k:Staré Hobzí", "k:Český Rudolec"], "německé osídlení do roku 1945"),
            (["k:Přímětice", "k:Plaveč", "k:Hluboké Mašůvky"], "české osídlení spřízněné s Moravskokrumlovskem (Jelínková)"),
            (["k:Znojmo-město", "k:Vranov nad Dyjí", "k:Mikulov na Moravě"], "Znojemsko, Vranovsko a Mikulovsko (Pešta)"),
            (["k:Valtice", "k:Lednice na Moravě", "k:Hustopeče u Brna", "k:Popice"], "Slovácko, u Malacha a Války Podyjí"),
            (["k:Velké Němčice", "k:Vranovice nad Svratkou"], "u Malacha a Války přechodný pás Slovácka a Podhorácka")]),
]

SU = sporna_uzemi.Sporna(
    MAPA, BODY, cteni=[("MalachValka2015", "Malach–Válka")], cteni_hlavicka=CTENI_HLAVICKA,
    cteni_pozn="; malý podíl často znamená přechodný pás, který mapa kreslí šrafou",
    uvod="Území, na jejichž zařazení se prameny o národopisném členění Moravy a Slezska neshodnou. U každého jsou jednotlivé názory: "
         "kdo je zastává a o co se opírají, a co ukazují mapy jiných autorů. Pořadí názorů nevyjadřuje jejich váhu. Mapa musí každý katastr "
         "zařadit jen jednou; jak je nakreslený, uvádí detail a sloupec „v mapě“. Okraje Slovácka popisuje "
         "[přehled u jeho mapy](../../slovacko/sporne_body/PREHLED.md).")

if __name__ == "__main__":
    SU.hlavni(sys.argv[1:])
