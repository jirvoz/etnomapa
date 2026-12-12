#!/usr/bin/env python3
"""Stáhne podklady, které nahradily DIBAVOD a Eurostat GISCO (12. 12. 2026).

- gis/zabaged_vodstvo/: vodní toky s názvem a vodní plochy nad 0,1 km² ze ZABAGED® (ČÚZK, CC BY 4.0),
  z mapové služby https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer
  (vrstvy 93 Vodní tok a 132 Vodní plocha), jen v okně mapy;
- gis/osm_hranice_statu/: hranice Slovensko–Rakousko z OpenStreetMap (ODbL) přes Overpass API.
  Hranice ČR se bere z RÚIAN, okolní státy vzniknou rozdělením zbytku okna touto hranicí
  (skripty/priprav_podklad.py).

Spuštění z kořene projektu:  .venv/bin/python -I skripty/stahni_podklady.py [zabaged] [osm]
"""
from pathlib import Path
import json
import sys
import time
import urllib.parse
import urllib.request

import geopandas as gpd
from shapely.geometry import box

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "etnomapa-data/1.0", "Accept": "*/*"}
TM = "+proj=tmerc +lat_0=48.95 +lon_0=17.45 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
ZABAGED = "https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer"
OVERPASS = "https://overpass-api.de/api/interpreter"
# Slovensko a Rakousko (hraniční relace admin_level=2)
DOTAZ_SK_AT = """[out:json][timeout:180];
relation(14296)->.sk;
relation(16239)->.at;
.sk out tags;
.at out tags;
way(r.sk)->.a;
way(r.at)->.b;
way.a.b;
out geom;
"""


def okno_5514():
    """Okno mapy (priprav_podklad.OKRAJ = 32 km) s rezervou 15 km, v S-JTSK."""
    o = gpd.read_file(ROOT / "gis/slovacko_regiony_navrh.gpkg", layer="obrys_slovacka").to_crs(TM)
    b, k = o.total_bounds, 32000 + 15000
    return gpd.GeoSeries([box(b[0] - k, b[1] - k, b[2] + k, b[3] + k)], crs=TM).to_crs(5514).total_bounds


def stahni(url, data=None):
    for pokus in range(4):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            print("  chyba:", e, "– opakuji")
            time.sleep(10 * (pokus + 1))
    raise SystemExit("stažení se nepovedlo: " + url)


def vrstva_zabaged(idv, where, pole, ven):
    b = okno_5514()
    zakl = {"where": where, "geometry": ",".join(str(round(v)) for v in b),
            "geometryType": "esriGeometryEnvelope", "inSR": "5514", "spatialRel": "esriSpatialRelIntersects",
            "outFields": pole, "outSR": "5514", "orderByFields": "OBJECTID", "f": "geojson"}
    prvky, off = [], 0
    while True:
        q = dict(zakl, resultOffset=off, resultRecordCount=2000)
        js = json.loads(stahni(f"{ZABAGED}/{idv}/query?" + urllib.parse.urlencode(q)))
        f = js.get("features", [])
        prvky += f
        print(f"  vrstva {idv}: {len(prvky)}")
        if len(f) < 2000 and not js.get("exceededTransferLimit"):
            break
        off += len(f)
    fc = {"type": "FeatureCollection", "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::5514"}},
          "features": prvky}
    ven.write_text(json.dumps(fc, ensure_ascii=False), encoding="utf-8")
    print(f"  → {ven.relative_to(ROOT)} ({ven.stat().st_size // 1024} kB)")


def zabaged():
    d = ROOT / "gis/zabaged_vodstvo"
    d.mkdir(exist_ok=True)
    vrstva_zabaged(93, "jmeno IS NOT NULL", "jmeno,idvt,utokj_id,chp,typtoku_p", d / "zabaged_vodni_tok.geojson")
    vrstva_zabaged(132, "Shape_Area > 100000", "jmeno,typ_vp_p,stojvoda", d / "zabaged_vodni_plocha.geojson")


def osm():
    d = ROOT / "gis/osm_hranice_statu"
    d.mkdir(exist_ok=True)
    (d / "dotaz_overpass.txt").write_text(DOTAZ_SK_AT, encoding="utf-8")
    raw = stahni(OVERPASS, urllib.parse.urlencode({"data": DOTAZ_SK_AT}).encode())
    ven = d / "osm_hranice_sk_at.json"
    ven.write_bytes(raw)
    js = json.loads(raw)
    rel = [e["tags"].get("name:cs", e["tags"].get("name")) for e in js["elements"] if e["type"] == "relation"]
    print(f"  relace: {rel}; cest: {sum(e['type'] == 'way' for e in js['elements'])}; "
          f"{ven.relative_to(ROOT)} ({len(raw) // 1024} kB)")


if __name__ == "__main__":
    co = sys.argv[1:] or ["zabaged", "osm"]
    if "zabaged" in co:
        zabaged()
    if "osm" in co:
        osm()
