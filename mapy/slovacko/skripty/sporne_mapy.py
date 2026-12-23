#!/usr/bin/env python3
"""Detailní mapy ke sporným územím.

Pro každé sporné území vykreslí do sporne_body/mapy/ (cesty jsou od složky mapy mapy/slovacko/):
  <bod>_0_navrh.png         – zařazení katastrů v mapě (katastry území tučně)
  <bod>_1_plocek.png        – výřez Plockovy mapy (2002) s hranicemi katastrů
  <bod>_2_malach_valka.png  – výřez mapy Malach–Válka 2015
  <bod>_3_jmk.png           – výřez Tematického atlasu JMK 2017 (jen kde mapa sahá)
  <bod>_4_jerabek.png       – výřez Jeřábkovy mapy národopisných oblastí

Výřezy zdrojových map jsou chráněná díla: jen pro vlastní studium, NEPATŘÍ na web.
Georeference (afinní transformace TM -> pixely) je v gis/georeference_zdrojovych_map.json;
přesnost zhruba 150-400 m, hranice ve zdrojových mapách jsou navíc generalizované.

Výběr katastrů a kresbu detailu má společný modul skripty/sporna_uzemi.py.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/slovacko/skripty/sporne_mapy.py [bod ...]
"""
import json
import pathlib
import sys

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from PIL import Image
from shapely.ops import transform
import warnings

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "skripty"))
import katalog
import sporna_uzemi
from katalog import ROOT
from sporna_uzemi import popis

warnings.filterwarnings("ignore")

Image.MAX_IMAGE_PIXELS = None
MAPA = katalog.mapa_skriptu(__file__)
OUT = MAPA.SPORNE / "mapy"
GEO = json.loads((MAPA.GIS / "georeference_zdrojovych_map.json").read_text())

# bod -> (titulek, obce určující výřez [(obec, okres) nebo obec], okraj v km)
BODY = {
    "01_veselsko_ostrozsko": ("Veselsko a Ostrožsko", [
        "Veselí nad Moravou", "Vnorovy", "Kněždub", "Hroznová Lhota", "Tvarožná Lhota", "Kozojídky", "Žeraviny",
        "Tasov", "Moravský Písek", "Uherský Ostroh", "Ostrožská Nová Ves", "Ostrožská Lhota",
        "Blatnice pod Svatým Antonínkem", "Blatnička", "Hluk", "Strážnice", ("Petrov", "Hodonín"), "Sudoměřice",
        "Radějov", "Rohatec"], 2.5),
    "02_strani_brezova_kopanice": ("Strání, Březová, Lopeník a Kopanice", [
        "Strání", ("Březová", "Uherské Hradiště"), "Lopeník", "Bystřice pod Lopeníkem", "Starý Hrozenkov", "Žítková",
        "Vápenice", "Vyškovec", "Korytná", "Horní Němčí"], 3),
    "03_podluzi_hanacke_slovacko": ("Rozhraní Podluží a Hanáckého Slovácka", [
        "Velké Bílovice", "Moravský Žižkov", "Čejkovice", "Nový Poddvorov", "Starý Poddvorov", "Rakvice", "Podivín",
        "Ladná", "Prušánky", ("Josefov", "Hodonín"), "Dolní Bojanovice", "Mutěnice", "Velké Pavlovice"], 2.5),
    "04_bojkovsko_slavicinsko": ("Bojkovsko, Slavičínsko a Vlachovsko", [
        "Bojkovice", "Pitín", "Hostětín", "Komňa", "Nezdenice", "Záhorovice", ("Šumice", "Uherské Hradiště"), "Slavičín",
        ("Rokytnice", "Zlín"), ("Šanov", "Zlín"), "Bohuslavice nad Vláří", "Vlachovice", "Vlachova Lhota", "Křekov",
        "Haluzice", ("Lipová", "Zlín"), "Rudimov", "Petrůvka", "Slopné"], 3),
    "05_luhacovske_zalesi": ("Luhačovské Zálesí", ["@Luhačovské Zálesí"], 4),
    "06_podchribi": ("Podhůří Chřibů a Bzenecko", [
        "Osvětimany", ("Medlovice", "Uherské Hradiště"), ("Stříbrnice", "Uherské Hradiště"), ("Újezdec", "Uherské Hradiště"), ("Vážany", "Uherské Hradiště"),
        ("Ořechov", "Uherské Hradiště"), "Hostějov", "Domanín", "Syrovín", "Těmice", "Žeravice", "Ježov", "Buchlovice",
        "Stupava", "Staré Hutě", "Bzenec", "Moravský Písek", "Polešovice"], 2.5),
    "07_zapad_podluzi": ("Západ Podluží: Valticko, Lednice, Břeclav", [
        "Valtice", "Lednice", "Hlohovec", "Břeclav", "Podivín", "Ladná", "Bulhary", "Přítluky", "Lanžhot"], 2.5),
    "08_hodonin_mutensko": ("Hodonín, Rohatec a Mutěnsko-Hovoransko", [
        "Hodonín", "Rohatec", "Ratíškovice", "Dubňany", "Mutěnice", "Hovorany", "Čejč", ("Terezín", "Hodonín"),
        ("Karlín", "Hodonín"), "Šardice", "Lužice", "Mikulčice", "Vacenovice", "Milotice"], 2.5),
    "09_korycansko": ("Koryčansko", ["Koryčany"], 4),
    "10_zapadni_okraj": ("Západní okraj: Hustopečsko, Kloboucko, Ždánicko", [
        "Hustopeče", "Starovice", "Starovičky", "Kurdějov", "Nikolčice", "Diváky", "Boleradice", "Šakvice", "Zaječí",
        "Klobouky u Brna", "Ždánice", "Dambořice", "Žarošice", "Archlebov", "Želetice", "Bořetice", "Krumvíř"], 3),
    "11_severni_okraj": ("Severní okraj: Napajedelsko", [
        "Napajedla", "Halenkovice", "Žlutava", "Spytihněv", ("Pohořelice", "Zlín"), ("Komárov", "Zlín"), "Topolná",
        ("Bílovice", "Uherské Hradiště"), "Nedachlebice", "Otrokovice", "Březolupy", "Šarovy"], 3),
}

