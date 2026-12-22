"""Obsah webové stránky mapy Slovácka (https://etnomapa.kosarky.cz/slovacko/): texty, zajímavosti, sporná území, prameny.

Stránku z něj sestaví skripty/web.py, kostra a společné části jsou ve skripty/web_spolecne.py. web.py čte:
  TITUL, PODTITUL, POPIS, POPIS_KRATCE, ROZCESTNIK, NAHLED, OKRAJ, UVOD, KONCEPTY – viz komentáře níže;
  oddily()     – oddíly stránky [(id, položka v menu, nadpis, html)]; první je „mapy“ (html = poznámka k mapám, samotné mapy
                 doplní web.py z KONCEPTY), „postup“, „prameny“, „licence“ a „kontakt“ mít musí.
Nepovinné:
  SKUPINY, UDAJE – pořadí a údaje listů, když má mapa víc než dvě podoby;
  SLOUPCE        – které závěrečné oddíly stojí v levém a v pravém sloupci;
  HLEDANI_BEZ_JS – zapne hledání obce v záhlaví stránky; text se ukáže, když prohlížeč nemá JavaScript;
  pripravit()    – další obrázky do složky stránky;
  podstranky()   – podstránky [{adresa, titul, nadpis, podtitul, popis, telo, trida}].
"""
from functools import cache
from pathlib import Path
import re
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
import katalog
import web_spolecne as W
from web_spolecne import cislo, e

MAPA = katalog.nacti(Path(__file__).resolve().parent.name)
# texty ke sporným územím (názory pramenů a doklady) se píšou na jednom místě: skripty/sporne_prehled.py
SP = katalog.modul(MAPA.SKRIPTY / "sporne_prehled.py")

