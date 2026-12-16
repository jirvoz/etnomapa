#!/usr/bin/env python3
"""Strojové čtení čtyř georeferencovaných zdrojových map po katastrech.

Pro každé KÚ v okně spočítá, jakou barvou (vzorem) je na které mapě vybarveno, a zapíše
seznamy_obci/cteni_map_KU_vse.csv (plné čtení, jen místně, mimo git; potřebuje skeny map, které v gitu nejsou;
zúženou cteni_map_KU.csv pro git zapisuje sporne_prehled.py). Je to pomůcka: mapy jsou generalizované a překryv má přesnost
150-400 m, takže u katastrů na hranici barev rozhoduje sloupec *_podil (podíl převažující třídy).

Spuštění z kořene projektu:  .venv/bin/python -I mapy/slovacko/skripty/cti_mapy.py [--ladeni]
"""
import json
import pathlib
import sys
import warnings

import geopandas as gpd
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from shapely.ops import transform

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "skripty"))
import katalog
from katalog import ROOT

warnings.filterwarnings("ignore")
Image.MAX_IMAGE_PIXELS = None
MAPA = katalog.mapa_skriptu(__file__)
GEO = json.loads((MAPA.GIS / "georeference_zdrojovych_map.json").read_text())
LADENI = "--ladeni" in sys.argv

ku = gpd.read_file(MAPA.PODKLAD, layer="ku")
ku["region"] = ku["region"].fillna("")


def tm2px(M):
    M = np.asarray(M)
    return lambda x, y, z=None: (M[0, 0] * np.asarray(x) + M[1, 0] * np.asarray(y) + M[2, 0],
                                 M[0, 1] * np.asarray(x) + M[1, 1] * np.asarray(y) + M[2, 1])


def pixely(klic, zmensi_px=1.5):
    """Vrací generátor (index KÚ, pole pixelů N×3) pro mapu klic."""
    g = GEO[klic]
    im = Image.open(ROOT / g["soubor"]).convert("RGB")
    arr = np.asarray(im)
    f = tm2px(g["M"])
    for i, geom in zip(ku.index, ku.geometry):
        p = transform(f, geom).buffer(-zmensi_px)
        if p.is_empty:
            p = transform(f, geom)
        x0, y0, x1, y1 = [int(v) for v in (np.floor(p.bounds[0]), np.floor(p.bounds[1]), np.ceil(p.bounds[2]), np.ceil(p.bounds[3]))]
        if x0 < 0 or y0 < 0 or x1 >= im.width or y1 >= im.height:
            yield i, None
            continue
        m = Image.new("1", (x1 - x0 + 1, y1 - y0 + 1), 0)
        d = ImageDraw.Draw(m)
        for part in getattr(p, "geoms", [p]):
            d.polygon([(x - x0, y - y0) for x, y in part.exterior.coords], fill=1)
            for h in part.interiors:
                d.polygon([(x - x0, y - y0) for x, y in h.coords], fill=0)
        mm = np.asarray(m, bool)
        px = arr[y0:y1 + 1, x0:x1 + 1][mm]
        yield i, (px.astype(int) if len(px) >= 6 else None)


def ref_barvy(klic, refs, stat=np.median):
    """Referenční barvy tříd z katastrů, které leží celé v jedné barvě."""
    px = dict(pixely(klic))
    out = {}
    for trida, obce in refs.items():
        vz = []
        for o in obce:
            for i in ku.index[(ku["OBEC"] == o[0]) & (ku["OKRES"] == o[1])] if isinstance(o, tuple) else ku.index[ku["OBEC"] == o]:
                if px.get(i) is not None:
                    vz.append(px[i])
        if not vz:
            print("  ! chybí vzorek pro", trida)
            continue
        out[trida] = stat(np.vstack(vz), axis=0)
    return out, px


def nejblizsi(px, ref, limit):
    T = list(ref)
    R = np.array([ref[t] for t in T], float)
    d = np.sqrt(((px[:, None, :] - R[None, :, :]) ** 2).sum(axis=2))
    j = d.argmin(axis=1)
    ok = d.min(axis=1) <= limit
    return T, j, ok


vys = pd.DataFrame({"KOD": ku["KOD"], "NAZEV": ku["NAZEV"], "OBEC": ku["OBEC"], "OKRES": ku["OKRES"], "navrh": ku["region"]})

