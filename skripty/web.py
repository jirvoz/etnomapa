#!/usr/bin/env python3
"""Vygeneruje statickou stránku web/ (index.html + obrázky + PDF) s koncepty mapy,
zajímavostmi a seznamem sporných bodů.

Spuštění z kořene projektu:  .venv/bin/python -I skripty/web.py
"""
from pathlib import Path
import html
import json
import importlib.util
import re
import shutil
import subprocess
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
DATUM = "13. 12. 2026"
KONTAKT = "etnomapa@kosarky.cz"
REPO = "https://github.com/jirvoz/etnomapa"

# texty ke sporným bodům (varianty, doklady, návrh) se píšou na jednom místě: skripty/sporne_prehled.py
_sp = importlib.util.spec_from_file_location("sporne_prehled", ROOT / "skripty/sporne_prehled.py")
SP = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(SP)

KONCEPTY = [
    ("A", "koncept_A_s_rejstrikem", "S rejstříkem",
     "Formát na výšku: nahoře mapa se sítí 10 × 10 km a všemi obcemi, pod ní abecední rejstřík všech měst a dědin "
     "Slovácka (i těch, které jsou dnes částí jiné obce) s barvou podregionu a čtvercem sítě.",
     "Nejpraktičtější: kdo hledá svou dědinu, najde ji v rejstříku a hned vidí, do kterého podregionu patří. "
     "Rejstřík je čitelný i na menším formátu.",
     "Mapa zabírá jen horní polovinu listu, je proto v menším měřítku a popisky dědin jsou drobné. "
     "Výtvarně střízlivá."),
    ("B", "koncept_B_vsechny_dediny", "Všechny dědiny",
     "Každý katastr zvlášť, odstínem rozlišené krojové okrsky podle Niederleho a Klvani, všechny obce popsané, "
     "šrafou přechodná pásma a tečkami obce s tradicí přenesenou po roce 1945.",
     "Nejvíc informací: každý si najde svou dědinu i krojový okrsek. Poctivě ukazuje, co je nejisté.",
     "Na plakát je potřeba velký formát (A0), jinak jsou popisky drobné. Výtvarně nejstřízlivější."),
    ("C", "koncept_C_usporna", "Úsporná",
     "Barevná mapa na bílém papíře: podregion má jen světlý tón a sytější lem podél hranice, okolí Slovácka zůstává "
     "bílé. Všechny dědiny popsané, krojové okrsky čárkovanou hranicí a názvem, přechodná pásma šrafou v barvě "
     "sousedního podregionu, tečkami obce s tradicí přenesenou po roce 1945.",
     "Levný barevný tisk: potištěno je jen asi 40 % listu, většinou světlými tóny, zbytek zůstává bílý; tiskne se "
     "proto jako barevná grafika, ne jako plnobarevný tisk. Černé popisky na téměř bílém podkladu se dobře čtou "
     "a mapa snese i obyčejný papír.",
     "Výtvarně střízlivá, bez reliéfu a silnic. Podregiony drží pohromadě hlavně lem, světlý tón plochy může na slabší "
     "tiskárně skoro zmizet."),
    ("D", "koncept_D_usporna_s_reliefem", "Úsporná s reliéfem",
     "Tatáž mapa se šedým stínováním terénu a s vrcholy. Za hranicí Slovácka stíny během několika kilometrů "
     "zeslábnou do bílé.",
     "Ukazuje Chřiby, Bílé Karpaty i roviny Podluží a jejich pokračování za hranicí. Okolí zůstává převážně bílé, "
     "potištěno je asi 45 % listu.",
     "Stíny ubírají drobným popiskům na čitelnosti. Stínování je rastrový obrázek vložený do vektorové mapy, "
     "při velkém zvětšení je měkčí než kresba."),
    ("E", "koncept_E_atlasova_s_reliefem", "Atlasová s reliéfem",
     "Klasická kartografie: stínovaný reliéf, tlumené barvy s lemem podél hranic, řeky, silnice, vrcholy "
     "a všechny obce Slovácka.",
     "Působí odborně a je vidět, jak podregiony souvisejí s krajinou (Chřiby, Bílé Karpaty, úval Moravy). "
     "Dobře snese hodně popisků.",
     "Méně „folklorní“ nálada."),
    ("F", "koncept_F_cernobila", "Černobílá",
     "Tatáž mapa jako modrotisková (L), ale černě na bílém papíře. Podregiony se liší technickým rastrem (tečky, čáry, "
     "mřížka, křížky, kroužky), ne barvou ani polotónem.",
     "Vytiskne se na každé černobílé tiskárně a snese i kopírku; hodí se do školy, na vývěsku nebo k vybarvení.",
     "Střízlivá, bez výtvarného pojetí; jen města a názvy podregionů, žádné dědiny ani přechodná pásma."),
    ("G", "koncept_G_nastenna", "Nástěnná",
     "Plochy podregionů v barvách krojových nití, podél hranic prošité předním stehem, pod nimi jemný reliéf; "
     "tmavý titulní pás a legenda jako barevné karty podregionů.",
     "Živá a z dálky přehledná; barvy vycházejí přímo ze slováckých krojů. Mapa zabírá celou "
     "plochu listu, a proto působí klidně a území má dost místa.",
     "Na tmavých plochách (Podluží, Horňácko, Uherskobrodsko) se hůř čtou drobné popisky obcí."),
    ("H", "koncept_H_moderni_plakat", "Moderní plakát",
     "Formát na výšku, ploché syté barvy, zaoblené tvary, velká typografie a devět karet podregionů "
     "s jejich středisky a tím, čím jsou známé.",
     "Nejvíc „plakátový“, čitelný na první pohled, dobře se tiskne i v menším formátu.",
     "Jen hlavní města, žádné dědiny; tvary jsou zjednodušené, takže se nehodí k hledání konkrétní obce."),
    ("I", "koncept_I_stara_mapa", "Stará mapa",
     "Pergamen, kopečková kresba hor, akvarelově lemované hranice, kartuš s titulem, růžice a zeměpisná síť.",
     "Dekorativní, hodí se do interiéru; připomíná staré mapy Moravy (Komenský, Müller).",
     "Stylizace je na úkor přesnosti čtení; drobné popisky jsou na texturovaném pozadí hůř čitelné."),
    ("J", "koncept_J_ze_jmen", "Ze jmen",
     "Typografická mapa: každý katastr vyplňuje jméno jeho dědiny nebo města, tvar katastru určuje velikost a sklon "
     "písma, barva písma podregion. Hranice se nekreslí, řeky jsou napsané svým jménem podél toku, kurzívou jsou "
     "přechodná pásma a tradice přenesená po roce 1945.",
     "Výrazný dekorativní plakát; každý si v něm najde svou dědinu a mapa sama říká, že Slovácko tvoří jeho dědiny.",
     "Velikost jména se řídí velikostí katastru, ne významem obce (Hluk nebo Strání jsou větší než Uherské Hradiště). "
     "Na A3 jsou nejmenší jména drobná, koncept počítá s formátem A1 až A0. Krojové okrsky neukazuje."),
    ("K", "koncept_K_sablona", "Šablona",
     "Mapa jako školní obkreslovací šablona z průhledného plastu: hranice podregionů a řeky jsou štěrbiny "
     "s můstky, města otvory, názvy a šrafa přechodných pásem jsou ryté, spodní hrana je pravítko v kilometrech. "
     "Tvar drží pohromadě jako jeden kus.",
     "Mapu si každý nakreslí sám: hodí se do školy, pro dětské soubory a do muzejních dílen. Vyrábí se laserem "
     "nebo řezacím plotrem.",
     "Vyřezání zatím nikdo nezkoušel, šířky štěrbin a můstků jsou odhad a pro výrobu chybí samostatný export "
     "řezů. Na šabloně jsou jen města."),
    ("L", "koncept_L_modrotiskova", "Modrotisková",
     "Bílá kresba na indigu jako modrotisk. Podregion vyplňuje vzor skutečné modrotiskové sukně nebo zástěry z téhož "
     "podregionu: vektorová kresba podle fotografií sbírkových předmětů Národního ústavu lidové kultury (Radějov, "
     "Syrovín, Buchlovice, Strání, Louka). V legendě je u každého vzoru obec a součást kroje.",
     "Tematická a výrazná, tiskne se jednou barvou: sítotisk, textil (taška, utěrka), razítko. Vzory jsou převzaté "
     "z dokladů, ne vymyšlené.",
     "Jen města a názvy podregionů, žádné dědiny ani přechodná pásma. Čtyři podregiony jsou jednobarevné: "
     "na Podluží a na Luhačovském Zálesí modrotisk v kroji doložený není, na Hanáckém Slovácku a na Moravských "
     "Kopanicích ano, ale fotografie kusu s otevřenou licencí zatím chybí."),
    ("M", "koncept_M_rezy_krajinou", "Řezy krajinou",
     "Mapa jen z čar: každá čára je výškový řez terénem od západu k východu, viděný šikmo od jihu a převýšený. "
     "Barva čáry je podregion; kde čára změní barvu, začíná jiný. Legenda je zároveň graf nadmořských výšek "
     "podregionů, od Podluží (150–293 m) po Moravské Kopanice (330–911 m).",
     "Výrazný dekorativní plakát, ukazuje, jak se Slovácko zvedá od nivy Moravy a Dyje k Bílým Karpatům. Čárovou "
     "kresbu zvládne i kreslicí plotr.",
     "Tmavý podklad znamená při tisku hodně barvy. Za hřebeny je kresba zakrytá, takže z mapy nejde přesně vyčíst, "
     "kam patří která obec; popsaná jsou jen města a měřítko platí jen od západu k východu."),
]