# (písmeno, soubor, název, popis, co je na ní dobré, co je její nevýhoda)
KONCEPTY = [
    ("A", "koncept_A_podrobna", "Podrobná",
     "Každý katastr zvlášť, odstínem rozlišené krojové okrsky podle Niederleho a Klvani (1918–1923), všechny obce "
     "popsané, šrafou přechodná pásma a tečkami obce s tradicí přenesenou po roce 1945. Katastry, u kterých pramen "
     "krojový typ neuvádí, mají jen šedavý tón podregionu.",
     "Nejvíc informací: každý si najde svou dědinu i krojový okrsek. Poctivě ukazuje, co je nejisté.",
     "Popisků je hodně, na A3 jsou proto drobné; na zeď je lepší A1 až A0. Výtvarně nejstřízlivější. Krojový typ "
     "u Niederleho chybí zhruba pětině katastrů, hlavně na Hanáckém Slovácku."),
    ("B", "koncept_B_atlasova_s_reliefem", "Atlasová s reliéfem",
     "Klasická kartografie: stínovaný reliéf, tlumené barvy s lemem podél hranic, řeky, silnice, vrcholy "
     "a všechny obce Slovácka.",
     "Působí odborně a je vidět, jak podregiony souvisejí s krajinou (Chřiby, Bílé Karpaty, úval Moravy). "
     "Dobře snese hodně popisků.",
     "Méně „folklorní“ nálada."),
    ("C", "koncept_C_s_rejstrikem", "S rejstříkem",
     "Formát na výšku: nahoře mapa se sítí 10 × 10 km a všemi obcemi, pod ní abecední rejstřík všech měst a dědin "
     "Slovácka (i těch, které jsou dnes částí jiné obce) s barvou podregionu a čtvercem sítě.",
     "Praktická: kdo hledá svou dědinu, najde ji v rejstříku a hned vidí, do kterého podregionu patří. "
     "Rejstřík je čitelný i na menším formátu.",
     "Mapa zabírá jen horní polovinu listu, je proto v menším měřítku a popisky dědin jsou hustě u sebe. "
     "Výtvarně střízlivá."),
    ("D", "koncept_D_usporna", "Úsporná",
     "Barevná mapa na bílém papíře: podregion má jen světlý tón a sytější lem podél hranice, okolí Slovácka zůstává "
     "bílé. Všechny dědiny popsané, krojové okrsky čárkovanou hranicí a názvem, přechodná pásma šrafou v barvě "
     "sousedního podregionu, tečkami obce s tradicí přenesenou po roce 1945.",
     "Levný barevný tisk: potištěno je jen asi 40 % listu, většinou světlými tóny, zbytek zůstává bílý; tiskne se "
     "proto jako barevná grafika, ne jako plnobarevný tisk. Černé popisky na téměř bílém podkladu se dobře čtou "
     "a mapa snese i obyčejný papír.",
     "Výtvarně střízlivá, bez reliéfu a silnic. Podregiony drží pohromadě hlavně lem; světlý tón plochy může na slabší "
     "tiskárně skoro zmizet."),
    ("E", "koncept_E_usporna_s_reliefem", "Úsporná s reliéfem",
     "Tatáž mapa se šedým stínováním terénu a s vrcholy. Za hranicí Slovácka stíny během několika kilometrů "
     "zeslábnou do bílé.",
     "Ukazuje Chřiby, Bílé Karpaty i roviny Podluží a jejich pokračování za hranicí. Okolí zůstává převážně bílé, "
     "potištěno je asi 45 % listu.",
     "Stíny ubírají drobným popiskům na čitelnosti. Stínování je rastrový obrázek vložený do vektorové mapy, "
     "při velkém zvětšení je měkčí než kresba."),
    ("F", "koncept_F_cernobila", "Černobílá",
     "Mapa černě na bílém papíře. Podregiony se liší technickým rastrem (tečky, čáry, mřížka, křížky, kroužky), "
     "ne barvou ani polotónem.",
     "Vytiskne se na každé černobílé tiskárně a snese i kopírku; hodí se do školy, na vývěsku nebo k vybarvení.",
     "Střízlivá, bez výtvarného pojetí; jen města a názvy podregionů, žádné dědiny ani přechodná pásma."),
    ("G", "koncept_G_jednoducha", "Jednoduchá",
     "Mapa pro malé formáty: devět barevných ploch s názvem přímo uvnitř (legenda proto není potřeba), patnáct měst "
     "a obcí a řeky Morava, Dyje a Olšava. Mapa má formát A5 na šířku, písmo je vzhledem k mapě velké a hranice jsou zjednodušené.",
     "Čitelná i jako pohlednice (A6), v brožuře, v prezentaci nebo jako obrázek v článku; snese i černobílý tisk, "
     "protože podregiony určují názvy, ne jen barvy. Z vektorového PDF ji lze vytisknout i ve velkém formátu.",
     "Jen nejdůležitější města a obce, žádné další dědiny, krojové okrsky ani přechodná pásma. Hranice jsou zaoblené, takže se nehodí "
     "k hledání konkrétní obce."),
    ("H", "koncept_H_nastenna", "Nástěnná",
     "Plochy podregionů v barvách krojových nití, podél hranic prošité předním stehem, pod nimi jemný reliéf; "
     "tmavý titulní pás a legenda jako barevné karty podregionů.",
     "Živá a z dálky přehledná; barvy vycházejí přímo ze slováckých krojů. Mapa zabírá celou "
     "plochu listu, a proto působí klidně a území má dost místa.",
     "Na tmavých plochách (Podluží, Horňácko, Uherskobrodsko) se hůř čtou drobné popisky obcí."),
    ("I", "koncept_I_moderni_plakat", "Moderní plakát",
     "Formát na výšku, ploché syté barvy, zaoblené tvary, velká typografie a devět karet podregionů "
     "s jejich středisky a tím, čím jsou známé.",
     "Nejvíc „plakátový“, čitelný na první pohled, dobře se tiskne i v menším formátu.",
     "Jen vybraná města, žádné dědiny; tvary jsou zjednodušené, takže se nehodí k hledání konkrétní obce."),
    ("J", "koncept_J_stara_mapa", "Stará mapa",
     "Pergamen, kopečková kresba hor, akvarelově lemované hranice, kartuš s titulem, růžice a zeměpisná síť.",
     "Dekorativní, hodí se do interiéru; připomíná staré mapy Moravy (Komenský, Müller).",
     "Stylizace je na úkor přesnosti čtení; drobné popisky jsou na texturovaném pozadí hůř čitelné."),
    ("K", "koncept_K_ze_jmen", "Ze jmen",
     "Typografická mapa: každý katastr nese jméno své dědiny nebo města, velikost písma odpovídá počtu obyvatel "
     "katastru (sčítání 2021), barva písma podregionu. Hranice se nekreslí, řeky jsou napsané svým jménem podél "
     "toku, kurzívou jsou přechodná pásma a tradice přenesená po roce 1945.",
     "Výrazný dekorativní plakát; každý si v něm najde svou dědinu a mapa sama říká, že Slovácko tvoří jeho dědiny.",
     "Jména měst se do jejich katastrů nevejdou, proto přesahují k sousedům a jméno nemusí stát přesně na místě "
     "dědiny. Malé dědiny jsou napsané drobně; nejlíp mapa vynikne na A1 až A0. "
     "Krojové okrsky neukazuje."),
    ("L", "koncept_L_rezy_krajinou", "Řezy krajinou",
     "Mapa jen z čar: každá čára je výškový řez terénem od západu k východu, viděný šikmo od jihu a převýšený. "
     "Barva čáry označuje podregion. Změna barvy vyznačuje jeho hranici. Legenda je zároveň graf nadmořských výšek "
     "podregionů, od Podluží (150–293 m) po Moravské Kopanice (330–911 m).",
     "Výrazný dekorativní plakát; ukazuje, jak se Slovácko zvedá od niv Moravy a Dyje k Bílým Karpatům. Čárovou "
     "kresbu zvládne i kreslicí plotr.",
     "Tmavý podklad znamená při tisku hodně barvy. Za hřebeny je kresba zakrytá, takže z mapy nejde přesně vyčíst, "
     "kam patří která obec; popsaná jsou jen města a měřítko platí jen od západu k východu."),
]

