#!/usr/bin/env python3
"""Strojové čtení mapy B. Borsose (A magyar népi kultúra régiói, Magyarország Nemzeti Atlasza – Állam és nemzet, 2024, s. 100)
po obcích (místní pomůcka k vedení hranic; sken mapy ani plné čtení do gitu nepatří).

Mapa kreslí každý střední region uprostřed sytě a k okraji ho zesvětluje; hranice regionů vedou po hranicích obcí tam, kde je
barva nejbledší. Odstín bledého okraje proto o regionu nic neříká (okraj jednoho regionu vypadá jako střed jiného) a region se
hledá od středu k okraji:
1. mapa se georeferencuje podle 23 měst (`BODY`; polynom 2. stupně z místního příčného Mercatoru mapy na pixely, odchylka asi 1 km);
2. popisky, řeky a síť se nahradí okolím, sytý střed každého regionu se najde podle barvy kolem bodů v `SEMENA`;
3. od středů se plocha zaplavuje od nejsytějších pixelů k nejbledším (watershed), modrá, oranžová a ostatní barvy se nemísí; části
   oddělené nevybarvenými obcemi mají region podle své barvy, bledé podle nejbližší plochy téže barvy;
4. nalezené hranice se přiloží k hranicím obcí a georeference se zpřesní (polynom 3. stupně);
5. obec dostane region, který pokrývá největší část jejích vybarvených pixelů.
Obce, které jsou na mapě z větší části nevybarvené (v letech 1880–1910 v nich bylo méně než 20 % obyvatel s maďarskou mateřštinou),
zůstanou bez údaje.

Výstup: seznamy_obci/cteni_map_KU_vse.csv (KOD, NAZEV, OKRES, OBVOD, Borsos = region, Borsos_podil = jeho podíl, Borsos_2 a
Borsos_2_podil = druhý nejčastější region, Borsos_pixelu = počet vybarvených pixelů) – jen místně.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/madarsko/skripty/cti_mapy.py   (předtím navrh_regionu.py)
"""
from pathlib import Path
import heapq
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import katalog

MAPA = katalog.mapa_skriptu(__file__)
SOUBOR = katalog.ROOT / "mapy_hranic/borsos_2024_mna_regiony/borsos_2024_regiony_300dpi.png"
ZMENSENI = 2                    # čte se v polovičním rozlišení (1 px = asi 0,4 km)
# město: zeměpisná délka, šířka; střed bodu města na mapě (px při 300 dpi, mapa otočená severem nahoru)
BODY = {"Budapest": (19.0513, 47.4925, 1534.0, 1519.9), "Győr": (17.6358, 47.6833, 1030.9, 1411.5),
        "Kecskemét": (19.6914, 46.9061, 1747.3, 1836.4), "Pécs": (18.2323, 46.0727, 1206.7, 2257.6),
        "Szeged": (20.1414, 46.2530, 1904.4, 2178.7), "Székesfehérvár": (18.4221, 47.1899, 1295.1, 1672.5),
        "Kaposvár": (17.7968, 46.3594, 1055.0, 2098.2), "Zalaegerszeg": (16.8416, 46.8417, 721.8, 1839.9),
        "Veszprém": (17.9093, 47.0930, 1114.1, 1726.5), "Szolnok": (20.1825, 47.1747, 1920.3, 1696.1),
        "Békéscsaba": (21.0877, 46.6735, 2254.5, 1958.0), "Eger": (20.3772, 47.9025, 1992.2, 1326.0),
        "Miskolc": (20.7784, 48.1035, 2143.5, 1212.3), "Nyíregyháza": (21.7244, 47.9495, 2472.3, 1288.5),
        "Debrecen": (21.6273, 47.5316, 2441.0, 1511.8), "Szekszárd": (18.7062, 46.3474, 1388.0, 2122.3),
        "Tatabánya": (18.3933, 47.5692, 1298.1, 1471.7), "Salgótarján": (19.8030, 48.0985, 1798.3, 1209.5),
        "Ungvár": (22.2879, 48.6208, 2673.6, 928.4), "Kassa": (21.2611, 48.7164, 2305.9, 887.4),
        "Szatmárnémeti": (22.8850, 47.7900, 2883.9, 1360.5), "Nagyvárad": (21.9189, 47.0465, 2552.9, 1769.7),
        "Szabadka": (19.6650, 46.1003, 1731.1, 2260.3)}
