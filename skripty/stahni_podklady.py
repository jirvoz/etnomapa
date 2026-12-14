#!/usr/bin/env python3
"""Stáhne podklady pro vykreslení map kromě RÚIAN (ZABAGED, OpenStreetMap přes Overpass, Copernicus DEM, ČSÚ).

- gis/zabaged_vodstvo/: vodní toky s názvem a vodní plochy nad 0,1 km² ze ZABAGED® (ČÚZK, CC BY 4.0),
  z mapové služby https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer
  (vrstvy 93 Vodní tok a 132 Vodní plocha), jen v okně mapy;
- gis/osm_hranice_statu/: hranice Slovensko–Rakousko z OpenStreetMap (ODbL) přes Overpass API.
  Hranice ČR se bere z RÚIAN, okolní státy vzniknou rozdělením zbytku okna touto hranicí
  (skripty/priprav_podklad.py).

- gis/osm_silnice_zeleznice/osm_silnice_zeleznice.json a gis/osm_sidla/osm_sidla_vrcholy.json: výsledky dotazů
  Overpass; dotaz se bere ze sledovaného souboru dotaz_overpass.txt ve stejné složce;
- gis/copernicus_dem_glo30/: 6 dlaždic Copernicus DEM GLO-30 z veřejného bucketu AWS (viz ZDROJ.txt);
- gis/csu_sldb2021_zsj/: počty obyvatel a obydlených bytů ze Sčítání lidu, domů a bytů 2021 za části obcí
  a základní sídelní jednotky (ČSÚ, otevřená data, CC BY 4.0) i se schématem (viz ZDROJ.txt).

Existující soubory se přeskočí (smažte je, chcete-li je stáhnout znovu).
Spuštění z kořene projektu:
    .venv/bin/python -I skripty/stahni_podklady.py [--suchy] [zabaged] [osm] [overpass] [dem] [csu]
(`--suchy` jen vypíše, co by se stáhlo a kam; bez názvu části se stáhne vše.) RÚIAN se stahuje ručně (README.md).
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
UA = {"User-Agent": "etnomapa-skripty/1.0", "Accept": "*/*"}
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
# výsledky dotazů Overpass: složka v gis/ a název výstupu (dotaz je v <složka>/dotaz_overpass.txt)
OVERPASS_DOTAZY = [
    ("osm_silnice_zeleznice", "osm_silnice_zeleznice.json"),
    ("osm_sidla", "osm_sidla_vrcholy.json"),
]
DEM_URL = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{n}_00_{e}_00_DEM/Copernicus_DSM_COG_10_{n}_00_{e}_00_DEM.tif"
DEM_DLAZDICE = [(n, e) for n in ("N48", "N49") for e in ("E016", "E017", "E018")]
# SLDB 2021, počet obyvatel a obydlených bytů za části obcí a ZSJ (soubor a jeho schéma), ze stránky
# https://csu.gov.cz/produkty/vysledky-scitani-2021-otevrena-data
CSU_DOCS = "https://csu.gov.cz/docs/107508/"
CSU_SOUBORY = [("91765d52-c844-dfb1-b086-91b8f1d6e758", "sldb2021_obyv_byt_cob_zsj.csv"),
               ("aa14ade0-37be-89f0-e838-6e849986eb67", "sldb2021_obyv_byt_cob_zsj-metadata.json")]
SUCHY = False  # --suchy: jen vypsat, nic nestahovat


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
    for idv, where, pole, nazev in [(93, "jmeno IS NOT NULL", "jmeno,idvt,utokj_id,chp,typtoku_p", "zabaged_vodni_tok.geojson"),
                                    (132, "Shape_Area > 100000", "jmeno,typ_vp_p,stojvoda", "zabaged_vodni_plocha.geojson")]:
        ven = d / nazev
        if ven.exists():
            print(f"  existuje, přeskakuji: {ven.relative_to(ROOT)}")
        elif SUCHY:
            print(f"  stáhl bych: {ZABAGED}/{idv}/query → {ven.relative_to(ROOT)}")
        else:
            d.mkdir(exist_ok=True)
            vrstva_zabaged(idv, where, pole, ven)


def osm():
    d = ROOT / "gis/osm_hranice_statu"
    ven = d / "osm_hranice_sk_at.json"
    if ven.exists():
        return print(f"  existuje, přeskakuji: {ven.relative_to(ROOT)}")
    if SUCHY:
        return print(f"  stáhl bych: POST {OVERPASS} (dotaz v kódu) → {ven.relative_to(ROOT)}")
    d.mkdir(exist_ok=True)
    (d / "dotaz_overpass.txt").write_text(DOTAZ_SK_AT, encoding="utf-8")
    raw = stahni(OVERPASS, urllib.parse.urlencode({"data": DOTAZ_SK_AT}).encode())
    ven.write_bytes(raw)
    js = json.loads(raw)
    rel = [e["tags"].get("name:cs", e["tags"].get("name")) for e in js["elements"] if e["type"] == "relation"]
    print(f"  relace: {rel}; cest: {sum(e['type'] == 'way' for e in js['elements'])}; "
          f"{ven.relative_to(ROOT)} ({len(raw) // 1024} kB)")


def overpass():
    for slozka, soubor in OVERPASS_DOTAZY:
        d = ROOT / "gis" / slozka
        ven, dotaz = d / soubor, d / "dotaz_overpass.txt"
        if ven.exists():
            print(f"  existuje, přeskakuji: {ven.relative_to(ROOT)}")
        elif SUCHY:
            print(f"  stáhl bych: POST {OVERPASS} (dotaz {dotaz.relative_to(ROOT)}) → {ven.relative_to(ROOT)}")
        else:
            raw = stahni(OVERPASS, urllib.parse.urlencode({"data": dotaz.read_text(encoding="utf-8")}).encode())
            json.loads(raw)  # kontrola, že je to JSON (ne chybová stránka)
            ven.write_bytes(raw)
            print(f"  → {ven.relative_to(ROOT)} ({len(raw) // 1024} kB)")


def dem():
    d = ROOT / "gis/copernicus_dem_glo30"
    for n, e in DEM_DLAZDICE:
        url = DEM_URL.format(n=n, e=e)
        ven = d / url.rsplit("/", 1)[1]
        if ven.exists():
            print(f"  existuje, přeskakuji: {ven.relative_to(ROOT)}")
        elif SUCHY:
            print(f"  stáhl bych: {url} → {ven.relative_to(ROOT)}")
        else:
            d.mkdir(exist_ok=True)
            raw = stahni(url)
            tmp = ven.with_suffix(".tmp")
            tmp.write_bytes(raw)
            tmp.rename(ven)
            print(f"  → {ven.relative_to(ROOT)} ({len(raw) // 1024 // 1024} MB)")


def csu():
    d = ROOT / "gis/csu_sldb2021_zsj"
    for uuid, nazev in CSU_SOUBORY:
        url, ven = f"{CSU_DOCS}{uuid}/{nazev}?version=1.0", d / nazev
        if ven.exists():
            print(f"  existuje, přeskakuji: {ven.relative_to(ROOT)}")
        elif SUCHY:
            print(f"  stáhl bych: {url} → {ven.relative_to(ROOT)}")
        else:
            d.mkdir(exist_ok=True)
            raw = stahni(url)
            if raw.lstrip(b"\xef\xbb\xbf").lstrip()[:1] not in (b'"', b"{"):
                raise SystemExit(f"nečekaný obsah (není CSV ani JSON): {url}")
            ven.write_bytes(raw)
            print(f"  → {ven.relative_to(ROOT)} ({len(raw) // 1024} kB)")


if __name__ == "__main__":
    arg = sys.argv[1:]
    SUCHY = "--suchy" in arg
    co = [a for a in arg if a != "--suchy"] or ["zabaged", "osm", "overpass", "dem", "csu"]
    if "zabaged" in co:
        zabaged()
    if "osm" in co:
        osm()
    if "overpass" in co:
        overpass()
    if "dem" in co:
        dem()
    if "csu" in co:
        csu()