SU = sporna_uzemi.Sporna(MAPA, [])
vrstva, okno = SU.vrstva, SU.okno


def tm2px(M):
    M = np.asarray(M)
    return lambda x, y, z=None: (M[0, 0] * np.asarray(x) + M[1, 0] * np.asarray(y) + M[2, 0],
                                 M[0, 1] * np.asarray(x) + M[1, 1] * np.asarray(y) + M[2, 1])


_t = {}


def tr(n, klic):
    if (n, klic) not in _t:
        g = vrstva(n).copy()
        f = tm2px(GEO[klic]["M"])
        g["geometry"] = [transform(f, x) for x in g.geometry]
        _t[(n, klic)] = g
    return _t[(n, klic)]


_im = {}


def prekryv(kod, poradi, klic, titul, bb, vyber):
    g = GEO[klic]
    if klic not in _im:
        if not (ROOT / g["soubor"]).exists():
            print(f"! chybí sken {g['soubor']} – překryv se vynechá")
            _im[klic] = None
        else:
            _im[klic] = Image.open(ROOT / g["soubor"]).convert("RGB")
    im = _im[klic]
    if im is None:
        return False
    f = tm2px(g["M"])
    xs, ys = zip(*[tuple(map(float, f(x, y))) for x in (bb[0], bb[2]) for y in (bb[1], bb[3])])
    x0, x1, y0, y1 = int(min(xs)), int(max(xs)), int(min(ys)), int(max(ys))
    cx0, cx1, cy0, cy1 = max(0, x0), min(im.width, x1), max(0, y0), min(im.height, y1)
    if klic == "jmk":
        cx1 = min(cx1, 4350)  # pravý okraj mapového pole
    if cx1 - cx0 < 0.6 * (x1 - x0) or cy1 - cy0 < 0.6 * (y1 - y0):
        return False  # mapa výřez nepokrývá
    crop = im.crop((cx0, cy0, cx1, cy1))
    w, h = crop.size
    S = 12.0
    fig = plt.figure(figsize=(S, S * h / w + 0.55), dpi=150)
    ax = fig.add_axes([0, 0, 1, (S * h / w) / (S * h / w + 0.55)])
    ax.imshow(np.asarray(crop), extent=(cx0, cx1, cy1, cy0), interpolation="lanczos")
    ku = tr("ku", klic).cx[cx0:cx1, cy0:cy1]
    ku.boundary.plot(ax=ax, color="#101010", linewidth=0.5, alpha=0.7)
    reg = tr("regiony", klic)
    reg.boundary.plot(ax=ax, color="white", linewidth=3.4, alpha=0.9)
    reg.boundary.plot(ax=ax, color="#000000", linewidth=1.5, linestyle=(0, (5, 2)))
    tr("staty", klic).query("kod == 'CZ'").boundary.plot(ax=ax, color="#1f4fd8", linewidth=1.0, alpha=0.85)
    for r in ku.itertuples():
        p = r.geometry.representative_point()
        if not (cx0 < p.x < cx1 and cy0 < p.y < cy1):
            continue
        tucne = str(r.KOD) in vyber
        ax.text(p.x, p.y, popis(r.NAZEV), fontsize=7.2 if tucne else 6.2, ha="center", va="center",
                fontweight="bold" if tucne else "normal", color="#000", linespacing=0.9,
                path_effects=[pe.withStroke(linewidth=2.0, foreground="white", alpha=0.85)], zorder=6)
    ax.set_xlim(cx0, cx1); ax.set_ylim(cy1, cy0); ax.axis("off")
    fig.text(0.006, 0.995, f"{titul} – {g['nazev']}", fontsize=10, fontweight="bold", va="top")
    fig.text(0.006, 0.995 - 0.3 / (S * h / w + 0.55),
             f"tence: hranice katastrů · čárkovaně: hranice podregionů v mapě · modře: státní hranice · přesnost překryvu asi "
             f"{max(200, int(round(g['rms_m'] * 1.5, -2)))} m · chráněné dílo, jen pro vlastní studium",
             fontsize=7.2, va="top", color="#333")
    fig.savefig(OUT / f"{kod}_{poradi}_{klic}.png", dpi=150)
    plt.close(fig)
    return True


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    chci = sys.argv[1:] or list(BODY)
    for kod in chci:
        titul, obce, okraj = BODY[kod]
        bb, vyber = okno(obce, okraj)
        print(f"{kod}: {(bb[2]-bb[0])/1000:.0f} × {(bb[3]-bb[1])/1000:.0f} km, {len(vyber)} katastrů")
        SU.detail(kod, titul, bb, vyber, popisy_vse=True, legenda_pevna=True)
        hot = []
        for i, klic in enumerate(["plocek", "malach_valka", "jmk", "jerabek"], 1):
            if prekryv(kod, i, klic, titul, bb, vyber):
                hot.append(klic)
        print("   překryvy:", ", ".join(hot))


if __name__ == "__main__":
    main()