# střední regiony (zkratka velkého regionu + pořadí odstínu v legendě mapy) a body uvnitř nich (délka, šířka)
SEMENA = {
    "Kisalföld és Nyugat-Dunántúl": [(17.25, 47.61), (16.93, 47.25), (17.15, 47.26), (17.27, 47.87), (16.75, 46.95)],
    "Közép- és Kelet-Dunántúl": [(18.20, 47.37), (18.24, 46.93), (18.93, 46.96), (17.87, 47.26), (18.60, 47.20)],
    "Dél-Dunántúl": [(17.80, 46.36), (17.80, 46.05), (18.28, 46.63), (17.45, 46.55), (18.10, 45.88), (18.53, 46.305)],
    "Észak-alföldi peremvidék": [(19.93, 47.78), (19.68, 47.67), (20.58, 47.81), (20.20, 47.75)],
    "Nyugat- és Közép-Felföld": [(19.70, 47.92), (19.80, 48.10), (20.30, 48.22), (19.30, 48.07)],
    "Kelet-Felföld": [(21.12, 48.33), (20.94, 48.20), (20.73, 48.30), (21.30, 48.40)],
    "Jászság és Közép-Tisza mente": [(19.91, 47.50), (19.80, 47.17), (19.74, 47.41), (20.10, 47.40)],
    "Kiskunság és Duna mente": [(19.85, 46.71), (19.29, 46.62), (19.12, 47.03), (19.40, 46.90)],
    "Nagykunság, Hajdúság és Körösök vidéke": [(20.93, 47.31), (21.39, 47.44), (21.54, 47.22), (21.10, 47.10)],
    "Dél-Tiszántúl": [(20.33, 46.42), (20.67, 46.56), (20.48, 46.22), (20.90, 46.40)],
    "Bácska és Bánság": [(19.33, 46.13), (19.62, 46.20), (19.40, 45.95)],
    "Nyírség és környéke": [(22.13, 47.84), (22.08, 48.22), (21.72, 47.95), (21.95, 48.05)],
    "Szatmár és Bereg": [(22.52, 47.99), (22.31, 48.13), (22.32, 47.95), (22.70, 48.05)],
    "Érmellék és Szilágyság": [(22.05, 47.42), (22.20, 47.55), (22.40, 47.40)],
}
# barevná skupina regionu: 1 modrá, 2 oranžová, 3 žlutá a zelená
SKUPINA = np.array([0, 1, 1, 1, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2])
VAHY = np.array([0.5, 1.0, 1.0])     # váhy L, a, b
VYREZ = (210, 1460, 460, 1240)       # výřez s Maďarskem v px zmenšeného obrázku (x0, x1, y0, y1)


def lab(rgb):
    """sRGB (0–1) → CIE Lab (D65)."""
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    xyz = c @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def clen(x, y):
    x, y = np.asarray(x) / 1e5, np.asarray(y) / 1e5
    return np.c_[np.ones_like(x), x, y, x * x, x * y, y * y]


def clen3(x, y):
    a, b = np.asarray(x) / 1e5, np.asarray(y) / 1e5
    return np.c_[clen(x, y), a ** 3, a * a * b, a * b * b, b ** 3]


def georeference():
    """Polynom 2. stupně: (x, y) v TM mapy → pixely zmenšeného obrázku."""
    b = np.array(list(BODY.values()))
    x, y = MAPA.lon_lat(b[:, 0], b[:, 1])
    K = np.linalg.lstsq(clen(x, y), b[:, 2:], rcond=None)[0]
    r = np.hypot(*(clen(x, y) @ K - b[:, 2:]).T)
    print(f"georeference: {len(b)} bodů, střední odchylka {np.sqrt((r ** 2).mean()):.1f} px, nejvíc {r.max():.1f} px ({list(BODY)[r.argmax()]})")
    return K / ZMENSENI


def kruh(r):
    return np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r


