#!/usr/bin/env python3
"""Strojové čtení mapy J. Vařeky (Národopisné oblasti v Čechách, NÚLK) po katastrech (místní pomůcka k porovnání hranic).

Vybarvené plochy na mapě se od sebe oddělí jako souvislé skvrny a pojmenují se podle bodu, který v nich leží (SEMENA).
Katastr patří k oblasti, která pokrývá víc než polovinu jeho plochy; sloupec Vareka_jadro říká, že převažuje tmavší
jádro oblasti. Moravu a Slezsko čte mapy/morava/skripty/cti_mapy.py, jeho výsledek se sem připojí.
Výstup seznamy_obci/cteni_map_KU_vse.csv zůstává mimo git, stejně jako skeny map.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/cesko/skripty/cti_mapy.py   (předtím skripty/georeference_obrysem.py)
"""
from pathlib import Path
import json
import sys
import warnings
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi
import katalog
import uzemi

warnings.filterwarnings("ignore", message="Tag data larger")
MAPA = katalog.mapa_skriptu(__file__)
# bod uvnitř vybarvené oblasti (podíl šířky a výšky obrázku)
SEMENA = {"Chebsko": (.166, .309), "Plzeňsko": (.350, .575), "Chodsko": (.269, .582), "Podkrkonoší": (.738, .185),
          "Kozácko": (.590, .669), "Blata": (.594, .785), "Doudlebsko": (.519, .893), "České Horácko": (.725, .620)}


def main():
    g = json.loads((MAPA.GIS / "georeference_zdrojovych_map.json").read_text(encoding="utf-8"))["vareka"]
    a = np.asarray(Image.open(katalog.ROOT / g["soubor"]).convert("RGB")).astype(int)
    rozdil = a[..., 2] - a[..., 0]
    modra = ndi.binary_opening(ndi.binary_closing((rozdil > 28) & (a.min(axis=2) > 90), iterations=2), iterations=5)
    skvrny, _ = ndi.label(modra)
    plochy = np.zeros(modra.shape, np.uint8)
    for i, (jmeno, (x, y)) in enumerate(SEMENA.items(), 1):
        okno = skvrny[int(y * a.shape[0]) - 40:int(y * a.shape[0]) + 40, int(x * a.shape[1]) - 40:int(x * a.shape[1]) + 40]
        c = np.bincount(okno[okno > 0])
        if not len(c):
            raise SystemExit(f"{jmeno}: v okolí zadaného bodu není vybarvená plocha")
        if (plochy[skvrny == c.argmax()] > 0).any():
            raise SystemExit(f"{jmeno}: plocha už má jméno jiné oblasti")
        plochy[skvrny == c.argmax()] = i
    # díry po popiscích a šrafách patří k ploše, která je obklopuje
    nejbl = ndi.distance_transform_edt(plochy == 0, return_distances=False, return_indices=True)
    plochy = np.where(ndi.binary_fill_holes(plochy > 0), plochy[tuple(nejbl)], 0)

    ku = gpd.read_file(MAPA.REGIONY_GPKG, layer="KU_navrh")
    vys = ku[["KOD", "NAZEV", "OBEC", "OKRES", "zeme", "region"]].copy()
    cechy = ku["zeme"] == "Čechy"
    vrstvy = np.dstack([plochy, (rozdil > 70) & modra, plochy * 0])
    jmena, radky = ["mimo vybarvení", *SEMENA], []
    for px in uzemi.pixely(MAPA, "vareka", ku[cechy].geometry, .5, vrstvy):
        if not len(px):
            radky.append(("", np.nan, ""))
            continue
        p = np.bincount(px[:, 0], minlength=len(jmena)) / len(px)
        i = p.argmax()
        radky.append((jmena[i], round(p[i], 2), "ano" if i and px[:, 1].mean() > .5 else ""))
    sl = ["Vareka", "Vareka_podil", "Vareka_jadro"]
    vys[sl] = [["", np.nan, ""]] * len(vys)
    vys.loc[cechy, sl] = np.array(radky, dtype=object)
    morava = katalog.nacti("morava").SEZNAMY / "cteni_map_KU_vse.csv"
    if morava.exists():
        m = pd.read_csv(morava, dtype={"KOD": str}).drop(columns=["NAZEV", "OBEC", "OKRES", "zeme", "region"])
        vys = vys.merge(m, on="KOD", how="left")
    vys.to_csv(MAPA.SEZNAMY / "cteni_map_KU_vse.csv", index=False)
    s = vys.loc[cechy, "Vareka"].value_counts().to_frame("katastrů")
    s["km2"] = (ku[cechy].geometry.area.groupby(vys.loc[cechy, "Vareka"]).sum() / 1e6).round(0)
    print(s.to_string())
    for o in ("Domažlice", "Plzeň", "Cheb", "Soběslav", "Tábor", "Třeboň", "Trhové Sviny", "Jilemnice", "Humpolec", "Praha", "Staňkov", "Tlumačov"):
        print(" ", o, vys.loc[(vys["OBEC"] == o) & cechy, "Vareka"].value_counts().to_dict())


if __name__ == "__main__":
    main()