POCET = {9: "devět", 10: "deset", 11: "jedenáct", 12: "dvanáct", 13: "třináct", 14: "čtrnáct",
         15: "patnáct", 16: "šestnáct"}[len(KONCEPTY)]

BARVY = {"Podluží": "#de7565", "Hanácké Slovácko": "#62b3a4", "Kyjovsko": "#9cc565", "Strážnicko": "#7aa0d8",
         "Uherskohradišťsko": "#efd04f", "Uherskobrodsko": "#e99b45", "Horňácko": "#b385c4",
         "Moravské Kopanice": "#a08064", "Luhačovské Zálesí": "#e68aae"}
PORADI = ["Uherskohradišťsko", "Uherskobrodsko", "Strážnicko", "Kyjovsko", "Horňácko", "Podluží",
          "Hanácké Slovácko", "Moravské Kopanice", "Luhačovské Zálesí"]
# krátké charakteristiky (orientační; zdroj: Wikipedie, přednášky M. Šimši, nominace verbuňku)
POPIS = {
    "Uherskohradišťsko": "Střed Dolňácka: od Napajedel a Halenkovic přes Uherské Hradiště a Kunovice po Hluk, na západě "
                         "Buchlovsko a podhůří Chřibů. V návrhu k němu patří i Ostrožsko. V Kunovicích a v Hluku "
                         "se jezdí jízda králů.",
    "Uherskobrodsko": "Dolňácko pod Bílými Karpatami: Uherský Brod, Vlčnov, Nivnice, Bánov. NÚLK sem řadí 19 obcí; "
                      "návrh přidává Bojkovsko a podle Plockovy mapy Strání s Březovou (sporné, šrafou). Vlčnovská jízda králů "
                      "se koná každý rok.",
    "Strážnicko": "Strážnice, Petrov, Sudoměřice a Radějov; v návrhu i Veselsko (Veselí nad Moravou, Vnorovy, "
                  "Kněždub, Hroznová Lhota). Od roku 1946 se tu koná Mezinárodní folklorní festival; ve Strážnici "
                  "pracuje modrotisková dílna.",
    "Kyjovsko": "Kyjovské Dolňácko: severní část kolem Kyjova a jižní kolem Dubňan, Milotic a Svatobořic-Mistřína; "
                "na jihozápadě přechod k Podluží (Mutěnice, Hovorany). V Kyjově se od roku 1921 koná Slovácký rok.",
    "Horňácko": "Devět obcí v Bílých Karpatech kolem Velké nad Veličkou – vymezení, na kterém se prameny shodnou "
                "nejlíp. Známé hudeckými muzikami a Horňáckými slavnostmi.",
    "Podluží": "Nížina mezi Moravou a Dyjí: jižní část kolem Břeclavi, Lanžhota a Tvrdonic, severní kolem Mikulčic, "
               "Prušánek a Dolních Bojanovic. Charakteristický mužský kroj s červenými nohavicemi. Na Valticku a v Lednici "
               "jde o tradici obnovenou po roce 1945.",
    "Hanácké Slovácko": "Přechod mezi Slováckem a Hanou: Ždánicko, Kloboucko a jih kolem Kobylí, Velkých Pavlovic "
                        "a Čejkovic; vinařský kraj.",
    "Moravské Kopanice": "Rozptýlené osídlení v Bílých Karpatech kolem Starého Hrozenkova (Žítková, Vápenice, "
                         "Vyškovec, Lopeník). Strání a Březová, které se ke Kopanicím někdy počítají, jsou podle Plockovy "
                         "mapy zakreslené u Uherskobrodska.",
    "Luhačovské Zálesí": "Okolí Luhačovic na přechodu Slovácka, Valašska a Hané. Vymezil je národopisec "
                         "Antonín Václavík (1930).",
}

STREDISKA = {"Moravské Kopanice": "Starý Hrozenkov (obec)"}

# úpravy textů ze sporne_prehled.py pro veřejnou stránku (bez odkazů na místní soubory, bez první osoby)
WEB_NAHRADY = [
    ("Bez šraf bych se držel Plockovy mapy a Klvani 1918, tedy b).", "Bez šraf se nabízí držet se Plockovy mapy a Klvani 1918, tedy b)."),
    ("jen pokud se držíte Plockovy mapy", "jen při pojetí podle Plockovy mapy"),
    (" Klvaňovy okrsky z roku 1899 jsou teď v matici pramenů jako sloupec `Klvana1899_kroje`.", ""),
    ("Opraveno v `seznamy_obci/zdrojove_seznamy_obci.csv`; u Keprníku je to můj úsudek, ne doklad.",
     "U Keprníku jde o úsudek z pořadí v seznamu, ne o doklad."),
]