# listy na stránce: nadpis skupiny a písmena podob v jednotlivých řadách
SKUPINY = [("K hledání obcí", ["ABC"]), ("Levný tisk a malé formáty", ["DEFG"]), ("Plakát na zeď", ["HIJ", "KL"])]
# formát a měřítko (jen u podob, které ho mají vytištěné na mapě)
UDAJE = {"A": "A3 na šířku, 1 : 318 000", "B": "A3 na šířku, 1 : 272 000", "C": "A3 na výšku", "D": "A3 na šířku, 1 : 254 000",
         "E": "A3 na šířku, 1 : 254 000", "F": "A3 na šířku", "G": "A5 na šířku", "H": "A3 na šířku, 1 : 300 000",
         "I": "A3 na výšku", "J": "A3 na šířku, 1 : 285 000", "K": "A3 na šířku", "L": "A3 na šířku, 1 : 262 000"}
SLOUPCE = (("postup", "licence", "kontakt"), ("prameny",))
HLEDANI_BEZ_JS = "Hledání obce potřebuje JavaScript. Abecední rejstřík všech obcí má mapa C."
POCET = {9: "devět", 10: "deset", 11: "jedenáct", 12: "dvanáct", 13: "třináct", 14: "čtrnáct",
         15: "patnáct", 16: "šestnáct"}

TITUL = "Slovácko – etnografická mapa národopisných regionů | Etnomapa"       # titulek v prohlížeči a při sdílení
PODTITUL = "etnografická mapa moravského Slovácka"             # pod názvem mapy v záhlaví stránky
POPIS = (f"Mapa národopisných regionů Slovácka volně ke stažení a k tisku jako plakát: {POCET[len(KONCEPTY)]} podob mapy od podrobné po uměleckou, "
         "zajímavosti a sporná území s přehledem různých názorů. Data a skripty k vlastním úpravám jsou v otevřeném repozitáři.")
POPIS_KRATCE = (f"Mapa národopisných regionů Slovácka volně ke stažení: {POCET[len(KONCEPTY)]} podob mapy k tisku, zajímavosti a sporná území "
                "s přehledem různých názorů.")
# text k mapě na úvodní stránce, když je na webu víc map
ROZCESTNIK = (f"Devět podregionů od Podluží po Luhačovské Zálesí v podrobnosti jednotlivých obcí a katastrů. {POCET[len(KONCEPTY)].capitalize()} podob "
              "mapy od podrobné po uměleckou, zajímavosti a sporná území s přehledem různých názorů.")
NAHLED = "koncept_B_atlasova_s_reliefem"      # podoba mapy pro úvodní stránku a pro sdílení
OKRAJ = f"{len(MAPA.REGIONY)} podregionů, {len(KONCEPTY)} podob mapy, formát A3 a A5"      # údaj pod mapou na úvodní stránce
UVOD = f"""<p class="lead">Mapa národopisných regionů Slovácka – Dolňácka s Uherskohradišťskem, Uherskobrodskem, Strážnickem
a Kyjovskem, Horňácka, Podluží, Hanáckého Slovácka, Moravských Kopanic a Luhačovského Zálesí – volně ke stažení
pro každého, kdo si ji chce vytisknout jako plakát nebo ji použít v dalších materiálech. Najdete tu {POCET[len(KONCEPTY)]} podob
mapy s PDF pro tisk, pár zajímavostí a území, na jejichž zařazení se prameny neshodnou, s přehledem různých názorů.</p>
<p class="uvod">Názory badatelů na to, jak Slovácko rozdělit na regiony, nejsou jednotné. Kdo chce změnit
členění regionů nebo vzhled mapy, najde v <a href="{W.REPO}">repozitáři projektu</a> data,
skripty i návod a může si ji upravit sám, třeba s pomocí AI agenta (návod pro lidi i agenty je v souboru
<a href="{W.REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="uvod">Tisk plakátu vám za úplatu zprostředkuji.
Pokud máte zájem o tisk, dotaz nebo návrh na zlepšení, napište mi na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>
<p class="pozn">Mapy jsou kreslené z otevřených dat ČÚZK, OpenStreetMap a Copernicus. Mapy a texty smíte šířit a upravovat, i komerčně, pod licencí
CC BY 4.0 (uveďte zdroj); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>"""

PORADI = ["Uherskohradišťsko", "Uherskobrodsko", "Strážnicko", "Kyjovsko", "Horňácko", "Podluží",
          "Hanácké Slovácko", "Moravské Kopanice", "Luhačovské Zálesí"]
