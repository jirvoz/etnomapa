#!/usr/bin/env python3
"""Vygeneruje statickou stránku web/ (index.html + obrázky + PDF) s koncepty mapy,
zajímavostmi a seznamem sporných bodů.

Spuštění z kořene projektu:  .venv/bin/python -I skripty/web.py
"""
from pathlib import Path
import html
import importlib.util
import json
import re
import shutil
import subprocess
import zipfile
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
import sys
sys.path.insert(0, str(ROOT / "skripty"))
import vysivky  # noqa: E402
DATUM = "12. 12. 2026"
KONTAKT = "etnomapa@kosarky.cz"

# texty ke sporným bodům (varianty, doklady, návrh) se píšou na jednom místě: skripty/sporne_prehled.py
_sp = importlib.util.spec_from_file_location("sporne_prehled", ROOT / "skripty/sporne_prehled.py")
SP = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(SP)

KONCEPTY = [
    ("A", "koncept_A_krojova", "Krojová",
     "Plochy podregionů v barvách krojových nití, podél hranic prošité předním stehem, pod nimi jemný reliéf; "
     "titulní pás s pruhem obtažených výšivek (každý díl z jiného podregionu, od západu k východu) a legenda "
     "jako karty se znaky regionů.",
     "Živá a z dálky přehledná; barvy i výšivky vycházejí přímo ze slováckých krojů. Mapa zabírá celou "
     "plochu listu, a proto působí klidně a území má dost místa.",
     "Na tmavých plochách (Podluží, Horňácko, Uherskobrodsko) se hůř čtou drobné popisky obcí; pruh výšivek "
     "je na A3 drobný a vynikne až při tisku na A1."),
    ("B", "koncept_B_atlasova_s_reliefem", "Atlasová s reliéfem",
     "Klasická kartografie: stínovaný reliéf, tlumené barvy s lemem podél hranic, řeky, silnice, vrcholy "
     "a všechny obce Slovácka.",
     "Působí odborně a je vidět, jak podregiony souvisejí s krajinou (Chřiby, Bílé Karpaty, úval Moravy). "
     "Dobře snese hodně popisků.",
     "Méně „folklorní“ nálada; z výšivek jsou jen drobné znaky regionů v legendě."),
    ("C", "koncept_C_stara_mapa", "Stará mapa",
     "Pergamen, kopečková kresba hor, akvarelově lemované hranice, kartuš s titulem, růžice a zeměpisná síť; "
     "v rozích a u titulu růžice a karafiáty z lanžhotských výšivek.",
     "Dekorativní, hodí se do interiéru; připomíná staré mapy Moravy (Komenský, Müller).",
     "Stylizace je na úkor přesnosti čtení; drobné popisky jsou na texturovaném pozadí hůř čitelné."),
    ("D", "koncept_D_moderni_plakat", "Moderní plakát",
     "Formát na výšku, ploché syté barvy, zaoblené tvary, velká typografie a devět karet podregionů "
     "s ornamentem z doložené výšivky daného podregionu.",
     "Nejvíc „plakátový“, čitelný na první pohled, dobře se tiskne i v menším formátu.",
     "Jen hlavní města, žádné dědiny; tvary jsou zjednodušené, takže se nehodí k hledání konkrétní obce."),
    ("E", "koncept_E_vsechny_dediny", "Všechny dědiny",
     "Každý katastr zvlášť, odstínem rozlišené krojové okrsky podle Niederleho a Klvani, všechny obce popsané, "
     "šrafou přechodná pásma a tečkami obce s tradicí přenesenou po roce 1945; v legendě znaky regionů.",
     "Nejvíc informací: každý si najde svou dědinu i krojový okrsek. Poctivě ukazuje, co je nejisté.",
     "Na plakát je potřeba velký formát (A0), jinak jsou popisky drobné. Výtvarně nejstřízlivější."),
    ("F", "koncept_F_vysivana", "Vyšívaná",
     "Celá mapa z křížkových stehů na plátně (1 křížek = 900 m), řeky a hranice předním stehem, vyšívaný lem "
     "s hvězdičkou z Vlčnova, stromečkem ze Starého Hrozenkova, háčkem z Veselí a srdéčky z hradišťské úvodnice.",
     "Originální a tematická; šla by podle ní opravdu vyšít.",
     "Hrubé rozlišení – hranice jsou jen přibližné a vejde se málo popisků."),
    ("G", "koncept_G_s_rejstrikem", "S rejstříkem",
     "Formát na výšku: nahoře mapa se sítí 10 × 10 km a všemi obcemi, pod ní abecední rejstřík všech měst a dědin "
     "Slovácka (i těch, které jsou dnes částí jiné obce) s barvou podregionu a čtvercem sítě.",
     "Nejpraktičtější: kdo hledá svou dědinu, najde ji v rejstříku a hned vidí, do kterého podregionu patří. "
     "Rejstřík je čitelný i na menším formátu.",
     "Mapa zabírá jen horní polovinu listu, je proto v menším měřítku a popisky dědin jsou drobné. "
     "Výtvarně střízlivá, bez výšivek."),
    ("H", "koncept_H_plynule_prechody", "Plynulé přechody",
     "Podregiony jako barevné skvrny bez ostrých hranic: jádra jsou sytá, v přechodných a sporných pásmech se barvy "
     "sousedů prolínají a na okraji k Valašsku a Hané barva bledne. Dědiny v těchto pásmech jsou vypsané jménem, "
     "pracovní hranice je jen tečkovaná.",
     "Nejvěrněji ukazuje, že národopisné hranice nejsou čáry. Sporná místa jsou vidět na první pohled "
     "a mapa působí jako akvarel.",
     "Nedá se z ní přesně vyčíst, kam která obec patří. Míra prolnutí je schematická (pevné poměry podle toho, "
     "jak je místo v tabulce označené), není to měření. Dědiny v jádrech popsané nejsou."),
    ("I", "koncept_I_modrobila", "Modrobílá",
     "Jediná barva bez polotónů: bílá kresba na indigu, barevností připomíná modrotisk. Podregiony se liší rastrem "
     "(tečky, linky, mřížka), ne barvou; dole pruh obtažených výšivek převedených do jedné barvy.",
     "Dá se tisknout jednou barvou: sítotisk, textil (taška, utěrka), razítko nebo gravírování. Z dálky výrazná.",
     "Jen města a názvy podregionů, žádné dědiny ani přechodná pásma. Rastry jsou technické, nejsou to "
     "modrotiskové vzory. Výšivky v jedné barvě ztrácejí původní barevnost."),
]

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
    ("M. Wanklová: Moravské ornamenty II. Vyšívání (Olomouc 1890; text Vlasta Havelková) – předlohy ornamentů, volné dílo",
     "https://archive.org/details/moravske_ornamenty-II"),
    ("J. Klvaňa, F. Kretz: Výtvarné umění lidu slovenského, in Moravské Slovensko II (1922), s. 549–594 a barevné "
     "tabulky – předlohy ornamentů, volné dílo v digitální knihovně KFBZ",
     "https://www.digitalniknihovna.cz/kfbz/uuid/uuid:e5c53ef5-4e28-4a03-b0d2-bada300c5213"),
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