ZAJIMAVOSTI = [
    "Slovácku se dřív říkalo <strong>Moravské Slovensko</strong>; tak se jmenuje i základní národopisná "
    "monografie z let 1918–1923, ze které vychází většina dnešních vymezení.",
    "Slovácko <strong>nikdy nebylo správní jednotkou</strong>. Dnes je rozdělené mezi Jihomoravský a Zlínský kraj "
    "a jeho hranice se dají kreslit jen podle kroje, nářečí a zvyků – proto se mapy od sebe liší.",
    "Na seznamu nehmotného dědictví UNESCO má Slovácko <strong>verbuňk</strong> (2005), "
    "<strong>jízdu králů</strong> (2011; Vlčnov, Hluk, Kunovice, Skoronice) a spolu s dalšími zeměmi "
    "<strong>modrotisk</strong> (2018; dílna ve Strážnici).",
    "Josef Klvaňa popsal už roku 1899 na Slovácku <strong>28 krojových okrsků</strong> a ke každému vyjmenoval obce; "
    "v monografii Moravské Slovensko (1918) je seskupil do osmi skupin. Z jeho seznamů pracovní návrh hranic vychází.",
    "Podle Klvani platilo <strong>„jedna farnost, jeden kroj“</strong>: krojové okrsky se kryly s velkými farnostmi "
    "17. a 18. století, protože různé kroje v jednom kostele by budily posměch.",
    "V <strong>Moravském Žižkově</strong> se nosil dvojí kroj. Obec vznikla koncem 18. století, osadili ji zčásti "
    "hanáčtí Slováci a zčásti Podlužáci a jejich rody se podle Klvani krojem lišily ještě po sto letech.",
    "<strong>Horňácko</strong> je jediný podregion, na jehož rozsahu se prameny shodnou beze zbytku: devět obcí.",
    "Slovo <strong>kopanice</strong> patřilo původně jen osadám Žítková, Vápenice, Vyškovec a Lopeník: na strmých "
    "svazích se nedalo orat, a tak se půda kopala motykou.",
    "Národní ústav lidové kultury vydal v letech 2000–2003 šest brožur o <strong>slováckém verbuňku</strong>; "
    "každá vyjmenovává obce svého regionu, a tak jsou zatím nejpodrobnějším novodobým vymezením podregionů.",
    "Soutěž o nejlepšího tanečníka verbuňku má <strong>šest regionálních kol</strong>: Horňácko, Strážnicko, "
    "Uherskohradišťsko s Uherskobrodskem, Kyjovsko, Hanácké Slovácko a Podluží. Kopanice ani Luhačovské Zálesí "
    "vlastní typ verbuňku nemají.",
    "Slovo <strong>Zálesí</strong> se stěhovalo: v 19. století jím F. Bartoš označoval Uherskobrodsko "
    "a Luhačovicko dohromady, dnes patří jen okolí Luhačovic. Atlas krajiny ČR (2009) ho vede jako region vymezený "
    "jen vlastivědným výzkumem, ne jako etnografický region.",
    "<strong>Hodonín</strong> dal podlužáckému kroji jedno z jmen (Klvaňa mu říká „břeclavsko-hodonský“), "
    "mezi obcemi, kde se nosil, ho ale Klvaňa nejmenuje.",
    "Slovácko mělo přesah i za dnešní hranice: na slovenské <strong>Záhorie</strong> a do Rakouska. Podlužácký kroj "
    "se podle Klvani nosil ještě kolem roku 1870 v Cáhnově (Hohenau) a Ranšpurku (Rabensburg).",
]

PRAMENY = [
    ("NÚLK: Lidové tance z Čech, Moravy a Slezska – Mužské taneční projevy I–VI (slovácký verbuňk, 2000–2003), "
     "kapitoly Územní vymezení se seznamy obcí",
     "https://www.lidovakultura.cz/lidova-kultura/lidova-kultura-v-cr/etnograficke-regiony/"),
    ("J. Klvaňa: Kroj lidu slovenského na Moravě (1899) – 28 krojových okrsků se seznamy obcí, volné dílo "
     "v digitální knihovně MZK",
     "https://www.digitalniknihovna.cz/mzk/uuid/uuid:b262d54f-6b92-451a-84ce-91a2cb29d8fe"),
    ("L. Niederle (ed.): Moravské Slovensko I–II (1918, 1922–23) – krojové typy a seznamy obcí, převzato přes "
     "diplomovou práci L. Sečkové (UP Olomouc 2007)",
     "http://web.archive.org/web/20160304123631/http://geography.upol.cz/soubory/studium/dp/2007/2007_Seckova.pdf"),
    ("A. Boháč: hranice Moravského Slovenska, in Moravské Slovensko II (1922), volné dílo v digitální knihovně KFBZ",
     "https://www.digitalniknihovna.cz/kfbz/uuid/uuid:ceaef91b-ebe0-4a77-bddb-1a97ce9398e7"),
    ("F. Bartoš: Dialektologie moravská I (1886)", "https://archive.org/details/dialektologiemor01bartuoft"),
    ("F. V. Peřinka: Vlastivěda moravská – Val.-Klobucký okres (1905), volné dílo v digitální knihovně KFBZ",
     "https://www.digitalniknihovna.cz/kfbz/uuid/uuid:37ad7ed9-d1c8-4e24-8af9-ee70451a087e"),
    ("J. Chloupek, A. Studnička: K postavení kopaničářských dialektů mezi nářečími východomoravskými "
     "(Sborník prací FF brněnské univerzity, 1955)", "https://hdl.handle.net/11222.digilib/100233"),
    ("R. Jeřábek: Etnické a etnografické skupiny a oblasti, in Lidová kultura na Moravě (Vlastivěda moravská 10, 2000), "
     "volně v digitální knihovně NÚLK", "https://www.digitalniknihovna.cz/nulk/uuid/uuid:a74c1a3d-3c67-463a-97fa-28061e2b19d8"),
    ("J. Pajer: Zvláštnosti lidové kultury strážnického Dolňácka (Národopisné aktuality 10, 1973), volně v digitální "
     "knihovně NÚLK", "https://www.digitalniknihovna.cz/nulk/uuid/uuid:b435a3ad-ae18-4449-bf6b-c69bc7918aa8"),
    ("R. Jeřábek: mapa Národopisné oblasti Moravy a Slezska (NÚLK)",
     "https://www.lidovakultura.cz/wp-content/uploads/2016/11/mapa_regiony_morava.jpg"),
    ("R. Jeřábek, J. Vařeka, J. Woitsch: Národopisné regiony 1 : 1 500 000, in Atlas krajiny České republiky "
     "(MŽP a VÚKOZ 2009), mapa 122", ""),
    ("R. Malach, M. Válka: Etnografická a kulturně-geografická diferenciace a rajonizace Moravy a Slezska (MU Brno 2015)",
     "https://gistralik.muni.cz/data/02_diferenciace_a_rajonizace.pdf"),
    ("Tematický atlas Jihomoravského kraje (2017), mapa Národopisné oblasti",
     "https://mapy.jmk.cz/geoportal/JMKStranky/files/documents/tematicky_atlas_jmk_3_vydani.pdf"),
    ("NÚLK: Slovácký verbuňk – nominace a seznam obcí (2004)", "https://www.nulk.cz/en/2019/08/28/slovacky-verbunk/"),
    ("D. Drápala, M. Pavlicová: Etnografická rajonizace (Národopisná revue 3/2014)", "https://revue.nulk.cz/?p=1802"),
    ("M. Šimša: Regionální typy lidového oděvu – přednášky (FF MU, 2025)",
     "https://is.muni.cz/el/phil/jaro2025/ETBB109/um/"),
    ("L. Jaborník: Geograficko-etnografická charakteristika regionu Podluží (JČU 2013)",
     "https://dspace.jcu.cz/handle/20.500.14390/30509"),
    ("K. Zigáčková: Lidový oděv a kroj v životě obyvatel Podluží na příkladu obce Dolní Bojanovice (diplomová práce MU)",
     "https://is.muni.cz/th/t0t9n/"),
    ("E. Rusňáková: Hodové slavnosti ve vybraných obcích hanáckého Slovácka (bakalářská práce MU)",
     "https://is.muni.cz/th/yb2fx/"),
    ("T. Gabrhelová: Vymezení regionálních typů lidového oděvu v oblasti moravsko-slovenského pomezí "
     "(diplomová práce MU)", "https://is.muni.cz/th/s5e1b/"),
    ("Z. Tesaříková: Soutěž verbířů na MFF ve Strážnici a verbuňk na Kyjovsku a Podluží (bakalářská práce MU)",
     "https://is.muni.cz/th/fkato/"),
    ("O. Maňák: Kulturní tradice regionu Ostrožsko (diplomová práce)", "https://theses.cz/id/5be0rw/"),
    ("M. Němeček: Imaginativní geografie vybraného regionu – mentální mapy Slovácka (UP Olomouc 2018)",
     "https://theses.cz/id/vhathk/"),
    ("Sborník Slovácko (Slovácké muzeum): O. Kondrová 2004 o krojových okrscích, L. Tarcalová aj.",
     "https://eknihy.slovackemuzeum.cz/slovacko/slovacko-2004-01.pdf"),
    ("Wikipedie: Slovácko, Dolňácko, Horňácko, Podluží, Moravské Kopanice, Hanácké Slovácko, Luhačovské Zálesí",
     "https://cs.wikipedia.org/wiki/Slov%C3%A1cko"),
]