# krátké charakteristiky (orientační; zdroj: Wikipedie, přednášky M. Šimši, nominace verbuňku)
POPIS_REGIONU = {
    "Uherskohradišťsko": "Střed Dolňácka: od Napajedel a Halenkovic přes Uherské Hradiště a Kunovice po Hluk, na západě "
                         "Buchlovsko a podhůří Chřibů. Na mapě k němu patří i Ostrožsko. V Kunovicích a v Hluku "
                         "se jezdí jízda králů.",
    "Uherskobrodsko": "Dolňácko pod Bílými Karpatami: Uherský Brod, Vlčnov, Nivnice, Bánov. NÚLK sem řadí 19 obcí; "
                      "na mapě k němu patří i Bojkovsko a podle Plockovy mapy Strání s Březovou (sporné, šrafou). Vlčnovská jízda králů "
                      "se koná každý rok.",
    "Strážnicko": "Strážnice, Petrov, Sudoměřice a Radějov; na mapě i Veselsko (Veselí nad Moravou, Vnorovy, "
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

ZAJIMAVOSTI = [
    "Slovácku se dřív říkalo <strong>Moravské Slovensko</strong>; tak se jmenuje i základní národopisná "
    "monografie z let 1918–1923, ze které vychází většina dnešních vymezení.",
    "Slovácko <strong>nikdy nebylo správní jednotkou</strong>. Dnes je rozdělené mezi Jihomoravský a Zlínský kraj "
    "a jeho hranice se dají kreslit jen podle kroje, nářečí a zvyků – proto se mapy od sebe liší.",
    "Na seznamu nehmotného dědictví UNESCO má Slovácko <strong>verbuňk</strong> (2005), "
    "<strong>jízdu králů</strong> (2011; Vlčnov, Hluk, Kunovice, Skoronice) a spolu s dalšími zeměmi "
    "<strong>modrotisk</strong> (2018; dílna ve Strážnici).",
    "Josef Klvaňa popsal už roku 1899 na Slovácku <strong>28 krojových okrsků</strong> a ke každému vyjmenoval obce; "
    "v monografii Moravské Slovensko (1918) je sdružil do osmi skupin. Z jeho seznamů vycházejí i hranice na mapě.",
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
    "<strong>Hodonín</strong> dal podlužáckému kroji jedno ze jmen (Klvaňa mu říká „břeclavsko-hodonský“), "
    "mezi obcemi, kde se nosil, ho ale Klvaňa nejmenuje.",
    "Slovácko mělo přesah i za dnešní hranice: na slovenské <strong>Záhorie</strong> a do Rakouska. Podlužácký kroj "
    "se podle Klvani nosil ještě kolem roku 1870 v Cáhnově (Hohenau) a Ranšpurku (Rabensburg).",
]

PRAMENY = [
    ("NÚLK: [Lidové tance z Čech, Moravy a Slezska – Mužské taneční projevy I–VI] (slovácký verbuňk, 2000–2003), "
     "kapitoly Územní vymezení se seznamy obcí",
     "https://www.lidovakultura.cz/lidova-kultura/lidova-kultura-v-cr/etnograficke-regiony/"),
    ("J. Klvaňa: [Kroj lidu slovenského na Moravě] (1899) – 28 krojových okrsků se seznamy obcí, volné dílo "
     "v digitální knihovně MZK",
     "https://www.digitalniknihovna.cz/mzk/uuid/uuid:b262d54f-6b92-451a-84ce-91a2cb29d8fe"),
    ("L. Niederle (ed.): [Moravské Slovensko I–II] (1918, 1922–23) – krojové typy a seznamy obcí, převzato přes "
     "diplomovou práci L. Sečkové (UP Olomouc 2007)",
     "http://web.archive.org/web/20160304123631/http://geography.upol.cz/soubory/studium/dp/2007/2007_Seckova.pdf"),
    ("A. Boháč: [hranice Moravského Slovenska], in Moravské Slovensko II (1922), volné dílo v digitální knihovně KFBZ",
     "https://www.digitalniknihovna.cz/kfbz/uuid/uuid:ceaef91b-ebe0-4a77-bddb-1a97ce9398e7"),
    ("F. Bartoš: [Dialektologie moravská I] (1886)", "https://archive.org/details/dialektologiemor01bartuoft"),
    ("F. V. Peřinka: [Vlastivěda moravská – Val.-Klobucký okres] (1905), volné dílo v digitální knihovně KFBZ",
     "https://www.digitalniknihovna.cz/kfbz/uuid/uuid:37ad7ed9-d1c8-4e24-8af9-ee70451a087e"),
    ("J. Chloupek, A. Studnička: [K postavení kopaničářských dialektů mezi nářečími východomoravskými] "
     "(Sborník prací FF brněnské univerzity, 1955)", "https://hdl.handle.net/11222.digilib/100233"),
    ("R. Jeřábek: [Etnické a etnografické skupiny a oblasti], in Lidová kultura na Moravě (Vlastivěda moravská 10, 2000), "
     "volně v digitální knihovně NÚLK", "https://www.digitalniknihovna.cz/nulk/uuid/uuid:a74c1a3d-3c67-463a-97fa-28061e2b19d8"),
    ("J. Pajer: [Zvláštnosti lidové kultury strážnického Dolňácka] (Národopisné aktuality 10, 1973), volně v digitální "
     "knihovně NÚLK", "https://www.digitalniknihovna.cz/nulk/uuid/uuid:b435a3ad-ae18-4449-bf6b-c69bc7918aa8"),
    ("R. Jeřábek: mapa [Národopisné oblasti Moravy a Slezska] (NÚLK)",
     "https://www.lidovakultura.cz/wp-content/uploads/2016/11/mapa_regiony_morava.jpg"),
    ("R. Jeřábek, J. Vařeka, J. Woitsch: Národopisné regiony 1 : 1 500 000, in Atlas krajiny České republiky "
     "(MŽP a VÚKOZ 2009), mapa 122", ""),
    ("R. Malach, M. Válka: [Etnografická a kulturně-geografická diferenciace a rajonizace Moravy a Slezska] (MU Brno 2015)",
     "https://gistralik.muni.cz/data/02_diferenciace_a_rajonizace.pdf"),
    ("[Tematický atlas Jihomoravského kraje] (2017), mapa Národopisné oblasti",
     "https://mapy.jmk.cz/geoportal/JMKStranky/files/documents/tematicky_atlas_jmk_3_vydani.pdf"),
    ("NÚLK: [Slovácký verbuňk – nominace a seznam obcí] (2004)", "https://www.nulk.cz/en/2019/08/28/slovacky-verbunk/"),
    ("D. Drápala, M. Pavlicová: [Etnografická rajonizace] (Národopisná revue 3/2014)", "https://revue.nulk.cz/?p=1802"),
    ("M. Šimša: [Regionální typy lidového oděvu] – přednášky (FF MU, 2025)",
     "https://is.muni.cz/el/phil/jaro2025/ETBB109/um/"),
    ("L. Jaborník: [Geograficko-etnografická charakteristika regionu Podluží] (JČU 2013)",
     "https://dspace.jcu.cz/handle/20.500.14390/30509"),
    ("K. Zigáčková: [Lidový oděv a kroj v životě obyvatel Podluží na příkladu obce Dolní Bojanovice] (diplomová práce MU)",
     "https://is.muni.cz/th/t0t9n/"),
    ("E. Rusňáková: [Hodové slavnosti ve vybraných obcích hanáckého Slovácka] (bakalářská práce MU)",
     "https://is.muni.cz/th/yb2fx/"),
    ("T. Gabrhelová: [Vymezení regionálních typů lidového oděvu v oblasti moravsko-slovenského pomezí] "
     "(diplomová práce MU)", "https://is.muni.cz/th/s5e1b/"),
    ("Z. Tesaříková: [Soutěž verbířů na MFF ve Strážnici a verbuňk na Kyjovsku a Podluží] (bakalářská práce MU)",
     "https://is.muni.cz/th/fkato/"),
    ("O. Maňák: [Kulturní tradice regionu Ostrožsko] (diplomová práce)", "https://theses.cz/id/5be0rw/"),
    ("M. Němeček: [Imaginativní geografie vybraného regionu – mentální mapy Slovácka] (UP Olomouc 2018)",
     "https://theses.cz/id/vhathk/"),
    ("[Sborník Slovácko] (Slovácké muzeum): M. Kondrová 2004 o krojových okrscích, L. Tarcalová aj.",
     "https://eknihy.slovackemuzeum.cz/slovacko/slovacko-2004-01.pdf"),
    ("[Wikipedie]: Slovácko, Dolňácko, Horňácko, Podluží, Moravské Kopanice, Hanácké Slovácko, Luhačovské Zálesí",
     "https://cs.wikipedia.org/wiki/Slov%C3%A1cko"),
]


def pripravit():
    """Detaily zařazení ve sporných územích (vlastní kresba z otevřených dat; překryvy cizích map na web nepatří)."""
    img = W.WEB / MAPA.KOD / "img"
    W.uklid(img, "sporne_*", {f"sporne_{b['kod']}" for b in SP.BODY if b["kod"]})
    for b in SP.BODY:
        if not b["kod"]:
            continue
        src = MAPA.SPORNE / "mapy" / f"{b['kod']}_0_navrh.png"
        if not src.exists():
            print(f"! chybí {src.relative_to(MAPA.SLOZKA)} – detail se vynechá (spusťte sporne_mapy.py)")
            continue
        W.zmensi(src, img / f"sporne_{b['kod']}.jpg", 1800, 86)
        W.zmensi(src, img / f"sporne_{b['kod']}_nahled.jpg", 900, 82)


def web_text(t):
    """Text ze sporne_prehled.py -> HTML pro veřejnou stránku."""
    t = re.sub(r"\s*\(`[^`]*`\)", "", t)
    t = t.replace("`", "")
    return SP.md2html(t)


def tab_ku(kody, dku):
    hl, radky = SP.tabulka_ku(kody, dku)
    return (f'<div {W.POSUVNA}><table class="ku"><thead><tr>' + "".join(f"<th>{e(h)}</th>" for h in hl) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in radky) + "</tbody></table></div>")


