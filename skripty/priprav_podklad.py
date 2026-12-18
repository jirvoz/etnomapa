#!/usr/bin/env python3
"""Připraví podklad pro vykreslení jedné mapy v jejím místním příčném Mercatoru.

Platí pro mapy na území ČR (katastry a obce z RÚIAN, vodstvo ze ZABAGED®). Co se u map liší (střed zobrazení, výřez,
sousední státy, řeky, rozlišení), je v mapy/<mapa>/mapa.py; ostatní cesty jsou od složky mapy.

Vstup : gis/regiony_navrh.gpkg (zařazení katastrů: vrstvy KU_navrh, regiony_navrh, obrys) a stažená data
        (stahni_podklady.py; RÚIAN ručně podle README.md)
Výstup: gis/podklad_mapy_TM.gpkg (vrstvy ku, obce, regiony, obrys, reky, nadrze,
        silnice, zeleznice, staty, sidla, vrcholy) a gis/relief_TM.npz (výšky + rozsah).
        Vrstva ku má navíc sloupec obyv: počet obyvatel katastru podle sčítání 2021 (ČSÚ).

Spuštění z kořene projektu:  .venv/bin/python -I skripty/priprav_podklad.py slovacko
"""
from pathlib import Path
import itertools
import json
import math
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import geopandas as gpd
from shapely.geometry import LineString, Point, box
from shapely.ops import linemerge, nearest_points, polygonize, unary_union
import katalog
from katalog import ROOT, RUIAN, SLDB


def okno_mapy(mapa, navic=0):
    """Výřez mapy v jejím TM: obrys mapovaného území s okrajem OKRAJ (a `navic`) metrů na každou stranu."""
    b = gpd.read_file(mapa.REGIONY_GPKG, layer="obrys").to_crs(mapa.TM).total_bounds
    k = mapa.OKRAJ + navic
    return box(b[0] - k, b[1] - k, b[2] + k, b[3] + k)


def rozsah_dem(mapa):
    """Zeměpisný rozsah výřezu mapy s rezervou 3 km. Rohy nestačí: u široké mapy sahá střed severního okraje dál na
    sever. Rozsah podle rohů se proto rozšíří, a to o celé pixely výškového modelu (1″), aby mřížka zůstala na místě."""
    okno = gpd.GeoSeries([okno_mapy(mapa)], crs=mapa.TM).buffer(3000)
    x0, y0, x1, y1 = okno.to_crs(4326).total_bounds
    a0, b0, a1, b1 = okno.segmentize(10000).to_crs(4326).total_bounds
    return (x0 - math.ceil(max(0, x0 - a0) * 3600) / 3600, y0 - math.ceil(max(0, y0 - b0) * 3600) / 3600,
            x1 + math.ceil(max(0, a1 - x1) * 3600) / 3600, y1 + math.ceil(max(0, b1 - y1) * 3600) / 3600)


def dlazdice_dem(mapa):
    """Dlaždice Copernicus DEM (1° × 1°), které výřez mapy s rezervou 3 km potřebuje: [("N48", "E016"), …]."""
    x0, y0, x1, y1 = rozsah_dem(mapa)
    return [(f"N{n:02d}", f"E{e:03d}") for n in range(math.floor(y0), math.floor(y1) + 1)
            for e in range(math.floor(x0), math.floor(x1) + 1)]


def soubor_dem(n, e):
    return katalog.DEM / f"Copernicus_DSM_COG_10_{n}_00_{e}_00_DEM.tif"


def spoj(g):
    """Spojí navazující části čáry."""
    return linemerge(g) if g.geom_type == "MultiLineString" else g