# favicon: vyšívaný kvítek na červeném poli (jednoduchá verze pro záložku, zdobnější pro velké ikony)
_KVET = """<g transform="translate(32 32) scale({m})">
<g fill="#f4c22b"><path id="z" d="M0-6C5.2-11 5-18 0-21.5C-5-18-5.2-11 0-6Z" transform="rotate(45)"/>
<use href="#z" transform="rotate(90)"/><use href="#z" transform="rotate(180)"/><use href="#z" transform="rotate(270)"/></g>
<g fill="#fff8e6"><path id="b" d="M0-5C8.5-10.5 8.5-21 0-25.5C-8.5-21-8.5-10.5 0-5Z"/>
<use href="#b" transform="rotate(90)"/><use href="#b" transform="rotate(180)"/><use href="#b" transform="rotate(270)"/></g>
<circle r="7.2" fill="#1f4f9e"/><circle r="2.8" fill="#f4c22b"/></g>"""
FAVICON_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><title>Etnomapa Slovácka</title>'
               '<rect width="64" height="64" rx="13" fill="#b5121b"/>' + _KVET.format(m="1.12") + "</svg>\n")
IKONA_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="{rx}" fill="#b5121b"/>'
             '<rect x="4.5" y="4.5" width="55" height="55" rx="9.5" fill="none" stroke="#fff4d6" stroke-width="1.6" '
             'stroke-dasharray="2.6 2.6" opacity=".8"/>' + _KVET.format(m="1") + "</svg>\n")


