#!/usr/bin/env python3
"""Připraví podklad mapy Maďarska ve stejných vrstvách, jaké pro mapy v ČR píše skripty/priprav_podklad.py.

Vstup : gis/regiony_navrh.gpkg (navrh_regionu.py; obce z OpenStreetMap), gis/copernicus_dem_glo30/ a data z OSM ve složce
        mapy (skripty/stahni_podklady.py madarsko overpass dem)
Výstup: gis/podklad_mapy_TM.gpkg a gis/relief_TM.npz

Čím se liší od map v ČR: hranice obcí, vodstvo i počty obyvatel jsou z OpenStreetMap. Vrstva ku obsahuje obce (Maďarsko
katastry v našem smyslu nemá), vrstva okresy župy. Sloupec status má 3 u měst a 4 u měst s právy župy.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/madarsko/skripty/priprav_podklad.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import katalog
import priprav_podklad as P

MAPA = katalog.mapa_skriptu(__file__)


def main():
    MAPA.PODKLAD.unlink(missing_ok=True)

    def uloz(gdf, vrstva):
        gdf.to_file(MAPA.PODKLAD, layer=vrstva, driver="GPKG")
        print(f"  {vrstva}: {len(gdf)}")

    ku = gpd.read_file(MAPA.REGIONY_GPKG, layer="KU_navrh").to_crs(MAPA.TM)
    for c in ku.columns:
        if ku[c].dtype == object:
            ku[c] = ku[c].fillna("")
    ku["obyv"] = ku["obyv"].fillna(0).astype(int)
    okno = P.okno_mapy(MAPA)
    uloz(ku, "ku")
    uloz(gpd.read_file(MAPA.REGIONY_GPKG, layer="regiony_navrh").to_crs(MAPA.TM), "regiony")
    obrys = gpd.read_file(MAPA.REGIONY_GPKG, layer="obrys").to_crs(MAPA.TM)
    uloz(obrys, "obrys")
    obce = ku[["KOD", "NAZEV", "OKRES", "obyv", "status", "region", "podoblast", "geometry"]].rename(columns={"status": "STATUS_KOD"})
    uloz(obce, "obce")
    uloz(ku.dissolve("OKRES", as_index=False)[["OKRES", "geometry"]].rename(columns={"OKRES": "NAZEV"}).assign(KOD=lambda d: d["NAZEV"]),
         "okresy")
    st = P.staty(MAPA, okno.buffer(20000), obrys.geometry.union_all(), "HU", MAPA.NAZEV_DOMACI)
    uloz(st, "staty")
    P.vodstvo_osm(MAPA, okno, uloz, MAPA.JMENA_REK, jazyk="cs")
    P.silnice_zeleznice(MAPA, okno, uloz)
    P.sidla_vrcholy(MAPA, okno, ku, obce, st, uloz)
    sidla = gpd.read_file(MAPA.PODKLAD, layer="sidla")
    sidla["nazev"] = sidla["nazev"].replace(MAPA.JMENA_SIDEL)
    sidla.to_file(MAPA.PODKLAD, layer="sidla", driver="GPKG")
    P.relief(MAPA, okno)


if __name__ == "__main__":
    main()
