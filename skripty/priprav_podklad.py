#!/usr/bin/env python3
"""Připraví společný podklad pro koncepty mapy v lokálním příčném Mercatoru.

Výstup: gis/podklad_mapy_TM.gpkg (vrstvy ku, obce, regiony, obrys, reky, nadrze,
        silnice, zeleznice, staty, sidla, vrcholy) a gis/relief_TM.npz (výšky + rozsah).
        Vrstva ku má navíc sloupec obyv: počet obyvatel katastru podle sčítání 2021 (ČSÚ).

Spuštění z kořene projektu:  .venv/bin/python -I skripty/priprav_podklad.py
"""
from pathlib import Path
import json
import numpy as np
import geopandas as gpd
from shapely.geometry import LineString, Point, box
from shapely.ops import linemerge, polygonize, unary_union

ROOT = Path(__file__).resolve().parent.parent
TM = "+proj=tmerc +lat_0=48.95 +lon_0=17.45 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
OKRAJ = 32000  # m kolem Slovácka
OUT = ROOT / "gis/podklad_mapy_TM.gpkg"
RUIAN = ROOT / "gis/cuzk_ruian_cr_shp/rozbaleno/1"
SLDB = ROOT / "gis/csu_sldb2021_zsj/sldb2021_obyv_byt_cob_zsj.csv"


def uloz(gdf, vrstva):
    gdf.to_file(OUT, layer=vrstva, driver="GPKG")
    print(f"  {vrstva}: {len(gdf)}")


def staty(ram):
    """Státy v rámu: ČR přesně z RÚIAN; zbytek rámu rozdělí hranice SK–AT z OSM (prodloužená o 2 km do ČR,
    aby přetnula českou hranici i při drobném nesouladu trojmezí). Strana se pozná podle kontrolních bodů."""
    cz = gpd.read_file(RUIAN / "STATY_P.shp").to_crs(TM).geometry.union_all().intersection(ram)
    zbytek = ram.difference(cz)
    js = json.load(open(ROOT / "gis/osm_hranice_statu/osm_hranice_sk_at.json"))
    cary = [LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in js["elements"] if e["type"] == "way"]
    hr = gpd.GeoSeries([linemerge(cary)], crs=4326).to_crs(TM).iloc[0]
    if hr.geom_type != "LineString":
        raise SystemExit(f"hranice SK–AT z OSM se nespojila do jedné linie ({hr.geom_type})")
    k = list(hr.coords)
    if Point(k[-1]).distance(cz) < Point(k[0]).distance(cz):
        k = k[::-1]
    (x0, y0), (x1, y1) = k[0], k[1]
    d = np.hypot(x1 - x0, y1 - y0)
    k = [(x0 - (x1 - x0) / d * 2000, y0 - (y1 - y0) / d * 2000)] + k
    plochy = [g for g in polygonize(unary_union([zbytek.boundary, LineString(k)]))
              if zbytek.contains(g.representative_point())]
    kontrola = {"SK": Point(17.37, 48.68), "AT": Point(16.70, 48.45)}  # Senica, Weinviertel (WGS84)
    kontrola = {kod: gpd.GeoSeries([p], crs=4326).to_crs(TM).iloc[0] for kod, p in kontrola.items()}
    hlavni = {kod: next(g for g in plochy if g.contains(p)) for kod, p in kontrola.items()}
    casti = {"SK": [], "AT": []}
    for g in plochy:
        kod = min(hlavni, key=lambda c: hlavni[c].distance(g) if not hlavni[c].equals(g) else -1)
        casti[kod].append(g)
    nazvy = {"CZ": "Česko", "SK": "Slovensko", "AT": "Rakousko"}
    radky = [("CZ", cz)] + [(kod, unary_union(gg)) for kod, gg in casti.items()]
    return gpd.GeoDataFrame([{"kod": kod, "nazev": nazvy[kod], "geometry": g} for kod, g in radky], crs=TM)


def obyvatele_ku():
    """Počet obyvatel katastrálních území (kód KÚ jako text → počet) podle sčítání 2021: součet obyvatel
    s obvyklým pobytem v základních sídelních jednotkách, které RÚIAN přiřazuje ke katastru (ZSJ_P.KATUZE_KOD).
    Jde o odvozený údaj; ČSÚ katastry samostatně neuvádí."""
    import pandas as pd
    d = pd.read_csv(SLDB, dtype=str, usecols=["hodnota", "ukaz_kod", "uzemi_kod", "uzemi_typ"])
    d = d[(d["ukaz_kod"] == "3162") & (d["uzemi_typ"] == "základní sídelní jednotka")]
    zsj = gpd.read_file(RUIAN / "ZSJ_P.shp", columns=["KOD", "KATUZE_KOD"], ignore_geometry=True).dropna()
    zsj = zsj.set_index(zsj["KOD"].astype(int))["KATUZE_KOD"].astype(int).astype(str)
    d["ku"] = d["uzemi_kod"].astype(int).map(zsj)
    bez = d[d["ku"].isna()]
    if len(bez):
        print(f"  ZSJ ze sčítání bez katastru v RÚIAN: {len(bez)} ({bez['hodnota'].astype(int).sum()} obyvatel)")
    return d.dropna(subset=["ku"]).groupby("ku")["hodnota"].apply(lambda h: h.astype(int).sum()).to_dict()