# ikona webu: vyšitý tulipán z Vápenice (vektorový obtah, původ v souboru a v oddílu Licence)
IKONA = (ROOT / "skripty/web_ikona.svg").read_text(encoding="utf-8")
FAVICON_SVG = IKONA.replace('viewBox="0 0 64 64">', 'viewBox="0 0 64 64"><title>Etnografická mapa</title>', 1)


def e(s):
    return html.escape(str(s))


def obrazky():
    (WEB / "img").mkdir(parents=True, exist_ok=True)
    (WEB / "pdf").mkdir(parents=True, exist_ok=True)
    platne = {jm for _, jm, *_ in KONCEPTY}
    for f in [*(WEB / "img").glob("koncept_*"), *(WEB / "pdf").glob("koncept_*")]:
        if f.name.split(".")[0].removesuffix("_nahled") not in platne:     # koncept přejmenovaný nebo zrušený
            f.unlink()
    for kod, jm, *_ in KONCEPTY:
        src = ROOT / "koncepty" / f"{jm}.png"
        subprocess.run(["magick", str(src), "-resize", "3000x3000", "-quality", "86", "-interlace", "Plane",
                        str(WEB / "img" / f"{jm}.jpg")], check=True)
        subprocess.run(["magick", str(src), "-resize", "1100x1100", "-quality", "82", "-interlace", "Plane",
                        str(WEB / "img" / f"{jm}_nahled.jpg")], check=True)
        shutil.copyfile(ROOT / "koncepty" / f"{jm}.pdf", WEB / "pdf" / f"{jm}.pdf")


def odkazy(t):
    """HTML text s klikacími adresami (https://…)."""
    return re.sub(r"(https?://[^\s;,)]+)", lambda m: f'<a href="{m.group(1)}">{m.group(1)}</a>', e(t))


def data_osm():
    """ODbL 4.6: odvozená data z OpenStreetMap (sídla, silnice, železnice, vrcholy, jak vstupují do map),
    dotazy Overpass a skript, který je zpracovává, ke stažení na webu."""
    d = WEB / "data"
    d.mkdir(parents=True, exist_ok=True)
    cil = d / "slovacko_osm_odvozena_data.gpkg"
    if cil.exists():
        cil.unlink()
    src = ROOT / "gis/podklad_mapy_TM.gpkg"
    for vrstva in ("sidla", "silnice", "zeleznice", "vrcholy", "staty"):
        g = gpd.read_file(src, layer=vrstva).to_crs(4326)
        g.to_file(cil, layer=vrstva, driver="GPKG")
    shutil.copyfile(ROOT / "gis/osm_silnice_zeleznice/dotaz_overpass.txt", d / "dotaz_overpass_silnice_zeleznice.txt")
    shutil.copyfile(ROOT / "gis/osm_sidla/dotaz_overpass.txt", d / "dotaz_overpass_sidla_vrcholy.txt")
    shutil.copyfile(ROOT / "gis/osm_hranice_statu/dotaz_overpass.txt", d / "dotaz_overpass_hranice_sk_at.txt")
    shutil.copyfile(ROOT / "skripty/priprav_podklad.py", d / "priprav_podklad.py")
    (d / "README.txt").write_text(f"""Etnomapa Slovácka – data odvozená z OpenStreetMap (stav {DATUM})

slovacko_osm_odvozena_data.gpkg (GeoPackage, WGS84, EPSG:4326), vrstvy tak, jak vstupují do map:
  sidla     – sídla (OSM place=*) s názvem a počtem obyvatel; přidané atributy: stat (kód státu podle vrstvy staty),
              region (podregion Slovácka podle pracovního návrhu Etnomapy), status (status obce podle RÚIAN,
              ČÚZK, 2026, CC BY 4.0)
  silnice   – hlavní silnice (OSM highway=*), sloučené podle třídy a zjednodušené
  zeleznice – železnice (OSM railway=rail), sloučené a zjednodušené
  vrcholy   – pojmenované vrcholy (OSM natural=peak) s výškou
  staty     – Česko, Slovensko a Rakousko ve výřezu mapy: hranice ČR z RÚIAN (ČÚZK, 2026, CC BY 4.0), zbytek výřezu
              rozdělený hranicí Slovensko–Rakousko z OSM (cesty sdílené relacemi 14296 a 16239)
Licence: Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/
Obsahuje data © přispěvatelé OpenStreetMap, https://www.openstreetmap.org/copyright

Postup vzniku: dotazy Overpass API (instance overpass-api.de) v souborech
dotaz_overpass_silnice_zeleznice.txt, dotaz_overpass_sidla_vrcholy.txt (staženo 2026-12-11)
a dotaz_overpass_hranice_sk_at.txt (staženo 2026-12-12), zpracování ve skriptu priprav_podklad.py
(výřez kolem Slovácka, převod do lokálního příčného Mercatoru, sloučení a zjednodušení linií, připojení atributů).
Data vstupují do map na https://etnomapa.kosarky.cz/ (koncepty A–{KONCEPTY[-1][0]}, PNG a PDF).
Kontakt: {KONTAKT}
""", encoding="utf-8")


def modrotisk_html():
    vzory = json.loads((ROOT / "skripty/modrotisk_vzory.json").read_text(encoding="utf-8"))
    kusy = {}
    for v in vzory.values():                       # jeden kus může dát vzor víc podregionům
        kusy.setdefault(v["inv"], (v, []))[1].append(v["region"])
    return "; ".join(f'<a href="{e(v["stranka"])}">{e(v["predmet"])}, {e(v["obec"])}, inv. č. {e(v["inv"])}</a> '
                     f'(vzor pro {e(", ".join(r))})' for v, r in kusy.values())


