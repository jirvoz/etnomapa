#!/usr/bin/env python3
"""Detailní mapy ke sporným územím.

Pro každé sporné území vykreslí do sporne_body/mapy/:
  <bod>_0_navrh.png         – zařazení katastrů v mapě (katastry území tučně)
  <bod>_1_plocek.png        – výřez Plockovy mapy (2002) s hranicemi katastrů
  <bod>_2_malach_valka.png  – výřez mapy Malach–Válka 2015
  <bod>_3_jmk.png           – výřez Tematického atlasu JMK 2017 (jen kde mapa sahá)
  <bod>_4_jerabek.png       – výřez Jeřábkovy mapy národopisných oblastí

Výřezy zdrojových map jsou chráněná díla: jen pro vlastní studium, NEPATŘÍ na web.
Georeference (afinní transformace TM -> pixely) je v gis/georeference_zdrojovych_map.json;
přesnost zhruba 150-400 m, hranice ve zdrojových mapách jsou navíc generalizované.

Spuštění z kořene projektu:  .venv/bin/python -I skripty/sporne_mapy.py [bod ...]
"""
import json
import pathlib
import sys

import geopandas as gpd
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.patches import Patch
from PIL import Image
from shapely.ops import transform
import warnings

warnings.filterwarnings("ignore")

Image.MAX_IMAGE_PIXELS = None
ROOT = pathlib.Path(__file__).resolve().parent.parent
G = ROOT / "gis/podklad_mapy_TM.gpkg"
OUT = ROOT / "sporne_body/mapy"
GEO = json.loads((ROOT / "gis/georeference_zdrojovych_map.json").read_text())

BARVY = {"Podluží": "#de7565", "Hanácké Slovácko": "#62b3a4", "Kyjovsko": "#9cc565", "Strážnicko": "#7aa0d8",
         "Uherskohradišťsko": "#efd04f", "Uherskobrodsko": "#e99b45", "Horňácko": "#b385c4",
         "Moravské Kopanice": "#a08064", "Luhačovské Zálesí": "#e68aae"}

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

_v = {}


def vrstva(n):
    if n not in _v:
        _v[n] = gpd.read_file(G, layer=n)
    return _v[n]


def okno(obce, okraj_km):
    ku = vrstva("ku")
    m = np.zeros(len(ku), bool)
    for o in obce:
        if isinstance(o, str) and o.startswith("@"):
            mm = (ku["region"] == o[1:]).values
        elif isinstance(o, tuple):
            mm = ((ku["OBEC"] == o[0]) & (ku["OKRES"] == o[1])).values
        else:
            mm = (ku["OBEC"] == o).values
        if not mm.any():
            print("   ! obec nenalezena:", o)
        m |= mm
    b = ku[m].total_bounds
    k = okraj_km * 1000
    return (b[0] - k, b[1] - k, b[2] + k, b[3] + k), set(ku[m]["KOD"].astype(str))


def popis(n):
    return n.replace(" u ", "\nu ").replace(" nad ", "\nn. ").replace(" pod ", "\np. ").replace(" na ", "\nna ")