def staty(mapa, ram, domaci=None, kod_domaci="CZ", nazev_domaci="Česko"):
    """Státy v rámu: domácí stát přesně (ČR z RÚIAN, jinak plocha `domaci` v TM); zbytek rámu rozdělí hranice mezi
    sousedními státy z OSM. Ta, která začíná na trojmezí s domácím státem, se do něj o 2 km prodlouží, aby přetnula jeho
    hranici i při drobném nesouladu trojmezí. Který díl je který stát, se pozná podle bodů v SOUSEDI."""
    TM = mapa.TM
    if domaci is None:
        domaci = gpd.read_file(RUIAN / "STATY_P.shp").to_crs(TM).geometry.union_all()
    cz = domaci.intersection(ram)
    zbytek = ram.difference(cz)
    cary = []
    if len(mapa.SOUSEDI) > 1:
        js = json.load(open(mapa.GIS / "osm_hranice_statu/osm_hranice_statu.json"))
        cesty = [LineString([(p["lon"], p["lat"]) for p in e["geometry"]]) for e in js["elements"] if e["type"] == "way"]
        hr = gpd.GeoSeries([linemerge(cesty)], crs=4326).to_crs(TM).iloc[0]
        for h in getattr(hr, "geoms", [hr]):
            if not h.intersects(ram):      # dotaz sahá dál než mapa
                continue
            k = list(h.coords)
            if Point(k[-1]).distance(cz) < Point(k[0]).distance(cz):
                k = k[::-1]
            if Point(k[0]).distance(cz) > 2000:      # hranice mezi sousedy dál od domácího státu (za trojmezím)
                cary.append(h)
                continue
            (x0, y0), (x1, y1) = k[0], k[1]
            d = np.hypot(x1 - x0, y1 - y0)
            cary.append(LineString([(x0 - (x1 - x0) / d * 2000, y0 - (y1 - y0) / d * 2000)] + k))
            if not cary[-1].intersects(cz):      # prodloužení hranici minulo: nejkratší spojka k ní, o kus přetažená
                q = nearest_points(cz, Point(x0, y0))[0]
                cary.append(LineString([(x0, y0), (2 * q.x - x0, 2 * q.y - y0)]))
    plochy = [g for g in polygonize(unary_union([zbytek.boundary, *cary])) if zbytek.contains(g.representative_point())]
    hlavni = {kod: next(g for g in plochy if g.contains(Point(mapa.lon_lat(*bod)))) for kod, (_, bod) in mapa.SOUSEDI.items()}
    for a, b in itertools.combinations(hlavni, 2):
        if hlavni[a].equals(hlavni[b]):
            raise SystemExit(f"hranice mezi státy {a} a {b} rám nerozdělila: čára z OSM je přetržená nebo nedosahuje k okraji rámu "
                             "(výřez v osm_hranice_statu/dotaz_overpass.txt musí mapu přesahovat aspoň o 1°)")
    casti = {kod: [] for kod in mapa.SOUSEDI}
    for g in plochy:
        kod = min(hlavni, key=lambda c: hlavni[c].distance(g) if not hlavni[c].equals(g) else -1)
        casti[kod].append(g)
    nazvy = {kod_domaci: nazev_domaci, **{kod: nazev for kod, (nazev, _) in mapa.SOUSEDI.items()}}
    radky = [(kod_domaci, cz)] + [(kod, unary_union(gg)) for kod, gg in casti.items()]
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


def silnice_zeleznice(mapa, okno, uloz):
    """Vrstvy silnice a zeleznice z OSM."""
    js = json.load(open(mapa.GIS / "osm_silnice_zeleznice/osm_silnice_zeleznice.json"))
    rows = []
    for e in js["elements"]:
        if e.get("type") != "way" or len(e.get("geometry", [])) < 2:
            continue
        t = e.get("tags", {})
        rows.append({"typ": t.get("highway") or "rail", "ref": t.get("ref", ""),
                     "geometry": LineString([(p["lon"], p["lat"]) for p in e["geometry"]])})
    osm = gpd.GeoDataFrame(rows, crs=4326).to_crs(mapa.TM)
    osm["geometry"] = osm.geometry.intersection(okno)
    osm = osm[~osm.geometry.is_empty]
    sil = osm[osm["typ"] != "rail"].dissolve("typ", as_index=False)
    sil["geometry"] = sil.geometry.apply(spoj).simplify(15)
    uloz(sil[["typ", "geometry"]], "silnice")
    zel = osm[osm["typ"] == "rail"].dissolve("typ", as_index=False)
    zel["geometry"] = zel.geometry.apply(spoj).simplify(15)
    uloz(zel[["typ", "geometry"]], "zeleznice")