def licence_html():
    return f"""<h2 id="licence">Licence a podkladová data</h2>
<p><strong>Vlastní mapy a texty:</strong> © 2026 Etnomapa Kosárky.cz, licence
<a href="https://creativecommons.org/licenses/by-nc/4.0/deed.cs">CC BY-NC 4.0</a> (uveďte zdroj, nepoužívejte komerčně).
Podkladová data mají vlastní licence a jejich podmínky platí dál:</p>
<ul class="fakta">
<li><strong>ČÚZK, 2026</strong> – RÚIAN (hranice obcí, katastrů a České republiky) a ZABAGED® (vodní toky a plochy), licence
<a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>, podmínky:
<a href="https://cuzk.gov.cz/Predpisy/Podminky-poskytovani-prostor-dat-a-sitovych-sluzeb/Podminky-poskytovani-prostorovych-dat-CUZK.aspx">Podmínky
poskytování prostorových dat ČÚZK</a>. Upraveno: výběr území, generalizace, převod do lokálního příčného Mercatoru,
spojení katastrů do podregionů.</li>
<li><strong>Reliéf:</strong> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space
GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Organizace odpovědné za
program Copernicus nenesou odpovědnost za jakékoli užití Copernicus WorldDEM-30.</li>
<li><strong>Silnice, železnice, sídla, vrcholy a hranice Slovenska s Rakouskem:</strong> mapová data z
<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>, licence
<a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>. Data odvozená z OSM, jak vstupují do map,
a postup jejich vzniku jsou ke stažení pod ODbL: <a href="data/slovacko_osm_odvozena_data.gpkg">GeoPackage</a>,
<a href="data/README.txt">popis</a>, dotazy Overpass (<a href="data/dotaz_overpass_silnice_zeleznice.txt">silnice
a železnice</a>, <a href="data/dotaz_overpass_sidla_vrcholy.txt">sídla a vrcholy</a>,
<a href="data/dotaz_overpass_hranice_sk_at.txt">hranice Slovensko–Rakousko</a>) a
<a href="data/priprav_podklad.py">skript zpracování</a>.</li>
<li><strong>Ikona stránky:</strong> vyšitý tulipán z mužské vesty z Vápenice (Moravské Kopanice), vektorový obtah podle
fotografie Národního ústavu lidové kultury, inv. č. 1518,
<a href="https://www.esbirky.cz/predmet/muzska-vesta-3699711">eSbírky</a>, licence
<a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>; upraveno: vektorový obtah, zjednodušení, výřez.</li>
<li><strong>Vzory modrotisku v konceptu L:</strong> vektorová kresba opakující se buňky vzoru podle fotografií sbírkových
předmětů Národního ústavu lidové kultury, eSbírky, licence
<a href="https://creativecommons.org/licenses/by-nc/4.0/deed.cs">CC BY-NC 4.0</a>: {modrotisk_html()}.
Upraveno: výřez rovné části látky, průměr opakovaných otisků, srovnání šikmého záběru, převod na křivky, změna
velikosti.</li>
</ul>
<p class="pozn">Detailní mapy u sporných bodů jsou vlastní kresba ze stejných podkladových dat. Mapy jiných autorů,
se kterými jsme návrh porovnávali, se tu nezveřejňují.</p>
"""


def obrazky_sporne():
    """Detaily pracovního návrhu ke sporným místům (vlastní kresba z otevřených dat; překryvy cizích map na web nepatří)."""
    for b in SP.BODY:
        src = ROOT / "sporne_body/mapy" / f"{b['kod']}_0_navrh.png"
        if not src.exists():
            print(f"! chybí {src.relative_to(ROOT)} – detail se vynechá (spusťte sporne_mapy.py)")
            continue
        subprocess.run(["magick", str(src), "-resize", "1800x1800", "-quality", "86", "-interlace", "Plane",
                        str(WEB / "img" / f"sporne_{b['kod']}.jpg")], check=True)
        subprocess.run(["magick", str(src), "-resize", "900x900", "-quality", "82", "-interlace", "Plane",
                        str(WEB / "img" / f"sporne_{b['kod']}_nahled.jpg")], check=True)


def favicon():
    (WEB / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    png = []
    for v in (16, 32, 48):
        f = WEB / f"_fav{v}.png"
        subprocess.run(["magick", "-background", "none", "-density", "1200", str(WEB / "favicon.svg"), "-resize", f"{v}x{v}",
                        str(f)], check=True)
        png.append(str(f))
    subprocess.run(["magick", *png, str(WEB / "favicon.ico")], check=True)
    pozadi = re.search(r'<rect width="64" height="64" rx="13" fill="(#[0-9a-f]{6})"', IKONA).group(1)
    # iOS si rohy zaoblí samo: průhledné rohy se vyplní barvou pozadí ikony
    subprocess.run(["magick", "-background", pozadi, "-density", "1200", str(WEB / "favicon.svg"), "-resize", "180x180",
                    "-flatten", str(WEB / "apple-touch-icon.png")], check=True)
    subprocess.run(["magick", "-background", "none", "-density", "1200", str(WEB / "favicon.svg"), "-resize", "512x512",
                    str(WEB / "icon-512.png")], check=True)
    for f in png:
        Path(f).unlink()


def web_text(t):
    """Text ze sporne_prehled.py -> HTML pro veřejnou stránku."""
    for a, b in WEB_NAHRADY:
        t = t.replace(a, b)
    t = re.sub(r"\s*\(`[^`]*`\)", "", t)
    t = t.replace("`", "")
    return SP.md2html(t)


def tab_ku(kody, dku):
    hl, radky = SP.tabulka_ku(kody, dku)
    return ('<div class="tab"><table class="ku"><thead><tr>' + "".join(f"<th>{e(h)}</th>" for h in hl) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in radky) + "</tbody></table></div>")


def stav_bunka(c):
    st, _ = SP.stav(c)
    roz = SP.ROZHODNUTI.get(c, "")
    return f'<td><span class="st {SP.TRIDA_STAVU[st]}">{e(st)}</span>{" " + e(roz) if roz else ""}</td>'


def stav_odstavec(c):
    st, t = SP.stav(c)
    return f'<p class="stav {SP.TRIDA_STAVU[st]}"><strong>Stav: {e(st)}.</strong> {web_text(t)}</p>'


def stav_uvod():
    """Věta do úvodu sekce: které body jsou rozhodnuté nebo vyřešené."""
    roz = [c for c, (st, _) in SP.STAV.items() if st == "rozhodnuto"]
    cele = [c for c, (st, _) in SP.STAV.items() if st == "vyřešeno"]
    otevrene = [c for c in [b["cislo"] for b in SP.BODY] + [o[0] for o in SP.OSTATNI] if SP.stav(c)[0] == "otevřené"]
    a = lambda xs: ", ".join(xs[:-1]) + " a " + xs[-1] if len(xs) > 1 else xs[0]
    return (f"Body {a(roz)} rozhodl autor mapy (11. a 13. 12. 2026), body {a(cele)} jsou vyřešené podle pramenů"
            + (f"; otevřené {'zůstává bod' if len(otevrene) == 1 else 'zůstávají body'} {a(otevrene)}" if otevrene else "")
            + ". Popis, varianty a doklady zůstávají u všech bodů, aby bylo vidět, proč je mapa nakreslená právě takto.")


def stav_ku(kod, sporne):
    c = SP.bod_vyreseneho_ku(kod, sporne)
    return (f'<span class="st ok">{e(SP.stav(c)[0])} (bod {e(c)})</span>' if c else
            '<span class="st otevrene">otevřené</span>')


