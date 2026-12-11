#!/usr/bin/env python3
"""Připraví společný podklad pro koncepty mapy v lokálním příčném Mercatoru.

Výstup: gis/podklad_mapy_TM.gpkg (vrstvy ku, obce, regiony, obrys, reky, nadrze,
        silnice, zeleznice, staty, sidla, vrcholy) a gis/relief_TM.npz (výšky + rozsah).

Spuštění z kořene projektu:  .venv/bin/python -I skripty/priprav_podklad.py
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString, Point, box
from shapely.ops import linemerge

ROOT = Path(__file__).resolve().parent.parent
TM = "+proj=tmerc +lat_0=48.95 +lon_0=17.45 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
OKRAJ = 32000  # m kolem Slovácka
OUT = ROOT / "gis/podklad_mapy_TM.gpkg"
RUIAN = ROOT / "gis/cuzk_ruian_cr_shp/rozbaleno/1"


def uloz(gdf, vrstva):
    gdf.to_file(OUT, layer=vrstva, driver="GPKG")
    print(f"  {vrstva}: {len(gdf)}")


def main():
    if OUT.exists():
        OUT.unlink()
    navrh = ROOT / "gis/slovacko_regiony_navrh.gpkg"
    ku = gpd.read_file(navrh, layer="KU_navrh").to_crs(TM)
    for c in ku.columns:
        if ku[c].dtype == object:
            ku[c] = ku[c].fillna("")
    reg = gpd.read_file(navrh, layer="regiony_navrh").to_crs(TM)
    obrys = gpd.read_file(navrh, layer="obrys_slovacka").to_crs(TM)
    b = obrys.total_bounds
    okno = box(b[0] - OKRAJ, b[1] - OKRAJ, b[2] + OKRAJ, b[3] + OKRAJ)
    okno_g = gpd.GeoSeries([okno], crs=TM)
    okno_5514 = okno_g.to_crs(5514).total_bounds
    okno_4326 = okno_g.to_crs(4326).total_bounds
    print("okno TM:", [round(v) for v in okno.bounds])

    uloz(ku, "ku")
    uloz(reg, "regiony")
    uloz(obrys, "obrys")

    # --- obce (celé ČR v okně) + status
    obce = gpd.read_file(RUIAN / "OBCE_P.shp", bbox=tuple(okno_5514),
                         columns=["KOD", "NAZEV", "STATUS_KOD", "OKRES_KOD"]).to_crs(TM)
    obce["KOD"] = obce["KOD"].astype(str)
    # region obce = region největší části jejích KÚ
    kk = ku[ku["region"] != ""].copy()
    kk["a"] = kk.area
    kat = gpd.read_file(RUIAN / "KATUZE_P.shp", bbox=tuple(okno_5514),
                        columns=["KOD", "OBEC_KOD"], ignore_geometry=True)
    kat["KOD"] = kat["KOD"].astype(str)
    kk = kk.merge(kat.rename(columns={"OBEC_KOD": "OBEC_KOD"}), on="KOD", how="left")
    kk["OBEC_KOD"] = kk["OBEC_KOD"].astype(str)
    hl = kk.sort_values("a", ascending=False).drop_duplicates("OBEC_KOD")[["OBEC_KOD", "region", "podoblast"]]
    obce = obce.merge(hl, left_on="KOD", right_on="OBEC_KOD", how="left").drop(columns="OBEC_KOD")
    obce["region"] = obce["region"].fillna("")
    obce["podoblast"] = obce["podoblast"].fillna("")
    uloz(obce, "obce")
    okresy = gpd.read_file(RUIAN / "OKRESY_P.shp", bbox=tuple(okno_5514)).to_crs(TM)
    uloz(okresy[["KOD", "NAZEV", "geometry"]], "okresy")

    # --- státy (GISCO) oříznuté oknem
    st = gpd.read_file(ROOT / "gis/gisco_eurostat_hranice/CNTR_RG_01M_2024_4326.geojson",
                       bbox=tuple(okno_4326)).to_crs(TM)
    st = st[["CNTR_ID", "NAME_ENGL", "geometry"]].copy()
    st["geometry"] = st.geometry.intersection(okno.buffer(20000))
    # přesnou českou hranici bereme z RÚIAN
    cz = gpd.read_file(RUIAN / "STATY_P.shp").to_crs(TM)
    czg = cz.geometry.union_all().intersection(okno.buffer(20000))
    st.loc[st["CNTR_ID"] == "CZ", "geometry"] = czg
    for i in st.index:
        if st.loc[i, "CNTR_ID"] != "CZ":
            st.loc[i, "geometry"] = st.loc[i, "geometry"].difference(czg)
    # případné škvíry mezi GISCO a RÚIAN přidělit sousedům není nutné – kreslí se pod ČR
    uloz(st, "staty")

    # --- vodstvo
    rp = ROOT / "gis/dibavod_vodstvo/dib_A02_Vodni_tok_JU/A02_Vodni_tok_JU.shp"
    r0 = gpd.read_file(rp, rows=1)
    okno_r = okno_g.to_crs(r0.crs).total_bounds
    reky = gpd.read_file(rp, bbox=tuple(okno_r), columns=["NAZ_TOK", "TOK_ID"]).to_crs(TM)
    reky = reky[reky.geometry.notna()].copy()
    reky["geometry"] = reky.geometry.intersection(okno)
    reky = reky[~reky.geometry.is_empty]
    reky["d"] = reky.length
    delky = reky.groupby("TOK_ID")["d"].sum()
    reky["delka_km"] = reky["TOK_ID"].map(delky) / 1000
    reky = reky[reky["delka_km"] >= 9]
    rd = reky.dissolve("TOK_ID", as_index=False, aggfunc={"NAZ_TOK": "first", "delka_km": "first"})
    rd["geometry"] = rd.geometry.apply(lambda g: linemerge(g) if g.geom_type == "MultiLineString" else g)
    hlavni = {"Morava": 5, "Dyje": 5, "Svratka": 4, "Olšava": 3, "Bečva": 4, "Jihlava": 4, "Dřevnice": 3,
              "Kyjovka": 3, "Velička": 3, "Vlára": 3, "Trkmanka": 3, "Litava": 3, "Haná": 3}
    rd["trida"] = rd.apply(lambda r: hlavni.get(r["NAZ_TOK"], 2 if r["delka_km"] > 18 else 1), axis=1)
    uloz(rd, "reky")
    npth = ROOT / "gis/dibavod_vodstvo/dib_A05_Vodni_nadrze/A05_Vodni_nadrze.shp"
    nad = gpd.read_file(npth, bbox=tuple(okno_g.to_crs(gpd.read_file(npth, rows=1).crs).total_bounds),
                        columns=["NAZ_NA", "PLOCHA_M2"]).to_crs(TM)
    nad = nad[nad.area > 120000]
    uloz(nad[["NAZ_NA", "geometry"]], "nadrze")

    # --- OSM silnice a železnice
    js = json.load(open(ROOT / "gis/osm_silnice_zeleznice/osm_silnice_zeleznice.json"))
    rows = []
    for e in js["elements"]:
        if e.get("type") != "way" or len(e.get("geometry", [])) < 2:
            continue
        t = e.get("tags", {})
        rows.append({"typ": t.get("highway") or "rail", "ref": t.get("ref", ""),
                     "geometry": LineString([(p["lon"], p["lat"]) for p in e["geometry"]])})
    osm = gpd.GeoDataFrame(rows, crs=4326).to_crs(TM)
    osm["geometry"] = osm.geometry.intersection(okno)
    osm = osm[~osm.geometry.is_empty]
    sil = osm[osm["typ"] != "rail"].dissolve("typ", as_index=False)
    sil["geometry"] = sil.geometry.apply(lambda g: linemerge(g) if g.geom_type == "MultiLineString" else g).simplify(15)
    uloz(sil[["typ", "geometry"]], "silnice")
    zel = osm[osm["typ"] == "rail"].dissolve("typ", as_index=False)
    zel["geometry"] = zel.geometry.apply(lambda g: linemerge(g) if g.geom_type == "MultiLineString" else g).simplify(15)
    uloz(zel[["typ", "geometry"]], "zeleznice")

    # --- sídla a vrcholy (OSM), jinak náhradou body obcí
    sp = ROOT / "gis/osm_sidla/osm_sidla_vrcholy.json"
    ok = False
    if sp.exists():
        try:
            js = json.load(open(sp))
            ok = True
        except Exception:
            ok = False
    if ok:
        s_rows, v_rows = [], []
        for e in js["elements"]:
            t = e.get("tags", {})
            g = Point(e["lon"], e["lat"])
            if "place" in t and t.get("name"):
                try:
                    pop = int(str(t.get("population", "0")).replace(" ", "").split(".")[0])
                except ValueError:
                    pop = 0
                s_rows.append({"nazev": t["name"], "place": t["place"], "obyv": pop, "geometry": g})
            elif t.get("natural") == "peak":
                try:
                    ele = float(str(t.get("ele", "0")).replace(",", ".").split()[0])
                except ValueError:
                    ele = 0
                v_rows.append({"nazev": t["name"], "vyska": ele, "geometry": g})
        sid = gpd.GeoDataFrame(s_rows, crs=4326).to_crs(TM)
        sid = sid[sid.within(okno)].copy()
        staty_j = gpd.sjoin(sid, st[["CNTR_ID", "geometry"]], how="left", predicate="within")
        sid["stat"] = staty_j["CNTR_ID"].reindex(sid.index).fillna("")
        # region podle KÚ
        j = gpd.sjoin(sid, ku[["region", "podoblast", "geometry"]], how="left", predicate="within")
        j = j[~j.index.duplicated()]
        sid["region"] = j["region"].reindex(sid.index).fillna("")
        j2 = gpd.sjoin(sid, obce[["KOD", "STATUS_KOD", "geometry"]], how="left", predicate="within")
        j2 = j2[~j2.index.duplicated()]
        sid["status"] = j2["STATUS_KOD"].reindex(sid.index).fillna("")
        uloz(sid, "sidla")
        vr = gpd.GeoDataFrame(v_rows, crs=4326).to_crs(TM)
        vr = vr[vr.within(okno)]
        uloz(vr, "vrcholy")
    else:
        print("  !! OSM sídla chybí – použiji body obcí (jen ČR)")
        sid = obce.copy()
        sid["geometry"] = sid.geometry.representative_point()
        sid = sid.rename(columns={"NAZEV": "nazev", "STATUS_KOD": "status"})
        sid["place"] = sid["status"].map({"3": "town", "4": "city"}).fillna("village")
        sid["obyv"] = 0
        sid["stat"] = "CZ"
        uloz(sid[["nazev", "place", "obyv", "stat", "region", "status", "geometry"]], "sidla")

    # --- reliéf
    import rasterio
    from rasterio.merge import merge
    from rasterio.warp import reproject, Resampling
    from rasterio.transform import from_origin
    tifs = sorted((ROOT / "gis/copernicus_dem_glo30").glob("*.tif"))
    srcs = [rasterio.open(t) for t in tifs]
    mos, tr = merge(srcs, bounds=tuple(okno_g.buffer(3000).to_crs(4326).total_bounds))
    krok = 40.0
    x0, y0, x1, y1 = okno.bounds
    w, h = int((x1 - x0) / krok), int((y1 - y0) / krok)
    dst = np.zeros((h, w), dtype="float32")
    reproject(mos[0], dst, src_transform=tr, src_crs=srcs[0].crs,
              dst_transform=from_origin(x0, y1, krok, krok), dst_crs=TM, resampling=Resampling.bilinear)
    np.savez_compressed(ROOT / "gis/relief_TM.npz", dem=dst, extent=np.array([x0, x1, y0, y1]), krok=krok)
    print("  reliéf:", dst.shape, "výšky", float(dst.min()), float(dst.max()))


if __name__ == "__main__":
    main()
