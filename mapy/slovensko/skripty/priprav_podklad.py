#!/usr/bin/env python3
"""Připraví podklad mapy Slovenska ve stejných vrstvách, jaké pro mapy v ČR píše skripty/priprav_podklad.py.

Vstup : gis/regiony_navrh.gpkg (navrh_regionu.py), společná data gis/ugkk_usj_sk/ (hranice, ÚGKK SR),
        gis/ugkk_geonazvy_sk/ (počty obyvatel obcí, ÚGKK SR), gis/copernicus_dem_glo30/ a data z OSM ve složce mapy
        (skripty/stahni_podklady.py slovensko overpass dem)
Výstup: gis/podklad_mapy_TM.gpkg a gis/relief_TM.npz

Čím se liší od map v ČR: vodstvo je z OSM (osm_vodstvo/), obyvatelé jsou známí jen za obce, a tak má sloupec obyv
vrstva obce a u katastrů je počet rozdělený podle plochy; sloupec status má 3 u měst a 4 u krajských měst.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/slovensko/skripty/priprav_podklad.py
"""
from pathlib import Path
import csv
import io
import json
import sys
import warnings
import zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import shapely
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union
import katalog
import priprav_podklad as P

warnings.filterwarnings("ignore", message="Non-conformant content")
MAPA = katalog.mapa_skriptu(__file__)
TM = MAPA.TM
HRANICE = f"/vsizip/{katalog.ROOT}/gis/ugkk_usj_sk/ah_gpkg_0.zip/USJ_hranice_0.gpkg"
GEONAZVY = katalog.ROOT / "gis/ugkk_geonazvy_sk/gn_csv.zip"
ROK_OBYV = "OBYV_2022"
# řeky, které mají v OSM za hranicí jiné nebo dvojjazyčné jméno
JMENA_REK = {"Ipoly / Ipeľ": "Ipeľ", "Hernád": "Hornád", "Hernád/Hornád": "Hornád", "Sajó": "Slaná", "Duna": "Dunaj", "Donau": "Dunaj",
             "Dunaj / Duna": "Dunaj", "Латориця": "Latorica", "Thaya / Dyje": "Dyje", "Biela voda/Białka": "Biela voda",
             "Olše / Olza": "Olše", "San - Сян": "San", "Radějovka / Radejovka": "Radejovka"}
KRAJSKA = {"Bratislava", "Trnava", "Trenčín", "Nitra", "Žilina", "Banská Bystrica", "Prešov", "Košice"}


def tabulka(jmeno):
    with zipfile.ZipFile(GEONAZVY) as z:
        return list(csv.DictReader(io.StringIO(z.read(jmeno).decode("cp1250")), delimiter=";"))


def vodstvo(okno, uloz):
    js = json.loads((MAPA.GIS / "osm_vodstvo/osm_vodstvo.json").read_text(encoding="utf-8"))
    toky, plochy = [], []
    for e in js["elements"]:
        t = e.get("tags", {})
        nazev = t.get("name:sk") or t.get("name", "")
        nazev = JMENA_REK.get(nazev, nazev)
        if "waterway" in t:
            toky.append({"nazev": nazev, "geometry": LineString([(p["lon"], p["lat"]) for p in e["geometry"]])})
            continue
        cary = {"outer": [], "inner": []}
        for c in ([e] if e["type"] == "way" else e["members"]):
            if len(c.get("geometry") or []) > 1:
                cary["inner" if c.get("role") == "inner" else "outer"].append(LineString([(p["lon"], p["lat"]) for p in c["geometry"]]))
        g = unary_union(list(polygonize(unary_union(cary["outer"])))) if cary["outer"] else None
        if g is None or g.is_empty:
            continue
        if cary["inner"]:
            g = g.difference(unary_union(list(polygonize(unary_union(cary["inner"])))))
        plochy.append({"nazev": nazev, "typ_vp_p": t.get("water", ""), "geometry": g})
    r = gpd.GeoDataFrame(toky, crs=4326).to_crs(TM)
    r["geometry"] = r.geometry.intersection(okno)
    r = r[~r.geometry.is_empty].dissolve("nazev", as_index=False)
    # dvě různé řeky stejného jména se rozdělí podle souvislých částí (mezera v toku do 3 km nevadí)
    casti = []
    for n, g in zip(r["nazev"], r.geometry):
        usek = list(getattr(P.spoj(g), "geoms", [P.spoj(g)]))
        for skupina in getattr(unary_union([u.buffer(1500) for u in usek]), "geoms", [unary_union([u.buffer(1500) for u in usek])]):
            casti.append({"nazev": n, "geometry": P.spoj(unary_union([u for u in usek if u.intersects(skupina)]))})
    r = gpd.GeoDataFrame(casti, crs=TM)
    r["delka_km"] = r.length / 1000
    r = r[r["delka_km"] >= MAPA.REKY_MIN_KM].reset_index(drop=True)
    r["idvt"] = [f"osm{i}" for i in r.index]
    r["nazev_cely"] = r["nazev"]
    r["trida"] = [MAPA.REKY_TRIDY.get(n, 2 if d > 2 * MAPA.REKY_MIN_KM else 1) for n, d in zip(r["nazev"], r["delka_km"])]
    uloz(r[["idvt", "nazev", "nazev_cely", "delka_km", "trida", "geometry"]], "reky")
    n = gpd.GeoDataFrame(plochy, crs=4326).to_crs(TM)
    uloz(n[(n.area > MAPA.NADRZE_MIN_M2) & n.intersects(okno)], "nadrze")