def uzemi_ku(kod, sporne):
    """Odkaz na sporné území, do kterého katastr patří."""
    c = SP.bod_ku(kod, sporne)
    return f'<a href="#uzemi-{c}">{c}</a>' if c else "–"


def uzemi_hledani():
    """Sporná území pro hledání obce: názvy podle čísla a funkce, která katastru najde číslo území."""
    return {b["cislo"]: b["nazev"] for b in SP.BODY}, SP.bod_ku


def prehled_uzemi(cil, kotvy=False):
    """Přehledová tabulka sporných území; `cil` = začátek odkazu na území. S `kotvy` má řádek kotvu #uzemi-N, na kterou vedou
    starší odkazy, a skript stránky z ní přejde na podstránku."""
    radky = []
    for b in SP.BODY:
        c = b["cislo"]
        kr = "<br>".join((f"<strong>{e(cast)}:</strong> " if cast else "") + e(nazor) for cast, nazor in SP.nazory_kratce(b))
        kotva = f' id="uzemi-{c}" data-presun="{cil}#uzemi-{c}"' if kotvy else ""
        radky.append(f'<tr{kotva}><td class="c"><a href="{cil}#uzemi-{c}">{c}</a></td><td>{e(b["nazev"])}</td><td>{kr}</td></tr>')
    return (f'<div {W.POSUVNA.replace("tab", "tab prehled", 1)}><table class="prehled-uzemi"><thead><tr><th>Č.</th><th>Území</th>'
            f"<th>Názory v pramenech</th></tr></thead><tbody>{''.join(radky)}</tbody></table></div>")