def nejblizsi(plati):
    """Pro každý pixel souřadnice nejbližšího pixelu, kde platí podmínka."""
    return tuple(ndi.distance_transform_edt(~plati, return_distances=False, return_indices=True))


def regiony(a, K):
    """Číslo regionu (pořadí v SEMENA od 1; 0 = neurčeno) pro pixely výřezu, maska nevybarvených ploch a vybarvených pixelů."""
    x0, x1, y0, y1 = VYREZ
    L = lab(a[y0:y1, x0:x1] / 255.0)
    bila = ndi.binary_opening((np.hypot(L[..., 1], L[..., 2]) < 11) & (L[..., 0] > 75), iterations=2)
    okoli = np.kron(ndi.median_filter(L[::2, ::2, 0], 11), np.ones((2, 2)))
    cary = ndi.binary_dilation(L[..., 0] < okoli - 9)      # popisky, řeky, síť
    i = nejblizsi(~cary)
    F = np.stack([ndi.median_filter(L[..., k][i], 5) for k in range(3)], -1)
    # 0 = bez barvy: nevybarvené obce a šedé pixely na jejich okraji
    barva = np.where(bila | (np.hypot(F[..., 1], F[..., 2]) < 9), 0, np.where(F[..., 2] < -3, 1, np.where((F[..., 1] > -1) & (F[..., 2] > 5), 2, 3)))
    body, d = [], []
    for b in SEMENA.values():
        P = clen(*MAPA.lon_lat(*np.array(b).T)) @ K - [x0, y0]
        body.append([(int(x), int(y)) for x, y in P if 10 <= x < x1 - x0 - 10 and 10 <= y < y1 - y0 - 10])
        stred = np.median(np.vstack([F[y - 8:y + 9, x - 8:x + 9].reshape(-1, 3) for x, y in body[-1]]), 0)
        d.append(np.sqrt((((F - stred) * VAHY) ** 2).sum(-1)))
    d = np.stack(d, -1)
    blizko = d.argmin(-1)
    t = np.zeros(bila.shape, int)
    for k, b in enumerate(body):
        volne = k >= 12              # regiony na okraji výřezu mají v Maďarsku jen malý sytý střed
        s, _ = ndi.label(ndi.binary_erosion((blizko == k) & (d[..., k] < (16 if volne else 9)), kruh(2 if volne else 5)))
        cisla = set().union(*(np.unique(s[y - 8:y + 9, x - 8:x + 9]) for x, y in b)) - {0}
        t[np.isin(s, list(cisla)) & (barva == SKUPINA[k + 1])] = k + 1
        for x, y in b:               # i malý oddělený kus, ve kterém leží bod
            m = np.s_[y - 2:y + 3, x - 2:x + 3]
            t[m] = np.where(barva[m] == SKUPINA[k + 1], k + 1, t[m])
    # části úplně oddělené nevybarvenými obcemi: region podle barvy, když se blíží barvě některého středu
    s, n = ndi.label(barva > 0)
    maji = set(np.unique(s[t > 0]))
    for c in set(range(1, n + 1)) - maji:
        m = s == c
        if m.sum() > 20 and np.median(d[m].min(-1)) < 9:
            t[m] = np.bincount(blizko[m]).argmax() + 1
    # zaplavení od sytých pixelů k bledým
    bledost = 100 - np.hypot(F[..., 1], F[..., 2]) + bila * 200
    H, W = t.shape
    q, n = [], 0
    for y, x in zip(*np.nonzero(ndi.binary_dilation(t == 0) & (t > 0))):
        q.append((bledost[y, x], n, y, x))
        n += 1
    heapq.heapify(q)
    while q:
        e, _, y, x = heapq.heappop(q)
        for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= v < H and 0 <= u < W and t[v, u] == 0 and barva[v, u] in (0, SKUPINA[t[y, x]]):
                t[v, u] = t[y, x]
                heapq.heappush(q, (max(e, bledost[v, u]), n, v, u))
                n += 1
    for g in (1, 2, 3):
        chybi = (barva == g) & (t == 0)
        t[chybi] = t[nejblizsi((t > 0) & (SKUPINA[t] == g))][chybi]
    return t, bila, barva > 0