def e(s):
    return html.escape(str(s))


def obrazky():
    (WEB / "img").mkdir(parents=True, exist_ok=True)
    (WEB / "pdf").mkdir(parents=True, exist_ok=True)
    for kod, jm, *_ in KONCEPTY:
        src = ROOT / "koncepty" / f"{jm}.png"
        subprocess.run(["magick", str(src), "-resize", "3000x3000", "-quality", "86", "-interlace", "Plane",
                        str(WEB / "img" / f"{jm}.jpg")], check=True)
        subprocess.run(["magick", str(src), "-resize", "1100x1100", "-quality", "82", "-interlace", "Plane",
                        str(WEB / "img" / f"{jm}_nahled.jpg")], check=True)
        shutil.copyfile(ROOT / "koncepty" / f"{jm}.pdf", WEB / "pdf" / f"{jm}.pdf")
    src = ROOT / "koncepty" / "vzornik_vysivek.png"
    subprocess.run(["magick", str(src), "-resize", "2400x2400", "-quality", "86", "-interlace", "Plane",
                    str(WEB / "img" / "vzornik_vysivek.jpg")], check=True)
    subprocess.run(["magick", str(src), "-resize", "900x900", "-quality", "82", "-interlace", "Plane",
                    str(WEB / "img" / "vzornik_vysivek_nahled.jpg")], check=True)
    shutil.copyfile(ROOT / "koncepty" / "vzornik_vysivek.pdf", WEB / "pdf" / "vzornik_vysivek.pdf")


