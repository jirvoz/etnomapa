"""Spáruje názvy obcí ze zdrojových seznamů (seznamy_obci/zdrojove_seznamy_obci.csv)
s katastrálními územími RÚIAN a vytvoří (cesty jsou od složky mapy mapy/slovacko/):
  seznamy_obci/parovani_zdroju_na_KU.csv   – každý řádek pramene + nalezená KÚ
  seznamy_obci/matice_KU_x_zdroje.csv      – každé KÚ v zájmovém území × zdroje
  gis/KU_zdroje.gpkg                       – totéž jako vrstva pro QGIS (S-JTSK, EPSG:5514)
Spuštění: .venv/bin/python -I mapy/slovacko/skripty/sparuj_obce.py   (z kořene projektu)
"""
import re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import pandas as pd
import katalog
from katalog import RUIAN

MAPA = katalog.mapa_skriptu(__file__)
OKRESY = {3703: "Brno-venkov", 3704: "Břeclav", 3706: "Hodonín", 3705: "Zlín",
          3708: "Kroměříž", 3711: "Uherské Hradiště", 3712: "Vyškov"}

def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z ]", " ", s).split()

def base(name):
    # "Jarošov u Uherského Hradiště" -> "Jarošov";  "Velká nad Veličkou" zůstává i v plném tvaru
    return re.split(r"\s+(u|nad|pod|na|v|ve)\s+", name)[0]

ku = gpd.read_file(RUIAN / "KATUZE_P.shp")
ku = ku[ku.OKRES_KOD.astype(int).isin(OKRESY)].copy()
obce = gpd.read_file(RUIAN / "OBCE_P.shp", ignore_geometry=True)[["KOD", "NAZEV"]]
obce = obce.rename(columns={"KOD": "OBEC_KOD", "NAZEV": "OBEC"})
ku["OBEC_KOD"] = ku.OBEC_KOD.astype(int); obce["OBEC_KOD"] = obce.OBEC_KOD.astype(int)
ku = ku.merge(obce, on="OBEC_KOD", how="left")
ku["OKRES"] = ku.OKRES_KOD.astype(int).map(OKRESY)
ku["k_full"] = ku.NAZEV.map(lambda s: " ".join(norm(s)))
ku["k_base"] = ku.NAZEV.map(lambda s: " ".join(norm(base(s))))
ku["o_full"] = ku.OBEC.map(lambda s: " ".join(norm(s)))

CORE = {"Hodonín", "Břeclav", "Uherské Hradiště", "Zlín"}

def find(name):
    """Najde KÚ pro název z pramene. Pořadí strategií: přesný název KÚ, název obce,
    název KÚ bez přívlastku („u …", „nad …").  Stejnojmenná KÚ v jádrových okresech
    Slovácka (Hodonín, Břeclav, Uh. Hradiště, Zlín) mají přednost před okrajovými."""
    n = " ".join(norm(name)); b = " ".join(norm(base(name)))
    found = []
    for col, key, how in (("k_full", n, "KÚ přesně"), ("o_full", n, "obec přesně"),
                          ("k_base", n, "KÚ bez přívlastku"), ("k_base", b, "KÚ bez přívlastku (oba)")):
        m = ku[ku[col] == key]
        if col == "o_full" and len(m):   # obec -> jen KÚ se stejným jménem, jinak všechna KÚ obce
            same = m[m.k_base == b]
            m = same if len(same) else m
        if len(m):
            found.append((m, how))
    for m, how in found:                  # nejdřív kandidáti v jádru
        c = m[m.OKRES.isin(CORE)]
        if len(c):
            return c, how
    if found:
        return found[0]
    return ku.iloc[0:0], "NENALEZENO"

src = pd.read_csv(MAPA.SEZNAMY / "zdrojove_seznamy_obci.csv")
out = []
src = src.fillna("")
for r in src.itertuples():
    if r.KU_explicitne == "-":
        m, how = ku.iloc[0:0], "NEJASNÉ (ručně vyřazeno)"
    elif r.KU_explicitne:
        m, how = ku[ku.NAZEV.isin(r.KU_explicitne.split(";"))], "ručně určeno"
    else:
        m, how = find(r.nazev)
    out.append({**r._asdict(), "zpusob": how, "pocet_KU": len(m),
                "KU_kod": ";".join(m.KOD.astype(str)), "KU_nazev": ";".join(m.NAZEV),
                "obec": ";".join(m.OBEC), "okres": ";".join(m.OKRES)})
out = pd.DataFrame(out).drop(columns="Index")
out.to_csv(MAPA.SEZNAMY / "parovani_zdroju_na_KU.csv", index=False)

# matice KÚ × zdroj
ku["KOD"] = ku.KOD.astype(str)
cols = {}
for r in out.itertuples():
    if not r.KU_kod: continue
    col = r.zdroj
    for k in r.KU_kod.split(";"):
        cols.setdefault(col, {}).setdefault(k, set()).add(r.kategorie)
mat = ku[["KOD", "NAZEV", "OBEC", "OKRES"]].copy()
for col, d in cols.items():
    mat[col] = mat.KOD.map(lambda k: " | ".join(sorted(d.get(k, []))))
mat["pocet_zdroju"] = (mat[list(cols)] != "").sum(axis=1)
mat = mat.sort_values(["OKRES", "OBEC", "NAZEV"])
mat.to_csv(MAPA.SEZNAMY / "matice_KU_x_zdroje.csv", index=False)
g = ku[["KOD", "geometry"]].merge(mat, on="KOD")
g.to_file(MAPA.GIS / "KU_zdroje.gpkg", layer="KU_zdroje", driver="GPKG")
print(out.zpusob.value_counts().to_string())
print("\nNENALEZENO:", sorted(set(out[out.zpusob == "NENALEZENO"].nazev)))
amb = out[out.pocet_KU > 1][["nazev", "KU_nazev", "obec"]].drop_duplicates("nazev")
print("\nVÍCEZNAČNÉ:\n" + amb.to_string())
print("\nKÚ s alespoň 1 zdrojem:", (mat.pocet_zdroju > 0).sum(), "z", len(mat))