def vodstvo_osm(mapa, okno, uloz, jmena_rek=None, jazyk="sk"):
    """Vrstvy reky a nadrze z OSM (osm_vodstvo/) pro mapy mimo ČR, kde není ZABAGED®. Jméno se bere v jazyce `jazyk`
    (name:<jazyk>, jinak name); `jmena_rek` je převádí na jména do mapy (jiné nebo dvojjazyčné jméno za hranicí)."""
    jmena_rek = jmena_rek or {}
    js = json.loads((mapa.GIS / "osm_vodstvo/osm_vodstvo.json").read_text(encoding="utf-8"))
    toky, plochy = [], []
    for e in js["elements"]:
        t = e.get("tags", {})
        nazev = t.get(f"name:{jazyk}") or t.get("name", "")
        nazev = jmena_rek.get(nazev, nazev)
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
    r = gpd.GeoDataFrame(toky, crs=4326).to_crs(mapa.TM)
    r["geometry"] = r.geometry.intersection(okno)
    r = r[~r.geometry.is_empty].dissolve("nazev", as_index=False)
    # dvě různé řeky stejného jména se rozdělí podle souvislých částí (mezera v toku do 3 km nevadí)
    casti = []
    for n, g in zip(r["nazev"], r.geometry):
        usek = list(getattr(spoj(g), "geoms", [spoj(g)]))
        for skupina in getattr(unary_union([u.buffer(1500) for u in usek]), "geoms", [unary_union([u.buffer(1500) for u in usek])]):
            casti.append({"nazev": n, "geometry": spoj(unary_union([u for u in usek if u.intersects(skupina)]))})
    r = gpd.GeoDataFrame(casti, crs=mapa.TM)
    r["delka_km"] = r.length / 1000
    r = r[r["delka_km"] >= mapa.REKY_MIN_KM].reset_index(drop=True)
    r["idvt"] = [f"osm{i}" for i in r.index]
    r["nazev_cely"] = r["nazev"]
    r["trida"] = [mapa.REKY_TRIDY.get(n, 2 if d > 2 * mapa.REKY_MIN_KM else 1) for n, d in zip(r["nazev"], r["delka_km"])]
    uloz(r[["idvt", "nazev", "nazev_cely", "delka_km", "trida", "geometry"]], "reky")
    n = gpd.GeoDataFrame(plochy, crs=4326).to_crs(mapa.TM)
    uloz(n[(n.area > mapa.NADRZE_MIN_M2) & n.intersects(okno)], "nadrze")


def sidla_vrcholy(mapa, okno, ku, obce, st, uloz):
    """Vrstvy sidla a vrcholy z OSM; když data chybí, sídla nahradí body obcí."""
    TM = mapa.TM
    sp = mapa.GIS / "osm_sidla/osm_sidla_vrcholy.json"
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


def relief(mapa, okno):
    """Výšky z Copernicus DEM ve výřezu mapy."""
    import rasterio
    from rasterio.merge import merge
    from rasterio.warp import reproject, Resampling
    from rasterio.transform import from_origin
    srcs = [rasterio.open(soubor_dem(*d)) for d in dlazdice_dem(mapa)]
    mos, tr = merge(srcs, bounds=rozsah_dem(mapa))
    krok = mapa.RELIEF_KROK
    x0, y0, x1, y1 = okno.bounds
    w, h = int((x1 - x0) / krok), int((y1 - y0) / krok)
    dst = np.zeros((h, w), dtype="float32")
    reproject(mos[0], dst, src_transform=tr, src_crs=srcs[0].crs,
              dst_transform=from_origin(x0, y1, krok, krok), dst_crs=mapa.TM, resampling=Resampling.bilinear)
    np.savez_compressed(mapa.RELIEF, dem=dst, extent=np.array([x0, x1, y0, y1]), krok=krok)
    print("  reliéf:", dst.shape, "výšky", float(dst.min()), float(dst.max()))


def zkontroluj_vstupy(mapa):
    if not mapa.REGIONY_GPKG.exists():
        raise SystemExit(f"chybí zařazení katastrů: {mapa.REGIONY_GPKG.relative_to(ROOT)} – vytvoří ho skript mapy (navrh_regionu.py)")
    if not (RUIAN / "STATY_P.shp").exists() or not (RUIAN / "ZSJ_P.shp").exists():
        raise SystemExit(f"chybí RÚIAN (SHP): {RUIAN.relative_to(ROOT)}/ – stáhněte ručně podle README.md, oddíl 3")
    vstupy = [mapa.GIS / "zabaged_vodstvo/zabaged_vodni_tok.geojson", mapa.GIS / "zabaged_vodstvo/zabaged_vodni_plocha.geojson",
              mapa.GIS / "osm_silnice_zeleznice/osm_silnice_zeleznice.json", SLDB, *(soubor_dem(*d) for d in dlazdice_dem(mapa))]
    if len(mapa.SOUSEDI) > 1:
        vstupy.append(mapa.GIS / "osm_hranice_statu/osm_hranice_statu.json")
    chybi = [str(v.relative_to(ROOT)) for v in vstupy if not v.exists()]
    if chybi:
        raise SystemExit("chybí podklady:\n  " + "\n  ".join(chybi) +
                         f"\nStáhněte je: .venv/bin/python -I skripty/stahni_podklady.py {mapa.KOD}")
    if not (mapa.GIS / "osm_sidla/osm_sidla_vrcholy.json").exists():
        print("! chybí osm_sidla/osm_sidla_vrcholy.json (stahni_podklady.py) – sídla se vezmou z bodů obcí, vrcholy budou chybět")


