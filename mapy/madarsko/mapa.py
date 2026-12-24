"""Mapa Maďarska: všechno, čím se liší od ostatních map projektu a co potřebuje víc skriptů najednou.

Podklady a prameny popisuje README.md v této složce, význam hodnot mapy/slovacko/mapa.py.
"""
NAZEV = "Maďarsko"
NAZEV_2P = "Maďarska"
NAZEV_DOMACI = "Maďarsko"      # domácí stát ve vrstvě staty
HRANICE_DOMACI = "Maďarska z OSM (osm_hranice_obci, ODbL)"      # do popisu dat z OSM na webu
STATUS_ZDROJ = ("helységnévtáru KSH", "(Forrás: KSH, CC BY 4.0)")
PORADI = 6
NA_WEB = True

VERZE = "prosinec 2026"
DATUM = "23. 12. 2026"

# --- zobrazení a výřez
STRED_TM = (19.50, 47.15)
OKRAJ = 35000
ZJEDNODUSENI = 40              # o kolik metrů se zjednoduší hranice obcí (0 = plné rozlišení)

# --- regiony (zařazení: seznamy_obci/pravidla_zarazeni.csv)
# střední národopisné regiony podle B. Borsose (Magyarország Nemzeti Atlasza, 2024), po velkých regionech
VELKE = {"Dunántúl": ["Kisalföld és Nyugat-Dunántúl", "Közép- és Kelet-Dunántúl", "Dél-Dunántúl"],
         "Felföld": ["Észak-alföldi peremvidék", "Nyugat- és Közép-Felföld", "Kelet-Felföld"],
         "Alföld": ["Jászság és Közép-Tisza mente", "Kiskunság és Duna mente", "Nagykunság, Hajdúság és Körösök vidéke",
                    "Dél-Tiszántúl"],
         "Északkelet-Alföld": ["Nyírség és környéke", "Szatmár és Bereg"]}      # Érmellék leží až za hranicí, v Rumunsku
REGIONY = [r for v in VELKE.values() for r in v]
LEGENDA = REGIONY
BARVY = {"Kisalföld és Nyugat-Dunántúl": "#e6a98f", "Közép- és Kelet-Dunántúl": "#d07f68", "Dél-Dunántúl": "#b45f52",
         "Észak-alföldi peremvidék": "#cdb9df", "Nyugat- és Közép-Felföld": "#a88fc4", "Kelet-Felföld": "#8a73b0",
         "Jászság és Közép-Tisza mente": "#ead78c", "Kiskunság és Duna mente": "#ddb65c", "Nagykunság, Hajdúság és Körösök vidéke": "#c89c45",
         "Dél-Tiszántúl": "#b9c877", "Nyírség és környéke": "#93cdc3", "Szatmár és Bereg": "#62aba3",
         "nezařazeno": "#f3efe6"}
PO_1945 = ()
PRECHODNE_REGIONY = {}
POPISY_NUTNE = ()
OKRSKY_BEZ_POPISKU = ()

# --- okolí mapy
OKOLI = []
OKOLI_OBLAST = {}
STATY_POPIS = [(18.35, 48.40, "S L O V E N S K O"), (16.30, 47.95, "R A K O U S K O"), (16.05, 46.75, "S L O V I N S K O"),
               (17.10, 45.72, "C H O R V A T S K O"), (19.90, 45.62, "S R B S K O"), (22.55, 46.55, "R U M U N S K O"),
               (22.90, 48.50, "U K R A J I N A")]
# jména sídel za hranicí, která mají běžné české jméno nebo jsou v OSM v cyrilici
JMENA_SIDEL = {"Wien": "Vídeň", "Ужгород": "Užhorod", "Мукачево": "Mukačevo", "Берегове": "Berehove", "Zagreb": "Záhřeb",
               "Timișoara": "Temešvár"}
VELKA_MESTA = {"Budapest", "Debrecen", "Szeged", "Miskolc", "Pécs", "Győr", "Nyíregyháza", "Kecskemét", "Székesfehérvár"}

# --- podklad
SOUSEDI = {"SK": ("Slovensko", (18.50, 48.30)), "AT": ("Rakousko", (16.40, 47.60)), "SI": ("Slovinsko", (16.20, 46.70)),
           "HR": ("Chorvatsko", (16.80, 45.90)), "RS": ("Srbsko", (19.70, 45.60)), "RO": ("Rumunsko", (22.20, 46.80)),
           "UA": ("Ukrajina", (22.80, 48.40)), "CZ": ("Česko", (16.95, 48.78))}
OSM_STAZENO = "18. 12. 2026"
REKY_MIN_KM = 45                # kratší toky (délka ve výřezu) se vynechají
REKY_TRIDY = {"Dunaj": 5, "Tisa": 5, "Dráva": 4, "Rába": 4, "Mura": 3, "Körös": 3, "Hármas-Körös": 3, "Sebes-Körös": 3,
              "Fehér-Körös": 3, "Fekete-Körös": 3, "Maros": 4, "Zagyva": 3, "Sajó": 3, "Hernád": 3, "Ipoly": 3, "Bodrog": 3,
              "Szamos": 3, "Berettyó": 3, "Zala": 3, "Sió": 3, "Kapos": 3, "Marcal": 3, "Kraszna": 2, "Túr": 2}
# jména z OSM (česká, jinak maďarská) → jména do mapy
JMENA_REK = {"Duna": "Dunaj", "Tisza": "Tisa", "Dráva": "Dráva", "Mura": "Mura"}
NADRZE_MIN_M2 = 1500000
RELIEF_KROK = 160.0             # rozlišení výškového modelu v metrech
