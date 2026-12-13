#!/usr/bin/env python3
"""Vektorové obtažení výšivek z volných předloh – ornamenty bez vlastní stylizace.

Každá předloha je výřez z dobové tabule nebo fotografie (pás z náramku či obojku, motiv z úvodnice…).
Barvy se zjistí shlukováním (k-means v prostoru Lab), drobná zrnitost stehů se slije filtrem většiny
a plochy jedné barvy se převedou na polygony. Výsledek je v původních barvách a tvarech předlohy,
jen bez textury nití.

Výstup: ornamenty_a_fotky/obtazene/<klic>.json (polygony v pixelech výřezu, barvy, popis předlohy)
a náhledy předloha × obtah v ornamenty_a_fotky/obtazene/nahledy/ (mimo git).
Čte vysivky.py (pásy výšivek, znaky regionů).

Předlohy:
  W – M. Wanklová: Moravské ornamenty II. Vyšívání (1890), ornamenty_a_fotky/vzorniky_PD/, strany při 350 dpi
  T – barevné tabulky Niederle 1922, ornamenty_a_fotky/Moravske_Slovensko_II_1922_barevne_tabulky_PD/
  I – stažené fotografie předmětů (eSbírky NM a NÚLK, CC BY 4.0), ornamenty_a_fotky/vysivky_internet/

    .venv/bin/python -I skripty/obtahni_vysivky.py [klic …]
    .venv/bin/python -I skripty/obtahni_vysivky.py --popis      # jen přepsat popisy předloh v hotových obtazích
"""
import json
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely
from PIL import Image
from rasterio import features
from rasterio.transform import Affine
from scipy import ndimage as ndi
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ornamenty_a_fotky/obtazene"
WANKLOVA = ROOT / "ornamenty_a_fotky/vzorniky_PD/1890_Wanklova_Moravske_ornamenty_II_vysivky.pdf"
TAB = ROOT / "ornamenty_a_fotky/Moravske_Slovensko_II_1922_barevne_tabulky_PD"
NET = ROOT / "ornamenty_a_fotky/vysivky_internet"

W1890 = "M. Wanklová: Moravské ornamenty II. Vyšívání (Olomouc 1890; text V. Havelková)"
N1922 = "J. Klvaňa, F. Kretz: Výtvarné umění lidu slovenského, in L. Niederle (ed.), Moravské Slovensko II (1922)"
NM_KOBYLI = ("Národní muzeum, inv. č. H4-NČ1942, foto O. Tlapáková 2014, CC BY 4.0, "
             "https://www.esbirky.cz/predmet/koutni-plachta-8715291; upraveno: vektorový obtah")