def zpresni(t, bila, obce, K):
    """Přiloží nalezené hranice k hranicím obcí; vrací polynom 3. stupně (x, y) v TM mapy → pixely výřezu."""
    u = np.where(bila, 99, t)
    h = np.zeros(t.shape, bool)
    for osa in (0, 1):
        r = np.roll(u, 1, osa)
        h |= (u != r) & (u > 0) & (r > 0)
    h[:3] = h[-3:] = h[:, :3] = h[:, -3:] = False
    cil = np.argwhere(h)[:, ::-1].astype(float)
    xy = np.unique(np.round(shapely.get_coordinates(shapely.segmentize(obce.boundary.values, 600))), axis=0)
    P = P0 = clen(*xy.T) @ K - [VYREZ[0], VYREZ[2]]
    cil = cil[cKDTree(P).query(cil)[0] < 12]                 # jen hranice uvnitř Maďarska
    for i in range(15):
        dalka, j = cKDTree(P).query(cil)
        ok = dalka < max(2.0, 6 - i * 0.4)
        K3 = np.linalg.lstsq(clen3(*xy[j[ok]].T), cil[ok], rcond=None)[0]
        P = clen3(*xy.T) @ K3
    print(f"zpřesnění podle hranic obcí: posun nejvíc {np.hypot(*(P - P0).T).max():.1f} px")
    return K3


def main():
    Image.MAX_IMAGE_PIXELS = None
    a = np.asarray(Image.open(SOUBOR).convert("RGB"))[::ZMENSENI, ::ZMENSENI].astype(float)
    K = georeference()
    t, bila, barevne = regiony(a, K)
    ku = gpd.read_file(MAPA.REGIONY_GPKG, layer="KU_navrh").to_crs(MAPA.TM)
    K3 = zpresni(t, bila, ku.geometry, K)
    jmena = list(SEMENA)
    H, W = t.shape
    radky = []
    for g in ku.geometry:
        g = shapely.transform(g, lambda c: clen3(c[:, 0], c[:, 1]) @ K3)
        uvnitr = g.buffer(-1.2)                    # bez pixelů na samé hranici
        g = uvnitr if uvnitr.area > 8 else g
        x0, y0 = np.maximum(np.floor(g.bounds[:2]).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(g.bounds[2:]).astype(int) + 1, [W, H])
        maska = Image.new("1", (int(x1 - x0), int(y1 - y0)), 0)
        kresli = ImageDraw.Draw(maska)
        for cast in getattr(g, "geoms", [g]):
            kresli.polygon([(x - x0, y - y0) for x, y in cast.exterior.coords], fill=1)
            for dira in cast.interiors:
                kresli.polygon([(x - x0, y - y0) for x, y in dira.coords], fill=0)
        m = np.asarray(maska, bool)
        px = t[y0:y1, x0:x1][m & barevne[y0:y1, x0:x1]]
        px = px[px > 0]
        if len(px) < max(3, 0.3 * m.sum()):
            radky.append(("", np.nan, "", np.nan, 0))
            continue
        c = np.bincount(px, minlength=len(jmena) + 1)[1:] / len(px)
        i, j = np.argsort(c)[::-1][:2]
        radky.append((jmena[i], round(c[i], 2), jmena[j] if c[j] else "", round(c[j], 2), len(px)))
    vys = ku[["KOD", "NAZEV", "OKRES", "OBVOD", "region"]].copy()
    vys[["Borsos", "Borsos_podil", "Borsos_2", "Borsos_2_podil", "Borsos_pixelu"]] = pd.DataFrame(radky, index=vys.index)
    vys.to_csv(MAPA.SEZNAMY / "cteni_map_KU_vse.csv", index=False)
    s = vys["Borsos"].value_counts().to_frame("obcí")
    s["km2"] = (ku.area.groupby(vys["Borsos"]).sum() / 1e6).round(0)
    print(s.to_string())
    print(f"bez údaje: {(vys['Borsos'] == '').sum()} obcí; podíl pod 0,6: {(vys['Borsos_podil'] < .6).sum()}")


if __name__ == "__main__":
    main()
