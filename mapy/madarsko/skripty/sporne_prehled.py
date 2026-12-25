#!/usr/bin/env python3
"""Sporná území Maďarska: texty (názory pramenů a doklady), detailní mapy a sporne_body/PREHLED.md.

Formát seznamu BODY a pravidla pro texty popisuje skripty/sporna_uzemi.py. Podrobné prameny jsou v cleneni.md, skupiny_zadunaji.md,
skupiny_sever_a_alfold.md a v tabulce seznamy_obci/soupisy_skupin.csv. Maďarsko nemá katastry, jednotkou je obec a sloupec OKRES je župa.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/madarsko/skripty/sporne_prehled.py [kód území ...]
Bez kódu nakreslí detaily všech území do sporne_body/mapy/; přehled se zapíše vždy.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "skripty"))
import katalog
import sporna_uzemi

MAPA = katalog.mapa_skriptu(__file__)
KOSA = "L. Kósa (1990, 2. vydání 1998; podle přehledu B. Borsose z roku 2009)"
BORSOS = "B. Borsos (Národní atlas Maďarska 2024, s. 94–101)"
BO = "I. Balassa a Gy. Ortutay (Magyar néprajz, 1979)"
MNL = "Maďarský národopisný lexikon"
WIKI = "Maďarská Wikipedie"
ZADUNAJI = ("skupiny_zadunaji.md", "oddíly o jednotlivých krajích")
SEVER = ("skupiny_sever_a_alfold.md", "oddíly o jednotlivých krajích")

BODY = [
    dict(
        kod="01_pest_matra_bukk", cislo="1", nazev="Okolí Pešti a předhůří Mátry a Bükku",
        podklady=[("cleneni.md", "oddíly 1.5, 2.3 a 3.3")],
        uvod="Pás od Budapešti po Miskolc leží mezi rovinou a horami. Hranici Horní země (Felföld) a Alföldu tu prameny samy označují za neostrou "
             "a každý z hlavních autorů ji vede jinudy.",
        nazory=[("", [
            ("K severnímu okraji Alföldu",
             [f"{KOSA} má střední kraj „severní okraj Alföldu“. Patří do něj okolí Budapešti, Tápió mente, předhůří Mátry a Bükku, údolí Hernádu "
              "a borsodské Potisí."]),
            ("K Horní zemi",
             [f"{BORSOS} porovnal Kósovo členění se shlukovou analýzou dat Maďarského národopisného atlasu. Severní okraj Alföldu mu vyšel jako část severního "
              "velkého regionu, oddělená hřebenem středohoří. Dolní Tápió a borsodské Potisí ale na jeho mapě zůstávají v Alföldu."])]),
            ("Budapešť", [
                ("Styk tří velkých krajů",
                 ["Podle Borsose se u Budapešti setkává Zadunají, Horní země i Alföld. Dunaj přitom bere národopis za kulturní hranici."]),
                ("Pešťské okolí jako vlastní malý kraj",
                 [f"Kósa je tak vyčleňuje a {MNL} (heslo 4-600) ho odvozuje od někdejšího okresu, k němuž patřily i Vác, Gödöllő a Ócsa."])]),
            ("Tápió mente", [
                ("Přechod mezi Alföldem a Horní zemí",
                 [f"{MNL} (heslo 5-412) tak popisuje pahorkatinu podél Tápió a jmenuje v ní Nagykátu, Tápiószele, Tápiógyörgye a Újszász."])])],
        mapy=["**Mapa B. Borsose (2024)** kreslí střední regiony bez hraniční čáry, barva každého regionu k okraji bledne. Předhůří od Vácu po "
              "Mezőkövesd má v jednom regionu, Budapešť dělí mezi tři velké regiony.",
              "**Tato mapa** se tu řídí Borsosovou mapou; Budapešť je na ní celá v regionu Észak-alföldi peremvidék."],
        vyrez=(["Budapest", "Vác", "Ócsa", "Nagykáta", "Újszász", "Gyöngyös", "Mezőkövesd", "Miskolc"], 8),
        ku=[(["Budapest"], "styk tří velkých krajů (Borsos); severní okraj Alföldu (Kósa)"),
            (["Vác", "Gödöllő", "Ócsa"], "pešťské okolí (lexikon)"),
            (["Nagykáta", "Tápiószele", "Tápiógyörgye", "Újszász"], "Tápió mente (lexikon)"),
            (["Gyöngyös", "Mezőkövesd", "Emőd"], "předhůří Mátry a Bükku")]),
    dict(
        kod="02_severovychod_alfoldu", cislo="2", nazev="Severovýchod Alföldu: vlastní velký region, nebo část nížiny",
        podklady=[("cleneni.md", "oddíly 1.5 a 2.4")],
        uvod="Kraj na horní Tise s Nyírségem, Szatmárem a Beregem se od zbytku Alföldu liší dějinami. Prameny se rozcházejí v tom, "
             "jestli je proto samostatným velkým regionem.",
        nazory=[("", [
            ("Samostatný přechodný velký region",
             [f"{BORSOS} ho odděluje linií Lippa – Nagyvárad – Debrecen – Miskolc. Ta zhruba sleduje východní hranici turecké moci "
              "a rozhraní lesů a lesostepi."]),
            ("Střední kraj uvnitř Alföldu",
             [f"{KOSA} má „Nyírség a jeho okolí“ jako jeden ze středních krajů Alföldu."]),
            ("Část Alföldu s vlastním vývojem",
             ["Shrnutí Magyar Néprajz I.1 (zpráva OTKA T 042789) dělí Alföld na tři podregiony a Horní Potisí mezi nimi není. Zároveň uvádí, že maďarské "
              "obyvatelstvo tu je od středověku kontinuální, zatímco ve středním Potisí ho za turecké vlády silně ubylo."])]),
            ("Debrecín", [
                ("Středisko Alföldu", ["Kósa ho počítá k centrům velkého kraje. Borsosova linie vede přímo kolem něj."])])],
        mapy=["**Mapa B. Borsose (2024)** má pro severovýchod vlastní barvu. Na etnomapě jí odpovídají regiony Nyírség és környéke a Szatmár és Bereg."],
        vyrez=(["Miskolc", "Debrecen", "Nyíregyháza", "Vásárosnamény", "Tiszabecs", "Tokaj"], 6),
        ku=[(["Miskolc", "Debrecen"], "body Borsosovy linie"),
            (["Nyíregyháza", "Mátészalka"], "Nyírség a okolí (Kósa: část Alföldu)"),
            (["Vásárosnamény", "Fehérgyarmat"], "Bereg a Szatmár")]),
    dict(
        kod="03_kisalfold", cislo="3", nazev="Kisalföld a Zadunají",
        podklady=[("cleneni.md", "oddíly 2.1 a 2.2")],
        uvod="Malá uherská nížina kolem Győru leží na pravém břehu Dunaje, tedy zeměpisně v Zadunají. Prameny se liší v tom, jestli k němu patří "
             "i národopisně.",
        nazory=[("", [
            ("Samostatný velký kraj",
             [f"{MNL} (heslo 3-493) ho nazývá velkým krajem a spojuje ho s rovinou severně od Dunaje. Heslo Dunántúl (1-1685) k němu národopisně řadí celé bývalé župy Moson, Győr a Komárom "
              "i část Šoproňské župy s Hanságem a Rábaközem."]),
            ("Součást Zadunají",
             [f"{KOSA} spojuje Kisalföld se západním Maďarskem do středního kraje uvnitř Zadunají.",
              f"{BO} mají čtyři velké oblasti a Kisalföld mezi nimi není; Zadunají vymezují Dunajem a Drávou.",
              f"{BORSOS} toto dělení v podstatě potvrdil, rovina severně od Dunaje mu ale vyšla zvlášť."])]),
            ("Původ pojmu", [
                ("Novější jméno",
                 ["Podle lexikonu vznikl kraj jako pojem až v 18. století. Uvnitř se rozlišují starší vodní kraje, například Szigetköz, Rábaköz a Tóköz."])])],
        mapy=["**Mapa B. Borsose (2024)** má Kisalföld a západní Zadunají v jednom středním regionu, Komárom a kraj na východ od Győru už ve středním a východním Zadunají. Na etnomapě je to skoro stejně, jen osm obcí Sokoróalji má proti Borsosovi region Kisalföld."],
        vyrez=(["Mosonmagyaróvár", "Sopron", "Győr", "Komárom", "Kapuvár", "Pápa"], 8),
        ku=[(["Mosonmagyaróvár"], "bývalá župa Moson; Kisalföld podle lexikonu"),
            (["Győr", "Komárom"], "bývalé župy Győr a Komárom; Kisalföld podle lexikonu"),
            (["Csorna", "Kapuvár"], "Rábaköz, východ Šoproňské župy"),
            (["Pápa"], "Bakonyalja, přechod ke Kisalföldu")]),
    dict(
        kod="04_palocfold_barkosag", cislo="4", nazev="Palócföld a Barkóság",
        podklady=[SEVER, ("cleneni.md", "oddíl 2.3")],
        uvod="Jménem Palócové se označují maďarští rolníci v kotlinách severně od Mátry a Bükku. Prameny se neshodnou, jak daleko jméno sahá "
             "ani jestli je Palócföld skutečný kraj. Úplný soupis obcí v použitých pramenech není, proto ho mapa nevyznačuje.",
        nazory=[("Palócföld", [
            ("Pojem z literatury",
             [f"{MNL} (heslo 4-391) mluví o „fiktivním krajovém pojmu“ pro bývalé župy Hont, Nógrád, Heves, Borsod a Gömör a doporučuje jméno Felföld.",
              "Podle Borsose (2024, s. 101) je vymezení dodnes sporné a zvláštní původ ani kulturu Palóců se nepodařilo přesvědčivě doložit."]),
            ("Užší kraj Palóců",
             ["Tentýž lexikon (heslo 4-394) klade Palóce do kotlin severně od Mátry a Bükku a do údolí Ipľa. Za původní oblast považuje okolí Bélapátfalvy."]),
            ("Širší kraj",
             [f"{BO} kladou Palóce od Hronu na východ až do středu Borsodu, místy i dál.",
              f"{WIKI} k palóckým střediskům počítá i Eger, Gyöngyös a Miskolc."])]),
            ("Barkóság", [
                ("Asi 50 obcí kolem Ózdu",
                 [f"{MNL} (heslo 1-588) klade skupinu Barkó na pomezí čtyř žup mezi Slanou (Sajó) a prameny Zagyvy. Z dnešních obcí jmenuje Ózd a Hangony. "
                  "Obce po jedné mapuje monografie A. Paládiho-Kovácse *A Barkóság és népe* (1982)."]),
                ("Větev Palóců",
                 ["Podle téhož hesla je maďarský národopis často probíral spolu s Palóci nebo jako jejich větev. Balassa a Ortutay píšou, že je "
                  "někteří za část Palóců pokládají."])]),
            ("Cserhát", [
                ("Obvykle k Palócům",
                 [f"{MNL} (heslo 1-1298) píše, že ho literatura k Palócům obvykle řadí, i když se od okolí Mátry v mnohém liší. Jmenuje kroje obcí Hollókő, "
                  "Rimóc a Buják."])])],
        mapy=["**Mapa B. Borsose (2024)** nerozlišuje Palóce ani skupinu Barkó jménem, obě skupiny leží převážně v regionu Nyugat- és Közép-Felföld."],
        vyrez=(["Balassagyarmat", "Buják", "Ózd", "Bélapátfalva", "Eger", "Gyöngyös", "Hangony"], 6),
        ku=[(["Hollókő", "Rimóc", "Buják"], "kroj Cserhátu, obvykle řazený k Palócům"),
            (["Bélapátfalva"], "původní oblast Palóců (lexikon)"),
            (["Balassagyarmat", "Szécsény", "Salgótarján"], "střediska v palóckém kraji"),
            (["Eger", "Gyöngyös", "Miskolc"], "k Palócům jen v širším pojetí"),
            (["Ózd", "Hangony"], "Barkóság (lexikon)")]),
    dict(
        kod="05_matyofold_bukkalja", cislo="5", nazev="Matyóföld, Bükkalja a Mátraalja",
        podklady=[SEVER, ("cleneni.md", "oddíl 3.2")],
        uvod="Pod Mátrou a Bükkem je několik malých krajů. O jejich jádru se prameny většinou shodnou, liší se v tom, ke kterému velkému "
             "kraji patří, a u Mátraalji i v tom, co jméno znamená.",
        nazory=[("Matyóové (Mezőkövesd, Tard, Szentistván)", [
            ("K Horní zemi", [f"{BO} je popisují u Horní země, ale na jejím rozhraní s Alföldem; hmotnou kulturou podle nich míří spíš k Alföldu, "
                              "duchovní tradicí k Palócům.",
                              f"{BORSOS} má okolí Mezőkövesdu jako mikroregion v severním velkém regionu."]),
            ("K okraji Alföldu",
             [f"{KOSA} má předhůří Mátry a Bükku v Alföldu. {MNL} je jmenuje i v popisu roviny Borsodi Mezőség a v heslu matyók (3-1613) jim přisuzuje tradiční řád severního okraje Alföldu."])]),
            ("Mátraalja", [
                ("Užší, místní význam",
                 [f"{MNL} (heslo 3-1601) tak označuje severní předpolí Mátry mezi Zagyvou a Tarnou se střediskem Parád."]),
                ("Širší význam",
                 [f"Tentýž lexikon uvádí i celé předpolí s Gyöngyösem. {WIKI} jméno užívá pro vinařské obce na jihu, například Abasár a Nagyréde."])]),
            ("Emőd", [
                ("Do Bükkalje", [f"{MNL} (heslo 1-1072) ho jmenuje spolu s obcemi Cserépfalu a Sály."]),
                ("Do Borsodi Mezőség", [f"{WIKI} ho uvádí mezi obcemi roviny."])])],
        mapy=["**Mapa B. Borsose (2024)** dává jižní předpolí hor do stejného regionu jako okolí Pešti; Matyóföld je na etnomapě vyznačený uvnitř něj. "
              "Parád na severní straně Mátry je na obou mapách v sousedním regionu Nyugat- és Közép-Felföld."],
        vyrez=(["Mezőkövesd", "Szentistván", "Emőd", "Sály", "Parád", "Gyöngyös", "Rózsaszentmárton"], 5),
        ku=[(["Mezőkövesd", "Szentistván"], "Matyóové (všechny prameny)"),
            (["Tard"], "Matyóové (lexikon, Wikipedie)"),
            (["Cserépfalu", "Sály"], "Bükkalja (lexikon)"),
            (["Emőd"], "Bükkalja i Borsodi Mezőség"),
            (["Parád"], "Mátraalja v užším smyslu"),
            (["Gyöngyös", "Abasár", "Nagyréde", "Rózsaszentmárton", "Gyöngyössolymos", "Gyöngyöstarján"], "Mátraalja jen v širším smyslu")]),
    dict(
        kod="06_sarkoz_mezofold", cislo="6", nazev="Sárköz a Mezőföld",
        podklady=[ZADUNAJI, ("cleneni.md", "oddíly 2.1 a 3.1")],
        uvod="Dunaj se bere za kulturní hranici Zadunají a Alföldu. Dva kraje na jeho pravém břehu ji ale komplikují: Sárköz u Szekszárdu "
             "a rovina Mezőföld.",
        nazory=[("Sárköz (Decs, Alsónyék, Báta, Őcsény, Sárpilis)", [
            ("K Zadunají", [f"{BO} ho popisují mezi zadunajskými skupinami, připojují k němu ale i Érsekcsanád a Szeremle na levém břehu.",
                           f"{MNL} (heslo 4-1126) ho klade do Tolny mezi Szekszárd a Bátu."]),
            ("K Podunají a Alföldu",
             ["Borsosova legenda ke Kósovu členění (2009) spojuje Sárköz s okolím Kalocsy v podunajském kraji, který patří k Alföldu. "
              "Zda tím Kósa myslí i pravý břeh, z legendy jednoznačně nevyplývá.",
              "Na Borsosově mapě (2024) má pravobřežní Sárköz barvu Alföldu.",
              f"{MNL} (heslo 2-1800) označuje Sárköz u Kalocsy za příbuzný."])]),
            ("Mezőföld", [
                ("Zeměpisně Alföld", ["Borsos ho tak popisuje podle reliéfu; novější zeměpisné dělení vede Alföld až do žup Tolna a Fejér."]),
                ("Kulturně Zadunají", [f"{KOSA} ho má ve východním Zadunají a Borsos (2024) také."]),
                ("Kulturně blízko Alföldu",
                 [f"Podle hesla lexikonu (3-1801) mají hospodaření, sídla i lidová kultura přes polohu v Zadunají alföldské rysy.",
                  "Podle shrnutí Magyar Néprajz I.1 na pravý břeh Dunaje zasahuje i alföldský typ domu."])])],
        mapy=["**Mapa B. Borsose (2024)** má Sárköz v barvě levého břehu. Na etnomapě je proto v regionu Kiskunság és Duna mente."],
        vyrez=(["Báta", "Decs", "Sárbogárd", "Enying", "Kalocsa", "Dunaújváros"], 6),
        ku=[(["Decs", "Alsónyék", "Báta", "Őcsény", "Sárpilis"], "Sárköz, pět obcí podle lexikonu"),
            (["Sárbogárd", "Enying", "Cece"], "Mezőföld (lexikon)"),
            (["Dunaföldvár"], "Mezőföld (lexikon)"),
            (["Paks", "Dunaújváros"], "Mezőföld (Wikipedie)"),
            (["Kalocsa"], "středisko Sárközu na levém břehu")]),
    dict(
        kod="07_orseg_gocsej_hetes", cislo="7", nazev="Őrség, Vendvidék, Göcsej a Hetés",
        podklady=[ZADUNAJI, ("cleneni.md", "oddíl 3.1")],
        uvod="V jihozápadním cípu Maďarska leží těsně vedle sebe čtyři známé malé kraje. Každý se vymezuje podle něčeho jiného: výsadami, jazykem, "
             "řekami nebo výčtem vsí.",
        nazory=[("Őrség", [
            ("18 historických obcí", [f"{MNL} (heslo 4-313) vychází ze staré samosprávy strážních osad.",
              "Balassa a Ortutay mají také 18 vsí a jejich obyvatele za potomky strážců hranic."]),
            ("22 dnešních obcí",
             [f"{WIKI} je vyjmenovává i s obcemi v údolí Kerky; to k Őrségu počítá i lexikon. Na mapě chybí jen Nemesnép v župě Zala."])]),
            ("Vendvidék", [
                ("Šest obcí a části Szentgotthárdu", [f"{WIKI} jmenuje Felsőszölnök, Alsószölnök, Szakonyfalu, Apátistvánfalvu, Kétvölgy a Orfalu."]),
                ("Širší okruh",
                 ["Tentýž pramen uvádí slovinská jména i pro Csörötnek, Rönök, Rábagyarmat, Kondorfu a Szalafő. Poslední dvě jsou zároveň "
                  "v soupisu Őrségu."]),
                ("Část slovinského jazykového území",
                 [f"{MNL} (heslo 5-1270) tak popisuje celý Vendvidék; po Trianonu z něj v Maďarsku zůstalo jen okolí Szentgotthárdu."])]),
            ("Hetés", [
                ("Čtyři obce v dnešním Maďarsku",
                 ["Z. Lendvai Kepe (2007, cit. podle Bedő – Horváth 2015): Bödeháza, Gáborjánháza, Szijártóháza a Zalaszombatfa; ostatní vsi leží ve Slovinsku."]),
                ("Sedmnáct obcí",
                 ["F. Gönczi (1914, cit. podle téže práce); z dnešních maďarských přidává Baglad, Belsősárd, Külsősárd, Csesztreg a Resznek."]),
                ("Jedenáct vsí mezi potoky Kebele a Lendva", [f"{MNL} (heslo 2-1283)."]),
                ("Osmnáct vsí", [f"{BO}, bez výčtu."])]),
            ("Göcsej", [
                ("Bez ostré hranice",
                 [f"{MNL} (heslo 2-678) ho klade mezi Zalu, Kerku a Válicku a upozorňuje, že doklady platí pro celé jihozápadní Zadunají."]),
                ("52 obcí", [f"{WIKI} je vyjmenovává podle zeměpisného celku, ne podle národopisu."])])],
        mapy=["**Mapa B. Borsose (2024)** má celý tento kout v jednom středním regionu. Malé kraje jsou na etnomapě podle soupisů obcí v pramenech."],
        vyrez=(["#Őrség", "#Vendvidék", "#Hetés", "Zalaegerszeg", "Rönök"], 5),
        ku=[(["Bajánsenye", "Kercaszomor", "Kerkáskápolna", "Magyarszombatfa", "Szatta", "Velemér"], "Őrség v údolí Kerky"),
            (["Kondorfa", "Szalafő"], "Őrség i širší Vendvidék"),
            (["Szentgotthárd"], "k Vendvidéku jen částmi města"),
            (["Nemesnép"], "Őrség podle Wikipedie"),
            (["Csörötnek", "Rönök", "Rábagyarmat"], "širší Vendvidék"),
            (["Bödeháza", "Gáborjánháza", "Szijártóháza", "Zalaszombatfa"], "Hetés"),
            (["Baglad", "Belsősárd", "Külsősárd", "Csesztreg", "Resznek"], "Hetés jen podle Göncziho (1914)")]),
    dict(
        kod="08_rabakoz_tokoz", cislo="8", nazev="Rábaköz, Tóköz a Szigetköz",
        podklady=[ZADUNAJI],
        uvod="Rábaköz leží mezi Rábou a bažinami Hanságu, na severovýchodě na něj navazuje menší Tóköz. Tři obce na okraji uvádějí prameny v obou krajích. U sousedního Szigetközu se posuzuje různě Kunsziget.",
        nazory=[("Tárnokréti, Rábcakapi a Farád", [
            ("K Tóközu", [f"{MNL} (heslo 5-689) je jmenuje jako jediné příklady obcí Tóközu."]),
            ("K Rábaközu", [f"{WIKI} je zahrnuje do výčtu 64 obcí Rábaközu a jádro od okraje nerozlišuje."])]),
            ("Rozsah Rábaközu", [
                ("Mezi Rábou, Hanságem a lesem Nagyerdő",
                 [f"{MNL} (heslo 4-809) ho klade do Šoproňské župy se středisky Kapuvár a Csorna, obce nevypočítává."])]),
            ("Společné jméno Vízköz", [
                ("Tóköz se Szigetközem a Csilizközem", [f"{MNL} (heslo 5-1425) zaznamenává toto lidové jméno. Csilizköz leží na Slovensku."])]),
            ("Kunsziget a Mecsér", [
                ("Szigetköz podle dnešní polohy",
                 ["Pozsgai a Baranyai (Szigetközi települések területhasznosítása, s. 115–116) počítají k Szigetközu Mecsér, Kunsziget ne: leží dnes na pravém "
                  "břehu Mosonského Dunaje."]),
                ("Kunsziget k Szigetközu dříve", ["Podle téže studie k němu patřil před 18. stoletím."])])],
        mapy=["**Mapa B. Borsose (2024)** tyto malé kraje barvou neodlišuje. Na etnomapě je Rábaköz bez tří sporných obcí a Tóköz vyznačený není."],
        vyrez=(["#Rábaköz", "Tárnokréti", "Rábcakapi", "Farád", "Kunsziget", "Mecsér"], 5),
        ku=[(["Tárnokréti", "Rábcakapi", "Farád"], "Tóköz (lexikon) i Rábaköz (Wikipedie)"),
            (["Kapuvár", "Csorna"], "střediska Rábaközu"),
            (["Mecsér"], "Szigetköz (Pozsgai – Baranyai)"),
            (["Kunsziget"], "Szigetköz jen před 18. stoletím (Pozsgai – Baranyai)")]),
    dict(
        kod="09_ormansag", cislo="9", nazev="Ormánság",
        podklady=[ZADUNAJI],
        uvod="Ormánság v jihozápadní Baranyi patří k nejznámějším malým krajům. Vymezoval se vyznáním, jazykem, krojem i sňatky, a počet obcí se proto "
             "v pramenech liší víc než dvojnásobně.",
        nazory=[("", [
            ("45 reformovaných maďarských vsí",
             ["G. Kiss (Ormányság, 1937) je vyjmenovává; dnes jim odpovídá 42 obcí. Drávakeresztúr a Drávasztáru vylučuje kvůli jinému jazyku a kroji (podle citátu v maďarské Wikipedii)."]),
            ("22 až 45 obcí", [f"{MNL} (heslo 4-212) uvádí rozpětí podle různých vymezení a připomíná, že jméno kdysi označovalo větší území."]),
            ("52 obcí", [f"{WIKI} přidává mimo jiné Drávasztáru, Drávakeresztúr, Felsőszentmárton, Királyegyházu a Sumony.",
              "Zároveň uvádí Kissovu výhradu, že Drávasztára a Drávakeresztúr k Ormánságu nepatří."])]),
            ("Drávaszabolcs, Drávapalkonya a Márfa", [
                ("K Ormánságu", ["Uvádí je Kiss."]), ("Mimo Ormánság", [f"Ve výčtu maďarské Wikipedie chybějí."])])],
        mapy=["**Tato mapa** vyznačuje 39 obcí, na kterých se shodnou oba soupisy. Borsosova mapa Ormánság barvou neodlišuje."],
        vyrez=(["#Ormánság", "Drávasztára", "Királyegyháza", "Márfa", "Felsőszentmárton"], 5),
        ku=[(["Sellye", "Vajszló"], "střediska ve všech pramenech"),
            (["Drávaszabolcs", "Drávapalkonya", "Márfa"], "jen Kiss (1937)"),
            (["Drávakeresztúr", "Drávasztára"], "Kiss vylučuje, Wikipedie uvádí"),
            (["Felsőszentmárton", "Gilvánfa", "Királyegyháza", "Kisasszonyfa", "Magyartelek", "Sumony", "Hegyszentmárton", "Ipacsfa", "Ózdfalu",
              "Tengeri", "Téseny"], "jen Wikipedie")]),
    dict(
        kod="10_somogy_zselic", cislo="10", nazev="Belső-Somogy, Külső-Somogy a Zselic",
        podklady=[ZADUNAJI],
        uvod="Bývalá župa Somogy se dělí na vnitřní a vnější, hranicí je údolí Kaposu. Na jihovýchodě k nim přiléhá lesnatý Zselic. Nejasné je zařazení Marcali na západě a rozsah Zselicu.",
        nazory=[("Marcali", [
            ("Ke kraji Külső-Somogy (vnější)", [f"{MNL} (heslo 3-1082) je jmenuje spolu s obcemi Karád, Tab a Igal."]),
            ("Ke kraji Belső-Somogy (vnitřní)", [f"{WIKI} je uvádí mezi městy tohoto zeměpisného kraje."])]),
            ("Zselic", [
                ("Lesnatá pahorkatina mezi župami Somogy a Baranya",
                 [f"{MNL} (heslo 5-1551) ho vymezuje údolím Kaposu a krajem kolem Szigetváru. Jmenuje Szilvásszentmárton, Patcu, Zselickisfalud a Szennu."]),
                ("52 obcí i s městy",
                 [f"{WIKI} vychází ze zeměpisu, proto uvádí i Kaposvár, Szigetvár a Sásd a z Tolny Jágónak a Kaposszekcső."]),
                ("Východní okraj k baranyskému Hegyhátu",
                 ["J. Zentai (Ethnographia 1978, s. 547) řadí Bakócu, Baranyajenő, Jágónak, Kisbeszterce, Meződ a Tormás podle kroje a zvyků k baranyskému Hegyhátu."])]),
            ("Údolí Kaposu", [
                ("Samostatné Víz mente", [f"{MNL} (heslo 5-1427) tak nazývá řadu obcí v údolí Kaposu se střediskem Kaposvár."])])],
        mapy=["**Mapa B. Borsose (2024)** má většinu Somogye i Zselic v regionu Dél-Dunántúl, severovýchod u Balatonu a Sió patří ke střednímu a východnímu Zadunají. Na etnomapě je vyznačený Zselic bez tří okrajových měst a bez šesti obcí, které J. Zentai řadí k Hegyhátu."],
        vyrez=(["#Zselic", "Marcali", "Karád", "Tab", "Csurgó"], 5),
        ku=[(["Marcali"], "Külső-Somogy (lexikon) i Belső-Somogy (Wikipedie)"),
            (["Karád", "Tab", "Igal"], "Külső-Somogy (lexikon)"),
            (["Csurgó"], "středisko kraje Belső-Somogy (lexikon)"),
            (["Szilvásszentmárton", "Patca", "Zselickisfalud", "Szenna"], "Zselic (lexikon)"),
            (["Kaposvár", "Szigetvár", "Sásd"], "okraj Zselicu (Wikipedie)"),
            (["Kaposszekcső"], "Zselic jen zeměpisně, župa Tolna"),
            (["Jágónak"], "Zselic jen zeměpisně, župa Tolna; Hegyhát (Zentai 1978)"),
            (["Bakóca", "Baranyajenő", "Kisbeszterce", "Meződ", "Tormás"], "Zselic (Wikipedie); Hegyhát (Zentai 1978)")]),
    dict(
        kod="11_volgyseg_hegyhat", cislo="11", nazev="Völgység a baranyský Hegyhát",
        podklady=[ZADUNAJI],
        uvod="Völgység v Tolně a Hegyhát v severní Baranyi na sebe plynule navazují. Prameny se liší v tom, jestli mezi nimi vést hranici po župě.",
        nazory=[("Obce v severní Baranyi", [
            ("K Völgységu",
             [f"{WIKI} počítá ze svých 31 obcí 17 v Baranyi, například Hegyhátmaróc, Köblény, Szászvár a Mágocs.",
              "Podle téhož hesla národopisně patří k Völgységu i další obce na východě, například Bátaapáti a Kakasd."]),
            ("K Hegyhátu",
             [f"{MNL} (heslo 2-1222) popisuje Hegyhát jako severní Baranyu před Mecsekem mezi Zselicí a Völgységem. Obce nejmenuje; Völgység klade jiné heslo (5-1468) do Tolny."])]),
            ("Zomba", [
                ("K Völgységu", [f"Uvádí ji {MNL} (heslo 5-1468)."]),
                ("Mimo Völgység", [f"Ve výčtu maďarské Wikipedie chybí."])]),
            ("Kisvejke", [
                ("K Völgységu", [f"Uvádí ji {WIKI}."]),
                ("Ke skupině Baranyazug", ["Tak ji řadí J. Zentai (Ethnographia 1978, s. 548–549)."])]),
            ("Hegyhát v Tolně", [
                ("Hegyhát tolnaský i baranyský", ["Kósův malý kraj podle Borsosovy legendy (2009) zahrnuje obě části."]),
                ("Hegyhát a Völgység spolu", ["Borsos (2024) má jeden malý region Baranyai-Hegyhát és Völgység."])])],
        mapy=["**Tato mapa** vyznačuje jako Völgység jen jedenáct obcí v Tolně. Několik obcí v okolí Borsosova mapa nevybarvuje, protože v nich v letech 1880–1910 "
              "nemluvilo maďarsky trvale přes 20 % obyvatel; většinou šlo o německé obce."],
        vyrez=(["#Völgység", "Mágocs", "Szászvár", "Zomba", "Köblény"], 5),
        ku=[(["Bonyhád", "Lengyel", "Nagymányok"], "Völgység"),
            (["Hegyhátmaróc", "Köblény", "Szászvár", "Mágocs"], "Völgység (Wikipedie); poloha na Hegyhátu"),
            (["Tevel"], "Völgység jen místní částí Kovácsi (Wikipedie)"),
            (["Zomba"], "Völgység jen podle lexikonu"),
            (["Kisvejke"], "Völgység (Wikipedie); Baranyazug (Zentai 1978)")]),
    dict(
        kod="12_kiskunsag", cislo="12", nazev="Kiskunság",
        podklady=[SEVER],
        uvod="Malá Kumánie vznikla jako samosprávný obvod Kumánů. Dnes se tím jménem často myslí celá střední část meziříčí Dunaje a Tisy, "
             "a prameny proto uvádějí velmi rozdílný počet obcí.",
        nazory=[("", [
            ("Území kumánské samosprávy",
             [f"{MNL} (heslo 3-530) jmenuje pro začátek 18. století pět větších obcí (Kiskunlacháza, Kunszentmiklós, Szabadszállás, Fülöpszállás, Kiskunhalas). Kiskunfélegyházu a Kiskundorozsmu, dnes část Szegedu, uvádí jako později osídlené z Jászságu. Rozšiřování jména "
              "na celé meziříčí označuje za nesprávné."]),
            ("Širší kraj se 39 místy",
             [f"{WIKI} přidává i Kecskemét, Kiskőrös a řadu obcí, které vznikly na někdejších pustách."])]),
            ("Kecskemét, Nagykőrös a Cegléd", [
                ("Samostatná Tři města", [f"{KOSA} je má jako vlastní malý kraj; {MNL} (heslo 2-1110) popisuje jejich spolupráci od 16. století."]),
                ("Spolu s Kiskunságem",
                 ["Podle Borsose (2024, s. 101) jsou už méně samostatná než Szeged a Debrecín a tvoří spíš celek s Kiskunságem. Také Kósův střední kraj zahrnuje "
                  "Kiskunság i Tři města."])])],
        mapy=["**Mapa B. Borsose (2024)** rozděluje obce širšího Kiskunságu mezi region Kiskunság és Duna mente, jih s okolím Szegedu a na severovýchodě region Jászság és Közép-Tisza mente. Tři města dělí: Kecskemét má v Kiskunságu, Cegléd a Nagykőrös u Jászságu.",
              "**Tato mapa** Kiskunság jako malý kraj nevyznačuje, protože soupis obcí někdejšího obvodu v použitých pramenech chybí. Kiskunfélegyháza "
              "a Kiskunmajsa jsou na ní i na Borsosově mapě v regionu Kiskunság és Duna mente."],
        vyrez=(["Kiskunlacháza", "Kiskunhalas", "Kiskunfélegyháza", "Kecskemét", "Szeged", "Cegléd"], 6),
        ku=[(["Kiskunlacháza", "Kunszentmiklós", "Szabadszállás", "Fülöpszállás", "Kiskunhalas"], "pět obcí na začátku 18. století (lexikon)"),
            (["Kiskunfélegyháza"], "Kiskunság (lexikon)"),
            (["Szeged"], "jen část Kiskundorozsma"),
            (["Kecskemét"], "Tři města; Kiskunság jen v širším pojetí"),
            (["Nagykőrös", "Cegléd"], "Tři města"),
            (["Kiskőrös", "Kiskunmajsa", "Lajosmizse"], "Kiskunság jen v širším pojetí")]),
    dict(
        kod="13_kalocsai_sarkoz", cislo="13", nazev="Kalocsai Sárköz",
        podklady=[SEVER],
        uvod="Okolí Kalocsy na levém břehu Dunaje proslavily výšivky a malování skupiny zvané poták. Prameny se liší hlavně v tom, jestli ke kraji počítat i obce severně od Géderlaku.",
        nazory=[("", [
            ("Od Géderlaku po Szeremle",
             [f"{MNL} (heslo 2-1800) ho vymezuje Dunajem a okrajem nivy. Jádro skupiny poták tvoří Homokmégy, Szakmár, Öregcsertő a Drágszél s Kalocsou."]),
            ("24 obcí",
             [f"{WIKI} vychází ze zeměpisného celku; navíc jmenuje Hartu, Dunapataj, Érsekcsanád a Miske."])]),
            ("Dunapataj a Uszód", [
                ("Zvláštní reformované obce", [f"{MNL} je od skupiny poták odlišuje jako podunajské reformované obce."])])],
        mapy=["**Tato mapa** vyznačuje pět obcí, které lexikon spojuje se skupinou poták. Mapa B. Borsose (2024) má celé Podunají v jednom regionu."],
        vyrez=(["#Kalocsai Sárköz", "Harta", "Szeremle", "Dunapataj"], 5),
        ku=[(["Kalocsa", "Homokmégy", "Szakmár", "Öregcsertő", "Drágszél"], "poták (lexikon)"),
            (["Géderlak", "Szeremle"], "krajní obce podle lexikonu"),
            (["Uszód"], "reformovaná podunajská obec (lexikon)"),
            (["Dunapataj"], "reformovaná obec (lexikon); Sárköz (Wikipedie)"),
            (["Harta"], "Sárköz jen podle Wikipedie"),
            (["Miske"], "uvnitř vymezení lexikonu, jménem ve Wikipedii"),
            (["Érsekcsanád"], "uvnitř vymezení lexikonu; k tolnaskému Sárközu ho připojují Balassa a Ortutay")]),
    dict(
        kod="14_nagykunsag_tiszazug", cislo="14", nazev="Nagykunság a Tiszazug",
        podklady=[SEVER],
        uvod="Velká Kumánie byla podobně jako Kiskunság samosprávným obvodem. Na jihu sousedí s Tiszazugem v ohbí Tisy a Körösu a dvě obce uvádějí "
             "prameny v obou krajích.",
        nazory=[("Nagykunság", [
            ("Šest obcí samosprávy",
             [f"{MNL} (heslo 3-2022): Karcag, Kisújszállás, Kunhegyes, Kunmadaras, Túrkeve a Kunszentmárton."]),
            ("Širší kraj po roce 1876",
             ["Podle téhož hesla se jméno po zániku samosprávy rozšířilo i na Abádszalók, Törökszentmiklós, Mezőtúr a Dévaványu."]),
            ("I obce na kumánských pustách", [f"{WIKI} přidává Berekfürdő, Kuncsorbu a Mesterszállás."])]),
            ("Tiszazug", [
                ("Šest obcí", [f"{MNL} (heslo 5-657): Tiszainoka, Tiszakürt, Tiszaug, Tiszasas, Csépa a Szelevény."]),
                ("Dvanáct obcí",
                 [f"{WIKI} přidává mimo jiné Kunszentmárton, Mesterszállás, Öcsöd a Cibakházu. Tiszaföldvár připojuje jen z národopisného hlediska."])])],
        mapy=["**Mapa B. Borsose (2024)** vede mezi oběma kraji hranici středních regionů. Kunszentmárton je na etnomapě v Nagykunságu."],
        vyrez=(["#Nagykunság", "#Tiszazug", "Mezőtúr", "Törökszentmiklós", "Dévaványa"], 5),
        ku=[(["Karcag", "Kisújszállás", "Kunhegyes", "Kunmadaras", "Túrkeve"], "Nagykunság, stará samospráva"),
            (["Kunszentmárton"], "stará samospráva; Tiszazug (Wikipedie)"),
            (["Mesterszállás"], "Nagykunság i Tiszazug (Wikipedie)"),
            (["Berekfürdő", "Kuncsorba"], "vznikly na kumánských pustách"),
            (["Abádszalók", "Törökszentmiklós", "Mezőtúr", "Dévaványa"], "Nagykunság jen v širším pojetí"),
            (["Tiszainoka", "Tiszakürt", "Tiszaug", "Tiszasas", "Csépa", "Szelevény"], "Tiszazug (lexikon)"),
            (["Öcsöd", "Cserkeszőlő", "Nagyrév", "Cibakháza"], "Tiszazug (Wikipedie)"),
            (["Tiszaföldvár"], "Tiszazug jen národopisně (Wikipedie)")]),
    dict(
        kod="15_hajdusag_hortobagy", cislo="15", nazev="Hajdúság a Hortobágy",
        podklady=[SEVER],
        uvod="Hajdúság dostal jméno podle měst, která získali hajduci výsadami. Později se tak jmenovala celá župa a prameny používají obojí význam.",
        nazory=[("Hajdúság", [
            ("Šest hajduckých měst",
             [f"{MNL} (heslo 2-912): Hajdúszoboszló, Hajdúböszörmény, Hajdúnánás, Hajdúhadház, Hajdúdorog a Vámospércs."]),
            ("Celá župa Hajdú (1876–1950)", ["Totéž heslo ji uvádí jako širší význam jména, i s okolím Debrecína."]),
            ("I Polgár", [f"{WIKI} ho řadí mezi staré hajducké obce."])]),
            ("Hortobágy", [
                ("Pastviny kolem řeky",
                 [f"{MNL} (heslo 2-1392) mluví o rovině, kterou od 18. století užíval hlavně Debrecín. Podíl na ní měly i Hajdúböszörmény, Balmazújváros, Nádudvar, Püspökladány, Karcag a Kunmadaras."])]),
            ("Karcag a Kunmadaras", [
                ("Nagykunság, zčásti Hortobágy", ["Lexikon je jmenuje u obou krajů: jako kumánské obce i jako podílníky na hortobágyských pastvinách."])])],
        mapy=["**Mapa B. Borsose (2024)** má Hajdúság, Hortobágy i Nagykunság v jednom středním regionu. Na etnomapě je vyznačeno šest hajduckých měst; ta spolu "
              "nesousedí všechna. Hajdúhadház má Borsosova mapa v barvě Nyírségu, na etnomapě je v jednom regionu s ostatními hajduckými městy."],
        vyrez=(["#Hajdúság", "Polgár", "Debrecen", "Karcag", "Hortobágy", "Püspökladány"], 5),
        ku=[(["Hajdúszoboszló", "Hajdúböszörmény", "Hajdúnánás", "Hajdúhadház", "Hajdúdorog", "Vámospércs"], "šest hajduckých měst"),
            (["Polgár"], "staré hajducké město jen podle Wikipedie"),
            (["Debrecen"], "Hajdúság v širším smyslu; pastviny na Hortobágyi"),
            (["Balmazújváros", "Nádudvar", "Püspökladány"], "župa Hajdú; podíl na Hortobágyi"),
            (["Karcag", "Kunmadaras"], "Nagykunság; podíl na Hortobágyi"),
            (["Hortobágy"], "samostatná obec až ve 20. století")]),
    dict(
        kod="16_tokaj_bodrogkoz_taktakoz", cislo="16", nazev="Tokaj-Hegyalja, Taktaköz a Bodrogköz",
        podklady=[SEVER],
        uvod="U Tokaje se setkávají vinařské kopce s nížinami podél Bodrogu, Takty a Tisy. Několik obcí leží na úpatí, a prameny je uvádějí ve dvou krajích.",
        nazory=[("Tarcal a Tokaj", [
            ("K Tokaj-Hegyalji", [f"{MNL} (heslo 2-1214) je jmenuje mezi jedenácti hegyaljaskými městečky."]),
            ("K Taktaközu", [f"{WIKI} je uvádí mezi důležitými obcemi Taktaközu.",
                               "Podle lexikonu (heslo 5-317) leží zemplínské obce při Taktě mimo něj, jejich katastry do něj ale zasahují."])]),
            ("Rozsah Tokaj-Hegyalje", [
                ("Městečka a německé osady", [f"{MNL}: jedenáct městeček od Szerencse po Sátoraljaújhely, dále Hercegkút a Károlyfalva."]),
                ("27 obcí vinařské oblasti", [f"{WIKI} přebírá právní vymezení tokajské vinařské oblasti."])]),
            ("Zalkod, Kenézlő a Viss", [
                ("Zvláštní část Bodrogzug",
                 [f"{MNL} (heslo 1-804) je odlišuje jako jihozápadní cíp Bodrogközu, který patřil k Szabolcsi, ne k Zemplínu."])]),
            ("Sárospatak a Sátoraljaújhely", [
                ("K Tokaj-Hegyalji, na okraji Bodrogközu",
                 ["Patří k hegyaljaským městečkům, pro Bodrogköz byly podle lexikonu trhovými středisky."])])],
        mapy=["**Mapa B. Borsose (2024)** vede mezi kopci a nížinou hranici velkých regionů, Horní země a severovýchodu Alföldu. Tokaj, Tarcal i Sátoraljaújhely na ní mají barvu severovýchodu, devět z 22 obcí Bodrogközu na východě barvu kraje Szatmár és Bereg, Taktaharkány a Tiszalúc barvu Horní země.",
              "**Tato mapa** nechává každý z těchto malých krajů celý v jednom regionu: Tokaj-Hegyalja v regionu Kelet-Felföld, Taktaköz a Bodrogköz v regionu Nyírség és környéke."],
        vyrez=(["#Tokaj-Hegyalja", "#Taktaköz", "#Bodrogköz"], 4),
        ku=[(["Tarcal", "Tokaj"], "Tokaj-Hegyalja (lexikon); Taktaköz (Wikipedie)"),
            (["Sárospatak", "Sátoraljaújhely"], "Tokaj-Hegyalja; střediska na okraji Bodrogközu"),
            (["Prügy", "Taktaharkány", "Tiszalúc"], "Taktaköz (lexikon)"),
            (["Zalkod", "Kenézlő", "Viss"], "Bodrogzug, historicky Szabolcs"),
            (["Hercegkút"], "německá osada Hegyalje")]),
    dict(
        kod="17_nyirseg_retkoz_szatmar", cislo="17", nazev="Nyírség, Rétköz, Szatmár a Bereg",
        podklady=[SEVER],
        uvod="Na severovýchodě Maďarska se kraje vymezují půdou a vodou: písčitý Nyírség obklopují nivy a bývalé bažiny. Lexikon obce většinou nejmenuje "
             "a zeměpisné výčty se překrývají.",
        nazory=[("Nyírség a Rétköz", [
            ("Rétköz jako bývalá bažina",
             [f"{MNL} (heslo 4-934) ho klade mezi Tisu a písky Nyírségu do katastrů 28 až 30 obcí a jmenuje Dombrád, Nagyhalász a Paszab."]),
            ("Pět obcí v obou výčtech",
             [f"{WIKI} uvádí Dombrád, Kemecse, Kótaj, Nyírbogdány a Rétközberencs v Rétközu i v Nyírségu."]),
            ("Severní okraj k Nyírségu",
             ["I. Páll (1980, s. 43–44) má Anarcs, Győröcske, Tiszabezdéd a Záhony v severním Nyírségu; Wikipedie je uvádí v Rétközu."]),
            ("Tiszadob mimo Rétköz",
             [f"{WIKI} ho má v Rétközu, I. Páll (1989, s. 205) i K. Kurucz (1989, s. 7) v kraji nyíri Mezőség."])]),
            ("Nyírség a Szatmár (Mérk, Vállaj, Nagyecsed)", [
                ("K Nyírségu", [f"{WIKI} je má ve výčtu Nyírségu."]),
                ("K Szatmáru", ["Nagyecsed a Vállaj uvádí tatáž encyklopedie i na Szatmárské rovině.",
                                 "Na mapě B. Borsose i na etnomapě jsou všechny tři v barvě Szatmáru."])]),
            ("Bereg", [
                ("Jen pravý břeh Tisy", [f"{MNL} (heslo 5-649) zná jen Beregi Tiszahát (druhý význam hesla Tiszahát): pravý břeh Tisy naproti szatmárskému Tiszahátu."]),
                ("Okres Vásárosnamény",
                 [f"{WIKI} uvádí, že okres vznikl roku 1923 ze zbytku Beregské župy. V dnešním okrese (od roku 2013) jsou i Nyírmada a Pusztadobos, "
                  "které má i ve výčtu Nyírségu."])]),
            ("Vnitřní členění Szatmáru", [
                ("Tiszahát, Erdőhát, Szamoshát a Túrhát",
                 [f"{MNL} popisuje tyto části zvlášť a shrnuje je pod jménem Szamosköz (heslo 4-1506); heslo Szatmár nemá. Erdőhát podle něj splývá se západem Túrhátu."])])],
        mapy=["**Mapa B. Borsose (2024)** odděluje Nyírség od Szatmáru a Beregu odstínem. Větší část Vásárosnamény má v barvě Nyírségu, podle toho je zařazené i na etnomapě. Ta řadí všech pět obcí uvedených v obou výčtech do Rétközu, Tiszadob ne."],
        vyrez=(["#Rétköz", "Vásárosnamény", "Nagyecsed", "Vállaj", "Mátészalka", "Tarpa", "Tiszadob"], 5),
        ku=[(["Dombrád", "Kemecse", "Kótaj", "Nyírbogdány", "Rétközberencs"], "Rétköz i Nyírség"),
            (["Nagyhalász", "Paszab"], "Rétköz (lexikon)"),
            (["Anarcs", "Győröcske", "Tiszabezdéd", "Záhony"], "Rétköz (Wikipedie); severní Nyírség (Páll 1980)"),
            (["Tiszadob"], "Rétköz (Wikipedie); nyíri Mezőség (Páll 1989, Kurucz 1989)"),
            (["Mérk", "Vállaj", "Nagyecsed"], "na rozhraní Nyírségu a Szatmáru"),
            (["Mátészalka"], "Szamoshát (lexikon)"),
            (["Nyírmada", "Pusztadobos"], "okres Vásárosnamény; výčet Nyírségu"),
            (["Tarpa", "Vásárosnamény"], "střediska Beregu")]),
]

SU = sporna_uzemi.Sporna(
    MAPA, BODY, jednotka=("obec", "obce", "po obcích"), okresy="župy",
    tiraz="Podkladová data: OpenStreetMap (ODbL), KSH (CC BY 4.0); upraveno: výběr, generalizace",
    uvod="Území, na jejichž zařazení nebo rozsahu se prameny neshodnou. U každého jsou jednotlivé názory: kdo je zastává a o co se opírají. Pořadí "
         "názorů nevyjadřuje jejich váhu. První území se týkají velkých krajů, další malých krajů a skupin. Čísla hesel u Maďarského "
         "národopisného lexikonu (Magyar Néprajzi Lexikon, 1977–1982) odpovídají adresám jeho elektronického vydání. Maďarsko nemá katastry "
         "v českém smyslu, tabulky proto uvádějí obce.")

if __name__ == "__main__":
    SU.hlavni(sys.argv[1:])