def main():
    MAPA.PODKLAD.unlink(missing_ok=True)

    def uloz(gdf, vrstva):
        gdf.to_file(MAPA.PODKLAD, layer=vrstva, driver="GPKG")
        print(f"  {vrstva}: {len(gdf)}")

    ku = gpd.read_file(MAPA.REGIONY_GPKG, layer="KU_navrh").fillna({"region": "", "podoblast": "", "okrsek": "", "prechod": ""}).to_crs(TM)
    okno = P.okno_mapy(MAPA)
    obce = gpd.read_file(HRANICE, layer="obec_0", columns=["IDN4", "NM4", "NM3"]).to_crs(TM)
    obce = obce.rename(columns={"IDN4": "KOD", "NM4": "NAZEV", "NM3": "OKRES"})
    obce["geometry"] = shapely.force_2d(obce.geometry.values)
    obyv = {r["IDN4"]: int(r[ROK_OBYV] or 0) for r in tabulka("GNO_obyv.csv")}
    mesta = {r["IDN4"] for r in tabulka("GNO.csv") if "mesto" in r["KATEGORIA"]}
    obce["KOD"] = obce["KOD"].astype(int).astype(str)
    obce["obyv"] = obce["KOD"].map(obyv).fillna(0).astype(int)
    obce["STATUS_KOD"] = ["4" if n.split("-")[0] in KRAJSKA else "3" if k in mesta else "2" for k, n in zip(obce["KOD"], obce["NAZEV"])]
    if len(bez := obce[obce["obyv"] == 0]):
        print(f"  obce bez počtu obyvatel: {len(bez)} ({', '.join(bez['NAZEV'].head(8))})")
    region = ku.assign(a=ku.area).sort_values("a", ascending=False).drop_duplicates(["OBEC", "OKRES"]).set_index(["OBEC", "OKRES"])
    for c in ("region", "podoblast"):
        obce[c] = [region[c].get((n, o), "") for n, o in zip(obce["NAZEV"], obce["OKRES"])]
    plocha = ku.area.groupby([ku["OBEC"], ku["OKRES"]]).transform("sum")
    pocet = obce.set_index(["NAZEV", "OKRES"])["obyv"]
    ku["obyv"] = [round(pocet.get((n, o), 0) * a / p) for n, o, a, p in zip(ku["OBEC"], ku["OKRES"], ku.area, plocha)]
    uloz(ku, "ku")
    uloz(gpd.read_file(MAPA.REGIONY_GPKG, layer="regiony_navrh").to_crs(TM), "regiony")
    obrys = gpd.read_file(MAPA.REGIONY_GPKG, layer="obrys").to_crs(TM)
    uloz(obrys, "obrys")
    uloz(obce, "obce")
    okresy = gpd.read_file(HRANICE, layer="okres_0", columns=["IDN3", "NM3"]).to_crs(TM).rename(columns={"IDN3": "KOD", "NM3": "NAZEV"})
    uloz(okresy, "okresy")
    st = P.staty(MAPA, okno.buffer(20000), obrys.geometry.union_all(), "SK", "Slovensko")
    uloz(st, "staty")
    vodstvo(okno, uloz)
    P.silnice_zeleznice(MAPA, okno, uloz)
    P.sidla_vrcholy(MAPA, okno, ku, obce, st, uloz)
    P.relief(MAPA, okno)


if __name__ == "__main__":
    main()
