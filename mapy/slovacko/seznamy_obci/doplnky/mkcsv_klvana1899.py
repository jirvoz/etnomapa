#!/usr/bin/env python3
"""Doplní do ../zdrojove_seznamy_obci.csv tři prameny (opakované spuštění je bezpečné):
  Klvana1899_kroje       – 28 krojových okrsků z J. Klvaňa: Kroj lidu slovenského na Moravě (1899), s. 4–7
  Klvana1899_hranice_MS  – krajní osady Moravského Slovenska tamtéž, s. 3
  Verbunk_nominace_2004  – seznam obcí Slovácka z nominace slováckého verbuňku (NÚLK 2004)
a opraví čtyři dříve neurčená jména (Březovice, Cerony, Keprník, Mladotice).
Spuštění z kořene projektu: .venv/bin/python -I mapy/slovacko/seznamy_obci/doplnky/mkcsv_klvana1899.py
"""
import pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[4]      # kořen projektu
CSV = pathlib.Path(__file__).resolve().parents[1] / "zdrojove_seznamy_obci.csv"
K = "Klvana1899_kroje"
# (kategorie, [obec | (obec, poznámka) | (obec, poznámka, KU_explicitne)])
TYPY = [
    ("A1a hradišťský (dolácký) – polešovský", ["Polešovice", "Ořechov", "Vážany", "Nedakonice", "Tučapy",
        ("Kostelany", "", "Kostelany nad Moravou"), "Zlechov", ("Boršice", "", "Boršice u Buchlovic"), "Tupesy",
        ("Moravský Písek", "částečně (ženy)")]),
    ("A1b hradišťský – velehradsko-spytinovský", ["Velehrad", "Modrá", "Salaš", "Staré Hutě", "Jalubí", "Jankovice",
        "Košíky", "Kudlovice", "Sušice", "Traplice", ("Halenkovice", "původní kroj „horňácký“ zanikl; osada osazena z kopanic"),
        ("Žlutava", "částečně"), "Spytihněv", "Babice", ("Cerony", "osada, od 1919 část Babic", "Babice u Uherského Hradiště"),
        "Huštěnovice"]),
    ("A1c hradišťský – staroměstsko-jarošovský", ["Staré Město", "Jarošov", ("Mařatice", "nyní většinou")]),
    ("A1d hradišťský – bílovský", ["Bílovice", "Mistřice", "Kněžpole", "Včelary", "Topolná", "Nedachlebice", "Částkov",
        "Březolupy", "Šarovy", "Komárov"]),
    ("A2 uherskoostrožský", ["Ostrožská Nová Ves", "Chylice", "Kvačice", "Ostrožské Předměstí",
        ("Milokošť", "u Klvani 1899 ostrožský, ne veselský"), ("Blatnice", "", "Blatnice pod Svatým Antonínkem"), "Blatnička",
        "Ostrožská Lhota", "Hluk"]),
    ("A3 kunovský", [("Sady", "Derfle"), ("Mařatice", "ustupuje staroměstskému asi od 30 let"), "Kunovice", "Vésky",
        "Popovice", "Podolí", "Míkovice"]),
    ("A4 hradčovský", ["Hradčovice", ("Lhotka", "", "Lhotka u Hradčovic"), "Drslavice", "Veletiny"]),
    ("A5 vlčnovský", ["Vlčnov"]),
    ("A6 uherskobrodský", ["Pašovice", "Maršov", "Polichno", "Rudice", "Šumice", ("Újezdec", "Újezd", "Újezdec u Luhačovic"),
        "Těšov", "Havřice", "Prakšice"]),
    ("A7 bánovský", ["Bánov", "Bystřice pod Lopeníkem", "Suchá Loz"]),
    ("A8 nivnický", ["Nivnice", "Korytná", "Horní Němčí", "Slavkov", "Dolní Němčí",
        ("Boršice u Blatnice", "s halenou podle kroje veleckého", "Boršice u Blatnice")]),
    ("A9 veselský", ["Veselí nad Moravou", "Veselí-Předměstí", "Zarazice", "Vnorovy", "Lidéřovice", "Hroznová Lhota",
        "Kozojídky", "Žeraviny", "Tasov", "Kněždub", "Tvarožná Lhota"]),
    ("A10 buchlovský", ["Buchlovice", "Břestek", "Stříbrnice"]),
    ("A11 domanínsko-osvětimanský", ["Osvětimany", "Medlovice", "Hostějov", ("Újezdec", "", "Újezdec u Osvětiman"),
        "Syrovín", "Těmice", "Domanín"]),
    ("A12 žeravský", [("Žeravice", "takměř zaniklý")]),
    ("A13 vracovský", ["Vracov"]),
    ("A14 kyjovský čili podhorácký", ["Sobůlky", "Nětčice", ("Kostelec", "", "Kostelec u Kyjova"), "Boršov", "Bukovany",
        "Moravany", "Čeložnice", "Labuty", "Hýsly", "Skalka", "Ježov", "Žádovice", "Kelčany", "Vlkoš", "Skoronice"]),
    ("A15 bohuslavský", [("Bohuslavice", "skoro zaniklý", "Bohuslavice u Kyjova")]),
    ("A16 dubňansko-milotský", ["Dubňany", "Ratíškovice", "Vacenovice", "Milotice", "Svatobořice", "Mistřín"]),
    ("A17 mutěnsko-hovoranský", ["Mutěnice", "Čejč", "Hovorany", "Terezín", "Karlín", "Šardice"]),
    ("A18 břeclavsko-hodonský čili podlužácký", [("Lednice", "skoro úplně poněmčilá"), ("Ladná", "Lanštorf"),
        ("Stará Břeclav", "", "Břeclav"), "Lanžhot", "Kostice", "Tvrdonice", "Týnec", "Hrušky", "Moravská Nová Ves",
        "Mikulčice", ("Těšice", "dnes část Mikulčic", "Mikulčice"), "Lužice", ("Dolní Bojanovice", "dříve „po mutěnsku“"),
        "Josefov", "Starý Poddvorov", "Prušánky", ("Moravský Žižkov", "z části (dvojí kroj)")]),
    ("A18 podlužácký – dolnorakouské osady (do 1920)", ["Hlohovec", "Charvátská Nová Ves", "Poštorná"]),
    ("A19 strážnický", ["Strážnice", "Petrov", ("Zvolenov", "dnes část Petrova", "Petrov u Hodonína"), "Sudoměřice", "Radějov"]),
    ("A20 rohatecký", ["Rohatec"]),
    ("A21 velecký („horňácký čili kopaničářský“)", ["Velká nad Veličkou", "Javorník", "Nová Lhota",
        ("Vápenky", "dnes část Nové Lhoty", "Nová Lhota u Veselí nad Moravou"), "Kuželov", "Hrubá Vrbka", "Malá Vrbka", "Lipov",
        "Louka", "Suchov"]),
    ("A22 straňanský („horňácký čili kopaničářský“)", ["Strání"]),
    ("A23 březovský („horňácký čili kopaničářský“)", [("Březová", "", "Březová u Uherského Brodu"),
        ("Olšovec", "osada u Březové", "Březová u Uherského Brodu"), "Lopeník"]),
    ("A24 starohrozenkovský („horňácký čili kopaničářský“)", ["Starý Hrozenkov", "Žítková", "Vápenice", "Vyškovec"]),
    ("B25 hanácko-slovácký jižní", ["Podivín", "Velké Bílovice", ("Moravský Žižkov", "z části (dvojí kroj)"), "Nový Poddvorov",
        "Čejkovice", "Kobylí", "Vrbice", "Bořetice", "Němčičky", "Starovičky", "Velké Pavlovice"]),
    ("B26 hanácko-slovácký severní", ["Brumovice", "Morkůvky", "Krumvíř", "Stavěšice", "Strážovice"]),
    ("C27 luhačovsko-pozlovský (valašsko-slovácký)", ["Zlámanec", "Hřivínův Újezd", "Kelníky", "Velký Ořechov",
        ("Kaňovice", "v OCR „Ivanovicích“ – čtení ověřit ve skenu"), "Březůvky", "Provodov", "Řetechov", ("Pradlisko", "osada u Řetechova", "Řetechov"), "Podhradí",
        "Pozlovice", ("Horní Lhota", "", "Horní Lhota u Luhačovic"), ("Dolní Lhota", "", "Dolní Lhota u Luhačovic"), "Sehradice",
        "Petrůvka", "Ludkovice", "Luhačovice", ("Žilín", "", "Kladná Žilín"), ("Kladná", "", "Kladná Žilín"), "Biskupice", "Přečkovice"]),
    ("C28 slavicko-bojkovský (valašsko-slovácký, takměř zaniklý)", ["Nevšová", "Lipová", "Vlachovice", "Vrbětice",
        ("Bohuslavice", "", "Bohuslavice nad Vláří"), "Hrádek", "Slavičín", ("Mladotice", "osada u Slavičína", "Slavičín"),
        "Rudimov", "Rokytnice", "Hostětín", "Šanov", "Pitín", "Bojkovice", "Krhov", "Bzová",
        ("Komňa", "dříve mnoho slováckých prvků rázu bystřicko-bánovského")]),
]
HRANICE = [("Lednice", "„juž skorém poněmčilé“"), "Podivín", "Rakvice", ("Starovičky", "nejisté čtení OCR"), "Němčičky",
    "Brumovice", "Morkůvky", "Krumvíř", "Stavěšice", "Strážovice", "Sobůlky", "Bukovany",
    ("Bohuslavice", "", "Bohuslavice u Kyjova"), "Jestřabice", "Stupava", "Staré Hutě", "Salaš", "Jankovice", "Košíky",
    "Halenkovice", "Žlutava", "Napajedla", "Komárov", "Šarovy", "Částkov", "Pašovice", "Maršov", "Polichno", "Rudice", "Šumice",
    "Bánov", "Bystřice pod Lopeníkem", "Starý Hrozenkov", "Žítková", "Vápenice", "Vyškovec"]
