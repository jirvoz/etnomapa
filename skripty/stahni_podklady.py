#!/usr/bin/env python3
"""Stáhne podklady pro vykreslení jedné mapy kromě RÚIAN (ZABAGED, OpenStreetMap přes Overpass, Copernicus DEM, ČSÚ).

Do složky mapy mapy/<mapa>/gis/ (jen ve výřezu mapy):
- zabaged_vodstvo/: vodní toky s názvem a vodní plochy nad 0,1 km² ze ZABAGED® (ČÚZK, CC BY 4.0),
  z mapové služby https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer
  (vrstvy 93 Vodní tok a 132 Vodní plocha);
- osm_hranice_statu/, osm_silnice_zeleznice/, osm_sidla/: výsledky dotazů na OpenStreetMap (ODbL) přes Overpass API;
  dotaz se bere ze sledovaného souboru dotaz_overpass.txt ve stejné složce. Hranice ČR se bere z RÚIAN, z OSM jen
  hranice mezi sousedními státy (priprav_podklad.py).

Do společné složky gis/ (použijí je všechny mapy):
- copernicus_dem_glo30/: dlaždice Copernicus DEM GLO-30, které mapa potřebuje, z veřejného bucketu AWS (viz ZDROJ.txt);
- csu_sldb2021_zsj/: počty obyvatel a obydlených bytů ze Sčítání lidu, domů a bytů 2021 za části obcí
  a základní sídelní jednotky (ČSÚ, otevřená data, CC BY 4.0) i se schématem (viz ZDROJ.txt).

Existující soubory se přeskočí (smažte je, chcete-li je stáhnout znovu).
Spuštění z kořene projektu:
    .venv/bin/python -I skripty/stahni_podklady.py slovacko [--suchy] [zabaged] [overpass] [dem] [csu]
(`--suchy` jen vypíše, co by se stáhlo a kam; bez názvu části se stáhne vše.) RÚIAN se stahuje ručně (README.md).
"""
from pathlib import Path
import json
import sys
import time
import urllib.parse
import urllib.request
sys.path.insert(0, str(Path(__file__).resolve().parent))
import geopandas as gpd
import katalog
from katalog import ROOT, SLDB
from priprav_podklad import dlazdice_dem, okno_mapy, soubor_dem

UA = {"User-Agent": "etnomapa-skripty/1.0", "Accept": "*/*"}
ZABAGED = "https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer"
OVERPASS = "https://overpass-api.de/api/interpreter"
# výsledky dotazů Overpass: složka v gis/ mapy a název výstupu (dotaz je v <složka>/dotaz_overpass.txt)
OVERPASS_DOTAZY = [
    ("osm_hranice_statu", "osm_hranice_statu.json"),
    ("osm_silnice_zeleznice", "osm_silnice_zeleznice.json"),
    ("osm_sidla", "osm_sidla_vrcholy.json"),
    ("osm_vodstvo", "osm_vodstvo.json"),      # jen mapy mimo ČR, kde není ZABAGED
]
DEM_URL = "https://copernicus-dem-30m.s3.amazonaws.com/{s}/{s}.tif"
# SLDB 2021, počet obyvatel a obydlených bytů za části obcí a ZSJ (soubor a jeho schéma), ze stránky
# https://csu.gov.cz/produkty/vysledky-scitani-2021-otevrena-data
CSU_DOCS = "https://csu.gov.cz/docs/107508/"
CSU_SOUBORY = [("91765d52-c844-dfb1-b086-91b8f1d6e758", "sldb2021_obyv_byt_cob_zsj.csv"),
               ("aa14ade0-37be-89f0-e838-6e849986eb67", "sldb2021_obyv_byt_cob_zsj-metadata.json")]
SUCHY = False  # --suchy: jen vypsat, nic nestahovat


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


