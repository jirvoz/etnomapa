#!/usr/bin/env python3
"""Území Valašska po katastrech a jeho podoblasti.

Vstup : RÚIAN, zařazení seznamy_obci/zarazeni_KU.csv (KOD;…;region;podoblast;okrsek;prechod;poznamka)
        a mapa Moravy a Slezska (regiony_navrh.gpkg)
Výstup: gis/regiony_navrh.gpkg, seznamy_obci/navrh_prirazeni_KU.csv

Rozsah Valašska musí být stejný jako na mapě Moravy a Slezska; když se liší, skript skončí chybou.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/valassko/skripty/navrh_regionu.py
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
    ku = uzemi.prirad(ku, MAPA.SEZNAMY / "zarazeni_KU.csv")
    uvnitr = ku["region"] != ""
    if cizi := set(ku.loc[uvnitr, "region"]) ^ set(MAPA.REGIONY):
        raise SystemExit(f"podoblasti v tabulce a v mapa.py se liší: {', '.join(sorted(cizi))}")
    mo = gpd.read_file(katalog.nacti("morava").REGIONY_GPKG, layer="KU_navrh", ignore_geometry=True)
    if jinak := set(mo.loc[mo["region"] == "Valašsko", "KOD"]) ^ set(ku.loc[uvnitr, "KOD"]):
        raise SystemExit(f"rozsah se liší od Valašska na mapě Moravy a Slezska: {', '.join(sorted(jinak))}")
    uzemi.ostruvky(ku)
    okoli = ku.geometry.centroid.within(ku[uvnitr].geometry.simplify(200).union_all().buffer(MAPA.OKRAJ))
    uzemi.zapis(MAPA, ku[uvnitr | okoli].reset_index(drop=True))


if __name__ == "__main__":
    main()
