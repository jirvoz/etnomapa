#!/usr/bin/env python3
"""Katastry celé České republiky a jejich zařazení do regionů.

Vstup : RÚIAN, historické zemské hranice z OSM (gis/osm_historicke_zeme/), zařazení z mapy Moravy
        (mapy/morava/gis/regiony_navrh.gpkg), pravidla zařazení Čech po správních obvodech, obcích a katastrech
        seznamy_obci/pravidla_zarazeni.csv a výjimky pro jednotlivé katastry seznamy_obci/zarazeni_KU.csv (nepovinné;
        KOD;region;podoblast;okrsek;prechod;poznamka)
Výstup: gis/regiony_navrh.gpkg, seznamy_obci/navrh_prirazeni_KU.csv

Morava a Slezsko se přebírají z mapy Moravy, ať se hranice na mapách neliší; Horácko se tu jmenuje Moravské Horácko, aby
se odlišilo od Českého. Hřebečsko má na obou stranách zemské hranice stejný název. Katastry bez pravidla
zůstávají „nezařazeno“.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/cesko/skripty/navrh_regionu.py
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
    ku["region"] = uzemi.NEZARAZENO
    mor = gpd.read_file(katalog.nacti("morava").REGIONY_GPKG, layer="KU_navrh", ignore_geometry=True)
    mor = mor[mor["region"].fillna("") != ""].fillna("").set_index("KOD")
    v = ku["KOD"].isin(mor.index)
    for c in ("region", "podoblast", "okrsek", "prechod", "duvod"):
        ku.loc[v, c] = ku.loc[v, "KOD"].map(mor[c])
    ku["region"] = ku["region"].replace({"Horácko": "Moravské Horácko"})
    ku["prechod"] = ku["prechod"].replace({"Horácko": "Moravské Horácko"})
    ku = uzemi.prirad_pravidla(ku, MAPA.SEZNAMY / "pravidla_zarazeni.csv", ku["zeme"] == "Čechy")
    ku = uzemi.prirad(ku, MAPA.SEZNAMY / "zarazeni_KU.csv")
    uzemi.ostruvky(ku)
    uzemi.zapis(MAPA, ku)


if __name__ == "__main__":
    main()