# klic: zdroj (("W", strana) | cesta), výřez v pixelech zdroje (x0, y0, x1, y1), k = počet barev,
#       typ ("pas" – vodorovný pás k opakování, "motiv"), vyska = výška obtahu v px, popis předlohy
PREDLOHY = {
    # --- Podluží: Lanžhot ---
    "lanzhot_obojek_ram": dict(
        zdroj=("W", 1), vyrez=(372, 1420, 735, 4180), otocit=90, k=4, typ="pas", vyska=360,
        region="Podluží", obec="Lanžhot", predmet="obojky ženských rukávců (dva lanžhotské obojky)",
        pramen=W1890 + ", titulní list"),
    "lanzhot_obojek_vir": dict(
        zdroj=("W", 1), vyrez=(1060, 1470, 1650, 2060), k=4, typ="motiv", vyska=480,
        region="Podluží", obec="Lanžhot", predmet="lístková růžice (vír) z lanžhotského obojku", pramen=W1890 + ", titulní list"),
    "lanzhot_satka": dict(
        zdroj=("W", 9), vyrez=(690, 3905, 2945, 4295), k=5, typ="pas", vyska=380,
        region="Podluží", obec="Lanžhot", predmet="šatka na růžky z roku 1811, dolní obruba „na růže“",
        pramen=W1890 + ", tab. I"),
    "lanzhot_satka_karafiat": dict(
        zdroj=("W", 9), vyrez=(1540, 720, 2160, 1340), k=7, rozmazat=0.6, typ="motiv", vyska=480,
        region="Podluží", obec="Lanžhot", predmet="šatka na růžky z roku 1811, karafiát (vějíř nad srdčitým kalichem)",
        pramen=W1890 + ", tab. I"),
    # --- Kyjovsko ---
    "kyjov_zasterka_pas": dict(
        zdroj=TAB / "tab_u_s576a.jpg", vyrez=(305, 438, 1170, 592), k=7, typ="pas", vyska=300,
        region="Kyjovsko", obec="Kyjov (okolí)", predmet="vyšívaná zástěrka, horní pás", pramen=N1922 + ", barevná tab. XLIII"),
    "kyjov_zasterka_kvet": dict(
        zdroj=TAB / "tab_u_s576a.jpg", vyrez=(420, 730, 720, 1030), k=7, typ="motiv", vyska=480,
        region="Kyjovsko", obec="Kyjov (okolí)", predmet="vyšívaná zástěrka, květ", pramen=N1922 + ", barevná tab. XLIII"),
    "dubnany_obojek": dict(
        zdroj=("W", 12), vyrez=(1995, 4185, 3300, 4800), k=6, median=3, rozmazat=0.6, typ="pas", vyska=380,
        region="Kyjovsko", obec="Dubňany", predmet="kus vyšívání z obojku, bílým a hnědým", pramen=W1890 + ", tab. IV č. 10"),
    # --- Uherskohradišťsko ---
    "uh_uvodnice_pas": dict(
        zdroj=TAB / "tab_u_s592a.jpg", vyrez=(290, 335, 1160, 600), k=4, typ="pas", vyska=360,
        region="Uherskohradišťsko", obec="Uherské Hradiště (okolí)", predmet="vyšívaná úvodnice, horní pás",
        pramen=N1922 + ", barevná tab. XLV"),
    "uh_uvodnice_kvet": dict(
        zdroj=TAB / "tab_u_s592a.jpg", vyrez=(610, 690, 940, 1040), k=8, typ="motiv", vyska=480,
        region="Uherskohradišťsko", obec="Uherské Hradiště (okolí)", predmet="vyšívaná úvodnice, hvězdicový květ",
        pramen=N1922 + ", barevná tab. XLV"),
    "nedakonice_obojek": dict(
        zdroj=("W", 13), vyrez=(700, 4115, 3030, 4800), k=8, typ="pas", vyska=380,
        region="Uherskohradišťsko", obec="Nedakonice", predmet="obojek", pramen=W1890 + ", tab. V č. 5"),
    # --- Uherskobrodsko ---
    "sumice_hvezdicka": dict(
        zdroj=("W", 11), vyrez=(1985, 755, 3250, 1150), k=7, papir=True, typ="pas", vyska=380,
        region="Uherskobrodsko", obec="Šumice", predmet="formička na sekáč, hvězdičku a výřez, sto let stará",
        pramen=W1890 + ", tab. III č. 2"),
    "uhbrod_naramek": dict(
        zdroj=("W", 11), vyrez=(355, 1495, 1620, 1940), k=7, papir=True, typ="pas", vyska=380,
        region="Uherskobrodsko", obec="Uherský Brod (okolí)", predmet="náramek ženských rukávců", pramen=W1890 + ", tab. III č. 3"),
    "nivnice_ostrozka": dict(
        zdroj=("W", 11), vyrez=(345, 2290, 1620, 2765), k=7, papir=True, typ="pas", vyska=380,
        region="Uherskobrodsko", obec="Nivnice", predmet="vyšívání (formička) na ostrožku, 80 let staré",
        pramen=W1890 + ", tab. III č. 5"),
    "vlcnov_naramek": dict(
        zdroj=("W", 11), vyrez=(1990, 3125, 3260, 3745), k=7, papir=True, typ="pas", vyska=420,
        region="Uherskobrodsko", obec="Vlčnov", predmet="náramek rukávců, formička na osmicípou hvězdičku",
        pramen=W1890 + ", tab. III č. 8"),
    "hradcovice_placht": dict(
        zdroj=("W", 12), vyrez=(330, 4170, 1640, 4800), k=4, median=3, rozmazat=0.6, typ="pas", vyska=380,
        region="Uherskobrodsko", obec="Hradčovice", predmet="pruh ze staré plachty se stehovými kvítky", pramen=W1890 + ", tab. IV č. 9"),
    "vlcnov_dynko": dict(
        zdroj=("W", 13), vyrez=(1885, 2665, 3135, 3645), k=6, typ="motiv", vyska=480,
        region="Uherskobrodsko", obec="Vlčnov", predmet="dýnko čepce, 70 let staré", pramen=W1890 + ", tab. V č. 4"),
    # --- Strážnicko a Veselsko ---
    "veseli_obojek": dict(
        zdroj=("W", 11), vyrez=(352, 4165, 1636, 4805), k=7, papir=True, typ="pas", vyska=420,
        region="Strážnicko", obec="Veselí nad Moravou", predmet="obojek ženských rukávců, formička na háček, vyplňování knoflíčkové",
        pramen=W1890 + ", tab. III č. 9"),
    "hrozna_lhota_obojek": dict(
        zdroj=("W", 11), vyrez=(1992, 4078, 3268, 4812), k=8, papir=True, typ="pas", vyska=440,
        region="Strážnicko", obec="Hroznová Lhota", predmet="obojek ženských rukávců, formička na háček",
        pramen=W1890 + ", tab. III č. 10"),
    "hrozna_lhota_dynko": dict(
        zdroj=("W", 13), vyrez=(625, 2680, 1485, 3675), k=6, typ="motiv", vyska=480,
        region="Strážnicko", obec="Hroznová Lhota", predmet="dýnko čepce, formička na sekáč, háčky a hvězdičku, přes 100 let staré",
        pramen=W1890 + ", tab. V č. 3"),
    # --- Horňácko ---
    "velka_chamy": dict(
        zdroj=("W", 12), vyrez=(2030, 1570, 3325, 2040), k=4, median=3, rozmazat=0.6, typ="pas", vyska=380,
        region="Horňácko", obec="Velká nad Veličkou", predmet="vyšívání, formička na „chámy“, řetázky a stehové kvítky",
        pramen=W1890 + ", tab. IV č. 4"),
    "velka_chamy_motiv": dict(
        zdroj=("W", 12), vyrez=(2480, 1570, 2950, 2040), k=4, median=3, rozmazat=0.6, typ="motiv", vyska=480,
        region="Horňácko", obec="Velká nad Veličkou", predmet="vyšívání na „chámy“, výřez", pramen=W1890 + ", tab. IV č. 4"),
    # --- Hanácké Slovácko ---
    "kobyli_vlnovka": dict(
        zdroj=NET / "HanackeSlovacko/NM_H4-NC1942_koutni_plachta_Kobyli_1845.jpg", vyrez=(260, 2165, 4900, 2330), k=4,
        typ="pas", vyska=300,
        region="Hanácké Slovácko", obec="Kobylí", predmet="koutní plachta, asi 1845, květinová vlnovka pod kyticemi",
        pramen=NM_KOBYLI),
    "kobyli_plachta_kytice": dict(
        zdroj=NET / "HanackeSlovacko/NM_H4-NC1942_koutni_plachta_Kobyli_1845.jpg", vyrez=(1850, 1590, 2310, 2210), k=4,
        typ="motiv", vyska=560,
        region="Hanácké Slovácko", obec="Kobylí", predmet="koutní plachta, asi 1845, kytice z květináče", pramen=NM_KOBYLI),
    # --- Moravské Kopanice ---
    "hrozenkov_vysivka": dict(
        zdroj=ROOT / "ornamenty_a_fotky/predlohy_motivu/hrozenkov_stromecek__Niederle1922_obr_397_398_St_Hrozenkov.jpg",
        vyrez=(632, 362, 978, 488), k=3, typ="pas", vyska=240,
        region="Moravské Kopanice", obec="Starý Hrozenkov", predmet="výšivka (černobílá fotografie)", pramen=N1922 + ", obr. 397"),
    "vapenice_tulipan": dict(
        zdroj=NET / "Kopanice/NULK_1518_vesta_muzska_Vapenice.jpg", vyrez=(630, 1690, 930, 2215), k=5, typ="motiv",
        vyska=520,
        region="Moravské Kopanice", obec="Vápenice", predmet="mužská vesta, výšivka u kapsy",
        pramen="NÚLK, inv. č. 1518, CC BY 4.0, https://www.esbirky.cz/predmet/muzska-vesta-3699711; upraveno: vektorový obtah"),
    # --- Luhačovské Zálesí ---
    "luhacovice_koutnice": dict(
        zdroj=ROOT / "ornamenty_a_fotky/predlohy_motivu/luhacovice_sit__Niederle1922_obr_413_koutnice_Luhacovice.jpg",
        vyrez=(310, 190, 1170, 640), k=3, median=3, rozmazat=0.4, vetsina=1, min_px=20, typ="pas", vyska=450,
        region="Luhačovské Zálesí", obec="Luhačovice", predmet="pruh ze síťované koutnice (černobílá fotografie)",
        pramen=N1922 + ", obr. 413"),
    "kanovice_kvitky": dict(
        zdroj=NET / "LuhacovskeZalesi/NULK_19157_vesta_chlapecka_Kanovice.jpg", vyrez=(1500, 630, 1670, 830), k=5,
        typ="motiv", vyska=420,
        region="Luhačovské Zálesí", obec="Kaňovice", predmet="chlapecká vesta, vyšité kvítky u límce",
        pramen="NÚLK, inv. č. 19157, CC BY 4.0, https://www.esbirky.cz/predmet/vesta-3699984; upraveno: vektorový obtah"),
}


