#!/usr/bin/env python3
"""Hranice obcí Maďarska z OpenStreetMap: stáhne výřez Maďarska z Geofabriku (OSM PBF, asi 330 MB), vybere z něj
správní hranice obcí (admin_level 8) a státu a uloží je do gis/osm_hranice_obci/osm_hranice_obci.gpkg. Výřez se po zpracování
smaže. Celostátní dotaz na hranice je pro veřejné servery Overpass příliš velký, proto výřez.

Obce se pak párují s helységnévtárem KSH podle kódu KSH (tag ref:hu:ksh, jinak jméno a župa); viz navrh_regionu.py.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/madarsko/skripty/stahni_hranice.py [cesta k již staženému PBF]
"""
from pathlib import Path
import hashlib
import re
import shutil
import sys
import tempfile
import urllib.request
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import pyogrio
import katalog

MAPA = katalog.mapa_skriptu(__file__)
PBF = "https://download.geofabrik.de/europe/hungary-latest.osm.pbf"
VEN = MAPA.GIS / "osm_hranice_obci/osm_hranice_obci.gpkg"
UA = {"User-Agent": "etnomapy-skripty/1.0"}


def stahni(cil):
    with urllib.request.urlopen(urllib.request.Request(PBF, headers=UA), timeout=600) as r, open(cil, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    with urllib.request.urlopen(urllib.request.Request(PBF + ".md5", headers=UA), timeout=60) as r:
        md5 = r.read().decode().split()[0]
    h = hashlib.md5()
    with open(cil, "rb") as f:
        for kus in iter(lambda: f.read(1 << 20), b""):
            h.update(kus)
    if h.hexdigest() != md5:
        raise SystemExit("kontrolní součet staženého výřezu nesouhlasí")


def tag(other, klic):
    m = re.search(rf'"{re.escape(klic)}"=>"([^"]*)"', other or "")
    return m[1] if m else ""


def main():
    with tempfile.TemporaryDirectory(dir=MAPA.GIS) as tmp:
        pbf = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tmp) / "hungary-latest.osm.pbf"
        if not pbf.exists():
            print("stahuji", PBF)
            stahni(pbf)
        g = pyogrio.read_dataframe(pbf, layer="multipolygons", where="boundary = 'administrative' AND admin_level IN ('2', '8')",
                                   columns=["osm_id", "name", "admin_level", "other_tags"])
    g = gpd.GeoDataFrame(g, crs=4326)
    g["ksh"] = [tag(o, "ref:hu:ksh") or tag(o, "ksh:code") for o in g["other_tags"]]
    g["name_hu"] = [tag(o, "name:hu") or n for o, n in zip(g["other_tags"], g["name"])]
    g = g[(g["admin_level"] == "8") | (g["osm_id"] == "21335")]
    VEN.unlink(missing_ok=True)
    g[["osm_id", "name", "name_hu", "admin_level", "ksh", "geometry"]].to_file(VEN, driver="GPKG")
    print(f"→ {VEN.relative_to(katalog.ROOT)}: {len(g)} ploch")


if __name__ == "__main__":
    main()