def sporne_html():
    nav = pd.read_csv(ROOT / "seznamy_obci/navrh_prirazeni_KU.csv", dtype=str).fillna("")
    mat = pd.read_csv(ROOT / "seznamy_obci/matice_KU_x_zdroje.csv", dtype=str).fillna("")
    cm = SP.cteni_map(nav)
    dku = mat.merge(nav[["KOD", "region", "podoblast", "sporne"]], on="KOD", how="left").merge(
        cm[["KOD", "Plocek2002", "Plocek2002_podil", "MalachValka2015", "Jerabek"]], on="KOD", how="left").fillna("")
    duk = pd.read_csv(ROOT / "sporne_body/dukazy_vse.csv", sep=";", dtype=str).fillna("")
    h = ['<div class="tab"><table><thead><tr><th>Bod</th><th>Sporné místo</th><th>Návrh</th><th>Jistota</th>'
         '<th>Rozhodnutí</th></tr></thead><tbody>']
    for b in SP.BODY:
        h.append(f'<tr><td class="c"><a href="#bod-{b["cislo"]}">{b["cislo"]}</a></td><td>{e(b["nazev"])}</td>'
                 f'<td>{e(SP.KRATCE[b["cislo"]])}</td><td>{e(b["jistota"].split(" –")[0])}</td>{stav_bunka(b["cislo"])}</tr>')
    for c, n, _, _, _ in SP.OSTATNI:
        h.append(f'<tr><td class="c"><a href="#bod-{c}">{c}</a></td><td>{e(n)}</td><td>{e(SP.KRATCE[c])}</td><td>–</td>'
                 f'{stav_bunka(c)}</tr>')
    h.append("</tbody></table></div>")
    for b in SP.BODY:
        _, obce, okraj = SP.SM.BODY[b["kod"]]
        _, kody = SP.SM.okno(obce, okraj)
        h.append(f'<article class="bod" id="bod-{b["cislo"]}"><h3><span class="kod">{b["cislo"]}</span>{e(b["nazev"])}</h3>'
                 f"{stav_odstavec(b['cislo'])}<p>{web_text(b['otazka'])}</p><div class=\"vars\">")
        for oz, popis, pro, proti in b["varianty"]:
            h.append(f'<div class="var"><h4><span>{e(oz)}</span>{e(popis)}</h4>' +
                     ('<ul class="pro">' + "".join(f"<li>{web_text(x)}</li>" for x in pro) + "</ul>" if pro else "") +
                     ('<ul class="proti">' + "".join(f"<li>{web_text(x)}</li>" for x in proti) + "</ul>" if proti else "") + "</div>")
        mapka = ""
        if (ROOT / "sporne_body/mapy" / f"{b['kod']}_0_navrh.png").exists():
            mapka = (f'<a class="mapka" href="img/sporne_{b["kod"]}.jpg"><img src="img/sporne_{b["kod"]}_nahled.jpg" '
                     f'alt="Detail pracovního návrhu po katastrech: {e(b["nazev"])}" loading="lazy">'
                     "<span>Detail pracovního návrhu po katastrech (kliknutím zvětšit)</span></a>")
        h.append('</div><div class="dva"><div><h4>Co ukazují mapy</h4><ul>' +
                 "".join(f"<li>{web_text(x)}</li>" for x in b["mapy"]) + "</ul></div>" + mapka + "</div>")
        h.append(f'<div class="navrh"><p><strong>Návrh:</strong> {web_text(b["navrh"])}</p>'
                 f'<p><strong>V mapě zapracováno:</strong> {web_text(SP.HOTOVO[b["cislo"]])}</p>'
                 f'<p><strong>Jistota:</strong> {e(b["jistota"])}</p></div>')
        h.append("<details><summary>Po katastrech: návrh, krojové okrsky, NÚLK a čtení map</summary>" + tab_ku(kody, dku) +
                 '<p class="pozn">Sloupce „Plocek 2002“, „Malach–Válka“ a „Jeřábek“ jsou strojově přečtené z georeferencovaných '
                 "map a jsou orientační; číslo v závorce je podíl převažující barvy, pokud je pod 0,6 (katastr leží na hranici "
                 "barev).</p></details></article>")
    for c, n, _, text, nv in SP.OSTATNI:
        h.append(f'<article class="bod" id="bod-{c}"><h3><span class="kod">{c}</span>{e(n)}</h3>{stav_odstavec(c)}<p>{web_text(text)}</p>'
                 f'<div class="navrh"><p><strong>Návrh:</strong> {web_text(nv)}</p>'
                 f'<p><strong>V mapě zapracováno:</strong> {web_text(SP.HOTOVO[c])}</p></div>')
        if c == "12":
            auto = dku[dku["sporne"].str.contains("automaticky")]
            h.append("<details><summary>Automaticky doplněné katastry a co o nich říkají nové prameny</summary>" +
                     tab_ku(set(auto["KOD"]), dku) + "</details>")
        h.append("</article>")
    return "".join(h), len(duk), duk["pramen"].nunique(), duk["obec"].nunique()


def data():
    g = ROOT / "gis/podklad_mapy_TM.gpkg"
    ku = gpd.read_file(g, layer="ku").fillna("")
    sl = ku[ku["region"] != ""]
    obce = gpd.read_file(g, layer="obce", ignore_geometry=True).fillna("")
    sid = gpd.read_file(g, layer="sidla", ignore_geometry=True).fillna("")
    z = np.load(ROOT / "gis/relief_TM.npz")
    dem, (x0, x1, y0, y1), krok = z["dem"], z["extent"], float(z["krok"])
    obrys = sl.geometry.union_all()
    xs = x0 + (np.arange(dem.shape[1]) + 0.5) * krok
    ys = y1 - (np.arange(dem.shape[0]) + 0.5) * krok
    XX, YY = np.meshgrid(xs[::3], ys[::3])
    m = shapely.contains_xy(obrys, XX, YY)
    d3 = dem[::3, ::3]
    stat = {"plocha": sl.area.sum() / 1e6, "ku": len(sl), "obce": int((obce["region"] != "").sum()),
            "vyska_max": float(d3[m].max()), "vyska_min": float(d3[m].min()),
            "sporne": int((sl["sporne"] != "").sum()),
            "vyreseno": int(sum(bool(SP.bod_vyreseneho_ku(k, t)) for k, t in zip(sl["KOD"], sl["sporne"]) if t))}
    reg = []
    for r in PORADI:
        k = sl[sl["region"] == r]
        mesta = sid[(sid["region"] == r) & sid["place"].isin(["town", "city"])].sort_values("obyv", ascending=False)
        typy = sorted({p for p in k["podoblast"] if p})
        reg.append({"region": r, "ku": len(k), "obce": int((obce["region"] == r).sum()),
                    "plocha": k.area.sum() / 1e6, "mesta": list(dict.fromkeys(mesta["nazev"]))[:5], "typy": typy})
    sp = pd.read_csv(ROOT / "seznamy_obci/navrh_prirazeni_KU.csv", dtype=str).fillna("")
    sp = sp[sp["sporne"] != ""].sort_values(["region", "NAZEV"])
    return stat, reg, sp