OPRAVY_2004 = {"Babice u Uh. Hradiště": "Babice u Uherského Hradiště", "Bílovice u Uh. Hradiště": "Bílovice u Uherského Hradiště",
    "Blatnice pod svatým Antonínkem": "Blatnice pod Svatým Antonínkem", "Staré Město u Uh. Hradiště": "Staré Město u Uherského Hradiště",
    "Bánov u Uherského Hradiště": "Bánov", "Kostelec u Hodonína": "Kostelec u Kyjova", "Bukovany u Hodonína": "Bukovany u Kyjova",
    "Karlín": "Karlín na Moravě", "Terezín": "Terezín u Čejče", "Podolí": "Podolí nad Olšavou", "Popovice": "Popovice u Uherského Hradiště"}


def radky(zdroj, kat, polozky):
    for p in polozky:
        n, pozn, ku = (p, "", "") if isinstance(p, str) else (tuple(p) + ("", ""))[:3]
        yield {"zdroj": zdroj, "kategorie": kat, "nazev": n, "poznamka": pozn, "KU_explicitne": ku, "poznamka_parovani": ""}


d = pd.read_csv(CSV, dtype=str).fillna("")
d = d[~d["zdroj"].isin([K, "Klvana1899_hranice_MS", "Verbunk_nominace_2004"])]
nove = []
for kat, pol in TYPY:
    nove += list(radky(K, kat, pol))
