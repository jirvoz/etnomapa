#!/usr/bin/env python3
"""Území Moravy a Českého Slezska po katastrech a jejich zařazení do regionů.

Vstup : RÚIAN, historické zemské hranice z OSM (gis/osm_historicke_zeme/), mapa Slovácka (regiony_navrh.gpkg)
        pravidla zařazení po správních obvodech a obcích seznamy_obci/pravidla_zarazeni.csv
        a výjimky pro jednotlivé katastry seznamy_obci/zarazeni_KU.csv (nepovinné; KOD;region;podoblast;okrsek;prechod;poznamka)
Výstup: gis/regiony_navrh.gpkg, seznamy_obci/navrh_prirazeni_KU.csv

Katastry Slovácka se berou z mapy Slovácka (podregion je ve sloupci podoblast), ať se hranice na mapách neliší.
Katastr patří k zemi, ve které leží jeho větší část.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/morava/skripty/navrh_regionu.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import katalog
import uzemi

MAPA = katalog.mapa_skriptu(__file__)


def main():
    ku = uzemi.katastry_cr()
    ku["region"] = ""
    ku.loc[ku["zeme"] != "Čechy", "region"] = uzemi.NEZARAZENO
    ku = uzemi.prirad_pravidla(ku, MAPA.SEZNAMY / "pravidla_zarazeni.csv", ku["zeme"] != "Čechy")
    ku = uzemi.prirad(ku, MAPA.SEZNAMY / "zarazeni_KU.csv")
    sl = gpd.read_file(katalog.nacti("slovacko").REGIONY_GPKG, layer="KU_navrh", ignore_geometry=True)
    sl = sl[sl["region"].fillna("") != ""].set_index("KOD")
    v = ku["KOD"].isin(sl.index)
    ku.loc[v, "podoblast"] = ku.loc[v, "KOD"].map(sl["region"])
    ku.loc[v, ["region", "prechod", "duvod"]] = ["Slovácko", "", "mapa Slovácka"]
    uzemi.ostruvky(ku)
    # z Čech jen pás kolem zemské hranice, ať katastry na okraji mapy navazují
    uvnitr = ku["region"] != ""
    okoli = ku.geometry.centroid.within(ku[uvnitr].geometry.simplify(200).union_all().buffer(MAPA.OKRAJ))
    uzemi.zapis(MAPA, ku[uvnitr | okoli].reset_index(drop=True))


if __name__ == "__main__":
    main()