CSS = """
:root{--bg:#faf6ee;--ink:#23201c;--mut:#6a635a;--line:#e3dccd;--acc:#b5121b;--card:#fff}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif}
a{color:#8f0e15}
header{background:#fff;border-bottom:6px solid var(--acc)}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}
header .wrap{padding-top:38px;padding-bottom:28px}
h1{font-size:clamp(2.1rem,5vw,3.6rem);line-height:1.05;margin:0 0 .35em;letter-spacing:-.02em}
h2{font-size:1.75rem;margin:2.6em 0 .6em;padding-top:.4em;border-top:1px solid var(--line)}
h3{font-size:1.15rem;margin:0 0 .3em}
.lead{font-size:1.15rem;max-width:60em;margin:.2em 0 .8em}
.uvod{max-width:60em;margin:.2em 0 .8em}
.stav{display:inline-block;background:#fdeeba;border:1px solid #e3c65a;border-radius:6px;margin:.2em 0 .6em;padding:.3em .8em;font-size:.95rem}
nav{margin-top:1.1em;display:flex;flex-wrap:wrap;gap:.5em 1.2em;font-size:.97rem}
.grid{display:grid;gap:22px;grid-template-columns:repeat(auto-fill,minmax(330px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
.card img{display:block;width:100%;height:250px;object-fit:cover;object-position:center;border-bottom:1px solid var(--line);background:#eee}
.card .in{padding:14px 16px 16px;display:flex;flex-direction:column;gap:.55em;flex:1}
.card p{margin:0;font-size:.95rem}
.kod{display:inline-block;background:var(--acc);color:#fff;border-radius:5px;padding:0 .45em;margin-right:.4em;font-weight:700}
.plus::before{content:"+ ";font-weight:700;color:#2c7a3f}
.minus::before{content:"− ";font-weight:700;color:#a33}
.odkazy{margin-top:auto;font-size:.93rem;display:flex;gap:1.1em;padding-top:.3em}
.tiles{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));margin:1em 0 1.4em}
.tile{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.tile b{display:block;font-size:1.7rem;line-height:1.15}
.tile span{color:var(--mut);font-size:.9rem}
ul.fakta{padding-left:1.2em;max-width:62em}
ul.fakta li{margin:.45em 0}
.tab{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:.93rem}
th,td{text-align:left;padding:.55em .8em;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#f4efe3;font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:0}
td.c{white-space:nowrap;text-align:right}
.chip{display:inline-block;width:.95em;height:.95em;border-radius:3px;margin-right:.45em;vertical-align:-.1em;border:1px solid rgba(0,0,0,.25)}
.bod{background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin:22px 0}
.bod>h3{font-size:1.25rem;margin-bottom:.45em}
.bod>p{max-width:64em}
.vars{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));margin:.9em 0 1.1em}
.var{border:1px solid var(--line);border-radius:8px;padding:10px 13px;background:#fdfbf6}
.var h4{margin:0 0 .35em;font-size:.98rem;line-height:1.35}
.var h4 span{display:inline-block;background:#6a635a;color:#fff;border-radius:4px;padding:0 .45em;margin-right:.45em;font-size:.84rem}
.var ul{margin:.3em 0 0;padding-left:1.3em;font-size:.92rem}
.var li{margin:.28em 0}
ul.pro li::marker{content:"+ ";color:#2c7a3f;font-weight:700}
ul.proti li::marker{content:"− ";color:#a33;font-weight:700}
.dva{display:grid;gap:18px;grid-template-columns:minmax(0,1.55fr) minmax(220px,1fr);align-items:start}
.dva h4{margin:.1em 0 .3em;font-size:1rem}
.dva ul{margin:0;padding-left:1.2em;font-size:.94rem}
.dva li{margin:.35em 0}
.mapka{display:block;border:1px solid var(--line);border-radius:8px;overflow:hidden;text-decoration:none;color:var(--mut);font-size:.86rem;background:#fff}
.mapka img{display:block;width:100%;height:auto}
.mapka span{display:block;padding:.35em .7em}
.stav.ok,.st.ok{background:#e1f0e3}.stav.cast,.st.cast{background:#eef2d8}.stav.otevrene,.st.otevrene{background:#f5e9e5}
.st{display:inline-block;padding:.05em .5em;border-radius:5px;font-size:.88rem;white-space:nowrap}
.navrh{background:#fff7e0;border-left:4px solid #d9a441;border-radius:0 8px 8px 0;padding:.5em 1em;margin:1.1em 0 .4em}
.navrh p{margin:.35em 0;font-size:.96rem}
table.ku{font-size:.8rem}
table.ku th{white-space:normal}
@media (max-width:760px){.dva{grid-template-columns:1fr}.bod{padding:14px 14px}}
details{margin:1.2em 0}
summary{cursor:pointer;font-weight:600}
.pozn{color:var(--mut);font-size:.92rem;max-width:62em}
footer{margin-top:3.5em;background:#fff;border-top:1px solid var(--line);font-size:.9rem;color:var(--mut)}
footer .wrap{padding-top:22px;padding-bottom:30px}
@media (max-width:560px){body{font-size:16px}.card img{height:200px}}
"""


def cislo(v, des=0):
    return f"{v:,.{des}f}".replace(",", " ").replace(".", ",")


