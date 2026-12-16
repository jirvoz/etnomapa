"""Mapa Slovácka: všechno, čím se liší od ostatních map projektu a co potřebuje víc skriptů najednou.

Vzhled jednotlivých podob mapy je ve skripty/koncepty.py, texty na web ve web_obsah.py. Cesty a zobrazení doplňuje
skripty/katalog.py v kořeni projektu.
"""
NAZEV = "Slovácko"
NAZEV_2P = "Slovácka"          # 2. pád do textů: „mapa Slovácka“
PORADI = 1                     # pořadí mezi mapami na webu
NA_WEB = True                  # False = mapa se na web nedává a nikde se tam nezmiňuje

VERZE = "prosinec 2026"        # vydání map, píše se do tiráže
DATUM = "15. 12. 2026"         # stav textů: patička webu, přehled sporných území, popis dat

# --- zobrazení a výřez
STRED_TM = (17.45, 48.95)      # střed místního příčného Mercatoru (délka, šířka): tady míří sever přesně nahoru
OKRAJ = 32000                  # o kolik metrů přesahuje podklad obrys území na každou stranu

# --- podregiony
REGIONY = ["Podluží", "Hanácké Slovácko", "Kyjovsko", "Strážnicko", "Uherskohradišťsko",
           "Uherskobrodsko", "Horňácko", "Moravské Kopanice", "Luhačovské Zálesí"]
# pořadí v legendě
LEGENDA = ["Horňácko", "Moravské Kopanice", "Hanácké Slovácko", "Kyjovsko", "Strážnicko",
           "Uherskobrodsko", "Uherskohradišťsko", "Podluží", "Luhačovské Zálesí"]
# barvy na webu a v detailech sporných území (jednotlivé podoby mapy mají vlastní)
BARVY = {"Podluží": "#de7565", "Hanácké Slovácko": "#62b3a4", "Kyjovsko": "#9cc565", "Strážnicko": "#7aa0d8",
         "Uherskohradišťsko": "#efd04f", "Uherskobrodsko": "#e99b45", "Horňácko": "#b385c4",
         "Moravské Kopanice": "#a08064", "Luhačovské Zálesí": "#e68aae"}
# regiony, které jsou celé přechodnou oblastí (do legend: krátce, podrobně)
PRECHODNE_REGIONY = {"Luhačovské Zálesí": ("přechodná oblast", "přechodná oblast mezi Slováckem, Valašskem a Hanou")}
# okrsky, jejichž popisek má přednost a píše se i v konceptech bez popisků okrsků
POPISY_NUTNE = ("moravští Charváti",)
# okrsky, které se nepopisují nikde
OKRSKY_BEZ_POPISKU = ("Strání a Březová",)

# --- okolí mapy
# okolní oblasti (délka, šířka, text, stát)
OKOLI = [
    (17.30, 49.285, "HANÁ", "CZ"), (18.02, 49.235, "VALAŠSKO", "CZ"), (16.78, 49.17, "BRNĚNSKO", "CZ"),
    (16.62, 48.90, "MIKULOVSKO", "CZ"), (17.22, 48.66, "ZÁHORIE", "SK"),
    (17.66, 48.735, "MYJAVSKÉ\nKOPANICE", "SK"), (18.02, 48.90, "POVAŽIE", "SK"),
    (16.78, 48.62, "WEINVIERTEL", "AT"),
]
# kde smí ležet střed posouvaného popisku okolní oblasti (délka 0, šířka 0, délka 1, šířka 1), aby nepřeskočil do jiné
OKOLI_OBLAST = {"VALAŠSKO": (17.66, 49.08, 18.60, 49.60)}
STATY_POPIS = [(17.62, 48.635, "S L O V E N S K O"), (16.60, 48.66, "R A K O U S K O")]
# města, která se popisují nejvýrazněji bez ohledu na velikost
VELKA_MESTA = {"Hodonín", "Břeclav", "Uherské Hradiště", "Zlín", "Kroměříž", "Vyškov", "Brno", "Vsetín"}

# --- podklad (skripty/priprav_podklad.py)
# sousední státy ve výřezu: kód -> (název, bod uvnitř státu ve výřezu: délka, šířka)
SOUSEDI = {"SK": ("Slovensko", (17.37, 48.68)), "AT": ("Rakousko", (16.70, 48.45))}      # Senica, Weinviertel
# kdy se stáhla data z OpenStreetMap (do popisu dat na webu)
OSM_STAZENO = "silnice, železnice, sídla a vrcholy 11. 12. 2026, hranice států 12. 12. 2026"
REKY_MIN_KM = 9                # kratší toky (délka ve výřezu) se vynechají
REKY_TRIDY = {"Morava": 5, "Dyje": 5, "Svratka": 4, "Olšava": 3, "Bečva": 4, "Jihlava": 4, "Dřevnice": 3,
              "Kyjovka": 3, "Velička": 3, "Vlára": 3, "Trkmanka": 3, "Litava": 3, "Haná": 3}    # 5 = největší řeka
NADRZE_MIN_M2 = 120000         # menší vodní plochy se vynechají
RELIEF_KROK = 40.0             # rozlišení výškového modelu v metrech