def vrstva_zabaged(mapa, idv, where, pole, ven):
    # výřez mapy s rezervou 15 km, v S-JTSK
    b = gpd.GeoSeries([okno_mapy(mapa, 15000)], crs=mapa.TM).to_crs(5514).total_bounds
    zakl = {"where": where, "geometry": ",".join(str(round(v)) for v in b),
            "geometryType": "esriGeometryEnvelope", "inSR": "5514", "spatialRel": "esriSpatialRelIntersects",
            "outFields": pole, "outSR": "5514", "orderByFields": "OBJECTID", "f": "geojson"}
    if zj := getattr(mapa, "VODSTVO_ZJEDNODUSENI", 0):      # velké mapy: hrubší čáry, jinak má celá ČR stovky MB
        zakl |= {"maxAllowableOffset": zj, "geometryPrecision": 0}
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


def zabaged(mapa):
    d = mapa.GIS / "zabaged_vodstvo"
    for idv, where, pole, nazev in [(93, "jmeno IS NOT NULL", "jmeno,idvt,utokj_id,chp,typtoku_p", "zabaged_vodni_tok.geojson"),
                                    (132, "Shape_Area > 100000", "jmeno,typ_vp_p,stojvoda", "zabaged_vodni_plocha.geojson")]:
        ven = d / nazev
        if ven.exists():
            print(f"  existuje, přeskakuji: {ven.relative_to(ROOT)}")
        elif SUCHY:
            print(f"  stáhl bych: {ZABAGED}/{idv}/query → {ven.relative_to(ROOT)}")
        else:
            d.mkdir(parents=True, exist_ok=True)
            vrstva_zabaged(mapa, idv, where, pole, ven)


def overpass(mapa):
    for slozka, soubor in OVERPASS_DOTAZY:
        if slozka == "osm_hranice_statu" and len(mapa.SOUSEDI) < 2:
            continue      # jediný sousední stát: není co dělit
        d = mapa.GIS / slozka
        ven, dotaz = d / soubor, d / "dotaz_overpass.txt"
        if ven.exists():
            print(f"  existuje, přeskakuji: {ven.relative_to(ROOT)}")
        elif not dotaz.exists():
            if slozka == "osm_vodstvo":
                continue
            print(f"  ! chybí dotaz {dotaz.relative_to(ROOT)} – přeskakuji")
        elif SUCHY:
            print(f"  stáhl bych: POST {OVERPASS} (dotaz {dotaz.relative_to(ROOT)}) → {ven.relative_to(ROOT)}")
        else:
            raw = stahni(OVERPASS, urllib.parse.urlencode({"data": dotaz.read_text(encoding="utf-8")}).encode())
            json.loads(raw)  # kontrola, že je to JSON (ne chybová stránka)
            ven.write_bytes(raw)
            print(f"  → {ven.relative_to(ROOT)} ({len(raw) // 1024} kB)")


def dem(mapa):
    for n, e in dlazdice_dem(mapa):
        ven = soubor_dem(n, e)
        url = DEM_URL.format(s=ven.stem)
        if ven.exists():
            print(f"  existuje, přeskakuji: {ven.relative_to(ROOT)}")
        elif SUCHY:
            print(f"  stáhl bych: {url} → {ven.relative_to(ROOT)}")
        else:
            ven.parent.mkdir(exist_ok=True)
            raw = stahni(url)
            tmp = ven.with_suffix(".tmp")
            tmp.write_bytes(raw)
            tmp.rename(ven)
            print(f"  → {ven.relative_to(ROOT)} ({len(raw) // 1024 // 1024} MB)")


def csu(_mapa):
    d = SLDB.parent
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


CASTI = {"zabaged": zabaged, "overpass": overpass, "dem": dem, "csu": csu}

if __name__ == "__main__":
    mapa = katalog.mapa_z_prikazu()
    arg = sys.argv[1:]
    SUCHY = "--suchy" in arg
    co = [a for a in arg if a != "--suchy"] or list(CASTI)
    if nezname := [a for a in co if a not in CASTI]:
        raise SystemExit(f"neznámá část: {', '.join(nezname)} (jsou: {', '.join(CASTI)})")
    for a in co:
        CASTI[a](mapa)