# ------------------------------------------------------------------ zdroje

@lru_cache(maxsize=None)
def strana_wanklove(cislo):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", "350", "-png", "-f", str(cislo), "-l", str(cislo), str(WANKLOVA),
                        str(Path(tmp) / "s")], check=True)
        p = next(Path(tmp).glob("s*.png"))
        return Image.open(p).convert("RGB").copy()


def nacti(zdroj):
    if isinstance(zdroj, tuple) and zdroj[0] == "W":
        return strana_wanklove(zdroj[1])
    return Image.open(zdroj).convert("RGB")


def barva_papiru(im):
    """Barva papíru tabule: medián okrajů stránky."""
    a = np.asarray(im)
    okraj = np.concatenate([a[:60].reshape(-1, 3), a[-60:].reshape(-1, 3), a[:, :60].reshape(-1, 3), a[:, -60:].reshape(-1, 3)])
    return np.median(okraj, 0)


def orizni_papir(im, papir, podil):
    """Ořízne z výřezu řádky a sloupce u kraje, kde prosvítá papír (roztřepené okraje výšivky)."""
    a = np.asarray(im).astype(float)
    m = np.sqrt(((a - papir) ** 2).sum(-1)) < 28
    radky, sloupce = m.mean(1), m.mean(0)
    y0, y1, x0, x1 = 0, len(radky), 0, len(sloupce)
    while y0 < y1 - 10 and radky[y0] > podil:
        y0 += 1
    while y1 > y0 + 10 and radky[y1 - 1] > podil:
        y1 -= 1
    while x0 < x1 - 10 and sloupce[x0] > podil:
        x0 += 1
    while x1 > x0 + 10 and sloupce[x1 - 1] > podil:
        x1 -= 1
    return im.crop((x0, y0, x1, y1))