# ---------- Plocek 2002: plné barvy, většinové hlasování pixelů ----------
REF_PL = {
    "Horňácko": [("Javorník", "Hodonín"), "Nová Lhota"], "Moravské Kopanice": ["Vyškovec", "Vápenice"],
    "Hanácké Slovácko": ["Boleradice", "Morkůvky"], "Kyjovsko": ["Skoronice", "Vlkoš"],
    "Strážnicko": ["Radějov", "Sudoměřice"], "Uherskobrodsko": ["Nivnice", "Bánov"],
    "Uherskohradišťsko": ["Nedakonice", "Polešovice"], "Podluží": ["Tvrdonice", "Kostice"],
    "Luhačovské Zálesí": ["Ludkovice", "Březůvky"], "Valašsko": ["Vizovice", "Valašské Klobouky"],
    "Haná": ["Zdounky", "Kvasice"], "Brněnsko": ["Žatčany", "Újezd u Brna"], "mimo (bílá)": ["Mikulov", "Dolní Věstonice"],
}
ref, px = ref_barvy("plocek", REF_PL)
if LADENI:
    print("Plocek – referenční barvy:", {k: v.round().astype(int).tolist() for k, v in ref.items()})
tr, pod = [], []
for i in ku.index:
    p = px.get(i)
    if p is None:
        tr.append(""); pod.append(np.nan); continue
    T, j, ok = nejblizsi(p, ref, 42)
    if ok.sum() < 5:
        tr.append(""); pod.append(np.nan); continue
    c = np.bincount(j[ok], minlength=len(T)).astype(float)
    # Podluží a Luhačovské Zálesí jsou obě červené: sečíst a rozlišit polohou (Zálesí leží na východě)
    ip, iz = T.index("Podluží"), T.index("Luhačovské Zálesí")
    cerv = c[ip] + c[iz]
    vychod = ku.geometry[i].centroid.x > 5000
    c[ip], c[iz] = (0, cerv) if vychod else (cerv, 0)
    tr.append(T[int(c.argmax())]); pod.append(round(c.max() / ok.sum(), 2))
vys["Plocek2002"] = tr; vys["Plocek2002_podil"] = pod

# ---------- Jeřábek: modrá = národopisná oblast ----------
px = dict(pixely("jerabek", 1.0))
tr, pod = [], []
for i in ku.index:
    p = px.get(i)
    if p is None:
        tr.append(""); pod.append(np.nan); continue
    sv = p.sum(axis=1) > 330                       # bez černých popisků a čar
    modra = (p[:, 2] - p[:, 0] > 22) & sv
    tmava = (p[:, 2] - p[:, 0] > 70) & sv          # tmavší jádro
    s = modra.sum() / max(1, sv.sum())
    tr.append("v oblasti" + (" (jádro)" if tmava.sum() / max(1, sv.sum()) > 0.5 else "") if s > 0.5 else "mimo vybarvení")
    pod.append(round(max(s, 1 - s), 2))
vys["Jerabek"] = tr; vys["Jerabek_podil"] = pod

# Atlas JMK 2017 má oblasti rozlišené jen směrem a barvou šraf v rozmazaném rastru; strojově se číst nedá,
# čte se z výřezů sporne_body/mapy/*_3_jmk.png.

# ---------- Malach–Válka 2015: základní barva + vzor ----------
from scipy import ndimage as ndi

gm = GEO["malach_valka"]
imv = np.asarray(Image.open(ROOT / gm["soubor"]).convert("RGB")).astype(int)
fm = tm2px(gm["M"])
BAR = {"cervena": (227, 30, 38), "hneda": (104, 33, 22), "oranzova": (240, 70, 30), "zluta": (250, 248, 165),
       "tm_zelena": (40, 70, 35), "cerna": (20, 20, 20), "zelena_tecky": (120, 200, 50), "bila": (255, 255, 255),
       "fialova": (150, 80, 180), "sv_zelena": (170, 220, 140), "modra": (70, 125, 215)}