def clanek_uzemi(b, dku):
    """Jedno sporné území na podstránce: názory s doklady, co ukazují mapy, detail mapy a tabulka po katastrech."""
    h = [f'<article class="uzemi" id="uzemi-{b["cislo"]}"><h2><span class="kod">{b["cislo"]}</span>{e(b["nazev"])}</h2>'
         f"""<div class="u-mrizka"><div class="u-nazory"><p>{web_text(b['uvod'])}</p>"""]
    for cast, nazory in b["nazory"]:
        if cast:
            h.append(f'<h3 class="cast">{e(cast)}</h3>')
        nh = "h4" if cast else "h3"
        h.append('<div class="nazory">' + "".join(
            f"<div class=\"nazor\"><{nh}>{e(nazor)}</{nh}><ul>" + "".join(f"<li>{web_text(x)}</li>" for x in doklady) + "</ul></div>"
            for nazor, doklady in nazory) + "</div>")
    mapka = ""
    if b["kod"] and (MAPA.SPORNE / "mapy" / f"{b['kod']}_0_navrh.png").exists():
        nahled = W.obrazek(f"{MAPA.KOD}/img/sporne_{b['kod']}_nahled.jpg", f"Zařazení v mapě po katastrech: {b['nazev']}", "../../", lazy=True)
        mapka = (f'<a class="mapka" href="../img/sporne_{b["kod"]}.jpg">{nahled}'
                 "<span>Zařazení v mapě po katastrech (kliknutím zvětšit)</span></a>")
    mapy = "<h3>Co ukazují mapy</h3><ul>" + "".join(f"<li>{web_text(x)}</li>" for x in b["mapy"]) + "</ul>"
    h.append(f'</div><div class="dva"><div>{mapy}</div>{mapka}</div></div>')
    if b["kod"]:
        _, obce, okraj = SP.SM.BODY[b["kod"]]
        _, kody = SP.SM.okno(obce, okraj)
        h.append("<details><summary>Po katastrech: zařazení v mapě, krojové okrsky, NÚLK a čtení map</summary>" + tab_ku(kody, dku) +
                 '<p class="pozn">Sloupce „Plocek 2002“, „Malach–Válka“ a „Jeřábek“ jsou strojově přečtené z georeferencovaných '
                 "map a jsou orientační; číslo v závorce je podíl převažující barvy, pokud je pod 0,6 (katastr leží na hranici "
                 "barev).</p></details>")
    i = SP.BODY.index(b)
    pred, po = SP.BODY[i - 1], SP.BODY[(i + 1) % len(SP.BODY)]
    h.append(f"""<nav class="prechod" aria-label="Další sporná území">
<a rel="prev" href="#uzemi-{pred['cislo']}">← {pred['cislo']} {e(pred['nazev'])}</a><a href="#prehled">přehled území</a>
<a rel="next" href="#uzemi-{po['cislo']}">{po['cislo']} {e(po['nazev'])} →</a></nav></article>""")
    return "".join(h)


SPORNE_NADPIS = "Sporná území"
SPORNE_PODTITUL = "různé názory na rozdělení"


def sporne_uvod(duk):
    return f"""<p>Hranice národopisných oblastí nejsou čáry, ale přechodná pásma, a badatelé je vedou různě podle toho, zda vycházejí
z kroje, nářečí, tance, správních vazeb, nebo z dnešní folklorní praxe. Tady je {len(SP.BODY)} území, na jejichž zařazení se
prameny neshodnou, a u každého jednotlivé názory: kdo je zastává a o co se opírají. Přehled vychází z {cislo(len(duk))}
dokladů ze {duk["pramen"].nunique()} pramenů pro {duk["obec"].nunique()} obcí a ze čtyř map jiných autorů.</p>
<p>Pořadí názorů nevyjadřuje jejich váhu. Mapa musí každý katastr zařadit jen k jednomu podregionu; kam ho řadí, ukazuje u každého
území detail a sloupec „v mapě“. O správnosti ostatních názorů to nic neříká.</p>"""


