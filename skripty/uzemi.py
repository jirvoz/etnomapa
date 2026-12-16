"""Společné funkce pro skripty navrh_regionu.py větších map (Morava, Česko, Slovensko): historické země, tabulka
zařazení a zápis gis/regiony_navrh.gpkg. Slovácko má vlastní pravidla v mapy/slovacko/skripty/."""
import json

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union

from katalog import ROOT, RUIAN

NEZARAZENO = "nezařazeno"      # katastr leží v mapovaném území, ale region zatím nemá
ZEME = ROOT / "gis/osm_historicke_zeme/osm_historicke_zeme.json"
SLOUPCE = ["KOD", "NAZEV", "OBEC", "OKRES", "zeme", "region", "podoblast", "okrsek", "prechod", "sporne", "duvod", "geometry"]


def historicke_zeme():
    """Čechy, Morava a České Slezsko (hranice do roku 1928) z OpenStreetMap, v S-JTSK."""
    radky = []
    for r in json.loads(ZEME.read_text(encoding="utf-8"))["elements"]:
        cary = [LineString([(p["lon"], p["lat"]) for p in m["geometry"]])
                for m in r["members"] if m["type"] == "way" and m.get("role") != "inner"]
        radky.append({"zeme": r["tags"]["name"], "geometry": unary_union(list(polygonize(unary_union(cary))))})
    g = gpd.GeoDataFrame(radky, crs=4326).to_crs(5514).set_index("zeme")
    # moravské enklávy leží uvnitř obrysu Slezska
    g.loc["České Slezsko", "geometry"] = g.geometry["České Slezsko"].difference(g.geometry["Morava"])
    return g


def katastry_cr():
    """Katastry celé ČR z RÚIAN se jmény obcí, okresů a správních obvodů obcí s pověřeným úřadem (OBVOD) a se zemí,
    ve které leží větší část katastru (S-JTSK)."""
    ku = gpd.read_file(RUIAN / "KATUZE_P.shp", columns=["KOD", "NAZEV", "OBEC_KOD", "POU_KOD"])
    obce = gpd.read_file(RUIAN / "OBCE_P.shp", columns=["KOD", "NAZEV", "OKRES_KOD"], ignore_geometry=True).set_index("KOD")
    okresy = gpd.read_file(RUIAN / "OKRESY_P.shp", columns=["KOD", "NAZEV"], ignore_geometry=True).set_index("KOD")["NAZEV"]
    ku["OBEC"] = ku["OBEC_KOD"].map(obce["NAZEV"])
    ku["OKRES"] = ku["OBEC_KOD"].map(obce["OKRES_KOD"]).map(okresy).fillna("")      # Praha okres nemá
    obvody = gpd.read_file(RUIAN / "POU_P.shp", columns=["KOD", "NAZEV"], ignore_geometry=True).set_index("KOD")["NAZEV"]
    ku["OBVOD"] = ku["POU_KOD"].map(obvody).fillna("")
    ku["KOD"] = ku["KOD"].astype(int).astype(str)
    hrube = ku.geometry.simplify(20)
    zeme = historicke_zeme()
    podil = pd.DataFrame(0.0, index=ku.index, columns=zeme.index)
    for z, g in zeme.geometry.items():
        g = g.buffer(0)
        shapely.prepare(g)
        cele = shapely.contains_properly(g, hrube.values)
        castecne = shapely.intersects(g, hrube.values) & ~cele      # jen katastry na hranici se musí počítat přesně
        podil.loc[cele, z] = 1.0
        podil.loc[castecne, z] = hrube[castecne].intersection(g).area / hrube[castecne].area
    ku["zeme"] = podil.idxmax(axis=1)
    ku["zeme_podil"] = podil.max(axis=1).round(2)
    return ku.drop(columns=["OBEC_KOD", "POU_KOD"])


UROVNE = {"okres": "OKRES", "obvod": "OBVOD", "obec": "OBEC", "katastr": "NAZEV"}


