"""Mapa Valašska: všechno, čím se liší od ostatních map projektu a co potřebuje víc skriptů najednou.

Prameny a vedení hranic popisuje README.md v této složce, texty na web jsou ve web_obsah.py. Význam hodnot je popsaný
v mapy/slovacko/mapa.py.
"""
NAZEV = "Valašsko"
NAZEV_2P = "Valašska"
PORADI = 2
NA_WEB = True

VERZE = "prosinec 2026"
DATUM = "25. 12. 2026"

# --- zobrazení a výřez
STRED_TM = (18.00, 49.31)
OKRAJ = 28000
ZJEDNODUSENI = 0               # hranice katastrů v plném rozlišení

# --- podoblasti (zařazení: seznamy_obci/zarazeni_KU.csv)
REGIONY = ["Frenštátsko a Hodslavsko", "Rožnovsko", "Valašskomeziříčsko", "Podhoří", "Vsetínsko", "Údolí Senice", "Valašskokloboucko",
           "Brumovsko", "Újezdsko", "Vizovicko", "Fryštácko", "Zlínsko", "Slavičínsko"]
LEGENDA = REGIONY
BARVY = {"Frenštátsko a Hodslavsko": "#7fb3cf", "Rožnovsko": "#6faa6b", "Valašskomeziříčsko": "#e3b04b", "Podhoří": "#a9829f",
         "Vsetínsko": "#d97a5e", "Údolí Senice": "#8fc7b0", "Valašskokloboucko": "#e8cf5a", "Brumovsko": "#7d93c8",
         "Újezdsko": "#d98aa6", "Vizovicko": "#a7c462", "Fryštácko": "#e09a57", "Zlínsko": "#b9a2d3", "Slavičínsko": "#b08d6a"}
PO_1945 = ()
PRECHODNE_REGIONY = {}
POPISY_NUTNE = ("Závrší", "Rusavsko")
OKRSKY_BEZ_POPISKU = ()

# --- okolí mapy
OKOLI = [
    (17.42, 49.36, "HANÁ", "CZ"), (17.66, 49.50, "ZÁHOŘÍ", "CZ"), (17.98, 49.66, "KRAVAŘSKO", "CZ"),
    (18.33, 49.62, "LAŠSKO", "CZ"), (17.62, 49.06, "SLOVÁCKO", "CZ"), (17.765, 49.12, "LUHAČOVSKÉ\nZÁLESÍ", "CZ"),
    (18.36, 49.13, "POVAŽIE", "SK"), (18.62, 49.36, "KYSUCE", "SK"),
]
OKOLI_OBLAST = {}
STATY_POPIS = [(18.30, 49.05, "S L O V E N S K O")]
VELKA_MESTA = {"Zlín", "Vsetín", "Valašské Meziříčí", "Rožnov pod Radhoštěm"}

# --- podklad
SOUSEDI = {"SK": ("Slovensko", (18.40, 49.12)), "PL": ("Polsko", (18.90, 49.66))}
OSM_STAZENO = "24. 12. 2026"
REKY_MIN_KM = 8                # kratší toky (délka ve výřezu) se vynechají
REKY_TRIDY = {"Morava": 5, "Odra": 4, "Váh": 5, "Bečva": 5, "Vsetínská Bečva": 4, "Rožnovská Bečva": 4, "Dřevnice": 3, "Vlára": 3,
              "Senice": 3, "Olšava": 3, "Moštěnka": 3, "Juhyně": 3, "Ostravice": 3, "Lubina": 3, "Brumovka": 2}
NADRZE_MIN_M2 = 100000
RELIEF_KROK = 40.0             # rozlišení výškového modelu v metrech