nove += list(radky("Klvana1899_hranice_MS", "krajní osady Moravského Slovenska (1899)", HRANICE))
vyp = (ROOT / "literatura/sporne_body/D/Verbunk_nominace_UNESCO_2004_seznam_obci_vypis.txt").read_text().splitlines()
kat = None
for r in vyp:
    r = r.strip()
    if r == "TANCUJE":
        kat = "verbuňk se tancuje"
    elif r == "NEDOCHOVAL":
        kat = "verbuňk se nedochoval"
    elif r and kat:
        ku = OPRAVY_2004.get(r, "")
        nove.append({"zdroj": "Verbunk_nominace_2004", "kategorie": kat, "nazev": r, "poznamka": "", "KU_explicitne": ku,
                     "poznamka_parovani": ""})
# čtyři dříve neurčená jména
OPR = {"Březovice": ("Vřesovice", "starší jméno Vřesovic (Brzesowicze, Březovice); Vřesovice v seznamu jinak chybějí"),
       "Cerony": ("Babice u Uherského Hradiště", "osada založená 1786, od 1919 část Babic; Klvaňa 1899: „v Babicích, Ceronech a Huštěnovicích“"),
       "Keprník": ("Lopeník", "nejspíš chyba přepisu: v abecední řadě mezi Lhotkou a Ludkovicemi, Lopeník v seznamu jinak chybí"),
       "Mladotice": ("Slavičín", "osada u Slavičína (Klvaňa 1899; Peřinka 1905, s. 206)")}
for n, (ku, pozn) in OPR.items():
    m = d["nazev"] == n
    d.loc[m, "KU_explicitne"] = ku
    d.loc[m, "poznamka_parovani"] = pozn
d = pd.concat([d, pd.DataFrame(nove)], ignore_index=True)
d.to_csv(CSV, index=False)
print("řádků celkem", len(d), "| nových", len(nove))
