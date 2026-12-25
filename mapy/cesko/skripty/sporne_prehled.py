#!/usr/bin/env python3
"""Sporná území Čech: texty (názory pramenů a doklady), detailní mapy a sporne_body/PREHLED.md.

Formát seznamu BODY a pravidla pro texty popisuje skripty/sporna_uzemi.py. Moravu a Slezsko popisuje mapa `morava`.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/cesko/skripty/sporne_prehled.py [kód území ...]
Bez kódu nakreslí detaily všech území do sporne_body/mapy/; přehled se zapíše vždy.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "skripty"))
import katalog
import sporna_uzemi

MAPA = katalog.mapa_skriptu(__file__)

CTENI_HLAVICKA = [
    "# Strojové čtení mapy J. Vařeky, Národopisné oblasti Čech (Národopisná encyklopedie 2007), po katastrech",
    "# (skripty/cti_mapy.py). Jen katastry, které přehled a web ukazují u sporných území; plné čtení zůstává u autora.",
    "# Orientační: mapa je v malém měřítku a vybarvených má jen osm oblastí, sloupec *_podil = podíl převažující barvy.",
    "# Šrafované hornické celky a čtyři katastry na okraji barevné plochy (Klenčí pod Čerchovem, Chodov u Domažlic, Pištín, Dívčice)",
    "# jsou doplněné ručně. Nejsou to údaje autora mapy; licence projektu se na tyto sloupce nevztahuje.",
]

# Ruční doplnění: šrafované hornické celky vycházejí ve strojovém čtení jako místo bez barvy.
SRAFY = {**dict.fromkeys(["Chomutov I", "Dolní Litvínov", "Most I", "Duchcov", "Teplice", "Ústí nad Labem"], "hornický revír (šrafa)"),
         "Sokolov": "Chebsko, hornický celek (šrafa)",
         # body na samém okraji plochy, které čtení po katastrech mine
         "Klenčí pod Čerchovem": "Chodsko", "Chodov u Domažlic": "Chodsko", "Pištín": "Blata", "Dívčice": "Blata"}

BODY = [
    dict(
        kod="01_chodsko", cislo="1", nazev="Chodsko",
        podklady=[("chodsko.md", "celý"), ("okraje.md", "Další kontrola vybarvených jader")],
        uvod="Jméno Chodsko se podle Národopisné encyklopedie objevuje až ve 2. polovině 19. století a každý jím myslel něco jiného: jedenáct "
             "vsí s výsadami strážců hranice, celé někdejší trhanovské panství, nebo kraj se společným nářečím a krojem v širokém okolí Domažlic.",
        nazory=[("", [
            ("Jen jedenáct výsadních vsí",
             ["Encyklopedie (s. 305) uvádí jako původní význam pět horních vsí (Postřekov, Klenčí pod Čerchovem, Chodov, Újezd, Draženov) "
              "a šest dolních (Mrákov, Klíčov, Tlumačov, Stráž a stranou ležící Pocinovice a Chodská Lhota)."]),
            ("I mladší vsi trhanovského panství",
             ["Podle téhož hesla se k Chodsku zpravidla počítaly i české vsi založené až v novověku: Pec, Díly a Nový Klíčov."]),
            ("Širší okolí Domažlic a Kdyňsko",
             ["Encyklopedie: jméno se postupně rozšířilo na vsi, které k chodskému území historicky nepatřily, ale měly stejné rysy kultury, "
              "hlavně nářečí. Jmenuje Luženice, Pasečnici a okolí Kdyně a dodává, že se pojem tím stal neurčitým, protože kroj, stavby "
              "i nářečí mají různý rozsah.",
              "J. Pešta (Plošný průzkum lidové architektury a venkovských sídel, NPÚ 2014, s. 56) vymezuje oblast nejbližším okolím Domažlic, podhůřím Českého lesa a Kdyňskem.",
              "Podle hesla o chodském kroji se jeho starší formy nosily na větším území, které vymezuje bulácké nářečí; "
              "zasahovalo na Horšovskotýnsko, Staňkovsko a do okolí Kdyně."]),
            ("„Velké Chodsko“ od Plané k Prachaticům",
             ["Návrh spisovatele J. Vrby. Podle encyklopedie se neujal."])]),
            ("Tachovsko a Přimdsko", [
                ("Strážní služba bez vazby na národopisné Chodsko",
                 ["E. Maur (studie o tachovském urbáři, s. 109–110) dokládá strážní službu v 16. století v Zadním Chodově, Písařově Vesci "
                  "a Žebrácích; jména Chodský Újezd, Maršovy Chody a Chodová Planá odkazují na starší vazbu.",
                  "Historie města Přimdy vypočítává devět vsí tamních Chodů.",
                  "Encyklopedie v hesle Chodové (s. 304) počítá k původním chodským vsím i Tachovsko a Přimdsko; tamní Chodové se podle ní "
              "v 16. století poněmčili. Heslo Chodsko je k národopisné oblasti neřadí."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** tmavší barvou odlišuje jádro s většinou výsadních vsí, světlejší širší oblast. Na severu "
              "sahá ke Staňkovu, na jihovýchodě zabírá i několik katastrů u Klatov.",
              "**Kartografie Praha:** Chodsko je jen napsané jménem uvnitř Pošumaví."],
        vyrez=(["#Chodsko", "k:Horšovský Týn"], 5),
        ku=[(["k:Postřekov", "k:Klenčí pod Čerchovem", "k:Chodov u Domažlic", "k:Újezd u Domažlic", "k:Draženov"], "horní výsadní vsi"),
            (["k:Mrákov", "k:Klíčov u Mrákova", "k:Tlumačov u Domažlic", "k:Stráž u Domažlic", "k:Pocinovice", "k:Chodská Lhota"],
             "dolní výsadní vsi"),
            (["k:Pec|Domažlice", "k:Díly|Domažlice"], "mladší vsi trhanovského panství"),
            (["k:Luženice", "k:Pasečnice"], "širší Chodsko podle nářečí a kultury (encyklopedie)"),
            (["k:Podzámčí", "k:Kdyně"], "Kdyňsko, u Pešty součást Chodska"),
            (["k:Staňkov-město", "k:Horšovský Týn"], "dosah starších forem kroje a buláckého nářečí")]),
    dict(
        kod="02_chebsko", cislo="2", nazev="Chebsko",
        podklady=[("bila_mista.md", "Západ a severozápad")],
        uvod="Chebsko (Egerland) byl kraj s německým obyvatelstvem, proslulý hrázděnými statky a krojem. Jeho rozsah závisí na tom, zda se "
             "vychází ze staveb, z kroje, nebo z povědomí vysídlených obyvatel.",
        nazory=[("", [
            ("Jádro kolem Chebu a Františkových Lázní",
             ["Národopisná encyklopedie (s. 297) sem klade střed oblasti s převahou návesních sídel.",
              "J. Pešta (2014, s. 61) mluví o nevelkém regionu a na Sokolovsku a Mariánskolázeňsku vidí jen ohlasy chebského hrázdění."]),
            ("Širší Chebsko podle staveb",
             ["Encyklopedie vede hranici přes Tři Sekery, Mariánské Lázně, Lázně Kynžvart, severozápadní úpatí Slavkovského lesa, Kostelní "
              "Břízu, Loket, Vřesovou, Krajkovou, Luby, Skalnou a Skalku."]),
            ("Egerland krajanských spolků",
             ["Krajanské členění ženských krojů, stanovené koncem 30. let 20. století při obnově kroje, má osm okrsků. Patří k nim i Ašsko, Kraslice s Nejdkem, Tachov s Přimdou a Borem "
              "a Horšovskotýnsko.",
              "Encyklopedie popisuje, že regionální povědomí trvá u vysídlených obyvatel mimo Chebsko. Krojové mapy spolků zachycují i obnovu krojů "
              "ve 20. století."])]),
            ("Ašsko", [
                ("Zvláštní oblast",
                 ["Encyklopedie u hesla chebský dům Ašsko výslovně vyjímá.",
                  "Pešta (s. 62) ho spojuje se Smrčinami a Krušnými horami.",
                  "Krajanské členění uvádí ašský kroj samostatně."]),
                ("Spolu s Chebskem",
                 ["Lidové tance I probírají Ašsko v jednom oddílu s Chebskem, Sokolovskem a Karlovarskem.",
                  "Krajanské členění ho počítá k Egerlandu jako jeden z osmi okrsků."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** Chebsko má jádro mezi Skalnou, Chebem a Starým Hrozňatovem a širší oblast, která "
              "zasahuje na Mariánskolázeňsko a k Hazlovu. Okolí Sokolova v ní šrafuje jako hornický a dělnický celek.",
              "**Kartografie Praha:** Chebsko je jen napsané jménem uvnitř Západních Čech, Ašsko je bez barvy."],
        vyrez=(["#Chebsko", "k:Tři Sekery u Kynžvartu", "k:Mariánské Lázně", "k:Aš", "k:Kraslice"], 5),
        ku=[(["k:Cheb", "k:Františkovy Lázně"], "střed oblasti"),
            (["k:Tři Sekery u Kynžvartu", "k:Mariánské Lázně", "k:Lázně Kynžvart", "k:Kostelní Bříza", "k:Loket", "k:Vřesová", "k:Krajková",
              "k:Luby I", "k:Skalná", "k:Skalka u Hazlova"], "okraj širšího Chebska podle encyklopedie"),
            (["k:Sokolov"], "ohlasy chebského hrázdění (Pešta); okolí města i jako hornický region, viz území 4"),
            (["k:Aš"], "samostatný ašský kroj; mimo oblast chebského domu"),
            (["k:Kraslice", "k:Nejdek"], "společný kroj v krajanském členění Egerlandu")]),
    dict(
        kod="03_plzensko", cislo="3", nazev="Plzeňsko",
        podklady=[("okraje.md", "Další kontrola vybarvených jader")],
        uvod="Pod jménem Plzeňsko se rozumí dvě různě velká území: vsi, které patřily městu Plzni, nebo velký kraj asi o pěti stech obcích.",
        nazory=[("", [
            ("Užší Plzeňsko: vsi městského panství",
             ["Národopisná encyklopedie (s. 748–749) ho zhruba ztotožňuje s někdejším panstvím královského města. Mělo jednotnou kulturu "
              "s bohatým krojem a zděnými statky, například v Božkově, Černicích a Koterově.",
              "Lidové tance I uvádějí, že městu patřilo 31 velkých vesnic."]),
            ("Širší Plzeňsko s podoblastmi",
             ["Encyklopedie k němu počítá asi 500 obcí a dělí ho na okolí Plas a Kralovic, Rokycansko s Radnickem, Blovicko, Stříbrsko "
              "a Chotěšovsko.",
              "Vliv Plzně jako střediska podle hesla spojoval kraje, které se krojem lišily."])]),
            ("Jih a sever", [
                ("Jižní a severní Plzeňsko jako samostatné stavební oblasti",
                 ["J. Pešta (2014) popisuje zvlášť Plzeňsko (s. 58), jižní Plzeňsko s Klatovskem (s. 57) a severní Plzeňsko spolu "
                  "s Křivoklátskem a Rakovnickem (s. 48)."]),
                ("Rozhraní na západě a severu podle hrázdění",
                 ["Encyklopedie vede hranici hrázděných staveb do 2. poloviny 19. století přes Těhlovice, Všeruby, Manětín, Žihli, Vysokou "
                  "Libyni a Novou Ves."])]),
            ("Rokycansko", [
                ("K širšímu Plzeňsku", ["Tak ho řadí Národopisná encyklopedie."]),
                ("K Rakovnicku a Berounsku",
                 ["Pešta (s. 48) je podle staveb spojuje s Křivoklátskem a Rakovnickem, Lidové tance I podle tanců s Rakovnickem "
                  "a Berounskem."])]),
            ("Stříbrsko a Chotěšovsko", [
                ("K Plzeňsku i s německými obcemi",
                 ["Encyklopedie je počítá k širšímu Plzeňsku, i když byly po třicetileté válce z velké části poněmčené. V českém ostrůvku "
                  "u Stříbra se kroj a řeč zastavily na stavu z přelomu 18. a 19. století."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** jádro kolem Plzně odlišuje tmavší barvou. Širší plocha se s touto mapou z velké části "
              "kryje, části Stříbrska, Manětínska, Všerubska, Nepomucka a Rokycanska v ní chybí.",
              "**Kartografie Praha:** Plzeňsko je jen napsané jménem uvnitř Západních Čech."],
        vyrez=(["#Plzeňsko"], 5),
        ku=[(["k:Božkov", "k:Černice", "k:Koterov"], "užší Plzeňsko, vsi městského panství"),
            (["k:Plasy", "k:Kralovice u Rakovníka"], "širší Plzeňsko, plaská či kralovická část"),
            (["k:Rokycany", "k:Radnice u Rokycan"], "širší Plzeňsko, rokycansko-radnická část"),
            (["k:Blovice"], "širší Plzeňsko, blovická část"),
            (["k:Stříbro", "k:Chotěšov"], "širší Plzeňsko, z velké části poněmčené"),
            (["k:Všeruby u Plzně", "k:Manětín", "k:Žihle", "k:Vysoká Libyně"], "rozhraní hrázděných staveb")]),
    dict(
        kod="04_podkrusnohori", cislo="4", nazev="Podkrušnohoří a Poohří",
        podklady=[("bila_mista.md", "Západ a severozápad"), ("okraje.md", "Další kontrola vybarvených jader")],
        uvod="Podhůří Krušných hor mělo do roku 1945 převážně německé obyvatelstvo a od 19. století tu rostly doly a průmyslová města. "
             "Prameny se liší v tom, zda je oblastí celé podhůří, nebo jen hornický pás, a zda k němu patří zemědělské Poohří.",
        nazory=[("", [
            ("Hornický pás od Prunéřova po Ústí nad Labem",
             ["Národopisná encyklopedie (s. 753) popisuje pruh široký asi 10 km, na Mostecku až 15 km, přes Chomutov, Litvínov, Most, Bílinu, "
              "Duchcov a Teplice. Spojovala ho dělnická kultura od 2. poloviny 19. století.",
              "Druhý, malý region tvoří nejbližší okolí Sokolova.",
              "Heslo ho odlišuje od samotného hnědouhelného revíru, který se hlavně od poloviny 20. století rozšířil i do zemědělských vsí "
              "na Kadaňsku, Chomutovsku a Teplicku."]),
            ("Celé podhůří Krušných hor",
             ["Totéž heslo začíná širším významem: oblast podhůří osídlená ve středověku německým obyvatelstvem.",
              "Přehledná mapa Kartografie Praha kreslí Podkrušnohoří jako souvislý pás od Klášterce nad Ohří po Ústí nad Labem."])]),
            ("Žatecko, Podbořansko a Poohří", [
                ("V jedné stavební oblasti s podkrušnohorskými pánvemi",
                 ["J. Pešta (2014, s. 63) je popisuje spolu s pánvemi jako přilehlé oblasti; ke znakům řadí velké hrázděné domy a stavby pro chmel. "
                  "V samotných pánvích se lidové stavby většinou nedochovaly."])]),
            ("Horský hřeben", [
                ("Zvlášť, jako pohraniční pásmo",
                 ["Pešta (s. 62) popisuje Krušné hory se Smrčinami samostatně, s patrovými hrázděnými a obkládanými domy."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** Podkrušnohoří je napsané jménem od Karlových Varů po Ústí nad Labem. Plochu "
              "má jen šrafovaný severočeský hnědouhelný revír mezi Chomutovem a Ústím.",
              "**Kartografie Praha:** pás má stejnou barvu jako Západní Čechy a navazuje na ně; Žatec leží mimo něj."],
        vyrez=(["@Podkrušnohoří", "k:Podbořany", "k:Žatec"], 5),
        ku=[(["k:Prunéřov", "k:Chomutov I", "k:Dolní Litvínov", "k:Most I", "k:Bílina", "k:Duchcov", "k:Teplice", "k:Ústí nad Labem"],
             "hornický pás podle encyklopedie"),
            (["k:Kadaň"], "zemědělské Kadaňsko mimo hornický pás"),
            (["k:Žatec", "k:Podbořany"], "Poohří s chmelařskými stavbami (Pešta)"),
            (["k:Vejprty"], "horské pohraničí (Pešta)")]),
    dict(
        kod="05_podkrkonosi_jicinsko", cislo="5", nazev="Podkrkonoší, Jičínsko a Hořicko",
        podklady=[("vychodni_cechy.md", "Jičínsko, Hořicko a hradecké Polabí"), ("bila_mista.md", "Sever, Pojizeří a Podkrkonoší")],
        uvod="Severní okraj Podkrkonoší přechází do Krkonoš, jižní do Českého ráje a Polabí. Prameny se neshodnou, zda Jičínsko, Hořicko "
             "a Sobotecko patří k Podkrkonoší, nebo jsou oblastmi samy pro sebe.",
        nazory=[("Jižní mez Podkrkonoší", [
            ("Po linii Lomnice nad Popelkou – Nová Paka – Dvůr Králové – Úpice",
             ["Národopisná encyklopedie (s. 752) tak vede jižní okraj zhruba po čtyřech městech. K jejím znakům patří roubené stavby "
              "s bohatě zdobenou lomenicí, malovaný nábytek a kroj."]),
            ("Podkrkonoší spolu s Českým rájem",
             ["J. Pešta (2014, s. 70) popisuje horní Pojizeří, podhůří Krkonoš a Český ráj jako jednu stavební oblast; příkladem je dům "
              "z Karlova na Jičínsku. Lomenice jsou nejlépe zachované na Novopacku a Lomnicku.",
              "Zvláštní ostrov v ní tvoří patrové domy kolem Sobotky."])]),
            ("Jičínsko a Hořicko", [
                ("Vlastní taneční oblasti",
                 ["H. Laudová (Lidové tance III, s. 4) je označuje za osobité taneční oblasti a uvádí k nim střediska Sobotku, Železnici, "
                  "Miletín a Lázně Bělohrad. V soupisu mají společný oddíl oddělený od Podkrkonoší."]),
                ("Sobotecko k Pojizeří podle tance",
                 ["Svazek Lidových tanců ze středních Čech řadí mazurku ze Sobotky a Staňkovy Lhoty do oddílu Podještědí a Pojizeří "
                  "(E.5, s. 105).",
                  "Pešta (s. 69) k tamním patrovým domům přirovnává i dům na Sobotecku, samo Sobotecko ale řadí k Českému ráji (s. 70)."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** Podkrkonoší je menší než na této mapě. Bez barvy nechává 111 ze zdejších "
              "259 katastrů, hlavně u Dvora Králové, Trutnova a Úpice. Značky Lomnice nad Popelkou a Úpice leží na samém okraji plochy.",
              "**Kartografie Praha:** Podkrkonoší tvoří společnou plochu s Podorlickem, Jičínsko a Hořicko jsou bez barvy."],
        vyrez=(["#Podkrkonoší", "k:Sobotka", "k:Hořice v Podkrkonoší"], 5),
        ku=[(["k:Lomnice nad Popelkou", "k:Nová Paka", "k:Dvůr Králové nad Labem", "k:Úpice"], "jižní mez Podkrkonoší podle encyklopedie"),
            (["k:Paseky nad Jizerou"], "dílna malovaného nábytku v hesle Podkrkonoší"),
            (["k:Jičín", "k:Železnice", "k:Zámezí"], "Jičínsko, vlastní taneční oblast"),
            (["k:Hořice v Podkrkonoší", "k:Miletín", "k:Cerekvice nad Bystřicí"], "Hořicko, vlastní taneční oblast"),
            (["k:Lázně Bělohrad"], "středisko Jičínska a Hořicka (Laudová)"),
            (["k:Sobotka", "k:Staňkova Lhota"], "s Jičínskem i v oddílu středních Čech")]),
    dict(
        kod="06_hradecke_polabi", cislo="6", nazev="Hradecké Polabí",
        podklady=[("vychodni_cechy.md", "Jičínsko, Hořicko a hradecké Polabí"), ("bila_mista.md", "Střed a východ")],
        uvod="U Polabí se prameny shodnou na nížině podél řeky, ale ne na tom, jak daleko na sever a na východ sahá. Nejasné je hlavně "
             "Bydžovsko, Kopidlensko a okolí Hradce Králové.",
        nazory=[("", [
            ("Hradecké Polabí jako součást Polabí",
             ["H. Laudová (Lidové tance III, s. 4) popisuje pás polabské nížiny, do kterého počítá „Bydžov“, Nechanice, Kopidlno a zázemí Hradce.",
              "J. Pešta (2014, s. 45) spojuje Hradecko s Polabím i podle staveb a počítá k němu také povodí Cidliny a Mrliny."]),
            ("Západ Pardubicka a Přeloučsko s jedním typem tanců",
             ["Laudová (s. 4) je spojuje jedním typem tanců i s Bohdanečskem a připomíná, že do poloviny 19. století patřily k Chrudimskému kraji.",
              "V jejím soupisu mají Hradecko a Pardubicko společný oddíl."])]),
            ("Smidary", [
                ("Na rozhraní dvou oblastí",
                 ["Poznámka k tanci A.2 v Lidových tancích (III, s. 19) klade Smidary na pomezí Hořicka a Bydžovska a upozorňuje, že zmínka "
                  "o jarmarku v písni ještě neurčuje, kde se tančilo."])]),
            ("Jaroměř a Smiřice", [
                ("K Hradecku a Pardubicku",
                 ["Laudová zařadila vrták z Jaroměře do oddílu Královéhradecko a Pardubicko (B.3). Ke Smiřicím přímý doklad chybí, "
                  "tamní paměti dokládají jen polohu v labské rovině."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** Polabí je napsané jménem bez vybarvené plochy.",
              "**Kartografie Praha:** Polabí sahá od Podřipska po Pardubicko, Hradec Králové a Bydžovsko jsou mimo něj."],
        vyrez=(["k:Kopidlno", "k:Nechanice", "k:Jaroměř", "k:Pardubice", "k:Městec Králové"], 6),
        ku=[(["k:Kopidlno", "k:Nechanice"], "hradecké Polabí (Laudová)"),
            (["k:Nový Bydžov"], "hradecké Polabí; pramen píše jen „Bydžov“"),
            (["k:Smidary"], "pomezí Hořicka a Bydžovska"),
            (["k:Hradec Králové"], "střed hradeckého Polabí"),
            (["k:Jaroměř", "k:Smiřice"], "labská rovina severně od Hradce"),
            (["k:Pardubice", "k:Přelouč", "k:Lázně Bohdaneč"], "Pardubicko, Přeloučsko a Bohdanečsko s jedním typem tanců")]),
    dict(
        kod="07_kozacko_blata", cislo="7", nazev="Kozácko a severní okraj Blat",
        podklady=[("jizni_cechy.md", "Kozácko a severní okraj Blat")],
        uvod="Mezi Táborem a Soběslaví se stýkal kozácký a blatský kroj. Hranici popsali tři autoři v devátém ročníku Českého lidu a každý "
             "ji vedl trochu jinudy.",
        nazory=[("Kudy vedl okraj kozáckého kroje", [
            ("Přes Radimovice, Malšice, Hlavatce a Želeč k Doubí",
             ["F. Lego (Český lid IX, s. 45) vede okraj přes Hlavatce, Vyhnanice, Budov, Třebešice, Čenkov, Malšice, Dražičku, Libějice, "
              "Radimovice, Planou, Doubí, Třebiště a Želeč."]),
            ("Přes Roudnou, Brandlín a Budislav k Psárovu",
             ["V. Petrů (s. 211), rodák z Klenovic, vychází z vlastních vzpomínek. Od Roudné vede hranici na západ přes Třebiště a Želeč "
              "k Hlavatcům, na východ přes Doubí, Brandlín, Mirovice (polohu se nepodařilo určit), Dvorce a Budislav k Tříklasovicím a Psárovu."]),
            ("Podle dochovaných oděvů, i uvnitř jedné obce",
             ["E. Fryšová (s. 292) našla ve Skalici kroj blatský a na osmi samotách severně od ní kozácký. Kozáckou stranu dokládá "
              "i v Hlavatcích, Želči, Doubí a Krátošicích."]),
            ("Souhrn sedmnácti okrajových vsí",
             ["Národopisná encyklopedie (heslo Kozácko, s. 413–414) vychází ze všech tří článků a z práce M. Prunerové-Roudné. "
              "Hranice platí pro oděv v 19. století."])]),
            ("Roudná a Klenovice", [
                ("Kozácký kroj, tance z obou stran",
                 ["U Petrů začíná v Roudné kozácká strana. V roce 1952 tu V. Prokešová a M. Flíček zapsali párové kolečko, které H. Laudová zařadila "
                  "k Blatům (Lidové tance II, s. 59–60). Přibíračku, zapsanou roku 1953 také v Roudné, zařadila k Táborsku (s. 49–50).",
                  "Klenovice leží podle Petrů přímo na rozhraní, Mezná už na blatské straně."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** rozhraní vede podobně jako na této mapě, Kozácko na severozápadě "
              "Táborska je menší a na východě přesahuje k Černovicím. Značka Želeč leží uvnitř Kozácka.",
              "**Kartografie Praha:** Kozácko i Blata jsou jen jména uvnitř Povltaví."],
        vyrez=(["k:Radimovice u Tábora", "k:Psárov", "k:Klenovice u Soběslavi", "k:Bechyňská Smoleč", "k:Záluží u Budislavě", "k:Mezná u Soběslavi"], 3),
        ku=[(["k:Dražičky", "k:Malšice", "k:Čenkov u Malšic", "k:Vyhnanice", "k:Libějice", "k:Planá nad Lužnicí"], "okraj kozáckého kroje (Lego)"),
            (["k:Radimovice u Tábora", "k:Radimovice u Želče"], "Lego píše jen Radimovice; encyklopedie je určuje jako Radimovice u Tábora"),
            (["k:Hlavatce", "k:Želeč u Tábora", "k:Doubí nad Lužnicí"], "kozácká strana u všech tří autorů"),
            (["k:Třebiště"], "kozácká strana (Lego, Petrů)"),
            (["k:Třebelice", "k:Dudov"], "okraj kozáckého kroje (encyklopedie); Lego píše Třebešice a Budov"),
            (["k:Brandlín u Tučap", "k:Dvorce u Tučap", "k:Budislav", "k:Tříklasovice", "k:Psárov"], "okraj kozáckého kroje (Petrů)"),
            (["k:Krátošice"], "kozácká strana (Fryšová)"),
            (["k:Roudná nad Lužnicí"], "kozácký kroj (Petrů), blatské kolečko (1952)"),
            (["k:Skalice nad Lužnicí"], "ve vsi blatský kroj, na samotách kozácký (Fryšová)"),
            (["k:Klenovice u Soběslavi"], "rozhraní (Petrů)"),
            (["k:Mezná u Soběslavi"], "blatská strana (Petrů)"),
            (["k:Bechyňská Smoleč", "k:Myslkovice", "k:Záluží u Budislavě", "k:Březina u Deštné"], "severní okraj blatského kroje (encyklopedie)")]),
    dict(
        kod="08_blata", cislo="8", nazev="Rozsah jihočeských Blat",
        podklady=[("jizni_cechy.md", "Soběslavsko-veselská a třeboňská Blata, Zbudovská Blata")],
        uvod="Jádrem Blat jsou podle encyklopedie vsi u Soběslavi a Veselí nad Lužnicí. Prameny se liší v tom, jak široké okolí k nim "
             "připojují; nejširší vymezení sahá od Jindřichova Hradce po Netolice.",
        nazory=[("", [
            ("Soběslavsko-veselská Blata",
             ["Národopisná encyklopedie (heslo jihočeská Blata) jmenuje jedenáct hlavních vsí, mezi nimi Borkovice, Komárov, Mažice, Vlastiboř a Zálší.",
              "Tance z Komárova, Mažic, Vlastiboře a Zálší tvoří většinu oddílu Blata v Lidových tancích (II)."]),
            ("I třeboňská a zbudovsko-hlubocká Blata",
             ["Encyklopedie uvádí jako další části třeboňská Blata v okolí Třeboně a Lomnice nad Lužnicí a zbudovsko-hlubocká, zvaná malá.",
              "Přechod blatského kroje k sousedním označuje mimo severní okraj za spíše pozvolný. Také podle E. Fryšové (Český lid IX, s. 292) "
              "se hranice k třeboňskému kroji určuje hůř."]),
            ("Široká Blata od Hradce po Netolice",
             ["Podle vymezení, které encyklopedie připisuje E. Fryšové, sahají na východ za Kardašovu Řečici k Deštné a Jindřichovu Hradci, "
              "na jih k Lutové a Domanínu a na západ k Netolicím."]),
            ("Více blatských okruhů podle staveb",
             ["J. Pešta (2014, s. 52) dělí kraj podle zednických mistrů na Soběslavsko-veselská, Pšeničná, Hlubocká a Zbudovská blata, Třeboňsko, "
              "Lomnicko, Českobudějovicko a Vodňansko. V encyklopedii jsou Pšeničná Blata jen jiné jméno pro soběslavsko-veselská."])]),
            ("Zbudovská blata", [
                ("Devět vsí",
                 ["F. Krejča a P. Luniaczek (Lidová architektura Zbudovských blat) k nim počítají Českou Lhotu, Novosedly, Zbudov, Hlavatce, Mydlovary, "
                  "Pašice, Pištín, Plástovice a Sedlec."]),
                ("Širší území stavebního vlivu",
                 ["Tatáž práce ukazuje podobné stavby v Mahouši, Malých Chrášťanech, Olešníku a Vlhlavech, na jihovýchodě až v Zalinách, "
                  "které leží na Doudlebsku."])]),
            ("Jindřichohradecko", [
                ("K Blatům podle kroje", ["Viz široké vymezení E. Fryšové."]),
                ("K jižnímu pohraničí podle staveb",
                 ["Pešta (s. 50) spojuje Jindřichohradecko s Novohradskými horami střídmými zděnými statky."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** tmavší barvou má čtyři jádra: u Soběslavi, u Třeboně, u Zbudova a u Hluboké nad Vltavou. Širší oblast sahá na "
              "východ k Jindřichovu Hradci (39 katastrů, které tady nemají barvu).",
              "**Kartografie Praha:** Blata jsou jen napsaná jménem uvnitř Povltaví."],
        vyrez=(["#Blata", "k:Netolice", "k:Jindřichův Hradec"], 5),
        ku=[(["k:Borkovice", "k:Hodětín", "k:Klečaty", "k:Komárov u Soběslavi", "k:Mažice", "k:Svinky", "k:Sviny|Tábor", "k:Vesce u Soběslavi",
              "k:Vlastiboř u Soběslavi", "k:Zálší|Tábor", "k:Záluží u Vlastiboře"], "jádro soběslavsko-veselských Blat"),
            (["k:Lomnice nad Lužnicí"], "třeboňská Blata"),
            (["k:Lutová", "k:Domanín u Třeboně"], "jižní okraj širokého vymezení"),
            (["k:Kardašova Řečice", "k:Deštná u Jindřichova Hradce", "k:Jindřichův Hradec"], "východní dosah širokého vymezení"),
            (["k:Netolice"], "západní dosah širokého vymezení; dosah doudlebského kroje"),
            (["k:Hlavatce u Českých Budějovic", "k:Mydlovary u Dívčic", "k:Pašice", "k:Pištín", "k:Plástovice",
              "k:Sedlec u Českých Budějovic"], "jedna z devíti vsí Zbudovských blat"),
            (["k:Dívčice"], "v katastru leží Česká Lhota, Novosedly a Zbudov, tři z devíti vsí Zbudovských blat"),
            (["k:Mahouš", "k:Malé Chrášťany", "k:Olešník", "k:Vlhlavy", "k:Zaliny"], "stavby podle zbudovských vzorů")]),
    dict(
        kod="09_doudlebsko", cislo="9", nazev="Doudlebsko",
        podklady=[("jizni_cechy.md", "Doudlebsko"), ("bila_mista.md", "Vysočina a jih")],
        uvod="Doudlebsko leží mezi Českými Budějovicemi a podhůřím Novohradských hor. Kroj, koledy a stavby mají každý jiný dosah, a proto "
             "se v pramenech liší hlavně jižní a západní okraj.",
        nazory=[("Západ a sever", [
            ("Okraj mezi Vrábčí a Brlohem",
             ["Národopisná encyklopedie (s. 152) tu klade severozápadní pás, jehož obyvatelům se říkalo Zahoráci."]),
            ("Kroj až k Netolicím a Lomnici nad Lužnicí",
             ["Tak široko sleduje oděv sousední heslo doudlebský kroj. V obou místech se překrývá s popisem Blat."]),
            ("I Křemžsko a okolí Zlaté Koruny",
             ["Encyklopedie (s. 152) vymezuje Doudlebsko místy České Budějovice, Brloh, Český Krumlov, Kaplice, Trhové Sviny a Borovany, "
              "tedy i s tímto krajem.",
              "Výstava Jihočeského muzea Střípky z Doudlebska zahrnuje i tyto vsi.",
              "H. Laudová zařadila doudlebská kolečka ze Zlatokorunska do oddílu Českokrumlovsko (F.4)."])]),
            ("Jih", [
                ("Po Kaplici",
                 ["Encyklopedie i soubor Doudleban uvádějí Kaplici jako jižní orientační bod.",
                  "H. Laudová (Lidové tance II) zahrnuje do oddílu Doudlebsko i Trhovosvinensko a Kaplicko."]),
                ("Za Pořešín a Besednici",
                 ["Jihočeské muzeum vede jižní mez za tyto dvě obce; Kaplici nejmenuje. Text výstavy z roku 2016 uvádí mezi zdroji i Wikipedii."]),
                ("Podle růžičkové koledy na Trhovosvinensko",
                 ["H. Káplová (bakalářská práce 2014, kap. 3) popisuje stejný typ doudlebské koledy v Mohuřicích, Čížkrajicích a Rychnově u Nových "
                  "Hradů. V Rychnově se podle ní rozšířila až po druhé světové válce."])]),
            ("Podle staveb", [
                ("Kraj mezi Vltavou a Malší",
                 ["J. Pešta (2014, s. 51) vymezuje Doudlebsko povodím obou řek od Českých Budějovic k podhůří Novohradských hor."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** plocha je skoro stejná jako na této mapě (společných 96 katastrů).",
              "**Kartografie Praha:** Doudlebsko je jen napsané jménem uvnitř Povltaví."],
        vyrez=(["#Doudlebsko", "k:Kaplice", "k:Rychnov u Nových Hradů"], 4),
        ku=[(["k:Doudleby"], "střed oblasti"),
            (["k:Vrábče", "k:Brloh pod Kletí"], "severozápadní okraj, Zahoráci"),
            (["k:Chlum u Křemže", "k:Zlatá Koruna"], "Křemžsko a Zlatokorunsko (encyklopedie, Jihočeské muzeum)"),
            (["k:Netolice", "k:Lomnice nad Lužnicí"], "dosah doudlebského kroje"),
            (["k:Kaplice"], "jižní bod podle encyklopedie"),
            (["k:Pořešín", "k:Besednice"], "jižní mez podle Jihočeského muzea"),
            (["k:Mohuřice", "k:Čížkrajice"], "růžičková koleda"),
            (["k:Rychnov u Nových Hradů"], "růžičková koleda, rozšířená až po roce 1945")]),
    dict(
        kod="10_hrebecsko", cislo="10", nazev="Hřebečsko v Čechách",
        podklady=[("hrebecsko.md", "celý")],
        uvod="Hřebečsko byl německý jazykový ostrov po obou stranách zemské hranice. Na české straně se prameny liší v tom, kam až sahal "
             "u Lanškrouna, Ústí nad Orlicí a Poličky.",
        nazory=[("", [
            ("Obecně okolí Lanškrouna a území východně od Poličky",
             ["R. Jeřábek (Národopisná encyklopedie, s. 288–289) popisuje českou část takto, bez soupisu vsí. Na severu podle něj Hřebečsko "
              "přes úzké české pásmo mezi Žamberkem a Zábřehem přecházelo do německého osídlení Jeseníků.",
              "J. Pešta (2014, s. 76) toto vymezení přebírá a přidává příklad Rudoltic."]),
            ("Po jednotlivých vsích",
             ["Český Místopis Hřebečska a německý soupis Der Schönhengstgau jmenují vsi na Lanškrounsku, Svitavsku, Litomyšlsku, Českotřebovsku, "
              "Ústeckoorlicku a Poličsku. Německý soupis připouští, že zařazení okrajových obcí může být sporné. "
              "Na severu má navíc Čenkovice, Orličky, Rýdrovice a Novou Ves."])]),
            ("Poličsko", [
                ("Část okresu k Hřebečsku",
                 ["J. Najbert (Češi a Němci na Poličsku, 2011, s. 19–20) počítá k jihozápadní části Hřebečska deset vsí, mezi nimi Jedlovou, "
                  "Banín, Bělou nad Svitavou a Brněnec; jazyková hranice podle něj pokračovala ke Květné."]),
                ("K Českému Horácku",
                 ["Lidové tance (NÚLK) řadí Poličsko k Vysočině, tedy k Českému Horácku. Dokládají ho hlavně tance z Nedvězí a Pusté Rybné, "
                  "ne z německých vsí."]),
                ("Podle staveb vlastní oblast",
                 ["J. Pešta (2014, s. 75) popisuje samostatně národnostně smíšené pomezí mezi Vysokým Mýtem, Litomyšlí a Poličkou."])]),
            ("Vsi se smíšeným obyvatelstvem", [
                ("Sčítání a osídlení jednotlivých vsí",
                 ["Najbert uvádí českou většinu v Brněnci už roku 1900. V Půlpecnu, části Chrastavce, napočetlo sčítání 1930 celkem 81 Čechů a 59 Němců.",
                  "Rohozná měla německé osídlení jen v horní části vsi, Hamry nad Křetínkou se do roku 1919 dělily mezi Rohoznou a Jedlovou."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** oblast nevyznačuje, kreslí tu jen bývalou německou jazykovou hranici.",
              "**Atlas krajiny ČR (2009):** píše jméno Hřebečsko a jazykovou hranici po obou stranách zemské hranice, barvu má jen moravská strana.",
              "**Kartografie Praha:** Lanškrounsko, české Svitavsko i Poličsko jsou bez barvy."],
        vyrez=(["k:Lanškroun", "k:Horní Libchavy", "k:Jedlová u Poličky", "k:Mezilesí u Lanškrouna", "k:Rohozná u Poličky", "k:Banín"], 5),
        ku=[(["k:Lanškroun", "k:Rudoltice u Lanškrouna", "k:Luková", "k:Jakubovice|Ústí nad Orlicí", "k:Mezilesí u Lanškrouna"], "Lanškrounsko, v obou soupisech"),
            (["k:Horní Libchavy", "k:Horní Dobrouč", "k:Knapovec"], "Ústeckoorlicko, v obou soupisech"),
            (["k:Třebovice", "k:Semanín", "k:Rybník u České Třebové"], "Českotřebovsko, v obou soupisech"),
            (["k:Janov u Litomyšle", "k:Čistá u Litomyšle", "k:Strakov"], "Litomyšlsko, v místopisech"),
            (["k:Květná"], "jazyková hranice (Najbert)"),
            (["k:Jedlová u Poličky", "k:Pomezí", "k:Modřec", "k:Stašov|Svitavy"], "Hřebečsko v místopisech i u Najberta; Poličsko v Lidových tancích u Vysočiny"),
            (["k:Banín", "k:Bělá nad Svitavou"], "Hřebečsko (Najbert)"),
            (["k:Brněnec"], "Hřebečsko (Najbert); česká většina už při sčítání 1900"),
            (["k:Chrastavec"], "do místopisu patří jen část obce, Půlpecen"),
            (["k:Rohozná u Poličky"], "německé osídlení jen v horní části vsi"),
            (["k:Hamry nad Křetínkou"], "do roku 1919 rozdělené mezi Rohoznou a Jedlovou, od roku 1880 většinou české")]),
    dict(
        kod="11_chrudimsko", cislo="11", nazev="Chrudimsko, Nasavrcko a Hlinecko",
        podklady=[("vychodni_cechy.md", "Chrudimsko a Nasavrcko, Přesah na Hlinecko a Poličsko")],
        uvod="Mezi Polabím a Vysočinou leží Železné hory. Prameny o tancích popisují Chrudimsko a Nasavrcko buď samostatně, "
             "nebo jako okraj Českého Horácka.",
        nazory=[("Chrudimsko a Nasavrcko", [
            ("K Českému Horácku",
             ["Svazek Horácko (Lidové tance, NÚLK, s. 3) počítá k Českému Horácku Chrudimsko, Hlinecko, Nasavrcko, Poličsko, Havlíčkobrodsko "
              "a Humpolecko s Pelhřimovskem."]),
            ("Samostatná taneční oblast",
             ["H. Laudová (Lidové tance III) jim dává vlastní oddíl D, Hlinecko a Poličsko řadí pod Vysočinu. V úvodu svazku ale "
              "Nasavrcko a okolí Heřmanova Městce jmenuje i mezi kraji s tanci z Vysočiny.",
              "J. Zemánek (Tance našich okresů, 1912) otiskl tance z řady vsí na Chrudimsku a Nasavrcku. Mnohé z těch, které už dřív sebral "
              "na Hlinecku a které vydal K. V. Adámek, znovu neotiskl."])]),
            ("Horní Bradlo", [
                ("Dvě jména v jedné obci",
                 ["Laudová píše u Lipky Chrudimsko (s. 52), u Velké Stříteže Nasavrcko (s. 55 a 57). Obě vsi dnes patří k Hornímu Bradlu."])]),
            ("Hlinecko", [
                ("Severní část Horácka",
                 ["J. Pešta (2014, s. 77) je se Žďárskem spojuje podle staveb."]),
                ("Přechod k Chrudimsku",
                 ["Zemánek uvádí i tance z Dřevíkova a Trhové Kamenice, které leží na Hlinecku."]),
                ("Hlinecko podle masopustních obchůzek",
                 ["Jako nositele obchůzek na Hlinecku uvádí Národní muzeum v přírodě Hamry, Studnice, Vortovou a Blatno u Hlinska."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** České Horácko sahá na sever po Hlinsko a Svratouch, Chrudimsko a Nasavrcko jsou bez barvy.",
              "**Kartografie Praha:** Hlinsko leží na severním okraji Horácka, Chrudimsko a Nasavrcko jsou bez barvy."],
        vyrez=(["k:Chrudim", "k:Heřmanův Městec", "k:Hlinsko v Čechách", "k:Vortová", "k:Skuteč", "k:Horní Bradlo"], 5),
        ku=[(["k:Chrudim", "k:Medlešice", "k:Heřmanův Městec", "k:Prachovice"], "zápisy tanců z Chrudimska (Zemánek)"),
            (["k:Nasavrky", "k:Ctětín", "k:Krásné", "k:Seč|Chrudim"], "zápisy tanců z Nasavrcka (Zemánek)"),
            (["k:Lipka|Chrudim"], "u Laudové Chrudimsko"),
            (["k:Velká Střítež"], "u Laudové Nasavrcko"),
            (["k:Dřevíkov", "k:Trhová Kamenice"], "Hlinecko, zapsal i Zemánek"),
            (["k:Hlinsko v Čechách"], "severní část Horácka (Pešta)"),
            (["k:Hamry u Hlinska", "k:Studnice u Hlinska", "k:Vortová", "k:Blatno u Hlinska"], "masopustní obchůzky na Hlinecku")]),
    dict(
        kod="12_ceske_horacko", cislo="12", nazev="Západní okraj Českého Horácka",
        podklady=[("bila_mista.md", "Vysočina a jih")],
        uvod="České Horácko nemá na západě zřetelnou hranici. Otevřené je hlavně horní Posázaví, Pacovsko a kraj mezi Pelhřimovem a Kozáckem.",
        nazory=[("", [
            ("Neostrá mez po úpatí vrchoviny",
             ["Národopisná encyklopedie (s. 259) vede hranici po severozápadním úpatí Českomoravské vrchoviny. Zřetelnější je podle ní až "
              "od humpoleckého Zálesí k jihozápadu; na české straně Horácko splývá se sousedy víc než na moravské."]),
            ("Až po Pelhřimovsko a Pacovsko",
             ["H. Laudová (Lidové tance III) označuje Pelhřimovsko a Pacovsko za poslední výspu Vysočiny. Dudácká hudba tu podle ní spojovala "
              "Vysočinu s jižními Čechami.",
              "Svazek Horácko (s. 3) jmenuje Humpolecko s Pelhřimovskem, Pacovsko ne. Počátecko, Žirovnicko a Kunžacko podle něj "
              "už sousedí s Jindřichohradeckem.",
              "Tance z Havlíčkobrodska řadí Laudová pod Čáslavsko, tanec ze Žirovnice k Vysočině."]),
            ("Podle staveb jedna oblast s Kozáckem a Posázavím",
             ["J. Pešta (2014, s. 49) spojuje Pelhřimovsko, Táborsko, Kozácko, Havlíčkobrodsko a horní Posázaví střídmými zděnými domy."])]),
            ("Štoky a Jihlavsko", [
                ("K Horácku",
                 ["Z. Jelínková (NÚLK, Horácko) popisuje Jihlavsko jako „kraj skřipáků“, který přesahuje do Čech ke Štokům a Havlíčkovu Brodu."]),
                ("Německý jazykový ostrov",
                 ["Mapka V. Urbánka v knize J. F. Svobody Moravské Horácko (1940) podle Vlastivědy moravské 10 (2000, s. 14) Jihlavsko "
                  "z Horácka vyčleňuje; zachycuje jen moravskou stranu.",
                  "Jazykovou hranici kolem Štok kreslí na české straně J. Vařeka."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** České Horácko je pás podél zemské hranice, zhruba polovina zdejšího. Pelhřimov, Humpolec "
              "a Chotěboř leží na jeho okraji. Severně od Humpolce píše jméno Voplešácko, mezi Humpolcem a Pelhřimovem Zálesí, "
              "obojí bez vlastní plochy.",
              "**Kartografie Praha:** okraj Horácka vede u Pelhřimova a Havlíčkova Brodu, Humpolec je už mimo; Ledečsko, Světelsko "
              "a Pacovsko jsou bez barvy."],
        vyrez=(["k:Pacov", "k:Humpolec", "k:Pelhřimov", "k:Havlíčkův Brod", "k:Ledeč nad Sázavou", "k:Počátky", "k:Kamenice nad Lipou", "k:Štoky"], 6),
        ku=[(["k:Havlíčkův Brod"], "Vysočina; podle Pešty s horním Posázavím, tance u Laudové pod Čáslavskem"),
            (["k:Humpolec", "k:Pelhřimov"], "České Horácko podle Lidových tanců"),
            (["k:Pacov"], "„poslední výspa Vysočiny“ (Laudová)"),
            (["k:Počátky"], "podle svazku Horácko už sousedí s Jindřichohradeckem"),
            (["k:Žirovnice"], "podle svazku Horácko už sousedí s Jindřichohradeckem; tanec u Laudové k Vysočině"),
            (["k:Ledeč nad Sázavou"], "horní Posázaví, stavby jako na Havlíčkobrodsku (Pešta); voplešácký kroj jako forma kroje Českého Horácka (encyklopedie, s. 259)"),
            (["k:Světlá nad Sázavou"], "horní Posázaví, stavby jako na Havlíčkobrodsku (Pešta)"),
            (["k:Štoky"], "přesah Jihlavska do Čech, „kraj skřipáků“")]),
    dict(
        kod="13_vitorazsko", cislo="13", nazev="Vitorazsko",
        podklady=[("bila_mista.md", "Vysočina a jih, Vitorazsko podle sídel")],
        uvod="Z Vitorazska, které patřilo k Dolním Rakousům, připadl Čechám po první světové válce pruh u Českých Velenic a Suchdola nad Lužnicí. "
             "Prameny ho většinou jen zmíní a liší se v počtu připojených vsí i v roce připojení (Laudová 1919, ČSÚ 1920).",
        nazory=[("", [
            ("Jmenované zvlášť",
             ["H. Laudová (Lidové tance II) uvádí Vitorazsko jako málo známý příhraniční kraj, ze kterého Čechám připadlo asi jedenáct vesnic; "
              "česko-německé obyvatelstvo tu bylo smíšené.",
              "Podle ní Č. Holas otiskl osm písní z Vitorazska v doplňku ke své sbírce."]),
            ("Území připojené roku 1920",
             ["Historický lexikon ČSÚ (s. 18) jmenuje patnáct sídel, která dnes leží v jedenácti katastrech. Jde o správní změnu, "
              "ne o popis národopisné oblasti."]),
            ("Součást jižního pohraničí",
             ["J. Pešta (2014, s. 50) popisuje celé pomezí s Rakouskem od Jindřichohradecka po Novohradské hory jako jednu národnostně smíšenou "
              "oblast se střídmými zděnými statky. Vitorazsko přitom výslovně nejmenuje."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007)** a **Kartografie Praha:** území nemá barvu ani vlastní jméno."],
        vyrez=(["k:České Velenice", "k:Halámky", "k:Rapšach", "k:Hranice u Nových Hradů", "k:Nakolice", "k:Tušť"], 5),
        ku=[(["k:České Velenice", "k:Nová Ves nad Lužnicí", "k:Krabonoš", "k:Dvory nad Lužnicí", "k:Halámky", "k:Tušť", "k:Rapšach"],
             "připojeno roku 1920, okolí Českých Velenic a Suchdola"),
            (["k:Vyšné|České Budějovice", "k:Obora u Vyšného", "k:Nakolice", "k:Hranice u Nových Hradů"], "připojeno roku 1920, okolí Nových Hradů")]),
    dict(
        kod="14_stredni_povltavi", cislo="14", nazev="Střední Povltaví",
        uvod="Kraj po obou stranách Vltavy mezi Slapy a Orlíkem s Dobříšskem, Příbramskem, Sedlčanskem, Neveklovskem a Votickem. Prameny ho "
             "berou jako vlastní oblast, jako část Posázaví nebo ho dělí mezi několik krajů, a jeho hranice se podle nich liší.",
        nazory=[("", [
            ("Vlastní oblast",
             ["L. Lišmanová (Lidová architektura středního Povltaví, 2017, s. 13) k němu počítá Příbramsko, Dobříšsko, Březnicko, Milevsko, "
              "Sedlčansko, Petrovicko, Sedlecko a Voticko, se Sedlčanskem uprostřed. Sama píše (s. 11), že oblast není v literatuře "
              "jednoznačně vymezená.",
              "Národopisná encyklopedie (s. 975) klade do středního Povltaví Živohošť u Neveklova.",
              "Turistický průvodce Střední Povltaví (1984, podle L. Lišmanové) vede hranici ještě dál, přes Benešov, Tábor, Bechyni, Vodňany "
              "a Horažďovice."]),
            ("Společně s Posázavím",
             ["J. Pešta (2014, s. 46) popisuje podle staveb jeden kopcovitý region z Posázaví, Podblanicka, Sedlčanska a středního Povltaví. "
              "Příbramsko s Podbrdskem má zvlášť (s. 47)."]),
            ("Podle starých krajů",
             ["H. Laudová (Lidové tance, Střední Čechy) řadí tance z Benešovska, Sedlecka a Sedlčanska k Berounsku, z Choceradska a Vlašimska "
              "ke Kouřimsku."])])],
        mapy=["**J. Vařeka (Národopisná encyklopedie 2007):** území nechává bez barvy; blízko píše jména Podbrdsko a Podblanicko.",
              "**Kartografie Praha:** kraj dělí mezi Povltaví, Posázaví, Kraj pražský a Západní Čechy."],
        vyrez=(["k:Dobříš", "k:Příbram", "k:Březnice", "k:Milevsko", "k:Votice", "k:Neveklov", "k:Slapy nad Vltavou"], 6),
        ku=[(["k:Sedlčany", "k:Sedlec u Votic", "k:Petrovice u Sedlčan"], "střední Povltaví (Lišmanová); Sedlecko a Sedlčansko u Laudové k Berounsku"),
            (["k:Živohošť"], "střední Povltaví (encyklopedie, s. 975)"),
            (["k:Velké Heřmanice", "k:Votice"], "střední Povltaví (Lišmanová)"),
            (["k:Příbram", "k:Dobříš", "k:Březnice"], "střední Povltaví (Lišmanová); Příbramsko s Podbrdskem zvlášť (Pešta)"),
            (["k:Milevsko"], "střední Povltaví (Lišmanová)"),
            (["k:Neveklov", "k:Benešov u Prahy"], "Posázaví a střední Povltaví jako jeden region (Pešta)")]),
]

SU = sporna_uzemi.Sporna(
    MAPA, BODY, cteni=[("Vareka", "J. Vařeka")], cteni_hlavicka=CTENI_HLAVICKA, cteni_opravy=SRAFY,
    uvod="Území v Čechách, na jejichž zařazení se prameny neshodnou. U každého jsou jednotlivé názory: kdo je zastává a o co se opírají, "
         "a co ukazují mapy jiných autorů. Pořadí názorů nevyjadřuje jejich váhu. Stavební regiony J. Pešty se podle něj (s. 43, pozn. 12) nemusí krýt s národopisnými. Mapa musí každý katastr zařadit jen jednou, nebo ho nechat "
         "bez barvy; jak je nakreslený, uvádí detail a sloupec „v mapě“. Území na Moravě a ve Slezsku popisuje "
         "[přehled mapy Moravy a Slezska](../../morava/sporne_body/PREHLED.md).")

if __name__ == "__main__":
    SU.hlavni(sys.argv[1:])