# ------------------------------------------------------------------ barvy

def rgb2lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def kmeans(X, k, iteraci=40, seed=1):
    rng = np.random.default_rng(seed)
    c = [X[rng.integers(len(X))]]
    for _ in range(1, k):                       # k-means++
        d = np.min(((X[:, None] - np.array(c)[None]) ** 2).sum(-1), 1)
        c.append(X[rng.choice(len(X), p=d / d.sum())])
    c = np.array(c)
    for _ in range(iteraci):
        lab = np.argmin(((X[:, None] - c[None]) ** 2).sum(-1), 1)
        nc = np.array([X[lab == i].mean(0) if (lab == i).any() else c[i] for i in range(k)])
        if np.allclose(nc, c, atol=1e-3):
            break
        c = nc
    return c


def vetsina(lab, k, r):
    """Filtr většiny: každý pixel dostane barvu, která v okně (2r+1)² převažuje."""
    sk = np.stack([ndi.uniform_filter((lab == i).astype(np.float32), size=2 * r + 1) for i in range(k)])
    return np.argmax(sk, 0)


def bez_drobnych(lab, k, min_px):
    """Souvislé plošky menší než min_px převezme okolní barva."""
    lab = lab.copy()
    for _ in range(3):
        spatne = np.zeros(lab.shape, bool)
        for i in range(k):
            comp, n = ndi.label(lab == i)
            if n == 0:
                continue
            vel = ndi.sum(np.ones_like(comp), comp, index=np.arange(1, n + 1))
            male = np.isin(comp, np.nonzero(vel < min_px)[0] + 1)
            spatne |= male
        if not spatne.any():
            break
        _, (iy, ix) = ndi.distance_transform_edt(spatne, return_indices=True)
        lab = lab[iy, ix]
    return lab


# ------------------------------------------------------------------ obtah