T = list(BAR); R = np.array([BAR[t] for t in T], float)
tr, pod, lad = [], [], {}
for i, geom in zip(ku.index, ku.geometry):
    p = transform(fm, geom).buffer(-2.0)
    if p.is_empty:
        tr.append(""); pod.append(np.nan); continue
    x0, y0, x1, y1 = [int(v) for v in (np.floor(p.bounds[0]), np.floor(p.bounds[1]), np.ceil(p.bounds[2]), np.ceil(p.bounds[3]))]
    if x0 < 0 or y0 < 0 or x1 >= imv.shape[1] or y1 >= imv.shape[0]:
        tr.append(""); pod.append(np.nan); continue
    m = Image.new("1", (x1 - x0 + 1, y1 - y0 + 1), 0)
    d = ImageDraw.Draw(m)
    for part in getattr(p, "geoms", [p]):
        d.polygon([(x - x0, y - y0) for x, y in part.exterior.coords], fill=1)
    mm = np.asarray(m, bool)
    crop = imv[y0:y1 + 1, x0:x1 + 1]
    dd = np.sqrt(((crop[:, :, None, :] - R[None, None, :, :]) ** 2).sum(axis=3))
    cls = dd.argmin(axis=2)
    n = mm.sum()
    r = {t: float(((cls == k) & mm).sum() / n) for k, t in enumerate(T)}
    # malé skvrny (tečky, čtverečky) na 1000 px plochy pro každou barvu vzoru
    hust = {}
    for t in ("cerna", "zelena_tecky", "bila", "hneda", "fialova"):
        lab, k = ndi.label((cls == T.index(t)) & mm)
        if k:
            vel = ndi.sum(np.ones_like(lab), lab, range(1, k + 1))
            hust[t] = float(((vel >= 5) & (vel <= 150)).sum() / n * 1000)
        else:
            hust[t] = 0.0
    lad[ku["NAZEV"][i]] = ({k: round(v, 3) for k, v in r.items() if v > 0.01}, {k: round(v, 2) for k, v in hust.items() if v > 0.05})
    zakl = max(("cervena", "hneda", "oranzova", "zluta", "tm_zelena", "sv_zelena"), key=lambda k: r[k])
    if zakl == "cervena":
        if hust["zelena_tecky"] > 0.45:
            t = "Slovácko – Horňácko"
        elif hust["bila"] > 0.6:
            t = "Slovácko – Kopanice"
        elif hust["fialova"] > 0.6 or r["fialova"] > 0.05:
            t = "Slovácko – Podluží"
        elif r["hneda"] > 0.04 and hust["hneda"] > 0.6:
            t = "Slovácko – Luhačovické Zálesí"
        elif hust["cerna"] > 1.4:
            t = "Slovácko – Hanácké Slovácko"
        else:
            t = "Slovácko (bez podoblasti)"
        if r["tm_zelena"] > 0.2:
            t += " / zčásti býv. německá oblast"
        if r["hneda"] > 0.3 and "Zálesí" not in t:
            t += " / zčásti Valašsko"
    else:
        t = {"hneda": "Valašsko", "oranzova": "Haná", "zluta": "Brněnsko", "tm_zelena": "býv. německá oblast (dosídlená)",
             "sv_zelena": "jiná oblast"}[zakl]
        if zakl == "tm_zelena" and (hust["fialova"] > 0.6 or r["fialova"] > 0.05):
            t += " – Charváti"
        if r["cervena"] > 0.2:
            t += " / zčásti Slovácko"
    tr.append(t); pod.append(round(r[zakl], 2))
vys["MalachValka2015"] = tr; vys["MalachValka2015_podil"] = pod
if LADENI:
    for nn in ["Boleradice", "Velká nad Veličkou", "Vyškovec", "Tvrdonice", "Ludkovice", "Nivnice", "Vizovice", "Kyjov", "Pozlovice", "Lanžhot", "Hustopeče u Brna", "Provodov na Moravě", "Valtice", "Hlohovec", "Kobylí na Moravě", "Buchlovice", "Strání"]:
        if nn in lad:
            print(f"  M–V {nn:22s}", lad[nn])

vys.to_csv(MAPA.SEZNAMY / "cteni_map_KU_vse.csv", index=False)
sl = vys[vys["navrh"] != ""]
print("zapsáno", len(vys), "KÚ; ve Slovácku", len(sl))
for s in ["Plocek2002", "MalachValka2015", "Jerabek"]:
    print("\n", s)
    print(pd.crosstab(sl["navrh"], sl[s]).to_string())
