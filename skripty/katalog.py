"""Seznam map projektu a cesty k jejich souborům.

Každá mapa má složku mapy/<kód>/ se souborem mapa.py: název, střed zobrazení, výřez, regiony, barvy a další hodnoty,
kterými se mapy liší. `nacti(kod)` tento soubor načte jako modul a doplní k němu kód, cesty a zobrazení.

Skripty mapy (mapy/<kód>/skripty/) začínají takto:

    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
    import katalog
    MAPA = katalog.mapa_skriptu(__file__)
"""
from functools import lru_cache
from pathlib import Path
import importlib.util
import sys

from pyproj import Transformer

ROOT = Path(__file__).resolve().parent.parent
MAPY = ROOT / "mapy"
# společná data pro mapy na území ČR
RUIAN = ROOT / "gis/cuzk_ruian_cr_shp/rozbaleno/1"
DEM = ROOT / "gis/copernicus_dem_glo30"
SLDB = ROOT / "gis/csu_sldb2021_zsj/sldb2021_obyv_byt_cob_zsj.csv"


def modul(cesta):
    """Načte soubor .py jako modul, i když neleží ve složce, kde Python hledá."""
    sp = importlib.util.spec_from_file_location(Path(cesta).stem, cesta)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def kody():
    """Kódy všech map (jména složek v mapy/, ve kterých je mapa.py)."""
    return sorted(f.parent.name for f in MAPY.glob("*/mapa.py"))


@lru_cache(maxsize=None)
def nacti(kod):
    """Nastavení mapy (modul mapy/<kód>/mapa.py) doplněné o kód, cesty a zobrazení."""
    if kod not in kody():
        raise SystemExit(f"mapa „{kod}“ neexistuje; jsou tu: {', '.join(kody())}")
    m = modul(MAPY / kod / "mapa.py")
    m.KOD, m.SLOZKA = kod, MAPY / kod
    m.SKRIPTY, m.GIS, m.KONCEPTY = m.SLOZKA / "skripty", m.SLOZKA / "gis", m.SLOZKA / "koncepty"
    m.SEZNAMY, m.SPORNE = m.SLOZKA / "seznamy_obci", m.SLOZKA / "sporne_body"
    m.REGIONY_GPKG = m.GIS / "regiony_navrh.gpkg"      # zařazení katastrů: vrstvy KU_navrh, regiony_navrh, obrys
    m.PODKLAD, m.RELIEF = m.GIS / "podklad_mapy_TM.gpkg", m.GIS / "relief_TM.npz"      # vytváří priprav_podklad.py
    lon, lat = m.STRED_TM
    m.TM = f"+proj=tmerc +lat_0={lat} +lon_0={lon} +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
    m.lon_lat = Transformer.from_crs(4326, m.TM, always_xy=True).transform      # (délka, šířka) -> (x, y) na mapě
    return m


def mapa_skriptu(soubor):
    """Mapa, do jejíž složky skript patří (mapy/<kód>/skripty/<skript>.py)."""
    return nacti(Path(soubor).resolve().parents[1].name)


def mapa_z_prikazu():
    """Mapa podle prvního argumentu příkazové řádky; argument se z ní odebere."""
    if len(sys.argv) < 2 or sys.argv[1] not in kody():
        raise SystemExit(f"použití: {Path(sys.argv[0]).name} <mapa> …   (mapy: {', '.join(kody())})")
    return nacti(sys.argv.pop(1))


def na_web():
    """Mapy zveřejněné na webu (NA_WEB = True) v pořadí, v jakém je web nabízí."""
    return sorted((m for m in map(nacti, kody()) if m.NA_WEB), key=lambda m: m.PORADI)