def podstranky():
    """Podstránka /slovacko/sporna/: všechna sporná území podrobně a tabulka všech sporných katastrů."""
    _, _, sp, duk = data()
    nav = pd.read_csv(MAPA.SEZNAMY / "navrh_prirazeni_KU.csv", dtype=str).fillna("")
    mat = pd.read_csv(MAPA.SEZNAMY / "matice_KU_x_zdroje.csv", dtype=str).fillna("")
    cm = SP.cteni_map()
    dku = mat.merge(nav[["KOD", "region", "podoblast", "sporne"]], on="KOD", how="left").merge(
        cm[["KOD", "Plocek2002", "Plocek2002_podil", "MalachValka2015", "Jerabek"]], on="KOD", how="left").fillna("")
    lista = "".join(f'<li><a href="#uzemi-{b["cislo"]}" title="{e(b["nazev"])}">{b["cislo"]}</a></li>' for b in SP.BODY)
    clanky = "\n".join(clanek_uzemi(b, dku) for b in SP.BODY)
    sp_html = "".join(
        f"<tr><td>{e(r.NAZEV)}</td><td>{e(r.OBEC)}</td><td>{W.chip(MAPA.BARVY[r.region])}"
        f"{e(r.region)}</td><td>{e(r.sporne)}</td><td class=\"c\">{uzemi_ku(r.KOD, r.sporne)}</td></tr>" for r in sp.itertuples())
    telo = f"""<section id="prehled">
<p class="zpet"><a href="../">Zpět na mapu Slovácka</a></p>
{sporne_uvod(duk)}
{prehled_uzemi("")}
</section>

<nav class="cisla-uzemi" id="cisla-uzemi" aria-label="Sporná území">
<span>Území</span>
<ol>{lista}</ol>
<span class="ktere" id="ktere"></span>
</nav>

{clanky}

<section id="vsechny-katastry">
<details><summary>Všech {len(sp)} katastrů, u kterých se prameny rozcházejí nebo zařazení neuvádějí</summary>
<div {W.POSUVNA}><table>
<thead><tr><th>Katastrální území</th><th>Obec</th><th>V mapě</th><th>V čem se prameny liší</th><th>Území</th></tr></thead>
<tbody>{sp_html}</tbody></table></div></details>
<p class="pozn">Víte o některé obci víc – kam se podle kroje, nářečí nebo zvyků hlásí?
Napište mi na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>
</section>"""
    return [{"adresa": "sporna", "titul": f"{SPORNE_NADPIS} Slovácka – {SPORNE_PODTITUL} | Etnomapa", "nadpis": SPORNE_NADPIS,
             "podtitul": f"{SPORNE_PODTITUL} Slovácka na regiony", "trida": "sporna", "telo": telo,
             "popis": f"{len(SP.BODY)} území Slovácka, na jejichž zařazení se prameny neshodnou: jednotlivé názory, doklady a detailní mapy."}]


@cache
def data():
    g = MAPA.PODKLAD
    ku = gpd.read_file(g, layer="ku").fillna("")
    sl = ku[ku["region"] != ""]
    obce = gpd.read_file(g, layer="obce", ignore_geometry=True).fillna("")
    sid = gpd.read_file(g, layer="sidla", ignore_geometry=True).fillna("")
    z = np.load(MAPA.RELIEF)
    dem, (x0, x1, y0, y1), krok = z["dem"], z["extent"], float(z["krok"])
    obrys = sl.geometry.union_all()
    xs = x0 + (np.arange(dem.shape[1]) + 0.5) * krok
    ys = y1 - (np.arange(dem.shape[0]) + 0.5) * krok
    XX, YY = np.meshgrid(xs[::3], ys[::3])
    m = shapely.contains_xy(obrys, XX, YY)
    d3 = dem[::3, ::3]
    stat = {"plocha": sl.area.sum() / 1e6, "ku": len(sl), "obce": int((obce["region"] != "").sum()),
            "vyska_max": float(d3[m].max()), "vyska_min": float(d3[m].min()),
            "sporne": int((sl["sporne"] != "").sum())}
    reg = []
    for r in PORADI:
        k = sl[sl["region"] == r]
        mesta = sid[(sid["region"] == r) & sid["place"].isin(["town", "city"])].sort_values("obyv", ascending=False)
        typy = sorted({p for p in k["podoblast"] if p})
        reg.append({"region": r, "ku": len(k), "obce": int((obce["region"] == r).sum()),
                    "plocha": k.area.sum() / 1e6, "mesta": list(dict.fromkeys(mesta["nazev"]))[:5], "typy": typy})
    sp = pd.read_csv(MAPA.SEZNAMY / "navrh_prirazeni_KU.csv", dtype=str).fillna("")
    sp = sp[sp["sporne"] != ""].sort_values(["region", "NAZEV"])
    duk = pd.read_csv(MAPA.SPORNE / "dukazy_vse.csv", sep=";", dtype=str).fillna("")
    return stat, reg, sp, duk