def navrh(kod, titul, bb, vyber):
    ku = vrstva("ku").cx[bb[0]:bb[2], bb[1]:bb[3]].copy()
    ku["region"] = ku["region"].fillna("")
    ku["sporne"] = ku["sporne"].fillna("")
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    S = 12.0
    HL = 1.15  # výška záhlaví v palcích
    VY = S * h / w + HL
    fig = plt.figure(figsize=(S, VY), dpi=150)
    ax = fig.add_axes([0, 0, 1, (S * h / w) / VY])
    ku[ku["region"] == ""].plot(ax=ax, color="#f1efe9", edgecolor="#b9b4a8", linewidth=0.4)
    for r, c in BARVY.items():
        d = ku[ku["region"] == r]
        if len(d):
            d.plot(ax=ax, color=c, edgecolor="#5c5a55", linewidth=0.45, alpha=0.92)
    ku["prechod"] = ku["prechod"].fillna("")
    pr = ku[(ku["prechod"] != "") & (ku["prechod"] != "po roce 1945")]
    if len(pr):
        pr.plot(ax=ax, facecolor="none", edgecolor="#2b2b2b", hatch="///", linewidth=0.0, alpha=0.6)
    n45 = ku[ku["prechod"] == "po roce 1945"]
    if len(n45):
        n45.plot(ax=ax, facecolor="none", edgecolor="#2b2b2b", hatch="..", linewidth=0.0, alpha=0.7)
    vrstva("regiony").boundary.plot(ax=ax, color="#1c1c1c", linewidth=1.9)
    try:
        vrstva("okresy").boundary.plot(ax=ax, color="#7b2fa0", linewidth=0.9, linestyle=(0, (6, 3)), alpha=0.8)
    except Exception:
        pass
    vrstva("reky").cx[bb[0]:bb[2], bb[1]:bb[3]].plot(ax=ax, color="#3f8fd0", linewidth=0.7, alpha=0.7)
    vrstva("staty").query("kod == 'CZ'").boundary.plot(ax=ax, color="#c0392b", linewidth=1.6)
    for r in ku.itertuples():
        p = r.geometry.representative_point()
        if not (bb[0] < p.x < bb[2] and bb[1] < p.y < bb[3]):
            continue
        tucne = str(r.KOD) in vyber
        ax.text(p.x, p.y, popis(r.NAZEV), fontsize=7.4 if tucne else 6.4, ha="center", va="center",
                fontweight="bold" if tucne else "normal", color="#111" if r.region else "#6d6a63", linespacing=0.9,
                path_effects=[pe.withStroke(linewidth=1.8, foreground="white", alpha=0.8)], zorder=6)
    ax.set_xlim(bb[0], bb[2]); ax.set_ylim(bb[1], bb[3]); ax.set_aspect("equal"); ax.axis("off")
    # měřítko 5 km
    x0, y0 = bb[0] + 0.03 * w, bb[1] + 0.03 * h
    ax.plot([x0, x0 + 5000], [y0, y0], color="#111", linewidth=3, solid_capstyle="butt", zorder=8)
    ax.text(x0 + 2500, y0 + 0.012 * h, "5 km", ha="center", fontsize=8, zorder=8,
            path_effects=[pe.withStroke(linewidth=2, foreground="white")])
    # tiráž: zdroje dat podle licencí
    ax.text(bb[2] - 0.006 * w, bb[1] + 0.008 * h,
            "Podkladová data: ČÚZK, 2026 (RÚIAN a ZABAGED®, CC BY 4.0; upraveno: výběr, generalizace)\n"
            "Mapa © 2026 Etnomapa Kosárky.cz, CC BY-NC 4.0 · licence a podmínky: etnomapa.kosarky.cz/#licence",
            ha="right", va="bottom", fontsize=5.6, color="#444", zorder=8, linespacing=1.3,
            path_effects=[pe.withStroke(linewidth=1.8, foreground="white", alpha=0.85)])
    reg = [r for r in BARVY if (ku["region"] == r).any()]
    hnd = [Patch(facecolor=BARVY[r], edgecolor="#5c5a55", label=r) for r in reg]
    hnd += [Patch(facecolor="white", edgecolor="#2b2b2b", hatch="///", label="přechodné pásmo"),
            Patch(facecolor="white", edgecolor="#2b2b2b", hatch="..", label="tradice po roce 1945"),
            Patch(facecolor="#f1efe9", edgecolor="#b9b4a8", label="mimo vymezení v mapě")]
    fig.text(0.006, 1 - 0.07 / VY, f"{titul} – zařazení v mapě po katastrech", fontsize=11, fontweight="bold", va="top")
    fig.text(0.006, 1 - 0.34 / VY, "tučně: katastry sporného území · černě: hranice podregionů v mapě · "
             "fialově čárkovaně: okresy · červeně: státní hranice", fontsize=7.5, va="top", color="#333")
    fig.legend(handles=hnd, loc="upper left", ncol=len(hnd), fontsize=7.2, frameon=False, columnspacing=1.0,
               handlelength=1.4, bbox_to_anchor=(0.0, 1 - 0.56 / VY))
    fig.savefig(OUT / f"{kod}_0_navrh.png", dpi=150)
    plt.close(fig)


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
        navrh(kod, titul, bb, vyber)
        hot = []
        for i, klic in enumerate(["plocek", "malach_valka", "jmk", "jerabek"], 1):
            if prekryv(kod, i, klic, titul, bb, vyber):
                hot.append(klic)
        print("   překryvy:", ", ".join(hot))


if __name__ == "__main__":
    main()