def ornamenty_html():
    radky = []
    pouziti = [(r, k, "znak regionu") for r, k in vysivky.EMBLEMY.items()] + \
              [(r, k, "pás výšivek") for r, pp in vysivky.PASY_OBTAH.items() for k in pp]
    for r, k, jak in sorted(pouziti, key=lambda x: (list(vysivky.EMBLEMY).index(x[0]), x[2] != "znak regionu")):
        o = vysivky.obtah(k)
        radky.append(f"<tr><td>{e(r)}</td><td>{e(jak)}</td><td>{e(o['obec'])}</td><td>{e(o['predmet'])}</td>"
                     f"<td>{odkazy(o['pramen'])}</td></tr>")
    return f"""<h2 id="ornamenty">Ornamenty podle slováckých výšivek</h2>
<div class="orn">
<a href="img/vzornik_vysivek.jpg"><img src="img/vzornik_vysivek_nahled.jpg" alt="Vzorník ornamentů podle slováckých výšivek" loading="lazy"></a>
<div>
<p>Ozdoby v mapách nejsou vymyšlené ani překreslené vzory. Každý ornament je <strong>vektorový obtah konkrétní doložené
výšivky ze Slovácka</strong> – náramku nebo obojku rukávců, úvodnice, zástěrky, šatky, dýnka čepce nebo plachty –
v jejích původních barvách a tvarech, jen bez textury nití. Podregion dostal výšivky ze svých obcí.
Předlohy jsou volná díla: vzorník Madlenky Wanklové <em>Moravské ornamenty II</em> (1890) a kapitola
J. Klvani a F. Kretze o výtvarném umění v Niederleho <em>Moravském Slovensku</em> (1922) s barevnými tabulkami.
Výšivky z Hanáckého Slovácka, Kopanic a Luhačovského Zálesí jsou obtažené z fotografií starých předmětů
Národního muzea a Národního ústavu lidové kultury v eSbírkách (CC BY 4.0); samotné fotografie se nezveřejňují.</p>
<p>Znak regionu v legendách má tvar vyšívaného <strong>dýnka čepce</strong> se zubatým černým lemem, jak je známe
z Kunovic, Vlčnova a Hroznové Lhoty. Pruh pod titulem konceptu A je složený z obtažených pásů po regionech, lem konceptu F
je z týchž pásů převedených na křížkový steh.
Vektorové obtahy jsou <a href="data/obtahy_vysivek.zip">ke stažení</a> (JSON v ZIP, licence CC BY-NC 4.0, s popisem předloh).</p>
<div class="odkazy"><a href="img/vzornik_vysivek.jpg">Velký vzorník</a><a href="pdf/vzornik_vysivek.pdf">PDF</a><a href="data/obtahy_vysivek.zip">Obtahy ke stažení (JSON)</a></div>
</div></div>
<div class="tab"><table>
<thead><tr><th>Podregion</th><th>Použití</th><th>Obec</th><th>Předmět</th><th>Předloha</th></tr></thead>
<tbody>{''.join(radky)}</tbody></table></div>
"""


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
Data vstupují do map na https://etnomapa.kosarky.cz/ (koncepty A–I, PNG a PDF).
Kontakt: {KONTAKT}
""", encoding="utf-8")


def data_obtahy():
    """Vektorové obtahy výšivek (ornamenty_a_fotky/obtazene/*.json) v jednom ZIPu ke stažení; bez cest z tohoto počítače,
    výstup je deterministický (pevné časy, seřazené položky)."""
    d = WEB / "data"
    d.mkdir(parents=True, exist_ok=True)
    cil = d / "obtahy_vysivek.zip"
    predpona = str(ROOT) + "/"
    soubory = []
    radky = []
    for f in sorted(vysivky.OBTAZENE.glob("*.json")):
        o = json.loads(f.read_text(encoding="utf-8"))
        if str(o.get("zdroj", "")).startswith(predpona):
            o["zdroj"] = o["zdroj"][len(predpona):]
        soubory.append((f"{o['klic']}.json", json.dumps(o, ensure_ascii=False, indent=0)))
        radky.append(f"{o['klic']} – {o['region']} – {o['obec']} – {o['predmet']} – {o['pramen']}")
    readme = f"""Etnomapa Slovácka – vektorové obtahy slováckých výšivek (stav {DATUM})

Jsou to vektorové obtahy, podle kterých se v mapách kreslí ornamenty: znaky podregionů v legendách, pásy výšivek,
lem konceptu F a rohy konceptu C. Každý soubor je jeden obtah jedné doložené výšivky.

Použití: rozbalte do složky ornamenty_a_fotky/obtazene/ v repozitáři projektu; bez nich skripty vykreslí mapy bez ornamentů.

Formát (JSON):
  klic      – název souboru bez přípony
  typ       – pas = pás, motiv = samostatný motiv
  region, obec, predmet, pramen – podregion, obec, předmět a pramen předlohy
  zdroj     – ('W', n) = strana n PDF vzorníku Wanklové, jinak cesta k předloze v projektu
  vyrez     – výřez předlohy v pixelech (x0, y0, x1, y1)
  sirka, vyska – rozměr obtahu v pixelech
  vrstvy    – seznam barevných ploch {{barva, wkt}}, souřadnice v pixelech výřezu, osa y dolů,
              první vrstva je podklad

Soubory (klíč – region – obec – předmět – pramen):
{chr(10).join(radky)}

Licence:
Obtahy: © 2026 Etnomapa Slovácka, licence CC BY-NC 4.0, https://creativecommons.org/licenses/by-nc/4.0/
Předlohy: volná díla (M. Wanklová, Moravské ornamenty II, 1890; J. Klvaňa a F. Kretz in L. Niederle, Moravské Slovensko II, 1922)
a fotografie předmětů Národního muzea a NÚLK v eSbírkách pod CC BY 4.0. Autor a odkaz jsou u každého souboru v poli pramen.
Úprava: vektorový obtah, zjednodušení na plochy barev. Fotografie samy v balíku nejsou.
Kontakt: {KONTAKT}
"""
    soubory.append(("README.txt", readme))
    soubory.sort()
    with zipfile.ZipFile(cil, "w", zipfile.ZIP_DEFLATED) as z:
        for jmeno, text in soubory:
            zi = zipfile.ZipInfo(jmeno, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, text.encode("utf-8"))
    with zipfile.ZipFile(cil) as z:
        for jmeno in z.namelist():
            data = z.read(jmeno).decode("utf-8")
            for cizi in (str(ROOT), str(Path.home())):
                if cizi in data:
                    raise RuntimeError(f"{cil.name}: {jmeno} obsahuje cestu {cizi}")


def licence_html():
    pouziti = [(r, k) for r, k in vysivky.EMBLEMY.items()] + [(r, k) for r, pp in vysivky.PASY_OBTAH.items() for k in pp]
    fotky = []
    for r, k in pouziti:
        o = vysivky.obtah(k)
        if "CC BY" in o["pramen"] and o["pramen"] not in [f[1] for f in fotky]:
            fotky.append((f"{o['obec']}: {o['predmet']}", o["pramen"]))
    f_html = "".join(f"<li>{e(a)} – {odkazy(b)}</li>" for a, b in fotky)
    return f"""<h2 id="licence">Licence a podkladová data</h2>
<p><strong>Vlastní mapy, texty a obtahy ornamentů:</strong> © 2026 Etnomapa Slovácka, licence
<a href="https://creativecommons.org/licenses/by-nc/4.0/deed.cs">CC BY-NC 4.0</a> (uveďte zdroj, nepoužívejte komerčně).
Podkladová data a předlohy mají vlastní licence a jejich podmínky platí dál:</p>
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
</ul>
<p><strong>Předlohy ornamentů</strong> jsou volná díla (M. Wanklová 1890; J. Klvaňa a F. Kretz 1922) a fotografie
muzejních předmětů pod licencí <a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>, ze kterých
je ornament obtažený (úprava: vektorový obtah, zjednodušení na plochy barev):</p>
<ul class="fakta">{f_html}</ul>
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
    tmp = WEB / "_ikona.svg"
    png = []
    for v in (16, 32, 48):
        f = WEB / f"_fav{v}.png"
        subprocess.run(["magick", "-background", "none", "-density", "1200", str(WEB / "favicon.svg"), "-resize", f"{v}x{v}",
                        str(f)], check=True)
        png.append(str(f))
    subprocess.run(["magick", *png, str(WEB / "favicon.ico")], check=True)
    tmp.write_text(IKONA_SVG.format(rx="0"), encoding="utf-8")      # iOS si rohy zaoblí samo
    subprocess.run(["magick", "-background", "#b5121b", "-density", "1200", str(tmp), "-resize", "180x180",
                    str(WEB / "apple-touch-icon.png")], check=True)
    tmp.write_text(IKONA_SVG.format(rx="13"), encoding="utf-8")
    subprocess.run(["magick", "-background", "none", "-density", "1200", str(tmp), "-resize", "512x512",
                    str(WEB / "icon-512.png")], check=True)
    for f in [tmp] + [Path(x) for x in png]:
        f.unlink()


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
    return f'<td><span class="st {SP.TRIDA_STAVU[st]}">{e(st)}</span></td>'


def stav_odstavec(c):
    st, t = SP.stav(c)
    return f'<p class="stav {SP.TRIDA_STAVU[st]}"><strong>Stav: {e(st)}.</strong> {web_text(t)}</p>'


def stav_uvod():
    """Věta do úvodu sekce: které body jsou rozhodnuté nebo vyřešené."""
    roz = [c for c, (st, _) in SP.STAV.items() if st == "rozhodnuto"]
    roz_sp = [c for c, (st, _) in SP.STAV.items() if st == "rozhodnuto, stále sporné"]
    cele = [c for c, (st, _) in SP.STAV.items() if st == "vyřešeno"]
    cast = [c for c, (st, _) in SP.STAV.items() if st == "částečně vyřešeno"]
    a = lambda xs: ", ".join(xs[:-1]) + " a " + xs[-1] if len(xs) > 1 else xs[0]
    return (f"{'Bod' if len(roz) == 1 else 'Body'} {a(roz)} {'je rozhodnutý' if len(roz) == 1 else 'jsou rozhodnuté'}; "
            + (f"{'bod' if len(roz_sp) == 1 else 'body'} {a(roz_sp)} {'je zakreslený' if len(roz_sp) == 1 else 'jsou zakreslené'} "
               f"podle rozhodnutí, ale {'zůstává označený jako sporný' if len(roz_sp) == 1 else 'zůstávají označené jako sporné'}; "
               if roz_sp else "") +
            f"místa, u kterých měl návrh vysokou jistotu (body {a(cele)} a části bodů {a(cast)}), jsou označená jako vyřešená. "
            "Ostatní návrhy jsou předběžné a dají se změnit. Popis, varianty a doklady zůstávají u všech bodů, i u vyřešených.")


def stav_ku(kod, sporne):
    c = SP.bod_vyreseneho_ku(kod, sporne)
    return f'<span class="st ok">vyřešeno (bod {e(c)})</span>' if c else '<span class="st otevrene">otevřené</span>'


def sporne_html():
    nav = pd.read_csv(ROOT / "seznamy_obci/navrh_prirazeni_KU.csv", dtype=str).fillna("")
    mat = pd.read_csv(ROOT / "seznamy_obci/matice_KU_x_zdroje.csv", dtype=str).fillna("")
    cm = SP.cteni_map(nav)
    dku = mat.merge(nav[["KOD", "region", "podoblast", "sporne"]], on="KOD", how="left").merge(
        cm[["KOD", "Plocek2002", "Plocek2002_podil", "MalachValka2015", "Jerabek"]], on="KOD", how="left").fillna("")
    duk = pd.read_csv(ROOT / "sporne_body/dukazy_vse.csv", sep=";", dtype=str).fillna("")
    h = ['<div class="tab"><table><thead><tr><th>Bod</th><th>Sporné místo</th><th>Předběžný návrh</th><th>Jistota</th>'
         '<th>Stav</th></tr></thead><tbody>']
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
        h.append(f'<div class="navrh"><p><strong>Předběžný návrh:</strong> {web_text(b["navrh"])}</p>'
                 f'<p><strong>V mapě zapracováno:</strong> {web_text(SP.HOTOVO[b["cislo"]])}</p>'
                 f'<p><strong>Jistota:</strong> {e(b["jistota"])}</p></div>')
        h.append("<details><summary>Po katastrech: návrh, krojové okrsky, NÚLK a čtení map</summary>" + tab_ku(kody, dku) +
                 '<p class="pozn">Sloupce „Plocek 2002“, „Malach–Válka“ a „Jeřábek“ jsou strojově přečtené z georeferencovaných '
                 "map a jsou orientační; číslo v závorce je podíl převažující barvy, pokud je pod 0,6 (katastr leží na hranici "
                 "barev).</p></details></article>")
    for c, n, _, text, nv in SP.OSTATNI:
        h.append(f'<article class="bod" id="bod-{c}"><h3><span class="kod">{c}</span>{e(n)}</h3>{stav_odstavec(c)}<p>{web_text(text)}</p>'
                 f'<div class="navrh"><p><strong>Předběžný návrh:</strong> {web_text(nv)}</p>'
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
.stav{display:inline-block;background:#fdeeba;border:1px solid #e3c65a;border-radius:6px;padding:.35em .7em;font-size:.93rem}
nav{margin-top:1.1em;display:flex;flex-wrap:wrap;gap:.5em 1.2em;font-size:.97rem}
.grid{display:grid;gap:22px;grid-template-columns:repeat(auto-fill,minmax(330px,1fr))}
.orn{display:grid;grid-template-columns:minmax(260px,380px) 1fr;gap:24px;align-items:start;margin-bottom:1em}
.orn img{width:100%;border:1px solid var(--line);border-radius:8px;display:block}
.orn p{margin:0 0 .8em}
@media (max-width:760px){.orn{grid-template-columns:1fr}}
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
ol.sporne{padding-left:1.3em;max-width:62em}
ol.sporne li{margin:.75em 0}
ol.sporne strong{display:block}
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
.stav{display:inline-block;margin:.2em 0 .6em;padding:.3em .8em;border-radius:6px;font-size:.95rem}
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
<title>Etnomapa Slovácka – národopisné regiony (pracovní verze)</title>
<meta name="description" content="Pracovní verze mapy národopisných regionů Slovácka: devět návrhů vzhledu plakátu, zajímavosti a sporná místa hranic s doklady z pramenů.">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#b5121b">
<meta property="og:title" content="Etnomapa Slovácka – národopisné regiony">
<meta property="og:description" content="Devět návrhů vzhledu mapy, zajímavosti a sporná místa hranic s doklady z pramenů. Pracovní verze.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://etnomapa.kosarky.cz/">
<meta property="og:image" content="https://etnomapa.kosarky.cz/img/koncept_B_atlasova_s_reliefem_nahled.jpg">
<style>{CSS}</style>
</head>
<body>
<header><div class="wrap">
<h1>Etnomapa Slovácka</h1>
<p class="lead">Chystáme velkou tištěnou mapu národopisných regionů Slovácka: Dolňácka s Uherskohradišťskem,
Uherskobrodskem, Strážnickem a Kyjovskem, Horňácka, Podluží, Hanáckého Slovácka, Moravských Kopanic
a Luhačovského Zálesí. Tady je devět návrhů, jak by mohla vypadat, pár zajímavostí a místa,
kde se prameny neshodnou – ke každému s doklady pro a proti.</p>
<p class="stav"><strong>Pracovní verze, {DATUM}.</strong> Hranice podregionů jsou předběžné a ještě se můžou měnit.</p>
<p class="pozn">Mapy jsou kreslené z otevřených dat ČÚZK, OpenStreetMap a Copernicus. Podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.
Návrhy a dotazy posílejte na <a href="mailto:{KONTAKT}">{KONTAKT}</a>.</p>
<nav><a href="#koncepty">Návrhy vzhledu</a><a href="#ornamenty">Ornamenty</a><a href="#zajimavosti">Zajímavosti</a><a href="#regiony">Podregiony</a>
<a href="#sporne">Sporné body a doklady</a><a href="#postup">Jak mapa vzniká</a><a href="#prameny">Prameny</a>
<a href="#licence">Licence</a><a href="#kontakt">Kontakt</a></nav>
</div></header>
<main class="wrap">

<h2 id="koncepty">Devět návrhů vzhledu</h2>
<p class="pozn">Všechny návrhy kreslí stejná data a stejné pracovní hranice, liší se jen výtvarným pojetím.
Náhledy jsou ve formátu A3; plakát se z vektorového PDF zvětší na A1 až B0. Kliknutím se otevře velký obrázek.
Od 11. 12. 2026 jsou v mapách zapracované předběžné návrhy ke sporným místům: šrafa značí přechodné pásmo nebo tradici
přenesenou po roce 1945, kurzivou jsou popsané krojové okrsky.</p>
<div class="grid">
{''.join(k_html)}
</div>

{ornamenty_html()}
<h2 id="zajimavosti">Slovácko v číslech a zajímavosti</h2>
<div class="tiles">
<div class="tile"><b>{cislo(stat['plocha'])} km²</b><span>rozloha pracovního vymezení</span></div>
<div class="tile"><b>9</b><span>podregionů na mapě</span></div>
<div class="tile"><b>{stat['obce']}</b><span>obcí ({stat['ku']} katastrálních území)</span></div>
<div class="tile"><b>28</b><span>krojových okrsků popsal J. Klvaňa (1899)</span></div>
<div class="tile"><b>150–970 m</b><span>nadmořská výška: od soutoku Moravy a Dyje po Velkou Javořinu</span></div>
<div class="tile"><b>{stat['sporne'] - stat['vyreseno']}</b><span>katastrů zatím sporných nebo k ověření (dalších {stat['vyreseno']} je už vyřešeno)</span></div>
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
detail návrhu po katastrech a předběžný návrh řešení. Předběžné návrhy jsou od 11. 12. 2026 <strong>zapracované do map
výše</strong>. {stav_uvod()}</p>
{sporne}
<details><summary>Všech {len(sp)} sporných katastrů v pracovním návrhu (z toho {stat['vyreseno']} už vyřešeno)</summary>
<div class="tab" style="margin-top:.8em"><table>
<thead><tr><th>Katastrální území</th><th>Obec</th><th>Zatím zařazeno</th><th>Proč je sporné</th><th>Stav</th></tr></thead>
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
<li>Ornamenty jsou vektorové obtahy doložených slováckých výšivek ze starých vzorníků a z fotografií muzejních
předmětů, v původních barvách (viz <a href="#ornamenty">Ornamenty</a>).</li>
<li>Další kroky: rozhodnout sporná místa a vybrat vzhled.</li>
</ul>

<h2 id="prameny">Prameny a podklady</h2>
<ul class="fakta">{p_html}</ul>
<p class="pozn">Podnětem k mapě byla Folklorní mapa Moravy (J. Plocek, Gnosis Brno 2002). Její kresbu ani rozvržení
nepřebíráme.
Pro porovnání jsme ji po katastrech přečetli (sloupec „Plocek 2002“ u sporných bodů) a podle ní je zařazení Strání
a Březové k Uherskobrodsku (sporný bod 2).</p>

{licence_html()}

<h2 id="kontakt">Kontakt</h2>
<p>Návrhy, opravy a dotazy k mapě posílejte na <a href="mailto:{KONTAKT}">{KONTAKT}</a>. Zvlášť nás zajímá, kam
podle vás patří obce u sporných bodů a jestli znáte další doklady.</p>
</main>
<footer><div class="wrap">Etnomapa Slovácka · pracovní verze z {DATUM} · © 2026 Etnomapa Slovácka, vlastní mapy, texty
a obtahy ornamentů pod licencí <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.cs">CC BY-NC 4.0</a>;
podkladová data a předlohy mají vlastní licence (<a href="#licence">Licence a podkladová data</a>) ·
návrhy a dotazy: <a href="mailto:{KONTAKT}">{KONTAKT}</a></div></footer>
</body>
</html>
"""


def main():
    chybi = [k for k in list(vysivky.EMBLEMY.values()) + [b for pp in vysivky.PASY_OBTAH.values() for b in pp]
             if not vysivky.ma_obtah(k)]
    if chybi:
        sys.exit("web.py potřebuje obtahy výšivek v ornamenty_a_fotky/obtazene/ (viz README)")
    obrazky()
    obrazky_sporne()
    favicon()
    data_osm()
    data_obtahy()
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