def prirad_pravidla(ku, tabulka, kde, sloupec="region"):
    """Zařadí katastry z výběru `kde` podle tabulky pravidel (uroven;jmeno;okres;region;podoblast;prechod;opora). Platí
    nejpodrobnější řádek: katastr před obcí, obec před správním obvodem, obvod před okresem. `okres` rozliší stejná jména,
    u okresu a obvodu zůstává prázdný. Region se zapíše do sloupce `sloupec`."""
    t = pd.read_csv(tabulka, sep=";", dtype=str, comment="#").fillna("")
    if cizi := set(t["uroven"]) - set(UROVNE):
        raise SystemExit(f"{tabulka.name}: neznámá úroveň: {', '.join(sorted(cizi))}")
    if len(dva := t[t.duplicated(["uroven", "jmeno", "okres"])]):
        raise SystemExit(f"{tabulka.name}: dvojí pravidlo: {', '.join(dva['jmeno'][:10])}")
    chybi = []
    for uroven, c in UROVNE.items():
        for r in t[t["uroven"] == uroven].itertuples():
            v = kde & (ku[c] == r.jmeno) & ((ku["OKRES"] == r.okres) if r.okres else True)
            if not v.any():
                chybi.append(f"{uroven} {r.jmeno}")
            ku.loc[v, [sloupec, "podoblast", "prechod", "duvod"]] = [r.region, r.podoblast, r.prechod, r.opora]
    if chybi:
        raise SystemExit(f"{tabulka.name}: v území mapy není: {', '.join(chybi[:20])}")
    return ku


def ostruvky(ku, sloupec="region", mez_km2=40):
    """Vypíše oddělené části regionů menší než `mez_km2` (kontrola zařazení; enklávy mohou být i správně)."""
    d = ku[~ku[sloupec].isin(["", NEZARAZENO])]
    for r, g in d.groupby(sloupec):
        casti = list(getattr(g.geometry.buffer(15).union_all(), "geoms", []))
        for c in sorted(casti, key=lambda c: -c.area)[1:]:
            if c.area < mez_km2 * 1e6:
                obce = g["OBEC"][g.geometry.representative_point().within(c)].unique()
                print(f"  oddělená část: {r}, {c.area / 1e6:.0f} km²: {', '.join(obce[:6])}")


def prirad(ku, tabulka):
    """Doplní katastrům region podle tabulky zařazení (KOD;region;podoblast;okrsek;prechod;poznamka); další sloupce jsou
    jen pro čtenáře. Katastry, které v tabulce nejsou nebo nemají vyplněný region, se nemění."""
    if not tabulka.exists():
        return ku
    t = pd.read_csv(tabulka, sep=";", dtype=str, comment="#").fillna("")
    t = t[t["region"].str.strip() != ""]
    if len(cizi := set(t["KOD"]) - set(ku["KOD"])):
        raise SystemExit(f"{tabulka.name}: neznámé kódy katastrů: {', '.join(sorted(cizi)[:10])}")
    if t["KOD"].duplicated().any():
        raise SystemExit(f"{tabulka.name}: katastr je v tabulce dvakrát: {', '.join(t['KOD'][t['KOD'].duplicated()][:10])}")
    t = t.set_index("KOD")
    v = ku["KOD"].isin(t.index)
    for c in ("region", "podoblast", "okrsek", "prechod"):
        ku.loc[v, c] = ku.loc[v, "KOD"].map(t[c]).str.strip() if c in t else ""
    ku.loc[v, "duvod"] = "tabulka zařazení"
    return ku