def stranka(stat, reg, sp):
    sporne, n_duk, n_pram, n_obci = sporne_html()
    k_html = []
    for kod, jm, nazev, popis, plus, minus in KONCEPTY:
        k_html.append(f"""<article class="card" id="koncept-{kod}">
<a href="img/{jm}.jpg"><img src="img/{jm}_nahled.jpg" alt="Koncept {kod} – {e(nazev)}: náhled mapy Slovácka" loading="lazy"></a>
<div class="in"><h3><span class="kod">{kod}</span>{e(nazev)}</h3>
<p>{e(popis)}</p><p class="plus">{e(plus)}</p><p class="minus">{e(minus)}</p>
<div class="odkazy"><a href="img/{jm}.jpg">Velký náhled</a><a href="pdf/{jm}.pdf">PDF pro tisk (vektor)</a></div></div>
</article>""")
    r_html = []
    for r in reg:
        typy = ", ".join(r["typy"]) if r["typy"] else "–"
        r_html.append(f"""<tr><td><span class="chip" style="background:{BARVY[r['region']]}"></span><strong>{e(r['region'])}</strong></td>
<td>{e(', '.join(r['mesta']) or STREDISKA.get(r['region'], '–'))}</td><td class="c">{r['obce']}</td><td class="c">{r['ku']}</td>
<td class="c">{cislo(r['plocha'])}</td><td>{e(typy)}</td><td>{e(POPIS[r['region']])}</td></tr>""")
    sp_html = "".join(
        f"<tr><td>{e(r.NAZEV)}</td><td>{e(r.OBEC)}</td><td><span class=\"chip\" style=\"background:{BARVY[r.region]}\"></span>"
        f"{e(r.region)}</td><td>{e(r.sporne)}</td><td>{stav_ku(r.KOD, r.sporne)}</td></tr>" for r in sp.itertuples())
    z_html = "".join(f"<li>{z}</li>" for z in ZAJIMAVOSTI)
    p_html = "".join(f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' if u else f"<li>{e(t)}</li>" for t, u in PRAMENY)
    return f"""<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Etnografická mapa – národopisné regiony Slovácka (pracovní verze)</title>
<meta name="description" content="Mapa národopisných regionů Slovácka volně ke stažení a k tisku jako plakát: {POCET} návrhů vzhledu, zajímavosti a sporná místa hranic s doklady z pramenů. Data a skripty k vlastním úpravám jsou v otevřeném repozitáři.">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#b5121b">
<meta property="og:title" content="Etnografická mapa – národopisné regiony Slovácka">
<meta property="og:description" content="Mapa národopisných regionů Slovácka volně ke stažení: {POCET} návrhů vzhledu k tisku, zajímavosti a sporná místa hranic s doklady z pramenů.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://etnomapa.kosarky.cz/">
<meta property="og:image" content="https://etnomapa.kosarky.cz/img/koncept_E_atlasova_s_reliefem_nahled.jpg">
<style>{CSS}</style>
</head>
<body>
<header><div class="wrap">
<h1>Etnografická mapa</h1>
<p class="lead">Mapa národopisných regionů Slovácka – Dolňácka s Uherskohradišťskem, Uherskobrodskem, Strážnickem
a Kyjovskem, Horňácka, Podluží, Hanáckého Slovácka, Moravských Kopanic a Luhačovského Zálesí – volně ke stažení
pro každého, kdo si ji chce vytisknout jako plakát nebo ji použít v dalších materiálech. Tady je {POCET} návrhů
vzhledu s PDF pro tisk, pár zajímavostí a místa, kde se prameny neshodnou – ke každému s doklady pro a proti.</p>
<p class="uvod">Názory badatelů na to, jak Slovácko rozdělit na regiony, nejsou jednotné. Kdo potřebuje mapu
s regiony rozdělenými jinak nebo jen v jiném vzhledu, najde v <a href="{REPO}">repozitáři projektu</a> data,
skripty i návod a může si ji upravit sám, třeba s pomocí AI agenta (návod pro lidi i agenty je v souboru
<a href="{REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="uvod">Kdo chce hotový tištěný plakát bez vlastní práce, tomu tisk za úplatu zprostředkujeme.
Podněty ke zlepšení map nebo projektu, dotazy i zájem o tisk posílejte na <a href="mailto:{KONTAKT}">{KONTAKT}</a>.</p>
<p class="stav"><strong>Pracovní verze, {DATUM}.</strong> Hranice podregionů jsou rozhodnuté, vzhled mapy zatím ne.</p>
<p class="pozn">Mapy jsou kreslené z otevřených dat ČÚZK, OpenStreetMap a Copernicus, vzory modrotisku podle fotografií ze sbírky
Národního ústavu lidové kultury. Mapy a texty smíte šířit i upravovat pod licencí CC BY-NC 4.0 (uveďte zdroj,
nepoužívejte komerčně); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>
<nav><a href="#koncepty">Návrhy vzhledu</a><a href="#zajimavosti">Zajímavosti</a><a href="#regiony">Podregiony</a>
<a href="#sporne">Sporné body a doklady</a><a href="#postup">Jak mapa vzniká</a><a href="#prameny">Prameny</a>
<a href="#licence">Licence</a><a href="#kontakt">Kontakt</a><a href="{REPO}">Repozitář na GitHubu</a></nav>
</div></header>
<main class="wrap">

<h2 id="koncepty">{POCET.capitalize()} návrhů vzhledu</h2>
<p class="pozn">Všechny návrhy kreslí stejná data a stejné pracovní hranice, liší se jen výtvarným pojetím. Seřazené jsou od nejpraktičtějšího
po nejvíc umělecký.
Náhledy jsou ve formátu A3; plakát se z vektorového PDF zvětší na A1 až B0. Kliknutím se otevře velký obrázek.
V mapách jsou zapracovaná rozhodnutí sporných míst (13. 12. 2026): šrafa značí přechodné pásmo nebo tradici
přenesenou po roce 1945, kurzivou jsou popsané krojové okrsky.</p>
<div class="grid">
{''.join(k_html)}
</div>

<h2 id="zajimavosti">Slovácko v číslech a zajímavosti</h2>
<div class="tiles">
<div class="tile"><b>{cislo(stat['plocha'])} km²</b><span>rozloha pracovního vymezení</span></div>
<div class="tile"><b>9</b><span>podregionů na mapě</span></div>
<div class="tile"><b>{stat['obce']}</b><span>obcí ({stat['ku']} katastrálních území)</span></div>
<div class="tile"><b>28</b><span>krojových okrsků popsal J. Klvaňa (1899)</span></div>
<div class="tile"><b>150–970 m</b><span>nadmořská výška: od soutoku Moravy a Dyje po Velkou Javořinu</span></div>
<div class="tile"><b>{stat['sporne']}</b><span>katastrů, kde se prameny rozcházejí ({'všechny už rozhodnuté' if stat['sporne'] == stat['vyreseno'] else f"{stat['sporne'] - stat['vyreseno']} zatím otevřených"})</span></div>
<div class="tile"><b>{cislo(n_duk)}</b><span>dokladů ze {n_pram} pramenů ke sporným místům</span></div>
</div>
<ul class="fakta">{z_html}</ul>
<p class="pozn">Rozloha a počty obcí jsou spočítané z pracovního návrhu hranic a změní se s ním.</p>

<h2 id="regiony">Podregiony v pracovním návrhu</h2>
<div class="tab"><table>
<thead><tr><th>Podregion</th><th>Města</th><th>Obcí</th><th>Katastrů</th><th>km²</th><th>Krojové typy (Niederle 1923)</th><th>Stručně</th></tr></thead>
<tbody>{''.join(r_html)}</tbody></table></div>
<p class="pozn">Počty platí pro pracovní návrh. Obec se počítá k podregionu, ve kterém leží největší část jejích katastrů.</p>

<h2 id="sporne">Sporné body a doklady</h2>
<p>Hranice národopisných oblastí nejsou čáry, ale přechodová pásma, a každý pramen je kreslí trochu jinak.
Ke každému spornému místu jsme proto prošli další prameny: {cislo(n_duk)} jednotlivých dokladů ze {n_pram} pramenů
pro {n_obci} obcí (kroj, nářečí, tanec, svazky obcí, dnešní folklorní praxe) a pracovní návrh jsme porovnali se čtyřmi
odbornými a popularizačními mapami. U každého bodu jsou varianty s nejsilnějšími doklady pro (+) a proti (−),
detail návrhu po katastrech, návrh řešení a rozhodnutí, které je <strong>zapracované do map
výše</strong>. {stav_uvod()}</p>
{sporne}
<details><summary>Všech {len(sp)} katastrů, kde se prameny rozcházejí (rozhodnuto nebo vyřešeno {stat['vyreseno']})</summary>
<div class="tab" style="margin-top:.8em"><table>
<thead><tr><th>Katastrální území</th><th>Obec</th><th>Zařazeno</th><th>Proč je sporné</th><th>Stav</th></tr></thead>
<tbody>{sp_html}</tbody></table></div></details>
<p class="pozn">Víte o některé obci víc – kam se podle kroje, nářečí nebo zvyků hlásí? Právě takové místní
znalosti mapa potřebuje.</p>

<h2 id="postup">Jak mapa vzniká</h2>
<ul class="fakta">
<li>Podregiony se skládají z <strong>katastrálních území</strong>, ne z dnešních obcí: staré prameny jmenují
vesnice, které jsou dnes sloučené, a velká města zasahují do více oblastí.</li>
<li>Každý pramen je převedený do tabulky „katastr × pramen“. Přednost mají seznamy obcí NÚLK (2000–2003), pak
Niederleho krojové typy (1923) a další práce; kde se prameny rozcházejí, je katastr označený jako sporný.
Tabulka má dnes dvanáct pramenů včetně Klvaňových krojových okrsků z roku 1899 a seznamu obcí z nominace verbuňku.</li>
<li>Mapa je v lokálním příčném Mercatorově zobrazení se středem na Slovácku, takže sever míří přesně nahoru.
Na formát A0 vychází měřítko zhruba 1 : 105 000.</li>
<li>Návrh jsme porovnali se čtyřmi mapami (Folklorní mapa Moravy J. Plocka, Malach–Válka 2015, atlas Jihomoravského
kraje 2017 a Jeřábkova mapa): mapy jsme umístili do souřadnic a po katastrech přečetli, kam kterou obec kreslí.</li>
<li>Další krok: vybrat vzhled hotové mapy.</li>
</ul>

<h2 id="prameny">Prameny a podklady</h2>
<ul class="fakta">{p_html}</ul>
<p class="pozn">Podnětem k mapě byla Folklorní mapa Moravy (J. Plocek, Gnosis Brno 2002). Její kresbu ani rozvržení
nepřebíráme.
Pro porovnání jsme ji po katastrech přečetli (sloupec „Plocek 2002“ u sporných bodů) a podle ní je zařazení Strání
a Březové k Uherskobrodsku (sporný bod 2).</p>

{licence_html()}

<h2 id="kontakt">Kontakt</h2>
<p>Podněty ke zlepšení map nebo celého projektu, opravy a dotazy posílejte na <a href="mailto:{KONTAKT}">{KONTAKT}</a>.
Zvlášť nás zajímá, kam podle vás patří obce u sporných bodů a jestli znáte další doklady.</p>
<p>Na stejnou adresu pište, pokud chcete hotový tištěný plakát: tisk za úplatu zprostředkujeme.
Kdo si chce mapu upravit sám, najde data, skripty a návod v <a href="{REPO}">repozitáři projektu</a>.</p>
</main>
<footer><div class="wrap">Etnomapa Slovácka · pracovní verze z {DATUM} · © 2026 Etnomapa Kosárky.cz, vlastní mapy
a texty pod licencí <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.cs">CC BY-NC 4.0</a>;
podkladová data mají vlastní licence (<a href="#licence">Licence a podkladová data</a>) ·
podněty, dotazy a tisk: <a href="mailto:{KONTAKT}">{KONTAKT}</a> ·
<a href="{REPO}">repozitář</a></div></footer>
</body>
</html>
"""


def main():
    obrazky()
    obrazky_sporne()
    favicon()
    data_osm()
    stat, reg, sp = data()
    (WEB / "index.html").write_text(stranka(stat, reg, sp), encoding="utf-8")
    (WEB / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    print(stat)
    for r in reg:
        print(r["region"], r["obce"], r["ku"], round(r["plocha"]), r["mesta"], r["typy"])
    velikost = sum(f.stat().st_size for f in WEB.rglob("*") if f.is_file())
    print("web/:", round(velikost / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
