"""Mapa Moravy a Slezska: všechno, čím se liší od ostatních map projektu a co potřebuje víc skriptů najednou.

Prameny a vedení hranic popisuje README.md v této složce, texty na web jsou ve web_obsah.py. Význam hodnot je popsaný
v mapy/slovacko/mapa.py.
"""
NAZEV = "Morava a Slezsko"
NAZEV_2P = "Moravy a Slezska"
PORADI = 2
NA_WEB = True

VERZE = "prosinec 2026"
DATUM = "23. 12. 2026"

# --- zobrazení a výřez
STRED_TM = (17.00, 49.55)
OKRAJ = 30000
ZJEDNODUSENI = 15              # o kolik metrů se zjednoduší hranice katastrů (0 = plné rozlišení)
ZEMSKE_HRANICE = True          # rozsah zemí podle historických hranic z OSM (gis/osm_historicke_zeme/)

# --- regiony (zařazení: seznamy_obci/pravidla_zarazeni.csv)
REGIONY = ["Slovácko", "Haná", "Horní Haná", "Malá Haná", "Záhoří", "Valašsko", "Lašsko", "Těšínské Slezsko",
           "Opavské Slezsko", "Hlučínsko", "Brněnsko", "Drahansko", "Horácko", "Podhorácko", "Jesenicko", "Podyjí",
           "Šumpersko", "Hřebečsko", "Kravařsko", "Krnovsko – Osoblažsko", "Javornicko"]
LEGENDA = REGIONY
BARVY = {"Slovácko": "#d9705f", "Haná": "#e6b04a", "Horní Haná": "#f0d08a", "Malá Haná": "#cf9350", "Záhoří": "#b5758f",
         "Valašsko": "#6aa573", "Lašsko": "#6b9dc2", "Těšínské Slezsko": "#9a82b8", "Opavské Slezsko": "#d995ad",
         "Hlučínsko": "#8fc0c9", "Brněnsko": "#a58cc0", "Drahansko": "#5fa8a0", "Horácko": "#93b060",
         "Podhorácko": "#cad492", "Jesenicko": "#c9c4ba", "Podyjí": "#c6beb0", "Šumpersko": "#b9bbc0",
         "Hřebečsko": "#bdb3a8", "Kravařsko": "#cfc6c6", "Krnovsko – Osoblažsko": "#b9b1a6", "Javornicko": "#d6d0c6"}
# oblasti, kde se po roce 1945 vyměnilo obyvatelstvo: tlumená barva a šrafa
PO_1945 = ("Jesenicko", "Podyjí", "Šumpersko", "Hřebečsko",
           "Kravařsko", "Krnovsko – Osoblažsko", "Javornicko")
PRECHODNE_REGIONY = {}
POPISY_NUTNE = ()
OKRSKY_BEZ_POPISKU = ()

# --- okolí mapy
OKOLI = []   # doplní se při kresbě
OKOLI_OBLAST = {}
STATY_POPIS = [(18.35, 48.95, "S L O V E N S K O"), (16.10, 48.55, "R A K O U S K O"), (17.60, 50.55, "P O L S K O"),
               (15.20, 49.75, "Č E C H Y")]
VELKA_MESTA = {"Brno", "Ostrava", "Olomouc", "Zlín", "Jihlava", "Opava"}

# --- podklad
SOUSEDI = {"SK": ("Slovensko", (18.40, 49.10)), "AT": ("Rakousko", (16.20, 48.60)), "PL": ("Polsko", (17.80, 50.50))}
OSM_STAZENO = "16. 12. 2026"
REKY_MIN_KM = 20                # kratší toky (délka ve výřezu) se vynechají
REKY_TRIDY = {"Morava": 5, "Dyje": 5, "Odra": 5, "Svratka": 4, "Svitava": 4, "Jihlava": 4, "Bečva": 4, "Opava": 4, "Ostravice": 3,
              "Olše": 3, "Moravice": 3, "Oslava": 3, "Olšava": 3, "Kyjovka": 3, "Haná": 3, "Dřevnice": 3}
VODSTVO_ZJEDNODUSENI = 5      # vodstvo ze ZABAGED se stáhne zjednodušené o tolik metrů
NADRZE_MIN_M2 = 400000
RELIEF_KROK = 80.0             # rozlišení výškového modelu v metrech