def obtahni(klic, p):
    zdroj = nacti(p["zdroj"])
    im = zdroj.crop(p["vyrez"])
    if p.get("papir"):
        im = orizni_papir(im, barva_papiru(zdroj), p.get("papir_podil", 0.12))
    if p.get("otocit"):
        im = im.rotate(p["otocit"], expand=True)
    vyska = p.get("vyska", 260)
    sirka = round(im.width * vyska / im.height)
    im = im.resize((sirka, vyska), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    # medián slije zrnitost stehů a zachová hrany, slabé rozmazání pak srovná zbytky textury
    hladka = ndi.median_filter(a, size=(p.get("median", 5),) * 2 + (1,))
    hladka = ndi.gaussian_filter(hladka, sigma=(p.get("rozmazat", 0.8),) * 2 + (0,))
    L = rgb2lab(hladka)
    X = L.reshape(-1, 3)
    vz = X[np.random.default_rng(0).choice(len(X), min(len(X), 30000), replace=False)]
    k = p["k"]
    cen = kmeans(vz, k)
    lab = np.argmin(((X[:, None] - cen[None]) ** 2).sum(-1), 1).reshape(vyska, sirka)
    lab = vetsina(lab, k, p.get("vetsina", 3))
    lab = bez_drobnych(lab, k, p.get("min_px", 45))
    # barvy jako průměr původních pixelů každého shluku
    barvy = []
    for i in range(k):
        m = lab == i
        rgb = a[m].mean(0) if m.any() else np.zeros(3)
        barvy.append("#%02x%02x%02x" % tuple(int(round(v)) for v in rgb))
    plochy = [int((lab == i).sum()) for i in range(k)]
    poradi = sorted(range(k), key=lambda i: -plochy[i])      # nejdřív největší (podklad)
    vrstvy = []
    for i in poradi:
        if plochy[i] == 0:
            continue
        geoms = [shape(g) for g, v in features.shapes(lab.astype(np.int32), mask=(lab == i), connectivity=8,
                                                     transform=Affine.identity()) if v == i]
        g = shapely.union_all(geoms)
        g = g.buffer(-0.9, join_style="round").buffer(1.25, join_style="round")   # zaoblí schody pixelů, překryje spáry
        g = shapely.set_precision(g.simplify(0.45), 0.1)
        vrstvy.append(dict(barva=barvy[i], podil=round(plochy[i] / lab.size, 4), wkt=g.wkt))
    vystup = dict(klic=klic, sirka=sirka, vyska=vyska, typ=p["typ"],
                  **{x: p[x] for x in ("region", "obec", "predmet", "pramen")}, zdroj=_zdroj_text(p["zdroj"]),
                  vyrez=list(p["vyrez"]), vrstvy=vrstvy)
    return vystup, im


def _zdroj_text(z):
    """Zdroj do JSON: cesta k předloze relativně ke kořeni projektu (bez domovské složky), ostatní hodnoty jako text."""
    if isinstance(z, Path):
        try:
            return z.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            pass
    return str(z)


def nahled(v, im, cil):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath
    fig, axs = plt.subplots(2, 1, figsize=(v["sirka"] / 100, 2 * v["vyska"] / 100 + 0.2), dpi=100)
    axs[0].imshow(im)
    ax = axs[1]
    for vr in v["vrstvy"]:
        g = shapely.from_wkt(vr["wkt"])
        for pol in shapely.get_parts(g):
            if pol.geom_type != "Polygon":
                continue
            verts, codes = [], []
            for r in [pol.exterior] + list(pol.interiors):
                c = list(r.coords)
                verts += c
                codes += [MPath.MOVETO] + [MPath.LINETO] * (len(c) - 2) + [MPath.CLOSEPOLY]
            ax.add_patch(PathPatch(MPath(verts, codes), fc=vr["barva"], ec="none", lw=0))
    ax.set_xlim(0, v["sirka"])
    ax.set_ylim(v["vyska"], 0)
    for a in axs:
        a.axis("off")
    fig.subplots_adjust(0, 0, 1, 1, 0, 0.02)
    fig.savefig(cil)
    plt.close(fig)


def jen_popis():
    """Přepíše popis předloh (region, obec, předmět, pramen) v hotových obtazích bez nového obtahování."""
    for klic, p in PREDLOHY.items():
        f = OUT / f"{klic}.json"
        if not f.exists():
            continue
        v = json.loads(f.read_text(encoding="utf-8"))
        v.update({x: p[x] for x in ("region", "obec", "predmet", "pramen")})
        f.write_text(json.dumps(v, ensure_ascii=False, indent=0), encoding="utf-8")
        print("popis:", klic)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "nahledy").mkdir(exist_ok=True)
    if sys.argv[1:] == ["--popis"]:
        return jen_popis()
    klice = sys.argv[1:] or list(PREDLOHY)
    for klic in klice:
        v, im = obtahni(klic, PREDLOHY[klic])
        (OUT / f"{klic}.json").write_text(json.dumps(v, ensure_ascii=False, indent=0), encoding="utf-8")
        nahled(v, im, OUT / "nahledy" / f"{klic}.png")
        print(f"{klic}: {v['sirka']}×{v['vyska']} px, {len(v['vrstvy'])} barev, "
              f"{sum(len(shapely.get_parts(shapely.from_wkt(x['wkt']))) for x in v['vrstvy'])} ploch, "
              f"{(OUT / f'{klic}.json').stat().st_size // 1024} kB")


if __name__ == "__main__":
    main()