def oddily():
    stat, reg, _, duk = data()
    regiony = W.legenda([{"barva": MAPA.BARVY[r["region"]], "nazev": r["region"], "strucne": e(POPIS_REGIONU[r["region"]]),
                          "mesta": ", ".join(r["mesta"]) or STREDISKA.get(r["region"], ""), "obce": r["obce"], "ku": r["ku"], "plocha": r["plocha"],
                          "navic": "Krojové typy (Niederle 1923): " + ", ".join(r["typy"]) if r["typy"] else ""} for r in reg], "siroka")
    z_html = "".join(f"<li>{z}</li>" for z in ZAJIMAVOSTI)
    return [
        ("mapy", "Mapy", f"{POCET[len(KONCEPTY)].capitalize()} podob mapy", f"""<p>Všechny mapy vycházejí ze stejných dat a zachycují stejné hranice. Liší se pojetím.
Na začátku najdete mapy pro praktické použití, na konci umělecké plakáty. Kliknutím na náhled mapu zvětšíte.</p>
<p class="pozn">Mapy mají formát A3, jednoduchá mapa G má formát A5. Z vektorového PDF můžete vytisknout i plakát formátu A1 až B0.
Nejmenší písmo má na A3 pět bodů; na A4 už vychází hodně drobné, tam se hodí mapa G.
Šrafa značí přechodné pásmo nebo tradici přenesenou po roce 1945, kurzívou jsou popsané krojové okrsky.</p>"""),

        ("zajimavosti", "Zajímavosti", "Slovácko v číslech a zajímavosti", f"""<div class="cisla-a-fakta">
{W.cisla([(f"{cislo(stat['plocha'])} km²", "rozloha Slovácka na mapě"),
          (len(MAPA.REGIONY), "podregionů na mapě"),
          (stat["obce"], f"obcí ({stat['ku']} katastrálních území)"),
          (28, "krojových okrsků popsal J. Klvaňa (1899)"),
          ("150–970 m", "nadmořská výška: od soutoku Moravy a Dyje po Velkou Javořinu"),
          (stat["sporne"], "katastrů, u kterých se prameny rozcházejí nebo mlčí"),
          (cislo(len(duk)), f"dokladů ze {duk['pramen'].nunique()} pramenů ke sporným územím")])}
<div>
<ul class="fakta">{z_html}</ul>
<p class="pozn">Rozloha a počty obcí jsou spočítané z hranic na mapě; při jiném vymezení by vyšly jinak.</p>
</div>
</div>"""),

        ("regiony", "Podregiony", "Podregiony na mapě", f"""{regiony}
<p class="pozn">Počty platí pro hranice na mapě. Obec se počítá k podregionu, ve kterém leží největší část jejích katastrů.</p>"""),

        ("sporne", "Sporná území", f"{SPORNE_NADPIS}: {SPORNE_PODTITUL}", f"""{sporne_uvod(duk)}
{prehled_uzemi("sporna/", kotvy=True)}
<p class="dal"><a href="sporna/">Všech {POCET[len(SP.BODY)]} území podrobně: názory, doklady a detailní mapy</a></p>"""),

        ("postup", "Jak mapa vznikla", "Jak mapa vznikla", """<ul class="fakta">
<li>Podregiony se skládají z <strong>katastrálních území</strong>, ne z dnešních obcí: staré prameny jmenují
vesnice, které jsou dnes sloučené, a velká města zasahují do více oblastí.</li>
<li>Každý pramen je převedený do tabulky „katastr × pramen“. Přednost mají seznamy obcí NÚLK (2000–2003), pak
Niederleho krojové typy (1923) a další práce; kde se prameny rozcházejí, je katastr označený jako sporný.
Tabulka má dvanáct pramenů včetně Klvaňových krojových okrsků z roku 1899 a seznamu obcí z nominace verbuňku.</li>
<li>Mapa je v lokálním příčném Mercatorově zobrazení se středem na Slovácku, takže sever míří přesně nahoru.
Při tisku na formát A0 vychází měřítko zhruba 1 : 105 000.</li>
<li>Zařazení obcí jsem porovnal se čtyřmi mapami (Folklorní mapa Moravy J. Plocka, Malach–Válka 2015, atlas Jihomoravského
kraje 2017 a Jeřábkova mapa). Každou mapu jsem zasadil do souřadnicového systému a u jednotlivých katastrů zjistil,
do kterého regionu je mapa řadí.</li>
</ul>"""),

        ("prameny", "Prameny", "Prameny a podklady", W.prameny(PRAMENY) + """
<p class="pozn">Podnětem k mapě byla Folklorní mapa Moravy (J. Plocek, Gnosis Brno 2002). Její kresbu ani rozvržení
nepřebírám.
Pro porovnání je po katastrech přečtená (sloupec „Plocek 2002“ u sporných území) a podle ní je zařazení Strání
a Březové k Uherskobrodsku (sporné území 2).</p>"""),

        ("licence", "Licence", "Licence a podkladová data", W.licence([
            W.LIC_CUZK, W.LIC_RELIEF, W.lic_osm(MAPA, "hranice Slovenska s Rakouskem", "hranice Slovensko–Rakousko"),
            W.lic_csu("mapa K"), W.LIC_IKONA],
            W.citace(MAPA, [("", "podkladová data ČÚZK, OpenStreetMap, Copernicus")], "U mapy K přidejte k podkladovým datům ČSÚ.")) + """
<p class="pozn">Detailní mapy u sporných území jsou vlastní kresba ze stejných podkladových dat. Mapy jiných autorů,
se kterými je zařazení porovnané, se tu nezveřejňují. Na sloupce „Plocek 2002“, „Malach–Válka“ a „Jeřábek“ v tabulkách
po katastrech (orientační strojové čtení těchto map) se licence CC BY 4.0 nevztahuje.</p>"""),

        ("kontakt", "Kontakt", "Kontakt", f"""<p>Podněty ke zlepšení map nebo celého projektu, opravy a dotazy posílejte na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.
Zvlášť mě zajímá, kam podle vás patří obce ve sporných územích a jestli znáte další doklady.</p>
{W.tisk()}"""),
    ]