def main():
    mapa = katalog.mapa_z_prikazu()
    zkontroluj_vstupy(mapa)
    TM, GIS, navrh = mapa.TM, mapa.GIS, mapa.REGIONY_GPKG
    mapa.PODKLAD.unlink(missing_ok=True)

    def uloz(gdf, vrstva):
        gdf.to_file(mapa.PODKLAD, layer=vrstva, driver="GPKG")
        print(f"  {vrstva}: {len(gdf)}")

    ku = gpd.read_file(navrh, layer="KU_navrh").to_crs(TM)
    for c in ku.columns:
        if ku[c].dtype == object:
            ku[c] = ku[c].fillna("")
    reg = gpd.read_file(navrh, layer="regiony_navrh").to_crs(TM)
    obrys = gpd.read_file(navrh, layer="obrys").to_crs(TM)
    okno = okno_mapy(mapa)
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

    # --- státy: ČR z RÚIAN, zbytek okna rozdělený hranicemi sousedů z OSM (osm_hranice_statu/)
    st = staty(mapa, okno.buffer(20000))
    uloz(st, "staty")

    # --- vodstvo ze ZABAGED® (ČÚZK, CC BY 4.0; zabaged_vodstvo/, stahuje stahni_podklady.py)
    reky = gpd.read_file(GIS / "zabaged_vodstvo/zabaged_vodni_tok.geojson").to_crs(TM)
    reky = reky[reky.geometry.notna()].rename(columns={"jmeno": "nazev"})
    reky["idvt"] = reky["idvt"].fillna("")
    reky.loc[reky["idvt"] == "", "idvt"] = "n:" + reky["nazev"]
    reky["geometry"] = reky.geometry.intersection(okno)
    reky = reky[~reky.geometry.is_empty].copy()
    reky["d"] = reky.length
    delky = reky.groupby("idvt")["d"].sum()
    reky["delka_km"] = reky["idvt"].map(delky) / 1000
    reky = reky[reky["delka_km"] >= mapa.REKY_MIN_KM]
    rd = reky.dissolve("idvt", as_index=False, aggfunc={"nazev": "first", "delka_km": "first"})
    # ZABAGED uvádí i druhé jméno v závorce, např. „Kyjovka (Stupava)“; na mapě stačí první
    rd["nazev_cely"] = rd["nazev"]
    rd["nazev"] = rd["nazev"].str.split(" (", regex=False).str[0]
    rd["geometry"] = rd.geometry.apply(spoj)
    rd["trida"] = rd.apply(lambda r: mapa.REKY_TRIDY.get(r["nazev"], 2 if r["delka_km"] > 18 else 1), axis=1)
    uloz(rd[["idvt", "nazev", "nazev_cely", "delka_km", "trida", "geometry"]], "reky")
    nad = gpd.read_file(GIS / "zabaged_vodstvo/zabaged_vodni_plocha.geojson").to_crs(TM)
    nad = nad.rename(columns={"jmeno": "nazev"})
    # „ostatní vodní plocha“ bez názvu jsou většinou koryta řek (dlouhé úzké plochy) – ty vynechat
    kompakt = 4 * np.pi * nad.area / nad.length ** 2
    nad = nad[(nad.area > mapa.NADRZE_MIN_M2) & ~((nad["typ_vp_p"] == "ostatní vodní plocha") & (kompakt < 0.03))]
    nad = nad[nad.intersects(okno)]
    uloz(nad[["nazev", "typ_vp_p", "geometry"]], "nadrze")

    silnice_zeleznice(mapa, okno, uloz)
    sidla_vrcholy(mapa, okno, ku, obce, st, uloz)
    relief(mapa, okno)


if __name__ == "__main__":
    main()