def zapis(mapa, ku, dalsi=()):
    """Zapíše vrstvy KU_navrh, regiony_navrh a obrys (viz AGENTS.md, oddíl 4) a tabulku navrh_prirazeni_KU.csv. `dalsi` jsou
    sloupce s jiným členěním téhož území; každé dostane vlastní vrstvu regionů pojmenovanou po sloupci.
    Hranice zjednoduší o ZJEDNODUSENI metrů (mapa.py) tak, že sousední katastry na sebe dál přesně navazují."""
    for c in SLOUPCE[:-1]:
        ku[c] = ku[c].fillna("") if c in ku else ""
    ku = ku[SLOUPCE + [c for c in ku.columns if c not in SLOUPCE]].copy()
    ku["geometry"] = shapely.force_2d(ku.geometry.values)
    if mapa.ZJEDNODUSENI:
        ku["geometry"] = shapely.make_valid(shapely.coverage_simplify(np.asarray(ku.geometry.values), mapa.ZJEDNODUSENI))
    v = ku[ku["region"] != ""]

    def plochy(c):
        reg = v.dissolve(c, as_index=False)[[c, "geometry"]].rename(columns={c: "region"})
        reg["geometry"] = reg.geometry.buffer(15).buffer(-15)
        reg["plocha_km2"] = (reg.area / 1e6).round(0)
        reg["pocet_KU"] = reg["region"].map(v[c].value_counts())
        return reg

    reg = plochy("region")
    obrys = gpd.GeoDataFrame({"nazev": [mapa.NAZEV]}, geometry=[v.geometry.buffer(15).union_all().buffer(-15)], crs=ku.crs)
    ven = mapa.REGIONY_GPKG
    ven.parent.mkdir(exist_ok=True)
    ven.unlink(missing_ok=True)
    for g, vrstva in ((ku, "KU_navrh"), (reg, "regiony_navrh"), (obrys, "obrys"), *((plochy(c), c) for c in dalsi)):
        g.to_file(ven, layer=vrstva, driver="GPKG")
    v.drop(columns="geometry").sort_values(["region", "OKRES", "OBEC", "NAZEV"]).to_csv(
        mapa.SEZNAMY / "navrh_prirazeni_KU.csv", index=False)
    print(reg.drop(columns="geometry").to_string(index=False))
    print(f"katastrů: {len(v)} | plocha: {v.area.sum() / 1e6:.0f} km² | {ven.relative_to(ROOT)}")


def pixely(mapa, klic, geometrie, zmensi_px=1.5, arr=None):
    """Pro každou plochu (S-JTSK) pole barev N×3 ze zdrojové mapy `klic` podle gis/georeference_zdrojovych_map.json;
    místo barev může dodat vlastní obrázek `arr` stejných rozměrů."""
    from PIL import Image, ImageDraw
    Image.MAX_IMAGE_PIXELS = None
    g = json.loads((mapa.GIS / "georeference_zdrojovych_map.json").read_text(encoding="utf-8"))[klic]
    if arr is None:
        arr = np.asarray(Image.open(ROOT / g["soubor"]).convert("RGB")).astype(int)
    M = np.array(g["M"])
    for geom in geometrie:
        p = shapely.transform(geom, lambda c: np.c_[c, np.ones(len(c))] @ M)
        m = p.buffer(-zmensi_px)
        p = p if m.is_empty else m
        x0, y0 = np.floor(p.bounds[:2]).astype(int)
        x1, y1 = np.ceil(p.bounds[2:]).astype(int)
        if x0 < 0 or y0 < 0 or x1 >= arr.shape[1] or y1 >= arr.shape[0]:
            yield arr[:0, 0]
            continue
        maska = Image.new("1", (int(x1 - x0 + 1), int(y1 - y0 + 1)), 0)
        kresli = ImageDraw.Draw(maska)
        for cast in getattr(p, "geoms", [p]):
            kresli.polygon([(x - x0, y - y0) for x, y in cast.exterior.coords], fill=1)
            for dira in cast.interiors:
                kresli.polygon([(x - x0, y - y0) for x, y in dira.coords], fill=0)
        yield arr[y0:y1 + 1, x0:x1 + 1][np.asarray(maska, bool)]
