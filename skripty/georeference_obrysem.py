#!/usr/bin/env python3
"""Georeference přehledných map celé Moravy a Čech podle obrysu země (místní pomůcka; skeny map v gitu nejsou).

Mapa má na bílém pozadí nakreslenou zemskou hranici. Body hranice z OpenStreetMap (gis/osm_historicke_zeme/) se
postupně přikládají k nejbližším bodům vnějšího obrysu na mapě, dokud se afinní převod S-JTSK → pixel neustálí.
Výsledek zapíše do mapy/<mapa>/gis/georeference_zdrojovych_map.json: M (převod), rozlišení a odchylky obrysu v metrech.

Spuštění z kořene projektu:  .venv/bin/python -I skripty/georeference_obrysem.py
"""
from pathlib import Path
import json
import sys
import warnings
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import katalog
import uzemi

Image.MAX_IMAGE_PIXELS = None
warnings.filterwarnings("ignore", message="Tag data larger")
# mapa projektu, klíč, soubor, název, země, obdélník s obrysem země (podíly šířky a výšky obrázku), nejtmavší pozadí,
# bod na bílém pozadí u obrysu (podíl šířky a výšky)
MAPY = [
    ("morava", "malach_valka",
     "mapy_hranic/malach_valka_2015/Malach_Valka_2015_etnograficka_rajonizace_Moravy_a_Slezska_600dpi.png",
     "R. Malach, M. Válka: Etnografická rajonizace Moravy a Slezska (MU 2015)",
     ["Morava", "České Slezsko"], (.1406, .1528, .865, .9116), 235, (.0812, .1456)),
    ("morava", "jerabek", "mapy_hranic/nulk_lidovakultura_cz/mapa_regiony_morava.jpg",
     "R. Jeřábek, K. Zpěvák: Národopisné oblasti Moravy a Slezska (NÚLK)",
     ["Morava", "České Slezsko"], (.0675, .0217, .977, .9795), 150, (.0625, .13)),
    ("cesko", "vareka", "mapy_hranic/nulk_lidovakultura_cz/mapa_regiony_cechy_2.jpg",
     "J. Vařeka, K. Zpěvák: Národopisné oblasti v Čechách (NÚLK)",
     ["Čechy"], (.1094, .0044, .9625, .976), 150, (.0625, .132)),
]


def body_obrysu(g, krok=500):
    p = max(getattr(g, "geoms", [g]), key=lambda x: x.area).exterior
    return np.array([p.interpolate(d).coords[0][:2] for d in np.arange(0, p.length, krok)])


def prilozit(P, box, Q, podil=.9):
    """Afinní převod bodů P (metry) na body Q (pixely); začíná z obdélníků, pak opakuje nejbližší bod + nejmenší čtverce."""
    x0, y0, x1, y1 = box
    a, b = P.min(axis=0), P.max(axis=0)
    sx, sy = (x1 - x0) / (b[0] - a[0]), (y1 - y0) / (b[1] - a[1])
    M = np.array([[sx, 0], [0, -sy], [x0 - a[0] * sx, y1 + a[1] * sy]])
    strom, A = cKDTree(Q), np.c_[P, np.ones(len(P))]
    for _ in range(300):
        d, j = strom.query(A @ M)
        ok = d <= np.quantile(d, podil)
        novy = np.linalg.lstsq(A[ok], Q[j[ok]], rcond=None)[0]
        posun = np.abs(A @ novy - A @ M).max()
        M = novy
        if posun < .01:
            break
    return M, strom.query(A @ M)[0]


def main():
    zeme = uzemi.historicke_zeme()
    vysledky = {}
    for kod, klic, soubor, nazev, casti, box, prah, pozadi in MAPY:
        im = Image.open(katalog.ROOT / soubor).convert("RGB")
        v = np.array([im.width, im.height])
        svetle = np.asarray(im).min(axis=2) > prah
        lab, _ = ndi.label(svetle)
        ven = lab == lab[int(pozadi[1] * v[1]), int(pozadi[0] * v[0])]      # bílá plocha kolem země
        y, x = np.nonzero(ndi.binary_dilation(ven) & ~ven)
        b = np.array(box) * np.r_[v, v]
        u = (x > b[0] - 40) & (x < b[2] + 40) & (y > b[1] - 40) & (y < b[3] + 40)
        M, d = prilozit(body_obrysu(zeme.loc[casti].union_all()), b, np.c_[x[u], y[u]].astype(float))
        px_m = np.sqrt(abs(np.linalg.det(M[:2])))
        vysledky.setdefault(kod, {})[klic] = {
            "soubor": soubor, "nazev": nazev, "crs": "EPSG:5514", "M": M.tolist(), "px_na_km": round(px_m * 1000, 2),
            "median_m": int(np.median(d) / px_m), "p90_m": int(np.quantile(d, .9) / px_m)}
        print(f"{klic}: {px_m * 1000:.1f} px/km, odchylka obrysu: medián {np.median(d) / px_m:.0f} m, 90 % do {np.quantile(d, .9) / px_m:.0f} m")
    for kod, r in vysledky.items():
        (katalog.MAPY / kod / "gis/georeference_zdrojovych_map.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
