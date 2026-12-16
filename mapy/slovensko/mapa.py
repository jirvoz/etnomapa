"""Mapa Slovenska: všechno, čím se liší od ostatních map projektu a co potřebuje víc skriptů najednou.

Rozpracovaná mapa: podklady, prameny a co zbývá rozhodnout, popisuje README.md v této složce. Význam hodnot je popsaný
v mapy/slovacko/mapa.py.
"""
NAZEV = "Slovensko"
NAZEV_2P = "Slovenska"
PORADI = 4
NA_WEB = False                 # rozpracovaná mapa

VERZE = "prosinec 2026"
DATUM = "16. 12. 2026"

# --- zobrazení a výřez
STRED_TM = (19.70, 48.70)
OKRAJ = 25000
ZJEDNODUSENI = 30              # o kolik metrů se zjednoduší hranice katastrů (0 = plné rozlišení)

# --- regiony
# tradiční etnografické regiony první poloviny 20. století (zařazení: seznamy_obci/pravidla_zarazeni.csv)
REGIONY = ["Abov", "Dolný Zemplín", "Gemer", "Hont", "Horehronie", "Horný Zemplín", "Liptov", "Malokarpatsko", "Myjavsko",
           "Nitriansko", "Novohrad", "Orava", "Spiš", "Tekov", "Trenčiansko", "Trnavsko", "Turiec", "Zamagurie",
           "Zvolensko", "Záhorie", "Šariš", "Žilinsko a Kysuce"]
LEGENDA = REGIONY
BARVY = {"Abov": "#e6b04a", "Dolný Zemplín": "#d995ad", "Gemer": "#6b9dc2", "Hont": "#b5758f", "Horehronie": "#a8b85f",
         "Horný Zemplín": "#c98f6b", "Liptov": "#e0cf6a", "Malokarpatsko": "#6b9dc2", "Myjavsko": "#e0cf6a",
         "Nitriansko": "#d9705f", "Novohrad": "#93c0a0", "Orava": "#d995ad", "Spiš": "#9a82b8", "Tekov": "#5fa8a0",
         "Trenčiansko": "#a8b85f", "Trnavsko": "#e6b04a", "Turiec": "#9a82b8", "Zamagurie": "#b5758f",
         "Zvolensko": "#c98f6b", "Záhorie": "#8fa8d6", "Šariš": "#6aa573", "Žilinsko a Kysuce": "#6aa573"}
# dnešní kultúrne regióny podle Štatistického úradu SR a Ústavu etnológie a sociálnej antropológie SAV (2025)
REGIONY_2025 = ["Abov", "Bratislava", "Dolná Nitra", "Dolné Považie", "Dolný Zemplín", "Gemer", "Hont", "Horehronie",
                "Horná Nitra", "Horné Považie", "Horný Zemplín", "Kopanice", "Košice", "Kysuce", "Liptov", "Malohont",
                "Malokarpatsko", "Novohrad", "Orava", "Podpoľanie", "Podunajsko", "Spiš", "Stredné Pohronie",
                "Stredné Ponitrie", "Stredné Považie", "Tekov", "Turiec", "Zamagurie", "Záhorie", "Šariš", "Žitný ostrov"]
BARVY_2025 = {"Abov": "#e0cf6a", "Bratislava": "#6b9dc2", "Dolná Nitra": "#a8b85f", "Dolné Považie": "#6aa573",
              "Dolný Zemplín": "#6b9dc2", "Gemer": "#a8b85f", "Hont": "#c98f6b", "Horehronie": "#b5758f",
              "Horná Nitra": "#c98f6b", "Horné Považie": "#6b9dc2", "Horný Zemplín": "#6aa573", "Kopanice": "#9a82b8",
              "Košice": "#5fa8a0", "Kysuce": "#5fa8a0", "Liptov": "#9a82b8", "Malohont": "#6aa573",
              "Malokarpatsko": "#8fa8d6", "Novohrad": "#8fa8d6", "Orava": "#d995ad", "Podpoľanie": "#d9705f",
              "Podunajsko": "#9a82b8", "Spiš": "#e6b04a", "Stredné Pohronie": "#5fa8a0", "Stredné Ponitrie": "#b5758f",
              "Stredné Považie": "#e0cf6a", "Tekov": "#e6b04a", "Turiec": "#8fa8d6", "Zamagurie": "#c98f6b",
              "Záhorie": "#d995ad", "Šariš": "#d9705f", "Žitný ostrov": "#d9705f"}
PO_1945 = ()
PRECHODNE_REGIONY = {}
POPISY_NUTNE = ()
OKRSKY_BEZ_POPISKU = ()

# --- okolí mapy
OKOLI = []   # doplní se při kresbě
OKOLI_OBLAST = {}
STATY_POPIS = [(17.90, 49.45, "Č E S K O"), (20.30, 49.60, "P O Ľ S K O"), (22.75, 48.60, "U K R A J I N A"),
               (19.30, 47.75, "M A Ď A R S K O"), (16.65, 48.20, "R A K Ú S K O")]
VELKA_MESTA = {"Bratislava", "Košice", "Prešov", "Žilina", "Banská Bystrica", "Nitra", "Trnava", "Trenčín"}

# --- podklad
SOUSEDI = {"CZ": ("Česko", (17.60, 49.20)), "PL": ("Poľsko", (20.00, 49.60)), "UA": ("Ukrajina", (22.60, 48.70)),
           "HU": ("Maďarsko", (19.50, 47.80)), "AT": ("Rakúsko", (16.70, 48.20)),
           "RO": ("Rumunsko", (23.05, 47.80))}
OSM_STAZENO = "16. 12. 2026"
REKY_MIN_KM = 40                # kratší toky (délka ve výřezu) se vynechají
REKY_TRIDY = {"Dunaj": 5, "Váh": 5, "Hron": 4, "Nitra": 4, "Hornád": 4, "Morava": 4, "Bodrog": 4, "Tisa": 4, "Ipeľ": 4, "Laborec": 3,
              "Latorica": 3, "Ondava": 3, "Topľa": 3, "Torysa": 3, "Slaná": 3, "Orava": 3, "Poprad": 3, "Malý Dunaj": 4}
NADRZE_MIN_M2 = 800000
RELIEF_KROK = 120.0             # rozlišení výškového modelu v metrech