VSTUPY_ZE_STAHNI = [
    "gis/zabaged_vodstvo/zabaged_vodni_tok.geojson",
    "gis/zabaged_vodstvo/zabaged_vodni_plocha.geojson",
    "gis/osm_hranice_statu/osm_hranice_sk_at.json",
    "gis/osm_silnice_zeleznice/osm_silnice_zeleznice.json",
    "gis/csu_sldb2021_zsj/sldb2021_obyv_byt_cob_zsj.csv",
]


def zkontroluj_vstupy():
    chybi = [v for v in VSTUPY_ZE_STAHNI if not (ROOT / v).exists()]
    if not list((ROOT / "gis/copernicus_dem_glo30").glob("*.tif")):
        chybi.append("gis/copernicus_dem_glo30/*.tif")
    if chybi:
        raise SystemExit("chybí podklady:\n  " + "\n  ".join(chybi) +
                         "\nStáhněte je: .venv/bin/python -I skripty/stahni_podklady.py")
    if not (RUIAN / "STATY_P.shp").exists() or not (RUIAN / "ZSJ_P.shp").exists():
        raise SystemExit(f"chybí RÚIAN (SHP): {RUIAN.relative_to(ROOT)}/ – stáhněte ručně podle README.md, oddíl 2")
    if not (ROOT / "gis/osm_sidla/osm_sidla_vrcholy.json").exists():
        print("! chybí gis/osm_sidla/osm_sidla_vrcholy.json (stahni_podklady.py) – sídla se vezmou z bodů obcí, vrcholy budou chybět")


def main():
    zkontroluj_vstupy()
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

    ku["obyv"] = ku["KOD"].astype(str).map(obyvatele_ku()).fillna(0).astype(int)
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

    # --- státy: ČR z RÚIAN, zbytek okna rozdělený hranicí Slovensko–Rakousko z OSM
    #     (gis/osm_hranice_statu/, stahuje skripty/stahni_podklady.py); dřív Eurostat GISCO, ten nedovoluje komerční užití
    st = staty(okno.buffer(20000))
    uloz(st, "staty")

    # --- vodstvo ze ZABAGED® (ČÚZK, CC BY 4.0; gis/zabaged_vodstvo/, stahuje skripty/stahni_podklady.py)
    reky = gpd.read_file(ROOT / "gis/zabaged_vodstvo/zabaged_vodni_tok.geojson").to_crs(TM)
    reky = reky[reky.geometry.notna()].rename(columns={"jmeno": "nazev"})
    reky["idvt"] = reky["idvt"].fillna("")
    reky.loc[reky["idvt"] == "", "idvt"] = "n:" + reky["nazev"]
    reky["geometry"] = reky.geometry.intersection(okno)
    reky = reky[~reky.geometry.is_empty].copy()
    reky["d"] = reky.length
    delky = reky.groupby("idvt")["d"].sum()
    reky["delka_km"] = reky["idvt"].map(delky) / 1000
    reky = reky[reky["delka_km"] >= 9]
    rd = reky.dissolve("idvt", as_index=False, aggfunc={"nazev": "first", "delka_km": "first"})
    # ZABAGED uvádí i druhé jméno v závorce, např. „Kyjovka (Stupava)“; na mapě stačí první
    rd["nazev_cely"] = rd["nazev"]
    rd["nazev"] = rd["nazev"].str.split(" (", regex=False).str[0]
    rd["geometry"] = rd.geometry.apply(lambda g: linemerge(g) if g.geom_type == "MultiLineString" else g)
    hlavni = {"Morava": 5, "Dyje": 5, "Svratka": 4, "Olšava": 3, "Bečva": 4, "Jihlava": 4, "Dřevnice": 3,
              "Kyjovka": 3, "Velička": 3, "Vlára": 3, "Trkmanka": 3, "Litava": 3, "Haná": 3}
    rd["trida"] = rd.apply(lambda r: hlavni.get(r["nazev"], 2 if r["delka_km"] > 18 else 1), axis=1)
    uloz(rd[["idvt", "nazev", "nazev_cely", "delka_km", "trida", "geometry"]], "reky")
    nad = gpd.read_file(ROOT / "gis/zabaged_vodstvo/zabaged_vodni_plocha.geojson").to_crs(TM)
    nad = nad.rename(columns={"jmeno": "nazev"})
    # „ostatní vodní plocha“ bez názvu jsou většinou koryta řek (dlouhé úzké plochy) – ty vynechat
    kompakt = 4 * np.pi * nad.area / nad.length ** 2
    nad = nad[(nad.area > 120000) & ~((nad["typ_vp_p"] == "ostatní vodní plocha") & (kompakt < 0.03))]
    nad = nad[nad.intersects(okno)]
    uloz(nad[["nazev", "typ_vp_p", "geometry"]], "nadrze")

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
        staty_j = gpd.sjoin(sid, st[["kod", "geometry"]], how="left", predicate="within")
        staty_j = staty_j[~staty_j.index.duplicated()]
        sid["stat"] = staty_j["kod"].reindex(sid.index).fillna("")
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
