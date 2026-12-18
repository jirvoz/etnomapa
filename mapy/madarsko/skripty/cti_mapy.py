#!/usr/bin/env python3
"""Strojové čtení mapy B. Borsose (A magyar népi kultúra régiói, Magyarország Nemzeti Atlasza – Állam és nemzet, 2024, s. 100)
po obcích (místní pomůcka k vedení hranic; sken mapy ani plné čtení do gitu nepatří).

Mapa je georeferencovaná podle 23 měst (bod města na mapě a jeho zeměpisné souřadnice, `BODY`): polynom 2. stupně z místního
příčného Mercatoru mapy na pixely, střední odchylka asi 5 px (1 km). Barvy mapy se roztřídí do středních regionů podle vzorků
odebraných kolem bodů v `SEMENA` (vzdálenost v prostoru Lab, světlost s poloviční vahou; nevybarvené, šedé a tmavé pixely
se nepočítají). Obec dostane region, který pokrývá největší část jejích vybarvených pixelů. Nevybarvené obce (na mapě bílé:
v letech 1880–1910 v nich bylo méně než 20 % obyvatel s maďarskou mateřštinou) zůstanou bez údaje.

Výstup: seznamy_obci/cteni_map_KU_vse.csv (KOD, NAZEV, OKRES, OBVOD, Borsos = region, Borsos_podil = jeho podíl, Borsos_2 a
Borsos_2_podil = druhý nejčastější region, Borsos_pixelu = počet vybarvených pixelů) – jen místně.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/madarsko/skripty/cti_mapy.py   (předtím navrh_regionu.py)
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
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
    "Dél-Dunántúl": [(17.80, 46.36), (17.80, 46.05), (18.28, 46.63), (17.45, 46.55), (18.10, 45.88)],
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
VAHY = np.array([0.5, 1.0, 1.0])     # váhy L, a, b
MEZ = 22                             # nejdál od vzorku regionu (v Lab s vahami), jinak pixel není vybarvený
LEM = 5                              # poloměr otevření v px zmenšeného obrázku (asi 1 km)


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


def georeference():
    """Polynom 2. stupně: (x, y) v TM mapy → pixely zmenšeného obrázku."""
    b = np.array(list(BODY.values()))
    x, y = MAPA.lon_lat(b[:, 0], b[:, 1])
    K = np.linalg.lstsq(clen(x, y), b[:, 2:], rcond=None)[0]
    r = np.hypot(*(clen(x, y) @ K - b[:, 2:]).T)
    print(f"georeference: {len(b)} bodů, střední odchylka {np.sqrt((r ** 2).mean()):.1f} px, nejvíc {r.max():.1f} px ({list(BODY)[r.argmax()]})")
    return K / ZMENSENI


def tridy(a, K):
    """Číslo regionu (pořadí v SEMENA) pro každý pixel, 255 = nevybarveno."""
    L = lab(a / 255.0)
    stredy = []
    for jmeno, body in SEMENA.items():
        x, y = MAPA.lon_lat(*np.array(body).T)
        vz = []
        for px, py in clen(x, y) @ K:
            w = L[int(py) - 12:int(py) + 13, int(px) - 12:int(px) + 13].reshape(-1, 3)
            vz.append(w[(w[:, 0] > 45) & (np.hypot(w[:, 1], w[:, 2]) > 18)])
        stredy.append(np.median(np.vstack(vz), axis=0))
    d = np.stack([(((L - s) * VAHY) ** 2).sum(-1) for s in stredy], -1)
    t = d.argmin(-1).astype(np.uint8)
    vybarveno = (np.hypot(L[..., 1], L[..., 2]) > 15) & (L[..., 0] > 40) & (np.sqrt(d.min(-1)) < MEZ)
    t = np.where(vybarveno, t, 255)
    # na rozhraní dvou regionů přechází mapa plynule z jedné barvy do druhé a mezi nimi vzniká úzký lem barvy, která
    # připomíná třetí region; lemy užší než asi 2 km se odstraní a pixely dostanou nejbližší zbylý region
    kruh = np.hypot(*np.mgrid[-LEM:LEM + 1, -LEM:LEM + 1]) <= LEM
    cista = np.full(t.shape, 255, np.uint8)
    for k in range(len(SEMENA)):
        cista[ndi.binary_opening(t == k, kruh)] = k
    nejbl = ndi.distance_transform_edt(cista == 255, return_distances=False, return_indices=True)
    return np.where(t < 255, cista[tuple(nejbl)], 255)


def main():
    Image.MAX_IMAGE_PIXELS = None
    a = np.asarray(Image.open(SOUBOR).convert("RGB"))[::ZMENSENI, ::ZMENSENI].astype(float)
    K = georeference()
    t = tridy(a, K)
    ku = gpd.read_file(MAPA.REGIONY_GPKG, layer="KU_navrh").to_crs(MAPA.TM)
    jmena = list(SEMENA)
    radky = []
    for g in ku.geometry:
        g = shapely.transform(g, lambda c: clen(c[:, 0], c[:, 1]) @ K)
        x0, y0 = np.floor(g.bounds[:2]).astype(int)
        x1, y1 = np.ceil(g.bounds[2:]).astype(int)
        maska = Image.new("1", (x1 - x0 + 1, y1 - y0 + 1), 0)
        kresli = ImageDraw.Draw(maska)
        for cast in getattr(g, "geoms", [g]):
            kresli.polygon([(x - x0, y - y0) for x, y in cast.exterior.coords], fill=1)
            for dira in cast.interiors:
                kresli.polygon([(x - x0, y - y0) for x, y in dira.coords], fill=0)
        px = t[y0:y1 + 1, x0:x1 + 1][np.asarray(maska, bool)]
        px = px[px < 255]
        if not len(px):
            radky.append(("", np.nan, "", np.nan, 0))
            continue
        c = np.bincount(px, minlength=len(jmena)) / len(px)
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
