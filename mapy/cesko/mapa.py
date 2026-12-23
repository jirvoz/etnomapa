"""Mapa Česka: všechno, čím se liší od ostatních map projektu a co potřebuje víc skriptů najednou.

Prameny a vedení hranic popisuje README.md v této složce, texty na web jsou ve web_obsah.py. Význam hodnot je popsaný
v mapy/slovacko/mapa.py.
"""
NAZEV = "Česko"
NAZEV_2P = "Česka"
PORADI = 3
NA_WEB = True

VERZE = "prosinec 2026"
DATUM = "23. 12. 2026"

# --- zobrazení a výřez
STRED_TM = (15.50, 49.80)
OKRAJ = 30000
ZJEDNODUSENI = 40              # o kolik metrů se zjednoduší hranice katastrů (0 = plné rozlišení)
ZEMSKE_HRANICE = True          # rozsah zemí podle historických hranic z OSM (gis/osm_historicke_zeme/)

# --- regiony (zařazení: seznamy_obci/pravidla_zarazeni.csv; Morava a Slezsko z mapy Moravy)
REGIONY = ["Západní Čechy", "Podkrušnohoří", "Pošumaví", "Povltaví", "Kraj pražský", "Posázaví", "Polabí", "Pojizeří",
           "Podkrkonoší a Podorlicko", "České Horácko", "Slovácko", "Haná", "Horní Haná", "Malá Haná", "Záhoří",
           "Valašsko", "Lašsko", "Těšínské Slezsko", "Opavské Slezsko", "Hlučínsko", "Brněnsko", "Drahansko",
           "Moravské Horácko", "Podhorácko", "Jesenicko", "Podyjí", "Šumpersko", "Hřebečsko", "Kravařsko",
           "Krnovsko – Osoblažsko", "Javornicko", "nezařazeno"]
LEGENDA = REGIONY[:-1]
BARVY = {"Západní Čechy": "#8fa8d6", "Podkrušnohoří": "#c4bfc6", "Pošumaví": "#6aa573", "Povltaví": "#7fbcc4",
         "Kraj pražský": "#e6b04a", "Posázaví": "#d9808a", "Polabí": "#c98f6b", "Pojizeří": "#a58cc0",
         "Podkrkonoší a Podorlicko": "#d995ad", "České Horácko": "#b9c877", "Slovácko": "#d9705f", "Haná": "#e6b04a",
         "Horní Haná": "#f0d08a", "Malá Haná": "#cf9350", "Záhoří": "#b5758f", "Valašsko": "#6aa573",
         "Lašsko": "#6b9dc2", "Těšínské Slezsko": "#9a82b8", "Opavské Slezsko": "#d995ad", "Hlučínsko": "#8fc0c9",
         "Brněnsko": "#a58cc0", "Drahansko": "#5fa8a0", "Moravské Horácko": "#93b060", "Podhorácko": "#cad492",
         "Jesenicko": "#c9c4ba", "Podyjí": "#c6beb0", "Šumpersko": "#b9bbc0", "Hřebečsko": "#bdb3a8",
         "Kravařsko": "#cfc6c6", "Krnovsko – Osoblažsko": "#b9b1a6", "Javornicko": "#d6d0c6", "nezařazeno": "#f3efe6"}
# oblasti, kde se po roce 1945 vyměnilo obyvatelstvo: tlumená barva a šrafa
PO_1945 = ("Podkrušnohoří", "Chebsko", "Jesenicko", "Podyjí", "Šumpersko",
           "Hřebečsko", "Kravařsko", "Krnovsko – Osoblažsko", "Javornicko")      # Chebsko je podoblast
PRECHODNE_REGIONY = {}
POPISY_NUTNE = ()
OKRSKY_BEZ_POPISKU = ()

# --- okolí mapy
OKOLI = []   # doplní se při kresbě
OKOLI_OBLAST = {}
STATY_POPIS = [(18.60, 49.05, "S L O V E N S K O"), (15.30, 48.60, "R A K O U S K O"), (17.00, 50.75, "P O L S K O"),
               (12.65, 48.83, "N Ě M E C K O")]
VELKA_MESTA = {"Praha", "Brno", "Ostrava", "Plzeň", "Olomouc", "Liberec", "České Budějovice", "Hradec Králové", "Pardubice",
               "Ústí nad Labem", "Zlín", "Karlovy Vary", "Jihlava"}

# --- podklad
SOUSEDI = {"SK": ("Slovensko", (18.60, 49.10)), "AT": ("Rakousko", (15.50, 48.55)), "PL": ("Polsko", (17.00, 50.80)),
           "DE": ("Německo", (12.80, 49.20))}
OSM_STAZENO = "16. 12. 2026"
REKY_MIN_KM = 45                # kratší toky (délka ve výřezu) se vynechají
REKY_TRIDY = {"Labe": 5, "Vltava": 5, "Morava": 5, "Odra": 5, "Dyje": 4, "Ohře": 4, "Berounka": 4, "Sázava": 4, "Lužnice": 4,
              "Otava": 4, "Jizera": 4, "Svratka": 4, "Jihlava": 3, "Bečva": 3, "Opava": 3, "Orlice": 3}
VODSTVO_ZJEDNODUSENI = 25      # vodstvo ze ZABAGED se stáhne zjednodušené o tolik metrů
NADRZE_MIN_M2 = 1500000
RELIEF_KROK = 160.0             # rozlišení výškového modelu v metrech
