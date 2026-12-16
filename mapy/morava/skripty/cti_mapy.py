#!/usr/bin/env python3
"""Strojové čtení dvou přehledných map Moravy a Slezska po katastrech (místní pomůcka k porovnání hranic).

Malach–Válka 2015: která barva z legendy na ploše katastru převažuje; Jeřábkova mapa: jestli katastr leží ve vybarvené
národopisné oblasti. Mapy jsou 1 : 900 000 a menší, u katastrů na hranici barev proto rozhoduje sloupec *_podil.
Výstup seznamy_obci/cteni_map_KU_vse.csv zůstává mimo git, stejně jako skeny map.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/morava/skripty/cti_mapy.py   (předtím skripty/georeference_obrysem.py)
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import numpy as np
import pandas as pd
import katalog
import uzemi

MAPA = katalog.mapa_skriptu(__file__)
# barvy z legendy mapy Malach–Válka; Slovácko, Valašsko a Podýjí mají v sobě ještě vzory podoblastí, ty se nečtou
BARVY = {
    "Horácko": (211, 219, 141), "Podhorácko": (175, 222, 142), "Hřebečsko": (77, 189, 56), "Malá Haná": (165, 218, 92),
    "Posvitaví": (221, 181, 223), "Drahansko": (54, 173, 127), "Brněnsko": (250, 249, 176), "Podyjí": (45, 79, 34),
    "Slovácko": (230, 29, 37), "Horní Haná": (247, 151, 113), "Haná": (240, 68, 29), "Valašsko": (110, 35, 23),
    "Kelečsko, Pobečví a Záhoří": (108, 69, 26), "Lašsko": (162, 105, 30), "Těšínské Slezsko": (131, 78, 60),
    "Opavské Slezsko": (109, 99, 184), "Kravařsko": (124, 126, 127), "Hlučínsko": (200, 236, 216),
    "Šumpersko": (38, 40, 96), "Javornicko": (40, 75, 166), "Jesenicko": (34, 113, 74), "Krnovsko – Osoblažsko": (67, 36, 109),
}


def main():
    ku = gpd.read_file(MAPA.REGIONY_GPKG, layer="KU_navrh")
    ku = ku[ku["region"].fillna("") != ""].reset_index(drop=True)
    vys = ku[["KOD", "NAZEV", "OBEC", "OKRES", "zeme", "region"]].copy()

    jmena, R = list(BARVY), np.array(list(BARVY.values()), float)
    radky = []
    for px in uzemi.pixely(MAPA, "malach_valka", ku.geometry):
        d = np.sqrt(((px[:, None, :] - R[None]) ** 2).sum(axis=2))
        n = np.bincount(d.argmin(axis=1)[d.min(axis=1) < 22], minlength=len(R))      # bez popisků, řek a hranic
        if not n.sum():
            radky.append(("", np.nan, ""))
            continue
        p = n / n.sum()
        i, j = np.argsort(-p)[:2]
        radky.append((jmena[i], round(p[i], 2), jmena[j] if p[j] >= .15 else ""))
    vys[["MalachValka2015", "MalachValka2015_podil", "MalachValka2015_druhy"]] = radky

    radky = []
    for px in uzemi.pixely(MAPA, "jerabek", ku.geometry):
        px = px[px.sum(axis=1) > 330]                      # bez černých popisků a čar
        s = (px[:, 2] - px[:, 0] > 22).mean() if len(px) else np.nan
        radky.append(("v oblasti" if s > .5 else "mimo vybarvení", round(max(s, 1 - s), 2)) if len(px) else ("", np.nan))
    vys[["Jerabek", "Jerabek_podil"]] = radky

    vys.to_csv(MAPA.SEZNAMY / "cteni_map_KU_vse.csv", index=False)
    ku["cteni"] = vys["MalachValka2015"]
    s = vys["MalachValka2015"].value_counts().to_frame("katastrů")
    s["km2"] = (ku.geometry.area.groupby(ku["cteni"]).sum() / 1e6).round(0)
    print(s.to_string())
    print("nejistých (podíl pod 0,7):", (vys["MalachValka2015_podil"] < .7).sum())
    print(pd.crosstab(vys["region"], vys["MalachValka2015"] == "Slovácko").to_string())


if __name__ == "__main__":
    main()
