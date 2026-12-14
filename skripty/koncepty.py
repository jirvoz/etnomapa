#!/usr/bin/env python3
"""Koncepty vzhledu mapy Slovácka (náhledy A3, vektorově PDF/SVG + PNG).

Spuštění z kořene projektu:
    .venv/bin/python -I skripty/koncepty.py            # všechny
    .venv/bin/python -I skripty/koncepty.py A C        # jen vybrané (A–M)

Hranice podregionů jsou PRACOVNÍ (viz skripty/navrh_regionu.py); koncepty slouží k výběru vzhledu.
"""
import sys
import math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import geopandas as gpd
import shapely
from shapely.geometry import box, Point
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon as MplPolygon
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgb, LinearSegmentedColormap
from koncepty_spolecne import *  # noqa: F401,F403
from koncepty_spolecne import (nacti, osy_mapy, osy_volne, kresli, okno, vyhlad, vyhlad2, stinovani, stin_rgba,
                               Popisovac, HALO, zkrat, meritko_graficke, ruzice,
                               papir, uloz, mm, LL2TM, REGIONY, LEGENDA,
                               OKOLI, STATY_POPIS, popisy_okrsku, sirka_mm, POPISY_NUTNE, PRECHODNE_REGIONY,
                               ZDROJE, blok, zalom)

A3 = (420, 297)
STRED = (-9750, -3600)        # střed Slovácka v lokálním TM
OKRESNI = {"Hodonín", "Břeclav", "Uherské Hradiště", "Zlín", "Kroměříž", "Vyškov", "Brno", "Vsetín"}
POZN = ("PRACOVNÍ NÁVRH (prosinec 2026) · hranice podle NÚLK 2000–2003, J. Klvani 1899/1918 a dalších pramenů · "
        "šrafa: přechodné pásmo nebo tradice přenesená po roce 1945")


def lon_lat(lon, lat):
    return LL2TM.transform(lon, lat)


def sidla_vyber(D, ax, jen_cz=False):
    s = D["sidla"]
    s = s[s.within(okno(ax))].copy()
    if jen_cz:
        s = s[s["stat"] == "CZ"]
    rad = {"city": 3, "town": 2, "village": 1}
    s["rad"] = s["place"].map(rad).fillna(1)
    s.loc[s["nazev"].isin(OKRESNI), "rad"] = 3
    s["vaha"] = s["rad"] * 1e6 + s["obyv"] + (s["region"] != "") * 3e5
    return s.sort_values("vaha", ascending=False)


# ---------------------------------------------------------------------- společné pro více konceptů
DVA_RADKY = {"Hanácké Slovácko": "HANÁCKÉ\nSLOVÁCKO", "Luhačovské Zálesí": "LUHAČOVSKÉ\nZÁLESÍ",
             "Moravské Kopanice": "MORAVSKÉ\nKOPANICE"}


def ztmav(barva, k=0.6):
    r, g, b = to_rgb(barva)
    return (r * k, g * k, b * k)


def zesvetli(barva, k=0.5):
    r, g, b = to_rgb(barva)
    return (r + (1 - r) * k, g + (1 - g) * k, b + (1 - b) * k)


def ctverec(ax, x, y, s, barva, okraj, z=8):
    """Barevný čtvereček legendy se středem (x, y) a stranou s (mm)."""
    ax.add_patch(FancyBboxPatch((x - s / 2, y - s / 2), s, s, boxstyle="round,pad=0,rounding_size=0.6", fc=barva,
                                ec=okraj, lw=0.5, zorder=z))


def jas(barva):
    r, g, b = to_rgb(barva)
    return 0.299 * r + 0.587 * g + 0.114 * b


def popis_reky(P, ax, D, nazev, frac, text=None, odsun=650, **kw):
    r = D["reky"][D["reky"]["nazev"] == nazev]
    if not len(r):
        return
    casti = [g.intersection(okno(ax)) for g in r.geometry.explode(index_parts=False)]
    casti = [c for g in casti for c in (g.geoms if g.geom_type.startswith("Multi") else [g]) if c.length > 0]
    if not casti:
        return
    g = max(casti, key=lambda c: c.length)
    d = g.length * frac
    p, p1, p2 = g.interpolate(d), g.interpolate(max(0, d - 1500)), g.interpolate(min(g.length, d + 1500))
    a = math.degrees(math.atan2(p2.y - p1.y, p2.x - p1.x))
    if a > 90: a -= 180
    if a < -90: a += 180
    ar = math.radians(a + 90)
    P.volny(p.x + odsun * math.cos(ar), p.y + odsun * math.sin(ar), text or nazev, rotation=a,
            rotation_mode="anchor", **kw)


def vyber_vrcholy(D, oblast, n=12, rozestup=8500):
    v = D["vrcholy"]
    v = v[v.within(oblast)].sort_values("vyska", ascending=False)
    out = []
    for _, r in v.iterrows():
        if all(r.geometry.distance(o.geometry) > rozestup for o in out):
            out.append(r)
        if len(out) >= n:
            break
    return out


def VALASSKO_HLEDAT(D, navic=None):
    """Parametry pro okoli_popisky: Valašsko se hledá i tam, kde se na výchozí místo nevejde (u všech konceptů).
    `navic` = další plochy, kterým se má popisek vyhnout (např. kopečky ve staré mapě)."""
    mimo = D["obrys"].buffer(600)
    return dict(hledat=25000, hledat_jen=("VALAŠSKO",), mimo=mimo if navic is None else mimo.union(navic), cr=D["cz"])


# kde smí ležet střed hledaného popisku okolní oblasti (lon0, lat0, lon1, lat1), aby nepřeskočil do jiné oblasti
OKOLI_OBLAST = {"VALAŠSKO": (17.66, 49.08, 18.60, 49.60)}


def okoli_popisky(P, ax, font, barva="#777", fs=8, staty=True, hledat=0, hledat_jen=None, jen=None, mimo=None, cr=None, **kw):
    """Popisky okolních oblastí. S `hledat` (m) se popisek, který na svém místě překáží nebo leží mimo výřez, posouvá
    po kružnicích kolem výchozího bodu, dokud nenajde volné místo uvnitř mapy, mimo plochu `mimo` (obrys Slovácka),
    u českých oblastí celé uvnitř `cr` a se středem v OKOLI_OBLAST. `hledat_jen` omezí hledání na vyjmenované
    popisky (ostatní se kreslí jen na svém místě), `jen` omezí, které popisky se kreslí vůbec."""
    for lon, lat, t, st in OKOLI:
        if jen is not None and t not in jen:
            continue
        x, y = lon_lat(lon, lat)
        text = "\u2009".join(t) if "\n" not in t else t
        if not hledat or (hledat_jen is not None and t not in hledat_jen):
            if okno(ax).contains(Point(x, y)):
                P.volny(x, y, text, fontsize=fs, family=font, color=barva, linespacing=1.1, **kw)
            continue
        kw2 = dict(kw, jen_kdyz_volno=True)
        oblast = None
        if t in OKOLI_OBLAST:
            a0, b0, a1, b1 = OKOLI_OBLAST[t]
            (ox0, oy0), (ox1, oy1) = lon_lat(a0, b0), lon_lat(a1, b1)
            oblast = box(ox0, oy0, ox1, oy1)
        kandidati = [(x, y)] + [(x + r * np.cos(a), y + r * np.sin(a)) for r in np.arange(1000, hledat + 1, 1000)
                                for a in np.radians(np.arange(0, 360, 15))]
        for cx, cy in kandidati:
            if oblast is not None and not oblast.contains(Point(cx, cy)):
                continue
            if not okno(ax).contains(Point(cx, cy)):
                continue
            tt = P.volny(cx, cy, text, fontsize=fs, family=font, color=barva, linespacing=1.1, zabrat=False, **kw2)
            if tt is None:
                continue
            b = P._bb(tt)
            (x0, y0), (x1, y1) = ax.transData.inverted().transform([(b[0], b[1]), (b[2], b[3])])
            bb = box(x0, y0, x1, y1)
            if (mimo is not None and mimo.intersects(bb)) or (cr is not None and st == "CZ" and not cr.contains(bb)):
                tt.remove()
                continue
            P.zaber(b)
            break
        else:
            print("   popisek okolí se nevešel:", t.replace("\n", " "))
    if staty:
        for lon, lat, t in STATY_POPIS:
            x, y = lon_lat(lon, lat)
            if okno(ax).contains(Point(x, y)):
                P.volny(x, y, t, fontsize=fs * 1.25, family=font, color=barva, **kw)


def spolecne_hranice(reg):
    """Společné hranice dvojic podregionů: {(a, b): čára}; kratší než 300 m se vynechají."""
    out = {}
    for i, a in enumerate(REGIONY):
        for b in REGIONY[i + 1:]:
            h = reg.loc[a, "geometry"].boundary.intersection(reg.loc[b, "geometry"].buffer(15))
            if h.is_empty or h.length < 300:
                continue
            h = shapely.line_merge(h) if h.geom_type == "MultiLineString" else h
            out[(a, b)] = h
    return out


# =====================================================================================
# A – „S rejstříkem“: na výšku, mapa se sítí 10 × 10 km a pod ní abecední rejstřík všech měst a dědin
#     s barvou podregionu a čtvercem sítě (kdo hledá svou dědinu, najde ji i její podregion)
# =====================================================================================
BARVY_A = {"Podluží": "#ee9d94", "Hanácké Slovácko": "#9ed2be", "Kyjovsko": "#f3d67c", "Strážnicko": "#a8c3ec",
           "Uherskohradišťsko": "#c5dc8c", "Uherskobrodsko": "#f2b37c", "Horňácko": "#c6a8e0",
           "Moravské Kopanice": "#c9b29b", "Luhačovské Zálesí": "#f0a8c8"}
SIT_KM = 10
SIT_PISMENA = "ABCDEFGHIJKLMN"
_CZ_ZAKLAD = {"á": "a", "ď": "d", "é": "e", "ě": "e", "í": "i", "ň": "n", "ó": "o", "ť": "t", "ú": "u", "ů": "u", "ý": "y"}
_CZ_ABECEDA = " abcčdefgh\x00ijklmnopqrřsštuvwxyzž"


def cesky_klic(s):
    """Klíč pro české abecední řazení (č, ř, š, ž a ch jsou samostatná písmena, čárky a kroužky až druhotně)."""
    t = s.lower().replace("ch", "\x00")
    return [_CZ_ABECEDA.find(_CZ_ZAKLAD.get(c, c)) for c in t if _CZ_ZAKLAD.get(c, c) in _CZ_ABECEDA], t


def prvni_pismeno(s):
    t = s.upper()
    if t.startswith("CH"):
        return "Ch"
    return _CZ_ZAKLAD.get(t[0].lower(), t[0].lower()).upper()


def koncept_A(D):
    W, H = A3[1], A3[0]
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor("white")
    okr, tit, pis = 8, 21, 3.6            # okraj stránky, titulní blok, proužek s písmeny sítě (mm)
    M = 350000
    mw, mh = W - 2 * okr, 200.0
    ym = H - okr - tit - pis - mh
    b = D["obrys"].bounds
    sm, vm = mw / 1000 * M, mh / 1000 * M
    x0, y1 = (b[0] + b[2]) / 2 - sm / 2 - 300, (b[1] + b[3]) / 2 + vm / 2
    ax = osy_mapy(fig, (okr, ym, mw, mh), (x0 + sm / 2, y1 - vm / 2), M, ramecek={"lw": 0.6, "barva": "#333"})
    ax.set_facecolor("#e7e6e2")
    ok = okno(ax)
    font, fnad = "Nimbus Sans Narrow", "URW Gothic"
    ob = D["obce"]
    kresli(D["cz"], ax, fc="#f7f6f2", ec="none", zorder=1)
    kresli(ob[ob["region"] == ""].boundary, ax, color="#e4e2dc", lw=0.25, zorder=1.1)
    ku = D["ku"][D["ku"]["region"] != ""]
    kresli(ku, ax, color=[BARVY_A[r] for r in ku["region"]], ec="none", lw=0, zorder=2)
    kresli(D["prechod_pas"], ax, fc="none", ec="white", hatch="////", lw=0, alpha=0.8, zorder=2.2)
    kresli(D["nove45"], ax, fc="none", ec="white", hatch="....", lw=0, alpha=0.9, zorder=2.2)
    kresli(ob[ob["region"] != ""].boundary, ax, color="white", lw=0.35, zorder=2.4)
    kresli(D["nadrze"], ax, fc="#bcdcf3", ec="#5b9bd5", lw=0.2, zorder=3)
    for t, lw in ((2, 0.3), (3, 0.5), (4, 0.7), (5, 1.1)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#4a90d0", lw=lw, zorder=3, capstyle="round")
    sil = D["silnice"].set_index("typ")
    for typ, barva, lw in (("secondary", "#b9b2aa", 0.3), ("primary", "#8f8780", 0.45)):
        if typ in sil.index:
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color=barva, lw=lw, zorder=3.2)
    for typ in ("trunk", "motorway"):
        if typ in sil.index:
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color="#7d746c", lw=1.1, zorder=3.3)
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color="#fff3c9", lw=0.4, zorder=3.4)
    reg = D["regiony"].set_index("region")
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_A[r], 0.5), lw=0.9, zorder=4)
    kresli(D["obrys"].boundary, ax, color="#222", lw=1.2, zorder=4.2)
    kresli(D["cz"].boundary.intersection(ok.buffer(-10)), ax, color="#222", lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=4.3)
    # síť 10 × 10 km od levého horního rohu mapy
    krok = SIT_KM * 1000
    nx, ny = math.ceil(sm / krok - 1e-6), math.ceil(vm / krok - 1e-6)
    for i in range(1, nx):
        ax.plot([x0 + i * krok] * 2, [y1 - vm, y1], color="#444", lw=0.3, alpha=0.55, zorder=6)
    for j in range(1, ny):
        ax.plot([x0, x0 + sm], [y1 - j * krok] * 2, color="#444", lw=0.3, alpha=0.55, zorder=6)

    def ctverec(x, y):
        return f"{SIT_PISMENA[int((x - x0) // krok)]}{int((y1 - y) // krok) + 1}"

    P = Popisovac(ax, pad=0.25)
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"], DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva=ztmav(BARVY_A[r], 0.42), max_fs=15, min_fs=4.6, weight="demibold", alpha=0.34, zorder=5,
                      zabrat=False)
    s = sidla_vyber(D, ax)
    rejstrik, nouzove = [], 0
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        uvnitr = r["region"] != ""
        if r["rad"] == 3:
            ms, fs, wt = 2.6, 6.2, "bold"
        elif r["rad"] == 2:
            ms, fs, wt = 2.0, 4.7, "bold"
        else:
            if not uvnitr:
                continue
            ms, fs, wt = 1.0, 3.05, "normal"
        kw = dict(fontsize=fs, family=font, weight=wt, color="#111" if uvnitr else "#8a8a8a", zorder=10,
                  path_effects=HALO("white", 0.8, 0.8) if uvnitr else None)
        o = ms * 0.75 + 0.3
        t = P.u_bodu(x, y, r["nazev"], odstup=o, **kw)
        if t is None and uvnitr:          # v rejstříku musí být každé sídlo: zkusit dál od značky, pak i přes jiný popisek
            t = P.u_bodu(x, y, r["nazev"], odstup=o * 2.6, **kw)
            if t is None:
                t = P.u_bodu(x, y, r["nazev"], odstup=o, nutny=True, **kw)
                nouzove += t is not None
        if t is not None:
            ax.plot(x, y, "o", ms=ms, mfc="#111" if uvnitr else "#999", mec="white", mew=0.25, zorder=9)
            P.zaber_bod(x, y, ms / 2)
        if uvnitr:
            rejstrik.append((r["nazev"], r["region"], ctverec(x, y), r["rad"] >= 2, t is not None))
    print(f"   rejstřík: {len(rejstrik)} sídel, popisek přes jiný: {nouzove}, bez popisku: "
          f"{sum(not p[4] for p in rejstrik)}")
    okoli_popisky(P, ax, fnad, barva="#a2a2a2", fs=7.5, weight="demibold", zorder=5, jen_kdyz_volno=True, hledat=14000,
                  mimo=D["obrys"].buffer(600), cr=D["cz"])

    axv = osy_volne(fig)
    # titul
    yt = H - okr - tit / 2 + 1.5
    tt = axv.text(okr, yt, "SLOVÁCKO", ha="left", va="center", fontsize=33, family=fnad, weight="demibold",
                  color="#1b1b1b")
    xp = okr + sirka_mm(axv, tt) + 7
    axv.text(xp, yt + 3.4, "národopisné podregiony", ha="left", va="center", fontsize=12.5, family=fnad,
             color="#1b1b1b")
    axv.text(xp, yt - 3.6, "mapa s rejstříkem měst a dědin", ha="left", va="center", fontsize=9.5, family=fnad,
             color="#555")
    axv.text(W - okr, yt, "pracovní návrh\nprosinec 2026", ha="right", va="center", fontsize=8, family=fnad,
             color="#555", linespacing=1.25)
    # označení sítě: písmena nad a pod mapou, čísla po stranách
    for i in range(nx):
        xa, xb = i * krok, min((i + 1) * krok, sm)
        xm = okr + (xa + xb) / 2 / M * 1000
        for yy in (ym + mh + pis / 2 - 0.1, ym - pis / 2 - 0.1):
            axv.text(xm, yy, SIT_PISMENA[i], ha="center", va="center", fontsize=6.6, family=fnad, weight="demibold",
                     color="#333")
    for j in range(ny):
        ya, yb = j * krok, min((j + 1) * krok, vm)
        yy = ym + mh - (ya + yb) / 2 / M * 1000
        for xx in (okr - 3.3, W - okr + 3.3):
            axv.text(xx, yy, str(j + 1), ha="center", va="center", fontsize=6.6, family=fnad, weight="demibold",
                     color="#333")
    # legenda: řádek podregionů a řádek značek
    yl = ym - pis - 5.0
    dw = mw / len(REGIONY)
    pocty = s[s["region"] != ""]["region"].value_counts()
    for i, r in enumerate(REGIONY):
        x = okr + i * dw
        axv.add_patch(Rectangle((x, yl - 1.9), 4.6, 3.8, fc=BARVY_A[r], ec=ztmav(BARVY_A[r], 0.5), lw=0.5))
        axv.text(x + 5.8, yl + 0.1, r, ha="left", va="center", fontsize=5.9, family=font, weight="bold", color="#111")
    yz = yl - 5.6
    axv.add_patch(Rectangle((okr, yz - 1.5), 4.6, 3.0, fc="#c8c8c8", ec="#888", hatch="//////", lw=0.3))
    axv.text(okr + 5.8, yz, "přechodné pásmo", ha="left", va="center", fontsize=5.2, family=font)
    axv.add_patch(Rectangle((okr + 34, yz - 1.5), 4.6, 3.0, fc="#c8c8c8", ec="#888", hatch="......", lw=0.3))
    axv.text(okr + 39.8, yz, "tradice přenesená nebo obnovená po roce 1945", ha="left", va="center", fontsize=5.2,
             family=font)
    axv.text(okr + 112, yz, f"čtverec sítě = {SIT_KM} × {SIT_KM} km", ha="left", va="center", fontsize=5.2, family=font)
    axv.text(okr + 152, yz, "v rejstříku: barva podregionu · název · čtverec sítě; města tučně", ha="left",
             va="center", fontsize=5.2, family=font)
    # rejstřík: abecedně, sloupce shora dolů
    rejstrik.sort(key=lambda p: cesky_klic(p[0]))
    radky, pism = [], None
    for p in rejstrik:
        pp = prvni_pismeno(p[0])
        if pp != pism:
            radky.append(pp)
            pism = pp
        radky.append(p)
    sloupcu = 6
    yi1, yi0 = yz - 4.6, okr + 15.5
    axv.plot([okr, W - okr], [yi1 + 1.6, yi1 + 1.6], color="#333", lw=0.5)
    axv.plot([okr, W - okr], [yi0 - 0.6, yi0 - 0.6], color="#333", lw=0.5)
    na_sloupec = math.ceil((len(radky) + 6) / sloupcu)
    rv = (yi1 - yi0) / na_sloupec
    fs = rv / 0.3528 / 1.42
    sw = mw / sloupcu
    sl, k = 0, 0
    for p in radky:
        if isinstance(p, str) and k == na_sloupec - 1:      # písmeno nesmí zůstat samo na konci sloupce
            sl, k = sl + 1, 0
        if k >= na_sloupec:
            sl, k = sl + 1, 0
        x, y = okr + sl * sw, yi1 - (k + 0.5) * rv
        if isinstance(p, str):
            axv.text(x + 0.2, y - 0.1, p, ha="left", va="center", fontsize=fs * 1.25, family=fnad, weight="demibold",
                     color="#111")
            axv.plot([x + 5.2, x + sw - 3.5], [y - 0.1, y - 0.1], color="#999", lw=0.3)
        else:
            nazev, r, ct, mesto, _ = p
            axv.add_patch(Rectangle((x + 0.2, y - rv * 0.3), rv * 0.6, rv * 0.6, fc=BARVY_A[r],
                                    ec=ztmav(BARVY_A[r], 0.5), lw=0.3))
            axv.text(x + rv * 0.6 + 1.3, y - 0.05, nazev, ha="left", va="center", fontsize=fs, family=font,
                     weight="bold" if mesto else "normal", color="#111")
            axv.text(x + sw - 3.5, y - 0.05, ct, ha="right", va="center", fontsize=fs, family=font, weight="bold",
                     color="#444")
        k += 1
    # měřítko a tiráž
    meritko_graficke(axv, okr + 0.3, okr + 7.2, M, km=(0, 5, 10, 20), font=font, fs=5, popis_meritka=False)
    axv.text(okr, okr + 4.2, "KONCEPT A – „s rejstříkem“", fontsize=6.2, family=font, weight="bold", va="center")
    axv.text(okr, okr + 1.2, "PRACOVNÍ NÁVRH VZHLEDU", fontsize=3.8, family=font, color="#333",
             va="center")
    blok(axv, okr + 74, okr + 12.4, ZDROJE, W - 2 * okr - 74, 2.8, va="top", family=font, color="#555", lh=1.25)
    uloz(fig, "koncept_A_s_rejstrikem")


# =====================================================================================
# B – „Všechny dědiny“: katastry jednotlivě, krojové podoblasti odstínem, každá obec popsaná
# =====================================================================================
BARVY_B = {"Podluží": "#e0584f", "Hanácké Slovácko": "#35a08c", "Kyjovsko": "#86b94a", "Strážnicko": "#4f84cf",
           "Uherskohradišťsko": "#e8bf2e", "Uherskobrodsko": "#e58a2f", "Horňácko": "#9c68b8",
           "Moravské Kopanice": "#8d6a4c", "Luhačovské Zálesí": "#de6f9b"}


# u Podluží by nejsvětlejší odstín (Hodonín, Valticko) splýval s bílými hranicemi katastrů, proto užší rozpětí
B_ROZPETI = {"Podluží": 0.38}


def koncept_B(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    M = 318000
    pw = 78
    ax = osy_mapy(fig, (8, 8, W - 16 - pw - 4, H - 16), (STRED[0] + 300, STRED[1] - 500), M, ramecek={"lw": 0.5, "barva": "#666"})
    ax.set_facecolor("#e3e3e1")
    ok = okno(ax)
    ob = D["obce"]
    kresli(ob[ob["region"] == ""], ax, fc="#f4f4f2", ec="white", lw=0.35, zorder=1)
    ku = D["ku"][D["ku"]["region"] != ""].copy()
    pod = D["podoblasti"]
    odstin = {}
    for r in REGIONY:
        pp = sorted(pod[pod["region"] == r]["podoblast"].tolist(), key=lambda p: (p == "", p))
        n = len(pp)
        for i, p in enumerate(pp):
            k = 0.0 if n == 1 else (i / (n - 1))
            odstin[(r, p)] = zesvetli(BARVY_B[r], 0.12 + B_ROZPETI.get(r, 0.52) * k)
    ku["barva"] = [odstin[(r, p)] for r, p in zip(ku["region"], ku["podoblast"])]
    kresli(ku, ax, color=ku["barva"].tolist(), ec="white", lw=0.3, zorder=2)
    kresli(D["prechod_pas"], ax, fc="none", ec="white", hatch="////", lw=0, alpha=0.75, zorder=2.2)
    kresli(D["nove45"], ax, fc="none", ec="white", hatch="....", lw=0, alpha=0.85, zorder=2.2)
    kresli(D["nadrze"], ax, fc="#b5d8f2", ec="#5b9bd5", lw=0.2, zorder=3)
    for t, lw in ((2, 0.3), (3, 0.5), (4, 0.7), (5, 1.1)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#4a90d0", lw=lw, zorder=3, capstyle="round")
    kresli(pod.boundary, ax, color="#ffffff", lw=0.9, zorder=3.4)
    kresli(pod.boundary, ax, color="#555", lw=0.3, ls=(0, (2, 1.2)), zorder=3.5)
    reg = D["regiony"].set_index("region")
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_B[r], 0.5), lw=1.0, zorder=4)
    kresli(D["obrys"].boundary, ax, color="#222", lw=1.3, zorder=4.2)
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#222", lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=4.3)
    P = Popisovac(ax, pad=0.35)
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"], DVA_RADKY.get(r, r.upper()), M, font="Open Sans",
                      barva=ztmav(BARVY_B[r], 0.4), max_fs=17, min_fs=4.6, weight="extra bold", alpha=0.30, zorder=5,
                      zabrat=False)
    popisy_okrsku(P, ax, D, font="Open Sans", barva=lambda r: ztmav(BARVY_B[r], 0.32), fs=5.2, weight="bold", alpha=0.85,
                  zorder=8, path_effects=HALO("white", 1.1, 0.6))
    s = sidla_vyber(D, ax)
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        uvnitr, cz = r["region"] != "", r["stat"] == "CZ"
        if r["rad"] == 3:
            ms, fs, wt = 2.8, 6.8, "bold"
        elif r["rad"] == 2:
            ms, fs, wt = 2.2, 5.2, "bold"
        else:
            if not uvnitr:
                continue
            ms, fs, wt = 1.1, 3.25, "normal"
        t = P.u_bodu(x, y, r["nazev"], odstup=ms * 0.75 + 0.3, nutny=uvnitr and r["rad"] >= 2, fontsize=fs, family="Open Sans",
                     weight=wt, color="#111" if uvnitr else "#8a8a8a", zorder=10,
                     path_effects=HALO("white", 0.8, 0.75) if uvnitr else None)
        if t is not None:
            ax.plot(x, y, "o", ms=ms, mfc="#111" if uvnitr else "#999", mec="white", mew=0.25, zorder=9)
            P.zaber_bod(x, y, ms / 2)
    okoli_popisky(P, ax, "Open Sans", barva="#9a9a9a", fs=8, weight="bold", zorder=5, jen_kdyz_volno=True, hledat=14000,
                  mimo=D["obrys"].buffer(600), cr=D["cz"])
    # panel s legendou podoblastí
    axv = osy_volne(fig)
    px = W - 8 - pw
    axv.text(px, H - 15, "SLOVÁCKO", fontsize=22, family="Open Sans", weight="extra bold", color="#1b1b1b", va="center")
    axv.text(px, H - 24, "všechny dědiny · regiony a krojové okrsky", fontsize=6.4, family="Open Sans", color="#333", va="center")
    y = H - 32
    for r in LEGENDA:
        ctverec(axv, px + 2.6, y, 4.4, BARVY_B[r], ztmav(BARVY_B[r], 0.45))
        n_obci = (ob["region"] == r).sum()
        tn = axv.text(px + 7, y, r, fontsize=7.2, family="Open Sans", weight="bold", va="center", color="#111")
        if r in PRECHODNE_REGIONY:
            axv.text(px + 7 + sirka_mm(axv, tn) + 2.2, y - 0.25, PRECHODNE_REGIONY[r][0], fontsize=5.4, family="Open Sans",
                     style="italic", va="center", color=ztmav(BARVY_B[r], 0.55))
        axv.text(px + pw, y, f"{n_obci} obcí", fontsize=5, family="Open Sans", va="center", ha="right", color="#666")
        y -= 5.2
        pp = sorted(pod[pod["region"] == r]["podoblast"].tolist(), key=lambda p: (p == "", p))
        for j, p in enumerate(pp):
            xx = px + 7 + (j % 2) * 35.5
            if j % 2 == 0 and j > 0:
                y -= 3.9
            axv.add_patch(Rectangle((xx, y - 1.3), 3, 2.6, fc=odstin[(r, p)], ec="#888", lw=0.25))
            axv.text(xx + 4, y, p or "(u Niederleho bez typu)", fontsize=4.5, family="Open Sans", va="center",
                     color="#333" if p else "#888", style="normal" if p else "italic")
        y -= 6.2
    y -= 1
    axv.add_patch(Rectangle((px, y - 2.2), 5, 4.4, fc="#bbb", ec="#888", hatch="//////", lw=0.3))
    axv.text(px + 7, y, "přechodné pásmo", fontsize=5.4, family="Open Sans", va="center")
    axv.plot([px + 38, px + 46], [y, y], color="#555", lw=0.5, ls=(0, (2, 1.2)))
    axv.text(px + 48, y, "hranice krojového okrsku", fontsize=5.0, family="Open Sans", va="center")
    y -= 5.6
    axv.add_patch(Rectangle((px, y - 2.2), 5, 4.4, fc="#bbb", ec="#888", hatch="......", lw=0.3))
    axv.text(px + 7, y, "tradice přenesená nebo obnovená po roce 1945", fontsize=5.4, family="Open Sans", va="center")
    y -= 6.6
    axv.text(px, y, "Krojové okrsky podle L. Niederleho a J. Klvani\n(Moravské Slovensko, 1918–1923).", fontsize=4.6,
             family="Open Sans", style="italic", va="top", color="#444", linespacing=1.3)
    meritko_graficke(axv, px, 24, M, km=(0, 5, 10, 20), font="Open Sans", fs=5)
    axv.text(px, 14.5, "KONCEPT B – „všechny dědiny“", fontsize=6.2, family="Open Sans", weight="bold")
    axv.text(px, 11.6, "PRACOVNÍ NÁVRH VZHLEDU", fontsize=3.8, family="Open Sans", color="#333")
    blok(axv, px, 9.6, ZDROJE, W - px - 8, 2.8, va="top", family="Open Sans", color="#555", lh=1.25)
    uloz(fig, "koncept_B_vsechny_dediny")


# =====================================================================================
# C – „Úsporná“: barevná mapa na bílém papíře s malou spotřebou barvy. Okolí Slovácka, okraje, titul i legenda
#     zůstávají bílé; podregion má světlý plochý tón a sytější lem podél hranice, jinak je barva jen v liniích
#     a písmu. Potištěno je asi 40 % listu, většinou světlými tóny, takže se tiskne za cenu barevné grafiky,
#     ne plnobarevného tisku.
# D – „Úsporná s reliéfem“: tatáž mapa se šedým stínováním terénu, které za hranicí Slovácka během několika
#     kilometrů zeslábne do bílé; potištěná je pořád méně než polovina listu.
# =====================================================================================
BARVY_C = {"Podluží": "#d8402f", "Hanácké Slovácko": "#0f9488", "Kyjovsko": "#6aa51e", "Strážnicko": "#2f73d0",
           "Uherskohradišťsko": "#d9a300", "Uherskobrodsko": "#e8761b", "Horňácko": "#8d55c2",
           "Moravské Kopanice": "#9a5f2e", "Luhačovské Zálesí": "#d9468f"}
TON_C, LEM_C = 0.90, 0.52     # zesvětlení plochy podregionu a lemu podél hranice (0 = plná barva, 1 = bílá)
SIRKA_LEMU_C = 200            # šířka lemu v metrech
TUS_C, SEDA_C, VODA_C, VRCHOL_C = "#1c1c1c", "#8e8e8e", "#3a8ed0", "#4a4a4a"
STATY_C = [(17.33, 48.745, "S L O V E N S K O"), (16.76, 48.675, "R A K O U S K O")]   # lon, lat, text
SRAFA_C = dict(roztec=560, uhel=45, lw=0.55)     # šrafa přechodného pásma (rozteč v metrech)
TECKY_C = dict(roztec=520, ms=1.05)               # tečky tradice přenesené po roce 1945
RELIEF_C = dict(podvzorek=2, prevyseni=5.5, vyhlazeni=1.3, sila=1.15, nejvic=0.42, barva=(0.30, 0.29, 0.28),
                presah=3500)


def koncept_C(D):
    usporna(D, "C")


def koncept_D(D):
    usporna(D, "D")


def stin_C(ax, D, plocha, z):
    """Šedé stíny terénu uvnitř plochy; za její hranicí během RELIEF_C["presah"] metrů plynule slábnou do bílé.
    Osvětlené a rovné svahy zůstávají bez barvy."""
    from scipy.ndimage import distance_transform_edt
    from rasterio.features import rasterize
    from rasterio.transform import from_bounds
    hs, _ = stinovani(D, podvzorek=RELIEF_C["podvzorek"], prevyseni=RELIEF_C["prevyseni"],
                      vyhlazeni=RELIEF_C["vyhlazeni"])
    x0, x1, y0, y1 = D["dem_extent"]
    ny, nx = hs.shape
    uvnitr = rasterize([plocha], out_shape=hs.shape, transform=from_bounds(x0, y0, x1, y1, nx, ny),
                       fill=0, default_value=1, dtype="uint8").astype(bool)
    vzdalenost = distance_transform_edt(~uvnitr, sampling=((y1 - y0) / ny, (x1 - x0) / nx))     # v metrech
    rgba = np.zeros(hs.shape + (4,), dtype="float32")
    rgba[..., :3] = RELIEF_C["barva"]
    rgba[..., 3] = (np.clip((0.70 - hs) * RELIEF_C["sila"], 0, RELIEF_C["nejvic"])
                    * np.clip(1 - vzdalenost / RELIEF_C["presah"], 0, 1))
    ax.imshow(rgba, extent=D["dem_extent"], origin="upper", interpolation="bilinear", zorder=z)


def vzorek_C(axv, x, y, w, h, barva, z=8):
    """Vzorek podregionu do legendy: světlý tón se sytějším lemem (x, y = levý dolní roh, mm)."""
    l = min(w, h) * 0.11
    axv.add_patch(Rectangle((x, y), w, h, fc=zesvetli(barva, LEM_C), ec="none", zorder=z))
    axv.add_patch(Rectangle((x + l, y + l), w - 2 * l, h - 2 * l, fc=zesvetli(barva, TON_C), ec="none", zorder=z + 0.1))
    axv.add_patch(Rectangle((x, y), w, h, fc="none", ec=barva, lw=0.6, zorder=z + 0.2))


def usporna(D, k):
    """Koncepty C (ploché tóny) a D (navíc šedé stínování terénu) na bílém papíře."""
    relief = k == "D"
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor("white")
    okr = 7
    M = 254000
    b = D["obrys"].bounds
    ax = osy_mapy(fig, (okr, okr, W - 2 * okr, H - 2 * okr), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2 - 200), M)
    ax.set_facecolor("white")
    ok = okno(ax)
    font, fnad = "Nimbus Sans Narrow", "Montserrat"
    reg = D["regiony"].set_index("region")
    ob = D["obce"]
    ku = D["ku"][D["ku"]["region"] != ""]
    # okolí zůstává bílé (jen řeky, nádrže, státní hranice a šedé popisky); podregiony: světlý tón a sytější lem
    # uvnitř hranice
    for r in REGIONY:
        g, c = reg.loc[r, "geometry"], BARVY_C[r]
        kresli(g, ax, fc=zesvetli(c, TON_C), ec="none", zorder=2)
        kresli(g.difference(g.buffer(-SIRKA_LEMU_C)), ax, fc=zesvetli(c, LEM_C), ec="none", zorder=2.1)
    if relief:
        stin_C(ax, D, D["obrys"], 2.2)
    obr = ob[ob["region"] != ""]
    kresli(obr.boundary, ax, color=[zesvetli(BARVY_C[r], 0.45) for r in obr["region"]], lw=0.22, zorder=2.3)
    # přechodná pásma: šrafa v barvě sousedního podregionu; tradice po roce 1945: tečky v barvě podregionu
    pr = ku[ku["prechod"] != ""]
    for (r, kam), gp in pr.groupby(["region", "prechod"]):
        g = gp.geometry.buffer(1).union_all().buffer(-1)
        if kam in BARVY_C:
            kresli(_rastr_linky(g, SRAFA_C["roztec"], SRAFA_C["uhel"]), ax, color=BARVY_C[kam], lw=SRAFA_C["lw"],
                   zorder=2.5, capstyle="butt")
        else:
            x, y = _rastr_body(g, TECKY_C["roztec"], stridave=True)
            ax.plot(x, y, "o", ms=TECKY_C["ms"], mfc=BARVY_C[r], mec="none", ls="none", zorder=2.5)
    kresli(D["nadrze"], ax, fc="#dcebf8", ec=VODA_C, lw=0.25, zorder=3)
    for t, lw in ((2, 0.3), (3, 0.5), (4, 0.75), (5, 1.1)):      # řeky: v okolí světlejší
        rt = D["reky"][D["reky"]["trida"] == t].geometry
        kresli(rt.difference(D["obrys"]), ax, color=zesvetli(VODA_C, 0.4), lw=lw, zorder=1.6, capstyle="round")
        kresli(rt.intersection(D["obrys"]), ax, color=VODA_C, lw=lw, zorder=3, capstyle="round")
    pod = D["podoblasti"]
    vnitrni = shapely.union_all([g.boundary for g in pod.geometry]).difference(
        shapely.union_all([g.boundary for g in reg.geometry]).buffer(5))
    for r in REGIONY:
        kresli(vnitrni.intersection(reg.loc[r, "geometry"]), ax, color=ztmav(BARVY_C[r], 0.8), lw=0.45,
               ls=(0, (2.2, 1.6)), zorder=3.5)
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_C[r], 0.72), lw=0.5, zorder=4, joinstyle="round")
    kresli(D["obrys"].boundary, ax, color=TUS_C, lw=0.9, zorder=4.2, joinstyle="round")
    kresli(D["cz"].boundary.intersection(ok.buffer(-10)), ax, color="#666", lw=0.55, ls=(0, (7, 2.2, 1.2, 2.2)), zorder=4.3)

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.45)
    # titul v levém horním rohu rámu, legenda v pravém dolním; obojí na bílém papíře (rozměry v mm)
    Tw, Th = 118, 33
    Tx, Ty = okr, H - okr - Th
    Lw, Lh = 150, 71.5 if relief else 67
    Lx, Ly = W - okr - Lw - 4, okr + 3
    Bx, By = Lx - 4, Ly + Lh + 3.5                                   # levý a horní okraj pole legendy
    P.zaber_mm(axv, Tx, Ty, Tw, Th)
    P.zaber_mm(axv, Bx, okr, W - okr - Bx, By - okr)
    halo = HALO("white", 1.0, 0.85)
    # v reliéfu je název sytější a má bílý obrys, aby nesplýval se stíny
    nazvy = dict(path_effects=HALO("white", 1.8, 0.8)) if relief else {}
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"], DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva=zesvetli(BARVY_C[r], 0.12 if relief else 0.42), max_fs=17, min_fs=5.0, weight="bold",
                      zorder=5, zabrat=False, sirka_znaku=0.80, **nazvy)
    popisy_okrsku(P, ax, D, font=font, barva=lambda r: ztmav(BARVY_C[r], 0.62), fs=6.0, weight="bold", zorder=8,
                  path_effects=HALO("white", 1.2, 0.85))
    s = sidla_vyber(D, ax)
    nouzove = bez = 0
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        uvnitr = r["region"] != ""
        if r["rad"] == 3:
            ms, fs, wt = 3.0, 7.4, "bold"
        elif r["rad"] == 2:
            ms, fs, wt = 2.3, 5.7, "bold"
        else:
            if not uvnitr:
                continue
            ms, fs, wt = 1.15, 3.9, "normal"
        kw = dict(fontsize=fs, family=font, weight=wt, color=TUS_C if uvnitr else SEDA_C, zorder=10,
                  path_effects=halo if uvnitr else None)
        o = ms * 0.75 + 0.35
        t = P.u_bodu(x, y, r["nazev"], odstup=o, **kw)
        if t is None and uvnitr:      # každé sídlo Slovácka má být popsané: zkusit dál od značky, pak i přes jiný popisek
            t = P.u_bodu(x, y, r["nazev"], odstup=o * 2.4, **kw)
            if t is None:
                t = P.u_bodu(x, y, r["nazev"], odstup=o, nutny=True, **kw)
                nouzove += t is not None
        if t is None:
            bez += uvnitr
            continue
        if not uvnitr:
            ax.plot(x, y, "o", ms=ms * 0.8, mfc="white", mec=SEDA_C, mew=0.5, zorder=9)
        elif r["rad"] > 1:
            ax.plot(x, y, "o", ms=ms, mfc="white", mec=TUS_C, mew=0.7, zorder=9)
        else:
            ax.plot(x, y, "o", ms=ms, mfc=TUS_C, mec="white", mew=0.2, zorder=9)
        P.zaber_bod(x, y, ms / 2)
    print(f"   sídla Slovácka: popisek přes jiný {nouzove}, bez popisku {bez}")
    if relief:
        for v in vyber_vrcholy(D, D["obrys"], n=10):
            x, y = v.geometry.x, v.geometry.y
            t = P.u_bodu(x, y, f"{v['nazev']} {v['vyska']:.0f}", odstup=2.0, fontsize=3.9, family=font, style="italic",
                         color=VRCHOL_C, zorder=10, path_effects=halo)
            if t is not None:
                ax.plot(x, y, "^", ms=2.0, mfc=VRCHOL_C, mec="none", zorder=9)
    for n, f in (("Morava", 0.36), ("Morava", 0.80), ("Dyje", 0.7), ("Olšava", 0.55), ("Kyjovka", 0.5), ("Velička", 0.45),
                 ("Svratka", 0.6), ("Trkmanka", 0.5), ("Dřevnice", 0.5), ("Vlára", 0.5)):
        popis_reky(P, ax, D, n, f, fontsize=5.0, family=font, style="italic", color=ztmav(VODA_C, 0.75), zorder=10,
                   path_effects=halo, jen_kdyz_volno=True)
    okoli_popisky(P, ax, fnad, barva="#a6a6a6", fs=7.5, weight="medium", zorder=5, jen_kdyz_volno=True, staty=False,
                  hledat=25000, mimo=D["obrys"].buffer(600), cr=D["cz"])
    for lon, lat, t in STATY_C:
        P.volny(*lon_lat(lon, lat), t, fontsize=9.5, family=fnad, weight="medium", color="#a6a6a6", zorder=5,
                jen_kdyz_volno=True)

    # --- rám listu a titul
    cara = dict(color="#555", lw=0.5, solid_capstyle="butt", zorder=2)
    axv.add_patch(Rectangle((okr, okr), W - 2 * okr, H - 2 * okr, fc="none", ec=cara["color"], lw=cara["lw"], zorder=2))
    axv.add_patch(Rectangle((Tx, Ty), Tw, Th, fc="white", ec="none", zorder=1))
    axv.plot([Tx, Tx + Tw, Tx + Tw], [Ty, Ty, Ty + Th], **cara)
    axv.text(Tx + 5, Ty + Th - 13.2, "SLOVÁCKO", ha="left", va="center", fontsize=38, family=fnad, weight="bold",
             color=TUS_C)
    axv.text(Tx + 5.6, Ty + 5.6, "národopisné podregiony, krojové okrsky a všechny dědiny", ha="left", va="center",
             fontsize=9.2, family=fnad, weight="medium", color=TUS_C)
    # --- legenda
    axv.add_patch(Rectangle((Bx, okr), W - okr - Bx, By - okr, fc="white", ec="none", zorder=1))
    axv.plot([Bx, Bx, W - okr], [okr, By, By], **cara)
    y = Ly + Lh - 3
    axv.text(Lx, y, "PODREGIONY", ha="left", va="center", fontsize=6.4, family=fnad, weight="bold", color=TUS_C)
    dx = (Lw + 3) / 3
    for i, r in enumerate(LEGENDA):
        xx, yy = Lx + (i % 3) * dx, y - 7.5 - (i // 3) * 8.2
        vzorek_C(axv, xx, yy - 2.6, 8.4, 5.2, BARVY_C[r])
        pre = PRECHODNE_REGIONY.get(r)
        axv.text(xx + 10.2, yy + 1.15, r, ha="left", va="center", fontsize=6.6, family=font, weight="bold", color=TUS_C)
        axv.text(xx + 10.2, yy - 1.55, f"{(ob['region'] == r).sum()} obcí" + (f" · {pre[0]}" if pre else ""), ha="left",
                 va="center", fontsize=4.9, family=font, color="#555")
    y -= 31
    axv.plot([Lx, Lx + Lw], [y, y], color="#999", lw=0.3)
    fz = dict(ha="left", va="center", fontsize=5.4, family=font, color=TUS_C, linespacing=1.0)
    c1, c2 = BARVY_C["Kyjovsko"], BARVY_C["Podluží"]
    radky = [y - 4.4 - i * 4.9 for i in range(4)]
    vw, vh = 8.4, 3.8
    # 1. sloupec: plochy a hranice okrsků
    xx = Lx
    vz = box(xx, radky[0] - vh / 2, xx + vw, radky[0] + vh / 2)
    axv.add_patch(Rectangle((xx, radky[0] - vh / 2), vw, vh, fc=zesvetli(c1, TON_C), ec=c1, lw=0.4, zorder=8))
    kresli(_rastr_linky(vz, SRAFA_C["roztec"] * 1000 / M, SRAFA_C["uhel"]), axv, color=c2, lw=SRAFA_C["lw"], zorder=8.1,
           capstyle="butt")
    axv.text(xx + 10.2, radky[0], "přechodné pásmo: šrafa v barvě\nsousedního podregionu", **fz)
    axv.add_patch(Rectangle((xx, radky[1] - vh / 2), vw, vh, fc=zesvetli(c2, TON_C), ec=c2, lw=0.4, zorder=8))
    tx, ty = _rastr_body(vz.buffer(-0.5), TECKY_C["roztec"] * 1000 / M, stridave=True)
    axv.plot(tx, ty - radky[0] + radky[1], "o", ms=TECKY_C["ms"], mfc=c2, mec="none", ls="none", zorder=8.1)
    axv.text(xx + 10.2, radky[1], "tradice přenesená nebo\nobnovená po roce 1945", **fz)
    axv.plot([xx, xx + vw], [radky[2]] * 2, color=ztmav(c1, 0.8), lw=0.45, ls=(0, (2.2, 1.6)))
    axv.text(xx + 10.2, radky[2], "hranice krojového okrsku podle\nL. Niederleho a J. Klvani (1918–1923)", **fz)
    # 2. sloupec: sídla a názvy
    xx = Lx + dx
    axv.plot(xx + 2.2, radky[0], "o", ms=3.0, mfc="white", mec=TUS_C, mew=0.7)
    axv.plot(xx + 6.2, radky[0], "o", ms=2.3, mfc="white", mec=TUS_C, mew=0.7)
    axv.text(xx + 10.2, radky[0], "okresní město, město", **fz)
    axv.plot(xx + 4.2, radky[1], "o", ms=1.15, mfc=TUS_C, mec="none")
    axv.text(xx + 10.2, radky[1], "dědina", **fz)
    axv.text(xx + 4.2, radky[2], "Veselsko", ha="center", va="center", fontsize=5.6, family=font, weight="bold",
             style="italic", color=ztmav(BARVY_C["Strážnicko"], 0.62))
    axv.text(xx + 10.2, radky[2], "název krojového okrsku", **fz)
    # 3. sloupec: linie
    xx = Lx + 2 * dx
    axv.plot([xx, xx + vw], [radky[0]] * 2, color=TUS_C, lw=0.9)
    axv.text(xx + 10.2, radky[0], "hranice Slovácka", **fz)
    axv.plot([xx, xx + vw], [radky[1]] * 2, color="#666", lw=0.55, ls=(0, (7, 2.2, 1.2, 2.2)))
    axv.text(xx + 10.2, radky[1], "státní hranice", **fz)
    axv.plot([xx, xx + vw], [radky[2]] * 2, color=VODA_C, lw=0.75)
    axv.text(xx + 10.2, radky[2], "řeka", **fz)
    if relief:
        axv.plot(xx + 4.2, radky[3], "^", ms=2.0, mfc=VRCHOL_C, mec="none")
        axv.text(xx + 10.2, radky[3], "vrchol, nadmořská výška v metrech", **fz)
        axv.text(Lx, radky[3], "Šedé stínování ukazuje terén: světlo dopadá od severozápadu.", **fz)
    y = radky[3 if relief else 2] - 4.2
    axv.plot([Lx, Lx + Lw], [y, y], color="#999", lw=0.3)
    meritko_graficke(axv, Lx + 0.3, y - 6.2, M, km=(0, 5, 10, 20), font=font, fs=5, barva=TUS_C, vyska=1.2,
                     popis_meritka=False)
    axv.text(Lx + 0.3 + 20e6 / M + 9, y - 5.6, f"1 : {M:,}".replace(",", " ") + " při tisku na A3", ha="left",
             va="center", fontsize=4.8, family=font, color="#555")
    nazev = "úsporná s reliéfem" if relief else "úsporná"
    axv.text(Lx + Lw, y - 3.4, f"KONCEPT {k} – „{nazev}“", ha="right", va="center", fontsize=6.2, family=font,
             weight="bold", color=TUS_C)
    axv.text(Lx + Lw, y - 6.2, "PRACOVNÍ NÁVRH VZHLEDU (prosinec 2026)", ha="right", va="center", fontsize=3.8,
             family=font, color="#444")
    blok(axv, Lx, y - 8.6, ZDROJE, Lw, 2.8, va="top", family=font, color="#666", lh=1.2)
    uloz(fig, "koncept_D_usporna_s_reliefem" if relief else "koncept_C_usporna")


# =====================================================================================
# E – „Atlasová“: stínovaný reliéf, tlumené barvy, všechny obce, klasická kartografie
# =====================================================================================
BARVY_E = {"Podluží": "#de7565", "Hanácké Slovácko": "#62b3a4", "Kyjovsko": "#9cc565", "Strážnicko": "#7aa0d8",
           "Uherskohradišťsko": "#efd04f", "Uherskobrodsko": "#e99b45", "Horňácko": "#b385c4",
           "Moravské Kopanice": "#a08064", "Luhačovské Zálesí": "#e68aae"}


def koncept_E(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor("white")
    M = 272000
    ax = osy_mapy(fig, (9, 33, W - 18, H - 42), (STRED[0], STRED[1] - 300), M, ramecek={"lw": 0.7, "barva": "#333"})
    ok = okno(ax)
    hs, dem = stinovani(D, podvzorek=2, prevyseni=5.5, vyhlazeni=1.3)
    hyps = LinearSegmentedColormap.from_list("hyps", ["#dfe9d3", "#eef0dc", "#f2e7c9", "#e3cfa6", "#cdb48f", "#b89d82"])
    ax.imshow(dem, cmap=hyps, vmin=140, vmax=950, extent=D["dem_extent"], origin="upper", interpolation="bilinear", zorder=1)
    # okolí potlačit
    venku = ok.difference(D["obrys"])
    kresli(venku, ax, fc="white", ec="none", alpha=0.42, zorder=2)
    reg = D["regiony"].set_index("region")
    for r in REGIONY:
        g = reg.loc[r, "geometry"]
        kresli(g, ax, fc=BARVY_E[r], ec="none", alpha=0.66, zorder=3)
        kresli(g.difference(g.buffer(-750)), ax, fc=ztmav(BARVY_E[r], 0.78), ec="none", alpha=0.55, zorder=3.2)
    if not D["prechod"].is_empty:
        kresli(D["prechod"], ax, fc="none", ec="white", hatch="////", lw=0, alpha=0.8, zorder=3.3)
    ax.imshow(stin_rgba(hs, 0.40, 0.25), extent=D["dem_extent"], origin="upper", interpolation="bilinear", zorder=4)
    sl_ku = D["ku"][D["ku"]["region"] != ""]
    kresli(sl_ku.boundary, ax, color="white", lw=0.22, alpha=0.55, zorder=4.5)
    kresli(D["nadrze"], ax, fc="#a9d1ee", ec="#4b8fc7", lw=0.25, zorder=5)
    for t, lw in ((1, 0.25), (2, 0.4), (3, 0.65), (4, 0.9), (5, 1.3)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#3f88c5", lw=lw, zorder=5, capstyle="round")
    sil = D["silnice"].set_index("typ")
    for typ, lw in (("primary", 0.45), ("trunk", 0.8), ("motorway", 0.8)):
        if typ in sil.index:
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color="white", lw=lw + 0.5, zorder=5.4, alpha=0.8)
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color="#8a6f5a", lw=lw, zorder=5.5)
    kresli(D["zeleznice"], ax, color="#555", lw=0.3, ls=(0, (6, 2)), zorder=5.5)
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_E[r], 0.45), lw=0.55, zorder=6)
    kresli(D["obrys"].boundary, ax, color="white", lw=2.4, zorder=6.1, alpha=0.9)
    kresli(D["obrys"].boundary, ax, color="#3a2a22", lw=1.0, zorder=6.2)
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#7d3c8c", lw=2.6, alpha=0.25, zorder=6.3)
    kresli(hr, ax, color="#5b2a68", lw=0.7, ls=(0, (7, 2, 1.2, 2)), zorder=6.4)

    P = Popisovac(ax, pad=0.5)
    # názvy regionů
    for r in REGIONY:
        t = DVA_RADKY.get(r, r.upper())
        nazev_regionu(P, ax, reg.loc[r, "geometry"], t, M, font="Open Sans", barva=ztmav(BARVY_E[r], 0.36), max_fs=16,
                      min_fs=4.6, weight="extra bold", alpha=0.62, zorder=7, zabrat=False,
                      path_effects=HALO("white", 1.6, 0.45))
    popisy_okrsku(P, ax, D, font="Open Sans", barva=lambda r: ztmav(BARVY_E[r], 0.38), fs=5.0, weight="semibold", zorder=8,
                  path_effects=HALO("white", 1.3, 0.7))
    s = sidla_vyber(D, ax)
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        cz, uvnitr = r["stat"] == "CZ", r["region"] != ""
        if r["rad"] == 3:
            ms, fs, wt = 3.2, 7.6, "bold"
        elif r["rad"] == 2:
            ms, fs, wt = 2.4, 5.8, "semibold"
        else:
            if not uvnitr:
                continue
            ms, fs, wt = 1.2, 3.3, "normal"
        barva = "#151515" if uvnitr else ("#444" if cz else "#666")
        t = P.u_bodu(x, y, r["nazev"], odstup=ms * 0.75 + 0.4, nutny=(r["rad"] == 3 and uvnitr), fontsize=fs,
                     family="Open Sans", weight=wt, color=barva, zorder=10, path_effects=HALO("white", 1.0, 0.8))
        if t is not None:
            ax.plot(x, y, "o", ms=ms, mfc="white" if r["rad"] > 1 else "#222", mec="#222", mew=0.5, zorder=9)
            P.zaber_bod(x, y, ms / 2)
    for v in vyber_vrcholy(D, D["obrys"].buffer(5000), n=12):
        x, y = v.geometry.x, v.geometry.y
        t = P.u_bodu(x, y, f"{v['nazev']} {v['vyska']:.0f}", odstup=2.0, fontsize=3.8, family="Open Sans", style="italic",
                     color="#4a3524", zorder=10, path_effects=HALO("white", 0.9, 0.8))
        if t is not None:
            ax.plot(x, y, "^", ms=2.2, mfc="#4a3524", mec="none", zorder=9)
    for n, f in (("Morava", 0.36), ("Morava", 0.80), ("Dyje", 0.7), ("Olšava", 0.55), ("Kyjovka", 0.5), ("Velička", 0.45),
                 ("Svratka", 0.6), ("Trkmanka", 0.5), ("Dřevnice", 0.5), ("Vlára", 0.5)):
        popis_reky(P, ax, D, n, f, fontsize=5.2, family="Noto Serif", style="italic", color="#1f5f9e", zorder=10,
                   path_effects=HALO("white", 1.0, 0.8), jen_kdyz_volno=True)
    okoli_popisky(P, ax, "Open Sans", barva="#6b6b6b", fs=8.5, weight="semibold", alpha=0.85, zorder=8,
                  path_effects=HALO("white", 1.2, 0.6), jen_kdyz_volno=True, **VALASSKO_HLEDAT(D))

    axv = osy_volne(fig)
    axv.text(9, 22.5, "SLOVÁCKO", fontsize=27, family="Open Sans", weight="extra bold", color="#2b211c", va="center")
    axv.text(9, 11.2, "národopisné podoblasti moravského Slovácka", fontsize=8.5, family="Noto Serif", style="italic",
             color="#2b211c", va="center")
    x0, wbox = 108, 30.5
    for i, r in enumerate(LEGENDA):
        xx, yy = x0 + (i % 5) * (wbox + 2), 21.5 - (i // 5) * 9.5
        ctverec(axv, xx + 3.2, yy, 5.4, zesvetli(BARVY_E[r], 0.25), ztmav(BARVY_E[r], 0.5))
        pr = PRECHODNE_REGIONY.get(r)
        axv.text(xx + 8, yy + (1.3 if pr else 0), r, fontsize=5.8, family="Open Sans", va="center", color="#222")
        if pr:
            axv.text(xx + 8, yy - 1.7, pr[0], fontsize=4.6, family="Open Sans", style="italic", va="center", color="#444")
    xx, yy = x0 + 4 * (wbox + 2), 12
    axv.add_patch(Rectangle((xx, yy - 2.6), 6.5, 5.2, fc="#ddd", ec="#777", hatch="////", lw=0.4))
    axv.text(xx + 8, yy, "přechodné pásmo,\nnově po r. 1945", fontsize=5.0, family="Open Sans", va="center", color="#222",
             linespacing=1.0)
    meritko_graficke(axv, 285, 19.5, M, km=(0, 5, 10, 20, 30), font="Open Sans", fs=5.5)
    y = 1.6 + blok(axv, W - 9, 1.6, ZDROJE, 205, 3.0, ha="right", family="Open Sans", color="#555") + 0.9
    y += blok(axv, W - 9, y, POZN, 205, 3.4, ha="right", family="Open Sans", color="#333") + 0.9
    axv.text(W - 9, y, "KONCEPT E – „atlasová“ s reliéfem", ha="right", fontsize=6.2, family="Open Sans", weight="bold")
    uloz(fig, "koncept_E_atlasova_s_reliefem")


# =====================================================================================
# L – „Modrotisková“: bílá kresba na indigu jako modrotisk. Podregion vyplňuje vzor modrotisku podle skutečné
#     modrotiskové sukně nebo zástěry z téhož podregionu (skripty/modrotisk.py); kde vzor doložený není, zůstává
#     plocha jednobarevná. Jde tisknout jednou barvou.
# F – „Černobílá“: tatáž mapa černě na bílém papíře pro černobílé tiskárny; podregiony se liší technickým
#     rastrem (čáry, tečky, křížky, kroužky), který vydrží i laciný tisk a kopírku.
# =====================================================================================
MODRA, BILA = "#1b2f6e", "#fbf8f0"
CERNA, PAPIR = "#000000", "#ffffff"
# rastry konceptu F: (druh, rozteč v metrech, velikost značky nebo síla linky v bodech[, úhel])
RASTRY_F = {"Podluží": ("tecky", 430, 0.75), "Hanácké Slovácko": ("linky", 470, 0.36, 0),
            "Kyjovsko": ("linky", 470, 0.36, 45), "Strážnicko": ("tecky_stridave", 760, 1.5),
            "Uherskohradišťsko": ("linky", 470, 0.36, 90), "Uherskobrodsko": ("linky", 470, 0.36, -45),
            "Horňácko": ("mrizka", 700, 0.3, 45), "Moravské Kopanice": ("krizky", 640, 1.7),
            "Luhačovské Zálesí": ("krouzky", 800, 1.7)}
PREDMET_2P = {"sukně": "sukně", "zástěra": "zástěry"}


def _rastr_linky(geom, roztec, uhel):
    from shapely.geometry import MultiLineString
    from shapely import affinity
    b = geom.bounds
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    R = math.hypot(b[2] - b[0], b[3] - b[1]) / 2 + roztec
    n = int(R / roztec) + 1
    # posun podle společného počátku, aby rastr navazoval nezávisle na tvaru plochy
    ar = math.radians(uhel)
    posun = (-(cx * -math.sin(ar) + cy * math.cos(ar))) % roztec
    ml = MultiLineString([[(cx - R, cy + k * roztec + posun), (cx + R, cy + k * roztec + posun)] for k in range(-n, n + 1)])
    return affinity.rotate(ml, uhel, origin=(cx, cy)).intersection(geom)


def _rastr_body(geom, roztec, stridave=False):
    b = geom.bounds
    dy = roztec * (0.866 if stridave else 1.0)
    xs = np.arange(math.floor(b[0] / roztec) * roztec, b[2] + roztec, roztec)
    ys = np.arange(math.floor(b[1] / dy) * dy, b[3] + dy, dy)
    X, Y = np.meshgrid(xs, ys)
    if stridave:
        X[(np.round(ys / dy).astype(int) % 2) == 1] += roztec / 2
    m = shapely.contains_xy(geom, X.ravel(), Y.ravel())
    return X.ravel()[m], Y.ravel()[m]


def rastr_F(ax, geom, vzor, k=1.0, z=3, barva=BILA):
    """Vyplní plochu rastrem; k převádí metry na jednotky os (v mapě 1, ve vzorku legendy 1000 / měřítko)."""
    druh, roztec, vel = vzor[0], vzor[1] * k, vzor[2]
    if geom.is_empty:
        return
    if druh in ("linky", "mrizka"):
        for uhel in ((vzor[3], vzor[3] + 90) if druh == "mrizka" else (vzor[3],)):
            kresli(_rastr_linky(geom, roztec, uhel), ax, color=barva, lw=vel, zorder=z, capstyle="butt")
        return
    x, y = _rastr_body(geom, roztec, stridave=(druh == "tecky_stridave"))
    if druh == "krizky":
        ax.plot(x, y, "+", ms=vel, mec=barva, mew=0.32, ls="none", zorder=z)
    elif druh == "krouzky":
        ax.plot(x, y, "o", ms=vel, mfc="none", mec=barva, mew=0.3, ls="none", zorder=z)
    else:
        ax.plot(x, y, "o", ms=vel, mfc=barva, mec="none", ls="none", zorder=z)


def koncept_L(D):
    jednobarevna(D, "L")


def koncept_F(D):
    jednobarevna(D, "F")


def jednobarevna(D, k):
    """Koncepty L (vzory modrotisku, bílá na indigu) a F (rastry, černá na bílém papíře)."""
    import modrotisk
    modr = k == "L"
    POZ, KR = (MODRA, BILA) if modr else (PAPIR, CERNA)
    vzory = {v["region"]: v for v in modrotisk.nacti().values()} if modr else {}
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(POZ)
    okr, pata = 8, 6.5                     # okraj stránky, tiráž (mm)
    M = 275000
    b = D["obrys"].bounds
    ym = okr + pata + 1.6
    ax = osy_mapy(fig, (okr, ym, W - 2 * okr, H - okr - ym), ((b[0] + b[2]) / 2 + 800, (b[1] + b[3]) / 2 - 300), M)
    ax.set_facecolor(POZ)
    ok = okno(ax)
    font, fnad = "Nimbus Sans Narrow", "URW Gothic"
    obrys_tah = [pe.withStroke(linewidth=2.4, foreground=POZ)]
    # okolí: jen řeky a státní hranice
    for t, lw in ((3, 0.35), (4, 0.6), (5, 0.9)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color=KR, lw=lw, zorder=2, capstyle="round")
    kresli(D["cz"].boundary.intersection(ok.buffer(-10)), ax, color=KR, lw=0.7, ls=(0, (7, 2.2, 1.2, 2.2)), zorder=2.2)
    # podregiony: plocha vyříznutá z okolí, vzor nebo rastr končí kousek před hranicí
    reg = D["regiony"].set_index("region")
    kresli(D["obrys"], ax, fc=POZ, ec="none", zorder=2.5)
    for r in REGIONY:
        plocha = reg.loc[r, "geometry"].buffer(-420)
        if modr:                                          # bez doloženého vzoru zůstává plocha jednobarevná
            if r in vzory:
                modrotisk.vypln(ax, plocha, vzory[r], M / 1000, KR, z=3)
        else:
            rastr_F(ax, plocha, RASTRY_F[r], z=3, barva=KR)
    for t, lw in ((4, 1.5), (5, 1.9)):                      # hlavní řeky uvnitř: průsek ve vzoru
        kresli(D["reky"][D["reky"]["trida"] == t].intersection(D["obrys"]), ax, color=POZ, lw=lw + 1.3, zorder=3.2,
               capstyle="round")
        kresli(D["reky"][D["reky"]["trida"] == t].intersection(D["obrys"]), ax, color=KR, lw=lw * 0.5, zorder=3.3,
               capstyle="round")
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"].boundary, ax, color=KR, lw=0.9, zorder=4, joinstyle="round")
    kresli(D["obrys"].boundary, ax, color=POZ, lw=4.2, zorder=4.1, joinstyle="round")
    kresli(D["obrys"].boundary, ax, color=KR, lw=2.0, zorder=4.2, joinstyle="round")

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.5)
    Lw, Lh = (140, 62) if modr else (118, 47)
    lx, ly = W - okr - Lw - 3, ym + 3
    P.zaber_mm(axv, lx, ly, Lw, Lh)                                   # legenda
    P.zaber_mm(axv, okr + 2, H - okr - 33, 138, 31)                   # titul
    s = sidla_vyber(D, ax)
    mesta = shapely.union_all([g.buffer(3500) for g in s[(s["rad"] == 3) & (s["stat"] == "CZ")].geometry]
                              + [g.buffer(2300) for g in s[(s["rad"] == 2) & (s["region"] != "")].geometry])
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"].difference(mesta), DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva=KR, max_fs=13, min_fs=5.2, weight="demibold", zorder=10, sirka_znaku=0.74,
                      path_effects=[pe.withStroke(linewidth=3.4, foreground=POZ)])
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        uvnitr = r["region"] != ""
        if r["rad"] == 3:
            ms, fs, wt, txt = 3.4, 7.8, "bold", zkrat(r["nazev"])
        elif r["rad"] == 2 and (uvnitr or r["stat"] != "CZ"):
            ms, fs, wt, txt = 2.5, 5.9, "bold", zkrat(r["nazev"])
        elif r["rad"] == 2:
            ms, fs, wt, txt = 2.2, 5.2, "normal", zkrat(r["nazev"])
        else:
            continue
        t = P.u_bodu(x, y, txt, odstup=ms * 0.75 + 0.5, nutny=(r["rad"] == 3 and r["stat"] == "CZ"), fontsize=fs,
                     family=font, weight=wt, color=KR, zorder=9, path_effects=obrys_tah)
        if t is not None:
            ax.plot(x, y, "o", ms=ms, mfc=KR if uvnitr else POZ, mec=POZ if uvnitr else KR,
                    mew=0.9 if uvnitr else 0.6, zorder=8)
            P.zaber_bod(x, y, ms / 2)
    okoli_popisky(P, ax, fnad, barva=KR, fs=7.5, zorder=5, jen_kdyz_volno=True, path_effects=obrys_tah,
                  **VALASSKO_HLEDAT(D))

    # --- titul vlevo nahoře (na čisté ploše)
    axv.add_patch(Rectangle((okr + 2, H - okr - 33), 138, 31, fc=POZ, ec="none", zorder=7))
    axv.text(okr + 6, H - okr - 13, "SLOVÁCKO", ha="left", va="center", fontsize=41, family=fnad, weight="demibold",
             color=KR, zorder=8)
    axv.text(okr + 6.5, H - okr - 26.5, "národopisné podregiony · " + ("vzory modrotisku" if modr else "černobílý tisk"),
             ha="left", va="center", fontsize=10.5, family=fnad, color=KR, zorder=8)
    # --- legenda vpravo dole: vzorek a název podregionu
    axv.add_patch(Rectangle((lx, ly), Lw, Lh, fc=POZ, ec=KR, lw=0.9, zorder=7))
    axv.add_patch(Rectangle((lx + 1.1, ly + 1.1), Lw - 2.2, Lh - 2.2, fc="none", ec=KR, lw=0.3, zorder=7.1))
    axv.text(lx + 5, ly + Lh - 6, "PODREGIONY SE LIŠÍ " + ("VZOREM MODROTISKU" if modr else "RASTREM"), ha="left",
             va="center", fontsize=7.4, family=fnad, weight="demibold", color=KR, zorder=8)
    vw, vh, dx, dy = (14, 10, 44, 13.4) if modr else (11, 6.2, 37.5, 9.4)
    for i, r in enumerate(REGIONY):
        x, y = lx + 5 + (i % 3) * dx, ly + Lh - (18.5 if modr else 16.5) - (i // 3) * dy
        vzorek = box(x, y - vh / 2, x + vw, y + vh / 2)
        if modr:
            if r in vzory:
                modrotisk.vypln(axv, vzorek, vzory[r], 1.0, KR, z=8)
        else:
            rastr_F(axv, vzorek, RASTRY_F[r], k=1000 / M, z=8, barva=KR)
        axv.add_patch(Rectangle((x, y - vh / 2), vw, vh, fc="none", ec=KR, lw=0.6, zorder=8.2))
        if modr:
            v = vzory.get(r)
            axv.text(x + vw + 1.6, y + 0.9, NAZVY_KARET.get(r, r), ha="left", va="bottom", fontsize=6.0, family=font,
                     weight="bold", color=KR, zorder=8, linespacing=1.0)
            axv.text(x + vw + 1.6, y - 0.4, f"vzor ze {PREDMET_2P[v['predmet']]}\n{v['obec']}" if v else
                     modrotisk.BEZ_VZORU[r], ha="left", va="top", fontsize=4.6, family=font, color=KR, zorder=8,
                     linespacing=1.05)
        else:
            axv.text(x + vw + 1.6, y, NAZVY_KARET.get(r, r), ha="left", va="center", fontsize=6.0, family=font,
                     weight="bold", color=KR, zorder=8, linespacing=1.0)
    meritko_graficke(axv, lx + 5, ly + 3.2, M, km=(0, 5, 10, 15), font=font, fs=5.2, barva=KR, svetla=POZ,
                     popis_meritka=False, vyska=1.3)
    axv.text(lx + Lw - 5, ly + 4.4, f"KONCEPT {k} – „{'modrotisková' if modr else 'černobílá'}“", ha="right",
             va="center", fontsize=6, family=font, weight="bold", color=KR, zorder=8)
    # --- tiráž pod linkou
    axv.plot([okr, W - okr], [okr + pata + 0.6] * 2, color=KR, lw=0.6, zorder=7.2)
    tiraz = "PRACOVNÍ NÁVRH VZHLEDU (prosinec 2026) · "
    if modr:
        cisla = ", ".join(v["inv"] for v in vzory.values())
        nedolozen = [r for r in REGIONY if "nedoložen" in modrotisk.BEZ_VZORU.get(r, "")]
        chybi = [r for r in REGIONY if r in modrotisk.BEZ_VZORU and r not in nedolozen]
        tiraz += (f"Vzory modrotisku: vektorová kresba podle fotografií sukní a zástěr ze sbírky Národního ústavu "
                  f"lidové kultury (eSbírky, CC BY-NC 4.0; inv. č. {cisla}). Jednobarevné podregiony: "
                  f"{' a '.join(nedolozen)} – modrotisk v kroji nedoložen; {' a '.join(chybi)} – modrotisk doložen, "
                  f"fotografie kusu s otevřenou licencí zatím chybí. · ")
    blok(axv, okr, okr + pata - 1.4, tiraz + ZDROJE, (W - 2 * okr) * 0.94, 2.6, va="top", family=font, color=KR,
         lh=1.2)
    for d, lw in ((okr - 3.4, 1.1), (okr - 2.0, 0.35)):
        axv.add_patch(Rectangle((d, d), W - 2 * d, H - 2 * d, fc="none", ec=KR, lw=lw, zorder=9))
    uloz(fig, "koncept_L_modrotiskova" if modr else "koncept_F_cernobila")


# =====================================================================================
# G – „Nástěnná“: barvy krojových nití, plochy prošité předním stehem, tmavý titulní pás, legenda jako
#     barevné karty v rohu mapy.
# =====================================================================================
BARVY_G = {"Podluží": "#a3243b", "Hanácké Slovácko": "#2e7d74", "Kyjovsko": "#dc9a2e", "Strážnicko": "#ecd496",
           "Uherskohradišťsko": "#e3a58a", "Uherskobrodsko": "#a95a2c", "Horňácko": "#33508e",
           "Moravské Kopanice": "#7a4a8c", "Luhačovské Zálesí": "#7b8a33"}
# legenda: nahoře podregiony Dolňácka, dole ostatní; v řadě od západu k východu
LEGENDA_G = [["Kyjovsko", "Strážnicko", "Uherskohradišťsko", "Uherskobrodsko"],
             ["Hanácké Slovácko", "Podluží", "Horňácko", "Luhačovské Zálesí", "Moravské Kopanice"]]
NAZVY_KARET = {"Hanácké Slovácko": "Hanácké\nSlovácko", "Luhačovské Zálesí": "Luhačovské\nZálesí",
               "Moravské Kopanice": "Moravské\nKopanice", "Uherskohradišťsko": "Uhersko-\nhradišťsko",
               "Uherskobrodsko": "Uhersko-\nbrodsko"}
PLATNO = "#f4eee2"     # lněné plátno
NIT = "#3a2c22"        # tmavá nit (písmo, linky)


def koncept_G(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(PLATNO)
    okr, ban = 8, 27                     # okraj stránky, titulní pás (mm)
    M = 300000
    b = D["obrys"].bounds
    ax = osy_mapy(fig, (okr, okr, W - 2 * okr, H - 2 * okr - ban),
                  ((b[0] + b[2]) / 2 + 1500, (b[1] + b[3]) / 2 - 1800), M)
    ax.set_facecolor("#e6dccb")
    ok = okno(ax)
    hs, _ = stinovani(D, podvzorek=3, prevyseni=7, vyhlazeni=1.0)
    ax.imshow(stin_rgba(hs, 0.40, 0.22, (0.30, 0.22, 0.14)), extent=D["dem_extent"], origin="upper",
              interpolation="bilinear", zorder=1)
    kresli(D["cz"], ax, fc=PLATNO, ec="none", alpha=0.78, zorder=2)
    # plochy podregionů: zaoblené, mezi nimi úzká mezera v barvě plátna
    reg = D["regiony"].set_index("region")
    tvary = {r: vyhlad(reg.loc[r, "geometry"].buffer(150), 600) for r in REGIONY}
    for r in REGIONY:
        kresli(tvary[r], ax, fc=BARVY_G[r], ec=PLATNO, lw=1.3, zorder=3, joinstyle="round")
    # přechodná pásma a tradice přenesená po roce 1945: zesvětlená plocha se šrafou v barvě regionu
    for r, gp in D["prechod_reg"].items():
        g = gp.buffer(200).intersection(tvary[r].buffer(-300))
        kresli(g, ax, fc=zesvetli(BARVY_G[r], 0.72), ec="none", zorder=3.1)
        kresli(g, ax, fc="none", ec=BARVY_G[r], hatch="//////", lw=0, zorder=3.2)
    # přední steh podél hranice podregionu (nit tmavšího, u tmavých ploch světlejšího odstínu)
    for r in REGIONY:
        st = tvary[r].buffer(-700)
        if st.is_empty:
            continue
        c = BARVY_G[r]
        nit = ztmav(c, 0.55) if jas(c) > 0.5 else zesvetli(c, 0.6)
        kresli(st.boundary, ax, color=nit, lw=0.7, ls=(0, (3.4, 2.2)), zorder=3.3, capstyle="round")
    # reliéf jemně i přes plochy
    ax.imshow(stin_rgba(hs, 0.22, 0.12, (0.20, 0.14, 0.10)), extent=D["dem_extent"], origin="upper",
              interpolation="bilinear", zorder=3.4)
    # vodstvo
    kresli(D["nadrze"], ax, fc="#a9c8de", ec="#3b78b0", lw=0.2, zorder=4)
    for t, lw in ((1, 0.22), (2, 0.32), (3, 0.5), (4, 0.75), (5, 1.1)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#3b78b0", lw=lw, zorder=4, capstyle="round")
    # silnice: tlumené hnědé, dálnice dvojitou linkou
    sil = D["silnice"].set_index("typ")
    for typ, barva, lw in (("secondary", "#8d735f", 0.3), ("primary", "#6e5240", 0.5)):
        if typ in sil.index:
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color=barva, lw=lw, zorder=5)
    for typ in ("trunk", "motorway"):
        if typ in sil.index:
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color="#4f3a2c", lw=1.25, zorder=5.1)
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color="#f1e3c4", lw=0.45, zorder=5.2)
    # státní hranice: světlý pás a tenká plná linka
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#cbb593", lw=3.4, alpha=0.85, zorder=6, capstyle="round")
    kresli(hr, ax, color="#5b4636", lw=0.65, zorder=6.1)

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.5)
    kw_, kh, mez = 33.5, 16, 2.0
    Lw, Lh = 5 * kw_ + 4 * mez + 8, 2 * kh + mez + 25
    lx, ly = W - okr - Lw - 2.5, okr + 2.5
    tx, tw, th = okr + 2.5, 110, 38
    P.zaber_mm(axv, lx, ly, Lw, Lh)                                 # legenda
    P.zaber_mm(axv, tx, okr + 2.5, tw, th)                          # měřítko a tiráž
    font, fnad = "Nimbus Sans Narrow", "URW Gothic"
    # názvy podregionů v plochách, mimo okolí okresních měst (jejich popisky se kreslí vždy)
    s = sidla_vyber(D, ax)
    mesta = shapely.union_all([g.buffer(3800) for g in s[(s["rad"] == 3) & (s["stat"] == "CZ")].geometry])
    for r in REGIONY:
        c = BARVY_G[r]
        nazev_regionu(P, ax, tvary[r].difference(mesta), DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva="white" if jas(c) < 0.6 else NIT, max_fs=11.5, min_fs=5.0, weight="demibold",
                      zorder=10, sirka_znaku=0.72, alpha=0.92)
    popisy_okrsku(P, ax, D, font=font, barva=lambda r: "white" if jas(BARVY_G[r]) < 0.6 else NIT, fs=5.4,
                  weight="bold", zorder=9)
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        cz = r["stat"] == "CZ"
        if r["rad"] == 3:
            ms, fs, wt, txt = 3.2, 8.0, "bold", zkrat(r["nazev"]).upper()
        elif r["rad"] == 2:
            ms, fs, wt, txt = 2.4, 6.0, "bold", zkrat(r["nazev"])
        else:
            ms, fs, wt, txt = 1.2, 3.5, "normal", zkrat(r["nazev"])
        if not cz:
            fs *= 0.9
        barva = "#1f1712" if cz else "#6b5d50"
        t = P.u_bodu(x, y, txt, odstup=ms * 0.75 + 0.4, nutny=(r["rad"] == 3 and cz), fontsize=fs, family=font,
                     weight=wt, color=barva, zorder=9, path_effects=HALO(PLATNO, 1.0, 0.8))
        if t is not None:
            ax.plot(x, y, "s" if r["rad"] == 3 else "o", ms=ms, mfc=PLATNO, mec=barva,
                    mew=0.5 if r["rad"] > 1 else 0.3, zorder=8)
            P.zaber_bod(x, y, ms / 2)
    okoli_popisky(P, ax, fnad, barva="#9a8670", fs=8.5, weight="demibold", zorder=4, jen_kdyz_volno=True,
                  path_effects=HALO(PLATNO, 1.0, 0.6), **VALASSKO_HLEDAT(D))

    # --- titulní pás
    yb = H - okr - ban
    axv.add_patch(Rectangle((okr, yb), W - 2 * okr, ban, fc="#2b2119", ec="none", zorder=7))
    axv.text(okr + 9, yb + ban / 2 + 0.6, "S L O V Á C K O", ha="left", va="center", fontsize=34, family=fnad,
             weight="demibold", color=PLATNO, zorder=8)
    axv.text(okr + 152, yb + ban / 2 + 3.6, "národopisné podregiony", ha="left", va="center", fontsize=12.5,
             family=fnad, color="#e7c98d", zorder=8)
    axv.text(okr + 152, yb + ban / 2 - 3.6, "krojové okrsky a přechodná pásma", ha="left", va="center",
             fontsize=9.5, family=fnad, color="#cbb89a", zorder=8)
    axv.text(W - okr - 8, yb + ban / 2, "pracovní návrh\nprosinec 2026", ha="right", va="center", fontsize=8,
             family=fnad, color="#cbb89a", zorder=8, linespacing=1.25)

    # --- legenda: karty v barvě podregionu
    axv.add_patch(FancyBboxPatch((lx, ly), Lw, Lh, boxstyle="round,pad=0,rounding_size=2", fc=PLATNO,
                                 ec="#5b4636", lw=0.6, alpha=0.96, zorder=7))
    axv.text(lx + 4, ly + Lh - 4.6, "NÁRODOPISNÉ PODREGIONY", ha="left", va="center", fontsize=8, family=fnad,
             weight="demibold", color=NIT, zorder=8)

    def karta(x, y, r):
        c = BARVY_G[r]
        axv.add_patch(FancyBboxPatch((x, y), kw_, kh, boxstyle="round,pad=0,rounding_size=1.2", fc=c, ec="none",
                                     zorder=8))
        tc = "white" if jas(c) < 0.6 else NIT
        pr = PRECHODNE_REGIONY.get(r)
        axv.text(x + 3.2, y + kh / 2 + (1.6 if pr else 0), NAZVY_KARET.get(r, r), ha="left", va="center",
                 fontsize=6.6, family=fnad, weight="demibold", color=tc, zorder=9, linespacing=1.05)
        if pr:
            axv.text(x + 3.2, y + 2.6, pr[0], ha="left", va="center", fontsize=4.8, family=font,
                     style="italic", color=tc, zorder=9)

    y1 = ly + Lh - 10 - 3.5 - kh
    x1 = lx + 4
    for i, r in enumerate(LEGENDA_G[0]):
        karta(x1 + i * (kw_ + mez), y1, r)
    # Dolňácko: linka nad jeho čtyřmi kartami
    xd0, xd1 = x1, x1 + 4 * kw_ + 3 * mez
    axv.plot([xd0, xd0, xd1, xd1], [y1 + kh + 1.2, y1 + kh + 2.4, y1 + kh + 2.4, y1 + kh + 1.2], color=NIT, lw=0.55,
             zorder=8)
    axv.text((xd0 + xd1) / 2, y1 + kh + 2.4, " D O L Ň Á C K O ", ha="center", va="center", fontsize=5.6,
             family=fnad, color=NIT, zorder=9, bbox=dict(fc=PLATNO, ec="none", pad=0.4))
    y2 = y1 - mez - kh
    for i, r in enumerate(LEGENDA_G[1]):
        karta(x1 + i * (kw_ + mez), y2, r)
    yk = y2 - 5.2
    axv.add_patch(Rectangle((x1, yk - 1.8), 9, 3.6, fc=zesvetli("#a95a2c", 0.72), ec="none", zorder=8))
    axv.add_patch(Rectangle((x1, yk - 1.8), 9, 3.6, fc="none", ec="#a95a2c", hatch="//////", lw=0, zorder=8.1))
    axv.text(x1 + 11, yk, "přechodné pásmo nebo tradice přenesená po roce 1945", ha="left", va="center",
             fontsize=5.4, family=font, color=NIT, zorder=9)
    axv.plot([x1 + 92, x1 + 101], [yk, yk], color=ztmav("#dc9a2e", 0.55), lw=0.8, ls=(0, (3.4, 2.2)), zorder=9)
    axv.text(x1 + 103, yk, "steh podél hranice podregionu", ha="left", va="center", fontsize=5.4, family=font,
             color=NIT, zorder=9)
    axv.text(x1 + 148, yk, "kurzívou krojové okrsky", ha="left", va="center", fontsize=5.4, family=font,
             style="italic", color=NIT, zorder=9)

    # --- měřítko a tiráž vlevo dole
    y = okr + 2.5 + 1.4
    sw = tw - 4
    y += blok(axv, tx + 2, y, ZDROJE, sw, 3.0, family=font, color="#4a3d33", zorder=8) + 1.0
    y += blok(axv, tx + 2, y, POZN, sw, 3.4, family=font, color=NIT, zorder=8) + 2.6
    meritko_graficke(axv, tx + 4, y + 2.2, M, km=(0, 5, 10, 15), font=font, fs=5.5, barva=NIT, svetla=PLATNO)
    axv.text(tx + tw - 2, y + 3.0, "KONCEPT G – „nástěnná“", ha="right", va="center", fontsize=6, family=font,
             weight="bold", color=NIT, zorder=8)
    y += 8.6
    axv.add_patch(FancyBboxPatch((tx, okr + 2.5), tw, y - okr - 2.5, boxstyle="round,pad=0,rounding_size=2",
                                 fc=PLATNO, ec="#5b4636", lw=0.6, alpha=0.94, zorder=7))
    # rám stránky: dvojitá linka
    for d, lw in ((okr - 3.2, 1.2), (okr - 1.8, 0.4)):
        axv.add_patch(Rectangle((d, d), W - 2 * d, H - 2 * d, fc="none", ec=NIT, lw=lw, zorder=9))
    uloz(fig, "koncept_G_nastenna")


# =====================================================================================
# H – „Moderní plakát“: na výšku, ploché syté barvy, velká typografie, karty regionů
# =====================================================================================
BARVY_H = {"Podluží": "#cf1f2e", "Hanácké Slovácko": "#2c8c57", "Kyjovsko": "#f3b61a", "Strážnicko": "#1f4fa3",
           "Uherskohradišťsko": "#ee7a22", "Uherskobrodsko": "#8b1c3f", "Horňácko": "#232323",
           "Moravské Kopanice": "#28a3a3", "Luhačovské Zálesí": "#e7769c"}
KARTY = {  # střediska; typické (jen ukázkový text pro rozvržení – před tiskem ověřit)
    "Podluží": ("Břeclav · Lanžhot · Hodonín", "vrtěná, červenice, malované žudro"),
    "Hanácké Slovácko": ("Klobouky · Hustopeče · Kobylí", "víno, zavádka a skočná"),
    "Kyjovsko": ("Kyjov · Vracov · Svatobořice-Mistřín", "Slovácký rok, skočná"),
    "Strážnicko": ("Strážnice · Veselí nad Moravou", "MFF Strážnice, modrotisk, danaj"),
    "Uherskohradišťsko": ("Uherské Hradiště · Kunovice · Uh. Ostroh", "jízda králů, slavnosti vína"),
    "Uherskobrodsko": ("Uherský Brod · Vlčnov · Nivnice", "vlčnovská jízda králů"),
    "Horňácko": ("Velká nad Veličkou", "sedlácká, hudecké muziky"),
    "Moravské Kopanice": ("Starý Hrozenkov", "kopaničářské slavnosti, žítkovské bohyně"),
    "Luhačovské Zálesí": ("Luhačovice · Pozlovice", "lázně, Písní a tancem"),
}
HLAVNI_MESTA = ["Uherské Hradiště", "Uherský Brod", "Hodonín", "Břeclav", "Kyjov", "Strážnice", "Veselí nad Moravou",
                "Velká nad Veličkou", "Luhačovice", "Starý Hrozenkov", "Hustopeče", "Klobouky u Brna", "Lanžhot",
                "Bojkovice", "Kunovice", "Vlčnov", "Bzenec", "Uherský Ostroh", "Velké Pavlovice", "Zlín", "Otrokovice",
                "Ždánice", "Vracov", "Napajedla", "Slavičín"]


def koncept_H(D):
    W, H = 297, 420
    fig = plt.figure(figsize=(mm(W), mm(H)))
    krem = "#f6f0e4"
    fig.patch.set_facecolor(krem)
    F = "Montserrat"
    axv = osy_volne(fig, zorder=1)
    axv.text(16, H - 36, "SLOVÁCKO", fontsize=71, family=F, weight="black", color="#1c1c1c", va="center")
    axv.add_patch(Rectangle((17, H - 56), 60, 1.6, fc=BARVY_H["Podluží"], ec="none"))
    axv.text(17, H - 63.5, "N Á R O D O P I S N É   R E G I O N Y", fontsize=10.5, family=F, weight="semibold", color="#1c1c1c", va="center")
    axv.text(W - 16, H - 63.5, "mapa krojových a folklorních oblastí", fontsize=10.5, family=F, weight="medium", style="italic", color="#666", va="center", ha="right")
    M = 372000
    ax = osy_mapy(fig, (10, 150, W - 20, 198), (STRED[0] + 500, STRED[1] - 500), M, zorder=2)
    ax.patch.set_alpha(0)
    ok = okno(ax)
    reg = D["regiony"].set_index("region")
    hr = D["cz"].boundary.intersection(ok.buffer(-10)).simplify(250)
    kresli(hr, ax, color="#b9b2a4", lw=0.8, ls=(0, (1, 2.2)), zorder=2, capstyle="round")
    for n, lw in (("Morava", 2.2), ("Dyje", 1.8), ("Olšava", 1.1), ("Svratka", 1.2), ("Kyjovka", 0.8), ("Velička", 0.8)):
        kresli(D["reky"][D["reky"]["nazev"] == n].simplify(120), ax, color="#bcd4e6", lw=lw, zorder=2.2, capstyle="round")
    kresli(D["nadrze"][D["nadrze"].area > 2e6], ax, fc="#bcd4e6", ec="none", zorder=2.2)
    poradi = sorted(REGIONY, key=lambda r: -reg.loc[r, "geometry"].area)
    tvary = {}
    for r in poradi:
        g = vyhlad2(reg.loc[r, "geometry"].buffer(220), 1500)
        tvary[r] = g
        kresli(g, ax, fc=BARVY_H[r], ec=krem, lw=2.4, zorder=3, joinstyle="round")
    for r, gp in D["prechod_reg"].items():
        kresli(vyhlad2(gp.buffer(350), 600).intersection(tvary[r].buffer(-380)), ax, fc="none", ec=krem,
               hatch="\\\\\\\\", lw=0, zorder=3.2)
    for n, lw in (("Morava", 1.5), ("Dyje", 1.2), ("Olšava", 0.8)):
        kresli(D["reky"][D["reky"]["nazev"] == n].simplify(120).intersection(D["obrys"]), ax, color=krem, lw=lw, alpha=0.75,
               zorder=3.5, capstyle="round")
    P = Popisovac(ax, pad=0.6)
    for r in REGIONY:
        svetly = jas(BARVY_H[r]) < 0.62
        nazev_regionu(P, ax, tvary[r], DVA_RADKY.get(r, r.upper()), M, font=F, barva="white" if svetly else "#1c1c1c",
                      max_fs=13.5, min_fs=5.0, weight="extra bold", zorder=11, sirka_znaku=0.74)
    popisy_okrsku(P, ax, D, font=F, barva=lambda r: "white" if jas(BARVY_H[r]) < 0.62 else "#1c1c1c", fs=5.0,
                  weight="semibold", zorder=10, jen=POPISY_NUTNE, posun=(-500, 300), zalomit=True)
    s = D["sidla"]
    s = s[s["nazev"].isin(HLAVNI_MESTA) & (s["stat"] == "CZ") & s.within(ok)].drop_duplicates("nazev")
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        uvnitr = r["region"] != ""
        svetly = uvnitr and jas(BARVY_H[r["region"]]) < 0.62
        barva = "white" if svetly else "#1c1c1c"
        t = P.u_bodu(x, y, zkrat(r["nazev"]), odstup=2.6, fontsize=5.4, family=F, weight="semibold", color=barva if uvnitr else "#777",
                     zorder=10)
        if t is not None:
            ax.plot(x, y, "o", ms=2.6, mfc=krem if uvnitr else "#999", mec=barva if uvnitr else "#999", mew=0.7, zorder=9)
    okoli_popisky(P, ax, F, barva="#b3ab9b", fs=8, weight="bold", zorder=4, jen_kdyz_volno=True, **VALASSKO_HLEDAT(D))
    # karty regionů 3 × 3
    kw_, kh, x0, y0 = 86, 36, 16, 26
    for i, r in enumerate(LEGENDA):
        cx, cy = x0 + (i % 3) * (kw_ + 3.5), y0 + (2 - i // 3) * (kh + 3.5)
        b = BARVY_H[r]
        axv.add_patch(FancyBboxPatch((cx, cy), kw_, kh, boxstyle="round,pad=0,rounding_size=2.2", fc="white", ec="none", zorder=5))
        axv.add_patch(FancyBboxPatch((cx, cy), 27, kh, boxstyle="round,pad=0,rounding_size=2.2", fc=b, ec="none", zorder=5.5))
        axv.add_patch(Rectangle((cx + 20, cy), 7, kh, fc=b, ec="none", zorder=5.5))
        axv.text(cx + 31, cy + kh - 8.5, r, fontsize=10, family=F, weight="bold", color="#1c1c1c", va="center", zorder=7)
        axv.text(cx + 31, cy + kh - 16.5, KARTY[r][0], fontsize=5.4, family=F, weight="medium", color="#444", va="center", zorder=7)
        axv.text(cx + 31, cy + kh - 23, KARTY[r][1], fontsize=5.4, family=F, style="italic", color="#666", va="center", zorder=7)
        if r in PRECHODNE_REGIONY:
            axv.text(cx + 31, cy + kh - 28.6, PRECHODNE_REGIONY[r][1], fontsize=4.5, family=F, weight="semibold",
                     color=ztmav(b, 0.7), va="center", zorder=7)
    meritko_graficke(axv, 17, 152.5, M, km=(0, 10, 20, 30), font=F, fs=5, barva="#555", svetla=krem, popis_meritka=False)
    y = 2.4 + blok(axv, W - 16, 2.4, ZDROJE, W - 32, 2.9, ha="right", family=F, color="#777") + 0.8
    y += blok(axv, W - 16, y, POZN + " · texty na kartách jsou jen ukázka rozvržení", W - 32, 3.3, ha="right", family=F,
              color="#555") + 0.9
    axv.text(W - 16, y, "KONCEPT H – „moderní plakát“ (na výšku)", ha="right", fontsize=6, family=F, weight="bold", color="#1c1c1c")
    uloz(fig, "koncept_H_moderni_plakat")


# =====================================================================================
# I – „Stará mapa“: pergamen, kopečky, akvarelové lemování hranic, kartuš
# =====================================================================================
BARVY_I = {"Podluží": "#c4513f", "Hanácké Slovácko": "#5f9a86", "Kyjovsko": "#9aad52", "Strážnicko": "#5c82b3",
           "Uherskohradišťsko": "#d8b33a", "Uherskobrodsko": "#cf8338", "Horňácko": "#93699f",
           "Moravské Kopanice": "#86603f", "Luhačovské Zálesí": "#c97f95"}
SEPIE = "#40301f"


def kopecky(ax, D, oblast, velikost=900, min_relief=55):
    from scipy.ndimage import maximum_filter, minimum_filter, gaussian_filter
    k = 3
    dem = gaussian_filter(D["dem"][::k, ::k], 1.5)
    krok = D["dem_krok"] * k
    okn = int(2600 / krok) | 1
    mx = maximum_filter(dem, okn)
    mn = minimum_filter(dem, int(3600 / krok) | 1)
    jj, ii = np.where((dem == mx) & (dem - mn > min_relief))
    x0, x1, y0, y1 = D["dem_extent"]
    segs, fills = [], []
    for j, i in zip(jj, ii):
        x, y = x0 + (i + 0.5) * krok, y1 - (j + 0.5) * krok
        if not oblast.contains(Point(x, y)):
            continue
        rel = float(dem[j, i] - mn[j, i])
        s = velikost * (0.75 + min(rel, 420) / 260)
        t = np.linspace(0, math.pi, 13)
        px = x - s * np.cos(t)
        py = y + s * 0.62 * np.sin(t) ** 0.85
        fills.append(np.column_stack([px, py]))
        segs.append(np.column_stack([px, py]))
        for f in (0.30, 0.52, 0.72):                      # šrafy na stinné (pravé) straně
            tx = x + s * f
            ty = y + s * 0.62 * math.sin(math.acos(f)) ** 0.85
            segs.append(np.array([[tx, ty], [tx + s * 0.10, y + s * 0.03]]))
    for f in fills:
        ax.add_patch(MplPolygon(f, closed=True, fc="#f3e8cc", ec="none", alpha=0.75, zorder=4.4))
    ax.add_collection(LineCollection(segs, colors=SEPIE, linewidths=0.32, zorder=4.5, capstyle="round"))
    return shapely.union_all([shapely.Polygon(f) for f in fills]) if fills else None


def koncept_I(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    axv = osy_volne(fig, zorder=0)
    axv.imshow(papir((500, 707), seed=5), extent=(0, W, 0, H), aspect="auto", interpolation="bilinear", zorder=0)
    M = 285000
    okr = 14
    ax = osy_mapy(fig, (okr, okr, W - 2 * okr, H - 2 * okr), (STRED[0] + 2500, STRED[1] - 3000), M)
    ax.patch.set_alpha(0)
    ok = okno(ax)
    hs, _ = stinovani(D, podvzorek=3, prevyseni=6, vyhlazeni=2.0)
    ax.imshow(stin_rgba(hs, 0.28, 0.0, barva_stinu=(0.35, 0.25, 0.15)), extent=D["dem_extent"], origin="upper",
              interpolation="bilinear", zorder=1)
    reg = D["regiony"].set_index("region")
    for r in REGIONY:
        g = vyhlad(reg.loc[r, "geometry"], 180)
        kresli(g, ax, fc=BARVY_I[r], ec="none", alpha=0.16, zorder=2)
        for k, a in ((1, 0.62), (2, 0.40), (3, 0.24), (4, 0.12)):
            pas = g.buffer(-(k - 1) * 330).difference(g.buffer(-k * 330))
            kresli(pas, ax, fc=BARVY_I[r], ec="none", alpha=a, zorder=2.1)
    if not D["prechod"].is_empty:
        kresli(D["prechod"], ax, fc="none", ec=SEPIE, hatch="....", lw=0, alpha=0.35, zorder=2.3)
    kresli(D["nadrze"], ax, fc="#9db7c4", ec="#4d6a7c", lw=0.3, zorder=3)
    for t, lw in ((1, 0.25), (2, 0.4), (3, 0.6), (4, 0.9), (5, 1.4)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#4d6a7c", lw=lw, zorder=3, capstyle="round")
    for t, lw in ((4, 0.35), (5, 0.6)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#cfdde0", lw=lw, zorder=3.1, capstyle="round")
    sil = D["silnice"].set_index("typ")
    for typ in ("primary", "trunk", "motorway"):
        if typ in sil.index:
            kresli(gpd.GeoSeries([sil.loc[typ, "geometry"]]), ax, color=SEPIE, lw=0.3, ls=(0, (3, 1.5)), alpha=0.6, zorder=3.5)
    hory = kopecky(ax, D, ok)
    for r in REGIONY:
        kresli(vyhlad(reg.loc[r, "geometry"], 180).boundary, ax, color=ztmav(BARVY_I[r], 0.55), lw=0.5,
               ls=(0, (1.2, 1.4)), zorder=5)
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#7a2f2a", lw=2.8, alpha=0.22, zorder=5.2)
    kresli(hr, ax, color=SEPIE, lw=0.8, ls=(0, (5, 1.5, 1, 1.5)), zorder=5.3)
    # zeměpisná síť po 10'
    for lon in np.arange(16.0, 18.6, 1 / 6):
        xs, ys = LL2TM.transform(np.full(40, lon), np.linspace(48.3, 49.6, 40))
        ax.plot(xs, ys, color=SEPIE, lw=0.18, alpha=0.45, zorder=1.5)
    for lat in np.arange(48.5, 49.51, 1 / 6):
        xs, ys = LL2TM.transform(np.linspace(16.0, 18.6, 60), np.full(60, lat))
        ax.plot(xs, ys, color=SEPIE, lw=0.18, alpha=0.45, zorder=1.5)

    P = Popisovac(ax, pad=0.5)
    axt = osy_volne(fig, zorder=6)
    kx, ky, kw_, kh = W - okr - 104, okr + 5, 99, 59      # kartuš
    P.zaber_mm(axt, kx - 1, ky - 1, kw_ + 2, kh + 2)
    P.zaber_mm(axt, okr + 2, okr + 2, 40, 40)             # růžice
    for r in REGIONY:
        t = DVA_RADKY.get(r, r.upper())
        nazev_regionu(P, ax, reg.loc[r, "geometry"], t, M, font="P052", barva=ztmav(BARVY_I[r], 0.42), max_fs=16,
                      min_fs=4.8, weight="bold", style="italic", zorder=7, sirka_znaku=0.72, alpha=0.8, zabrat=False,
                      path_effects=HALO("#f4ead0", 1.6, 0.5))
    popisy_okrsku(P, ax, D, font="P052", barva=lambda r: ztmav(BARVY_I[r], 0.36), fs=5.6, zorder=8,
                  path_effects=HALO("#f4ead0", 1.3, 0.7))
    s = sidla_vyber(D, ax)
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        uvnitr = r["region"] != ""
        if r["rad"] == 3:
            ms, fs, kw = 3.6, 7.8, dict(weight="bold")
            txt = r["nazev"].upper()
        elif r["rad"] == 2:
            ms, fs, kw = 2.6, 6.0, dict(weight="bold")
            txt = r["nazev"]
        else:
            if not uvnitr:
                continue
            ms, fs, kw = 1.3, 3.5, dict(style="italic")
            txt = r["nazev"]
        t = P.u_bodu(x, y, txt, odstup=ms * 0.75 + 0.4, nutny=(r["rad"] == 3 and uvnitr), fontsize=fs, family="P052",
                     color=SEPIE if uvnitr else "#6d5a45", zorder=10, path_effects=HALO("#f4ead0", 0.9, 0.7), **kw)
        if t is not None:
            if r["rad"] >= 2:
                ax.plot(x, y, "o", ms=ms, mfc="#f4ead0", mec=SEPIE, mew=0.5, zorder=9)
                ax.plot(x, y, "o", ms=ms * 0.38, mfc="#9b2c22", mec="none", zorder=9.1)
            else:
                ax.plot(x, y, "o", ms=ms, mfc="none", mec=SEPIE, mew=0.4, zorder=9)
            P.zaber_bod(x, y, ms / 2)
    for n, f in (("Morava", 0.36), ("Morava", 0.80), ("Dyje", 0.7), ("Olšava", 0.55), ("Kyjovka", 0.5), ("Velička", 0.45),
                 ("Svratka", 0.6)):
        popis_reky(P, ax, D, n, f, fontsize=6.5, family="Z003", color="#3d5869", zorder=10,
                   path_effects=HALO("#f4ead0", 1.0, 0.7), jen_kdyz_volno=True)
    for v in vyber_vrcholy(D, D["obrys"].buffer(4000), n=9):
        P.u_bodu(v.geometry.x, v.geometry.y, f"{v['nazev']}", odstup=3.0, fontsize=4.6, family="Z003", color=SEPIE,
                 zorder=10, path_effects=HALO("#f4ead0", 0.9, 0.7))
    okoli_popisky(P, ax, "P052", barva="#6d5a45", fs=9, style="italic", alpha=0.9, zorder=8, jen_kdyz_volno=True,
                  **VALASSKO_HLEDAT(D, navic=hory))

    # rám, kartuš, růžice, měřítko
    for d, lw in ((0, 1.4), (1.6, 0.4)):
        axt.add_patch(Rectangle((okr - d, okr - d), W - 2 * okr + 2 * d, H - 2 * okr + 2 * d, fc="none", ec=SEPIE, lw=lw))
    for lon in np.arange(16.0, 18.6, 1 / 6):
        xs, _ = LL2TM.transform(lon, 49.33)
        xm = okr + (xs - ax.get_xlim()[0]) / M * 1000
        if okr + 6 < xm < W - okr - 6:
            d, m_ = int(lon + 1e-6), int(round((lon - int(lon + 1e-6)) * 60))
            axt.text(xm, H - okr + 2.6, f"{d}°{m_:02d}′", ha="center", va="bottom", fontsize=4.6, family="P052", color=SEPIE)
    for lat in np.arange(48.5, 49.51, 1 / 6):
        _, ys = LL2TM.transform(17.45, lat)
        ym = okr + (ys - ax.get_ylim()[0]) / M * 1000
        if okr + 6 < ym < H - okr - 6:
            d, m_ = int(lat + 1e-6), int(round((lat - int(lat + 1e-6)) * 60))
            axt.text(okr - 2.6, ym, f"{d}°{m_:02d}′", ha="right", va="center", fontsize=4.6, family="P052", color=SEPIE,
                     rotation=90)
    axt.add_patch(FancyBboxPatch((kx, ky), kw_, kh, boxstyle="round,pad=0,rounding_size=3", fc="#f6edd6", ec=SEPIE, lw=1.1, alpha=0.96))
    axt.add_patch(FancyBboxPatch((kx + 1.5, ky + 1.5), kw_ - 3, kh - 3, boxstyle="round,pad=0,rounding_size=2", fc="none", ec=SEPIE, lw=0.35))
    axt.text(kx + kw_ / 2, ky + kh - 14, "Slovácko", ha="center", va="center", fontsize=34, family="Z003", color="#5a1f18")
    axt.text(kx + kw_ / 2, ky + kh - 25.5, "čili  MORAVSKÉ  SLOVENSKO", ha="center", va="center", fontsize=7.5, family="P052", color=SEPIE)
    axt.text(kx + kw_ / 2, ky + kh - 31, "mapa národopisných krajů a podoblastí", ha="center", va="center", fontsize=7,
             family="P052", style="italic", color=SEPIE)
    axt.plot([kx + 14, kx + kw_ - 14], [ky + kh - 34.5] * 2, color=SEPIE, lw=0.4)
    # legenda: tečkování a přechodné regiony
    axt.add_patch(Rectangle((kx + 14, ky + 19.0), 6, 3.0, fc="#f6edd6", ec=SEPIE, hatch=".....", lw=0.3, alpha=0.75))
    axt.text(kx + 22, ky + 20.5, "přechodné pásmo nebo tradice přenesená po roce 1945", va="center", fontsize=4.9,
             family="P052", style="italic", color=SEPIE)
    for i, (r, pr) in enumerate(PRECHODNE_REGIONY.items()):
        axt.add_patch(Rectangle((kx + 14, ky + 15.0 - i * 4), 6, 3.0, fc=BARVY_I[r], ec=ztmav(BARVY_I[r], 0.55), lw=0.3, alpha=0.6))
        axt.text(kx + 22, ky + 16.5 - i * 4, f"{r}: {pr[1]}", va="center", fontsize=4.9, family="P052", style="italic",
                 color=SEPIE)
    meritko_graficke(axt, kx + 16, ky + 9, M, km=(0, 5, 10, 20), font="P052", fs=5.2, barva=SEPIE, svetla="#f6edd6",
                     popis_meritka=False)
    axt.text(kx + kw_ / 2, ky + 4.2, f"měřítko 1 : {M:,} · koncept I – „stará mapa“ · pracovní návrh hranic".replace(",", " "),
             ha="center", va="center", fontsize=4, family="P052", style="italic", color=SEPIE)
    ruzice(axt, okr + 21, okr + 20, 13, barva=SEPIE, svetla="#f6edd6")
    blok(axt, W / 2, 1.4, ZDROJE, W - 2 * okr - 16, 3.0, ha="center", family="P052", color=SEPIE)
    uloz(fig, "koncept_I_stara_mapa")


# =====================================================================================
# J – „Ze jmen“: typografická mapa. Každý katastr je vyplněný jménem své dědiny nebo města, velikost a sklon
#     písma určuje tvar katastru, barvu podregion. Hranice se nekreslí: podregiony vzniknou z barvy písma.
# =====================================================================================
BARVY_J = {"Podluží": "#c0392b", "Hanácké Slovácko": "#1e8573", "Kyjovsko": "#b9860b", "Strážnicko": "#2f62b5",
           "Uherskohradišťsko": "#5f8f1f", "Uherskobrodsko": "#d0651a", "Horňácko": "#6d4aa3",
           "Moravské Kopanice": "#7a5236", "Luhačovské Zálesí": "#c2447e"}
PAPIR_J = "#fbfaf5"
PISMO_J = "Nimbus Sans Narrow"
# názvy podregionů stojí vně mapy: (x, y v mm stránky A3, zarovnání); vodicí linka vede k nejbližšímu místu plochy
POPISKY_J = {"Podluží": (40, 60, "left"), "Hanácké Slovácko": (42, 236, "left"), "Kyjovsko": (160, 236, "left"),
             "Strážnicko": (222, 96, "left"), "Uherskohradišťsko": (182, 273, "left"),
             "Uherskobrodsko": (311, 118, "left"), "Horňácko": (262, 92, "left"),
             "Moravské Kopanice": (352, 146, "left"), "Luhačovské Zálesí": (340, 281, "left")}
VODA_J, VODA_PISMO_J = "#a9cbe8", "#4f8fc6"
# řeky psané jménem: (název, od, do, odsun) – v jakém podílu délky toku se hledá místo pro jméno a jak daleko
# od linky stojí účaří (v násobcích velikosti písma; záporně = pod linkou, tedy na vnější straně hraniční Moravy)
REKY_J = (("Morava", 0.05, 0.50, -0.95), ("Morava", 0.55, 0.98, 0.3), ("Dyje", 0.0, 1.0, 0.3), ("Olšava", 0.0, 1.0, 0.3),
          ("Kyjovka", 0.0, 1.0, 0.3), ("Velička", 0.0, 1.0, 0.3), ("Trkmanka", 0.0, 1.0, 0.3), ("Svratka", 0.0, 1.0, 0.3),
          ("Vlára", 0.0, 1.0, 0.3))


def jmena_J(D):
    """Katastry Slovácka se jménem, které se do nich píše: jméno sídla (OSM), které v katastru leží, jinak název
    katastru bez přívlastku („u Kyjova“). Katastry bez vlastního sídla, které jsou jen další částí téže obce
    (Předměstí, II), se spojí s jejím hlavním katastrem."""
    import re
    ku = D["ku"]
    sl = ku[ku["region"] != ""][["KOD", "NAZEV", "OBEC", "region", "prechod", "geometry"]].copy()
    s = D["sidla"]
    s = s[s["stat"] == "CZ"][["nazev", "place", "obyv", "geometry"]]
    j = gpd.sjoin(s, sl[["KOD", "geometry"]], predicate="within").sort_values("obyv", ascending=False)
    j = j.drop_duplicates("KOD").set_index("KOD")
    sl["jmeno"] = sl["KOD"].map(j["nazev"]).fillna("")
    sl["mesto"] = sl["KOD"].map(j["place"]).isin(["town", "city"])
    sl["bez"] = sl["jmeno"] == ""
    sl.loc[sl["bez"], "jmeno"] = [re.sub(r"( u .*| na Moravě| I+)$", "", n) for n in sl.loc[sl["bez"], "NAZEV"]]
    # další části téže obce bez vlastního jména
    for i in sl.index[sl["bez"]]:
        r = sl.loc[i]
        if "Předměstí" not in r["NAZEV"] and r["jmeno"] != r["OBEC"]:
            continue
        hl = sl.index[(sl["OBEC"] == r["OBEC"]) & (sl["region"] == r["region"]) & ~sl["bez"] & (sl["jmeno"] == r["OBEC"])]
        if len(hl):
            sl.at[hl[0], "geometry"] = sl.at[hl[0], "geometry"].buffer(1).union(r.geometry.buffer(1)).buffer(-1)
            sl = sl.drop(i)
    return sl.reset_index(drop=True)


_METRIKY_J = {}


def _radek_J(text, fp):
    """Rozsah kresby řádku písma velikosti 1: (x0, x1, y0, y1) od počátku účaří."""
    from matplotlib.textpath import TextPath
    klic = (text, hash(fp))
    if klic not in _METRIKY_J:
        v = TextPath((0, 0), text, size=1, prop=fp).vertices
        _METRIKY_J[klic] = (v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max())
    return _METRIKY_J[klic]


def _rozdeleni_J(jmeno, nejvic=3):
    """Všechna rozdělení jména na 1 až `nejvic` řádků (dělí se v mezerách a za spojovníkem)."""
    slova = jmeno.replace("-", "-\u0000").replace(" ", " \u0000").split("\u0000")
    n = len(slova)
    out = []
    for maska in range(2 ** (n - 1)):
        if bin(maska).count("1") >= nejvic:
            continue
        radky, akt = [], slova[0]
        for i in range(1, n):
            if maska >> (i - 1) & 1:
                radky.append(akt.strip()); akt = slova[i]
            else:
                akt += slova[i]
        radky.append(akt.strip())
        out.append(radky)
    return out


def _vepis_J(g, obd, stredy=None, n=15, kroky=12):
    """Největší velikost písma, při které se obdélníky řádků `obd` (násobky velikosti, od středu bloku) vejdou
    do plochy g; zkouší středy v pravidelné síti. Vrací (velikost, x, y)."""
    b = g.bounds
    if stredy is None:
        X, Y = np.meshgrid(np.linspace(b[0], b[2], n + 2)[1:-1], np.linspace(b[1], b[3], n + 2)[1:-1])
        m = shapely.contains_xy(g, X.ravel(), Y.ravel())
        cx, cy = X.ravel()[m], Y.ravel()[m]
        p = g.representative_point()
        cx, cy = np.append(cx, p.x), np.append(cy, p.y)
    else:
        cx, cy = stredy
    sir = max(o[1] - o[0] for o in obd)
    vys = max(o[3] for o in obd) - min(o[2] for o in obd)
    lo = np.zeros(len(cx))
    hi = np.full(len(cx), min((b[2] - b[0]) / sir, (b[3] - b[1]) / vys))
    for _ in range(kroky):
        s = (lo + hi) / 2
        ok = np.ones(len(cx), bool)
        for x0, x1, y0, y1 in obd:
            ok &= shapely.contains(g, shapely.box(cx + s * x0, cy + s * y0, cx + s * x1, cy + s * y1))
        lo, hi = np.where(ok, s, lo), np.where(ok, hi, s)
    i = int(lo.argmax())
    return lo[i], cx[i], cy[i]


def vepis_jmeno_J(geom, jmeno, fp, roztec=0.94, okraj=50):
    """Najde rozdělení na řádky, sklon, velikost a místo, při kterých jméno vyplní plochu co největším písmem.
    Vrací (velikost v metrech, úhel, [(text, x, y počátku účaří)], [obdélníky řádků])."""
    from shapely import affinity
    if geom.geom_type == "MultiPolygon":
        geom = max(geom.geoms, key=lambda q: q.area)
    geom = geom.buffer(-okraj) if not geom.buffer(-okraj).is_empty else geom
    if geom.geom_type == "MultiPolygon":
        geom = max(geom.geoms, key=lambda q: q.area)
    o = geom.centroid
    c = list(geom.minimum_rotated_rectangle.exterior.coords)
    e = max(((c[i], c[i + 1]) for i in range(4)), key=lambda p: math.dist(p[0], p[1]))
    th = math.degrees(math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]))
    th = (th + 90) % 180 - 90
    if abs(th) > 68:                                        # svislá jména se čtou vždy zdola nahoru
        th = 90.0
    nej = None
    for uhel in sorted({float(round(th))} | {float(a) for a in range(-75, 91, 15)}):
        g = affinity.rotate(geom, -uhel, origin=o)
        shapely.prepare(g)
        for radky in _rozdeleni_J(jmeno):
            m = [_radek_J(t, fp) for t in radky]
            nr = len(radky)
            horni, dolni = m[0][3], -(nr - 1) * roztec + m[-1][2]
            yc = (horni + dolni) / 2
            obd = [(-(x1 - x0) / 2, (x1 - x0) / 2, -i * roztec + y0 - yc, -i * roztec + y1 - yc)
                   for i, (x0, x1, y0, y1) in enumerate(m)]
            s, cx, cy = _vepis_J(g, obd)
            if s <= 0:
                continue
            body = s * (1 - 0.35 * (abs(uhel) / 90) ** 1.2)
            if nej is None or body > nej[0]:
                nej = (body, uhel, radky, m, obd, yc, g, (s, cx, cy))
    if nej is None:
        return None
    _, uhel, radky, m, obd, yc, g, (s, cx, cy) = nej
    # zpřesnění: jemnější síť středů kolem nejlepšího místa
    d = max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) / 16
    X, Y = np.meshgrid(cx + np.linspace(-d, d, 9), cy + np.linspace(-d, d, 9))
    s2, cx2, cy2 = _vepis_J(g, obd, stredy=(X.ravel(), Y.ravel()))
    if s2 > s:
        s, cx, cy = s2, cx2, cy2
    out = []
    for i, (t, (x0, x1, y0, y1)) in enumerate(zip(radky, m)):
        p = affinity.rotate(Point(cx - s * (x0 + x1) / 2, cy + s * (-i * roztec - yc)), uhel, origin=o)
        out.append((t, p.x, p.y))
    plochy = [affinity.rotate(box(cx + s * a0, cy + s * b0, cx + s * a1, cy + s * b1), uhel, origin=o)
              for a0, a1, b0, b1 in obd]
    return s, uhel, out, plochy


def text_po_care_J(ax, cara, text, vel_pt, meritko, fp, rozsah=(0.0, 1.0), obsazeno=None, odsun=0.3, proklad=0.25, **kw):
    """Napíše text podél čáry znak po znaku, zleva doprava. Střed textu hledá v podílu délky `rozsah` tak, aby text
    co nejméně zakryl plochu `obsazeno`; když by z ní zakryl víc než pětinu, nenapíše nic. `odsun` zvedá účaří
    nad čáru (záporný ji spouští pod ni) a `proklad` rozšiřuje mezery mezi znaky (v násobcích velikosti písma)."""
    from shapely.ops import substring
    from shapely.geometry import LineString
    from matplotlib.textpath import text_to_path
    if cara.coords[0][0] > cara.coords[-1][0]:
        cara, rozsah = LineString(list(cara.coords)[::-1]), (1 - rozsah[1], 1 - rozsah[0])
    k = vel_pt * 0.3528 / 1000 * meritko                    # metrů na jednotku písma
    vel = fp.get_size_in_points()
    konce = [text_to_path.get_text_width_height_descent(text[:i + 1], fp, False)[0] / vel for i in range(len(text))]
    zac = [0.0] + konce[:-1]
    delka = (konce[-1] + proklad * (len(text) - 1)) * k
    nej = None
    for kde in np.linspace(rozsah[0], rozsah[1], 60):
        d0 = kde * cara.length - delka / 2
        if d0 < 0 or d0 + delka > cara.length:
            continue
        zakryto = 0.0
        if obsazeno is not None:
            pas = substring(cara, d0, d0 + delka).buffer(math.copysign(1.15 * k, odsun), single_sided=True)
            zakryto = pas.intersection(obsazeno).area / max(pas.area, 1.0)
        cena = (round(zakryto, 2), abs(kde - sum(rozsah) / 2))
        if nej is None or cena < nej[0]:
            nej = (cena, d0)
    if nej is None or nej[0][0] > 0.2:
        return False
    d0 = nej[1]
    for i, z in enumerate(text):
        p1 = cara.interpolate(d0 + (zac[i] + i * proklad) * k)
        p2 = cara.interpolate(d0 + (konce[i] + i * proklad) * k)
        uh = math.atan2(p2.y - p1.y, p2.x - p1.x)
        ax.text(p1.x - odsun * k * math.sin(uh), p1.y + odsun * k * math.cos(uh), z, fontsize=vel_pt, fontproperties=fp,
                rotation=math.degrees(uh), rotation_mode="anchor", ha="left", va="baseline", clip_on=True, **kw)
    return True


def koncept_J(D):
    from matplotlib.font_manager import FontProperties
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(PAPIR_J)
    okr, pata = 8, 11                    # okraj stránky, tiráž pod mapou (mm)
    M = 262000
    b = D["obrys"].bounds
    ax = osy_mapy(fig, (okr, okr + pata, W - 2 * okr, H - 2 * okr - pata),
                  ((b[0] + b[2]) / 2 + 1500, (b[1] + b[3]) / 2 - 600), M)
    ax.set_facecolor(PAPIR_J)
    ok = okno(ax)
    font, fnad = PISMO_J, "URW Gothic"
    tmava = "#2b2722"
    reg = D["regiony"].set_index("region")
    # podklad: velmi světlý tón podregionu, státní hranice tečkovaně; žádné hranice katastrů
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"], ax, fc=zesvetli(BARVY_J[r], 0.90), ec=PAPIR_J, lw=1.1, zorder=2,
               joinstyle="round")
    kresli(D["cz"].boundary.intersection(ok.buffer(-10)), ax, color="#b5ada0", lw=0.7, ls=(0, (0.6, 2.6)), zorder=1.5,
           capstyle="round")
    # řeky: světlá linka; jméno se píše podél ní až po jménech katastrů, do místa, kde je nezakryje
    for t, lw in ((3, 0.5), (4, 0.7), (5, 1.0)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color=VODA_J, lw=lw, zorder=2.4, capstyle="round")

    # --- jména katastrů
    K = jmena_J(D)
    sousede = gpd.sjoin(K[["geometry"]], K[["geometry"]], predicate="intersects")
    ton = {}
    for i in K.geometry.area.sort_values(ascending=False).index:          # tři tóny, sousedé se střídají
        obsazene = [ton[j] for j in sousede.loc[[i], "index_right"] if j in ton]
        ton[i] = min(range(3), key=lambda t: (obsazene.count(t), t))
    TONY = (lambda c: ztmav(c, 0.80), lambda c: c, lambda c: zesvetli(ztmav(c, 0.95), 0.22))
    obsazeno = []
    for i, r in K.iterrows():
        kurziva = r["prechod"] != ""
        fp = FontProperties(family=font, weight="bold", style="italic" if kurziva else "normal")
        v = vepis_jmeno_J(r.geometry, r["jmeno"].upper(), fp)
        if v is None:
            continue
        s, uhel, radky, plochy = v
        obsazeno += plochy
        fs = s / M * 1000 / 0.3528
        barva = TONY[ton[i]](BARVY_J[r["region"]])
        if r["mesto"]:
            barva = ztmav(BARVY_J[r["region"]], 0.62)
        for t, x, y in radky:
            ax.text(x, y, t, fontsize=fs, fontproperties=fp, color=barva, rotation=uhel, rotation_mode="anchor",
                    ha="left", va="baseline", zorder=5, clip_on=True)

    obsazeno = shapely.union_all(obsazeno)
    fp_r = FontProperties(family="C059", style="italic")
    for nazev, od, do, odsun in REKY_J:
        g = shapely.line_merge(D["reky"][D["reky"]["nazev"] == nazev].geometry.union_all()).intersection(ok.buffer(-2500))
        casti = [c for c in (g.geoms if g.geom_type.startswith("Multi") else [g]) if c.geom_type == "LineString"]
        if not casti:
            continue
        c = max(casti, key=lambda q: q.length).simplify(700)
        if not text_po_care_J(ax, c, nazev, 8.0 if nazev in ("Morava", "Dyje") else 6.2, M, fp_r, rozsah=(od, do),
                              obsazeno=obsazeno, odsun=odsun, color=VODA_PISMO_J, zorder=2.6):
            print("   jméno řeky se nevešlo:", nazev)

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.6)
    # --- názvy podregionů vně mapy s vodicí linkou
    obce = D["obce"]
    for r in REGIONY:
        x, y, ha = POPISKY_J[r]
        c = BARVY_J[r]
        t1 = axv.text(x, y, r.upper(), ha=ha, va="bottom", fontsize=12.5, family=fnad, weight="demibold", color=ztmav(c, 0.8),
                      zorder=8)
        n = int((K["region"] == r).sum())
        dov = f"{n} jmen · {int((obce['region'] == r).sum())} obcí"
        if r in PRECHODNE_REGIONY:
            dov += " · " + PRECHODNE_REGIONY[r][0]
        axv.text(x, y - 1.2, dov, ha=ha, va="top", fontsize=6.2, family=font, color=tmava, zorder=8)
        w = sirka_mm(axv, t1)
        x0 = x if ha == "left" else x - w
        P.zaber_mm(axv, x0 - 1, y - 5, w + 2, 11.5)
        # vodicí linka od podtržení k nejbližšímu místu plochy
        (gx, gy) = ax.transData.inverted().transform(axv.transData.transform((x0 + w / 2, y - 0.4)))
        cil = shapely.shortest_line(Point(gx, gy), reg.loc[r, "geometry"].buffer(-350)).coords[1]
        cx, cy = axv.transData.inverted().transform(ax.transData.transform(cil))
        kx = min(max(cx, x0), x0 + w)
        ky = y - 4.4 if cy < y else y + 5.4
        axv.plot([kx, cx], [ky, cy], color=ztmav(c, 0.8), lw=0.6, zorder=7.5, solid_capstyle="round")
        axv.plot([cx], [cy], "o", ms=2.2, mfc=ztmav(c, 0.8), mec=PAPIR_J, mew=0.5, zorder=7.6)

    Lw, Lh = 104, 49
    lx, ly = W - okr - Lw - 2, okr + pata + 2
    P.zaber_mm(axv, lx, ly, Lw, Lh)
    P.zaber_mm(axv, okr + 2, H - okr - 36, 132, 34)
    # --- okolí: města mimo Slovácko jen jménem, okolní oblasti
    s = sidla_vyber(D, ax)
    for _, r in s[(s["region"] == "") & (s["rad"] >= 2)].iterrows():
        P.volny(r.geometry.x, r.geometry.y, zkrat(r["nazev"]).upper(), fontsize=6.6 if r["rad"] == 3 else 5.0, family=font,
                color="#a39b8e", jen_kdyz_volno=True, zorder=4)
    okoli_popisky(P, ax, fnad, barva="#c9c2b4", fs=9, weight="demibold", zorder=3, jen_kdyz_volno=True,
                  **VALASSKO_HLEDAT(D))

    # --- titul vlevo nahoře
    axv.text(okr + 5, H - okr - 13, "SLOVÁCKO", ha="left", va="center", fontsize=43, family=fnad, weight="demibold",
             color=tmava, zorder=8)
    axv.text(okr + 5.6, H - okr - 26.5, "napsané jmény svých dědin a měst", ha="left", va="center", fontsize=13,
             family="C059", style="italic", color=tmava, zorder=8)
    axv.text(okr + 5.6, H - okr - 33, "národopisné podregiony · typografická mapa", ha="left", va="center", fontsize=7.4,
             family=font, color="#6b645a", zorder=8)

    # --- legenda vpravo dole
    axv.text(lx + 2, ly + Lh - 4, "JAK MAPU ČÍST", ha="left", va="center", fontsize=7.6, family=fnad, weight="demibold",
             color=tmava, zorder=8)
    yv = ly + Lh - 10.5
    vz = BARVY_J["Kyjovsko"]
    radky = [("DĚDINA", "normal", vz, "jméno vyplňuje svůj katastr: čím větší katastr, tím větší písmo"),
             ("MĚSTO", "normal", ztmav(vz, 0.62), "tmavším odstínem města"),
             ("DĚDINA", "italic", vz, "kurzívou přechodné pásmo nebo tradice přenesená po roce 1945"),
             ("BARVA", "normal", BARVY_J["Strážnicko"],
              "barva písma je podregion; odstíny se střídají jen proto, aby se sousední jména nespojila")]
    for vzor, styl, c, text in radky:
        axv.text(lx + 2, yv, vzor, ha="left", va="center", fontsize=8.2, family=font, weight="bold", style=styl, color=c,
                 zorder=8)
        rt = zalom(axv, text, Lw - 22, 5.4, family=font)
        axv.text(lx + 19, yv, "\n".join(rt), ha="left", va="center", fontsize=5.4, family=font, color=tmava, zorder=8,
                 linespacing=1.12)
        yv -= 6.6
    axv.text(lx + 2, yv, "Morava", ha="left", va="center", fontsize=7.6, family="C059", style="italic", color=VODA_PISMO_J,
             zorder=8)
    axv.text(lx + 19, yv, "řeky jsou napsané svým jménem · šedě města a oblasti mimo Slovácko", ha="left", va="center",
             fontsize=5.4, family=font, color=tmava, zorder=8)
    meritko_graficke(axv, lx + 2, ly + 1.8, M, km=(0, 5, 10, 15), font=font, fs=5.2, barva=tmava, svetla=PAPIR_J,
                     popis_meritka=False, vyska=1.3)
    # --- tiráž pod mapou
    axv.plot([okr, W - okr], [okr + pata + 0.3] * 2, color="#b5ada0", lw=0.4, zorder=7)
    axv.text(okr, okr + pata - 3.2, "KONCEPT J – „ze jmen“", fontsize=6.2, family=font, weight="bold", va="center",
             color=tmava)
    axv.text(okr + 36, okr + pata - 3.2, "PRACOVNÍ NÁVRH VZHLEDU (prosinec 2026) · jména sídel z OpenStreetMap, "
             "u katastrů bez vlastního sídla název katastru", fontsize=3.6, family=font, color="#4a4136", va="center")
    blok(axv, okr, okr + pata - 5.6, ZDROJE, (W - 2 * okr) * 0.94, 2.8, va="top", family=font, color="#555", lh=1.25)
    uloz(fig, "koncept_J_ze_jmen")


# =====================================================================================
# K – „Šablona“: mapa jako školní obkreslovací šablona z průhledného plastu. Hranice podregionů a řeky jsou
#     štěrbiny, města otvory, názvy jsou ryté; spodní hrana je pravítko v kilometrech skutečnosti. Kreslí se
#     tak, aby tvar šel rovnou vyříznout laserem nebo řezacím plotrem z jednoho kusu (štěrbiny drží můstky).
# =====================================================================================
BARVY_K = {"Podluží": "#d5443b", "Hanácké Slovácko": "#249680", "Kyjovsko": "#e0a51c", "Strážnicko": "#3d74c9",
           "Uherskohradišťsko": "#78a534", "Uherskobrodsko": "#e07f2e", "Horňácko": "#8156b3",
           "Moravské Kopanice": "#8d6344", "Luhačovské Zálesí": "#d65c95"}
PLAST_K, HRANA_K, RYTI_K = "#ff8a1c", "#f05a00", "#5c2400"      # plast, jeho svítící hrana, rytý popis
PAPIR_K, MRIZKA_K, TUHA_K = "#fdfdf9", "#c5d6e8", "#4b4b4f"     # čtverečkovaný papír pod šablonou, tužka
NAZVY_K = {"Hanácké Slovácko": "HANÁCKÉ\nSLOVÁCKO", "Luhačovské Zálesí": "LUHAČOVSKÉ\nZÁLESÍ",
           "Moravské Kopanice": "MORAVSKÉ\nKOPANICE", "Uherskohradišťsko": "UHERSKO-\nHRADIŠŤSKO"}


def sterbiny_K(cara, delka=17.0, mustek=2.2, okraj=2.7):
    """Rozdělí čáru (mm) na úseky štěrbin: mezi úseky zůstane můstek, na obou koncích čáry okraj."""
    from shapely.ops import substring
    L = cara.length
    if L < 2 * okraj + 2.5:
        return []
    n = max(1, int(round((L - 2 * okraj + mustek) / (delka + mustek))))
    d = (L - 2 * okraj - (n - 1) * mustek) / n
    return [substring(cara, okraj + k * (d + mustek), okraj + k * (d + mustek) + d) for k in range(n)]


def pismo_K(text, fp, vyska, x, y, mustek=1.3):
    """Písmena k vyříznutí (plochy v mm, levý dolní roh v x, y; `vyska` = výška verzálek). Písmena s uzavřeným
    vnitřkem (O, A) dostanou svislý můstek, aby vnitřek nevypadl."""
    from matplotlib.textpath import TextPath
    from shapely import affinity
    from shapely.geometry import Polygon
    tp = TextPath((0, 0), text, size=100, prop=fp)
    g = None
    for v in tp.to_polygons(closed_only=True):
        if len(v) >= 4:
            q = Polygon(v).buffer(0)
            g = q if g is None else g.symmetric_difference(q)
    k = vyska / TextPath((0, 0), "H", size=100, prop=fp).vertices[:, 1].max()
    g = affinity.translate(affinity.scale(g, k, k, origin=(0, 0)), x, y)
    for q in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        for d in q.interiors:
            cx = d.centroid.x
            g = g.difference(box(cx - mustek / 2, q.bounds[1] - 1, cx + mustek / 2, q.bounds[3] + 1))
    return g


def koncept_K(D):
    from matplotlib.font_manager import FontProperties
    from shapely import affinity
    from shapely.geometry import LineString
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(PAPIR_K)
    okr, pata = 8, 11                    # okraj stránky, tiráž pod šablonou (mm)
    M = 300000
    font, fnad = "Nimbus Sans Narrow", "URW Gothic"
    b = D["obrys"].bounds
    stred = ((b[0] + b[2]) / 2 + 2500, (b[1] + b[3]) / 2 + 500)
    k = 1000 / M
    na_mm = lambda g: affinity.affine_transform(g, [k, 0, 0, k, W / 2 - stred[0] * k, H / 2 - stred[1] * k])

    # --- čtverečkovaný papír pod šablonou
    axp = osy_volne(fig, zorder=1)
    y0 = okr + pata
    for x in np.arange(0, W + 0.1, 5):
        axp.plot([x, x], [y0, H], color=MRIZKA_K, lw=0.3, zorder=1)
    for y in np.arange(y0, H + 0.1, 5):
        axp.plot([0, W], [y, y], color=MRIZKA_K, lw=0.3, zorder=1)

    # --- tvar šablony: deska se zaoblenými rohy, z ní se odečtou štěrbiny, otvory a písmena
    sx0, sy0, sx1, sy1 = okr + 1, okr + pata + 2.5, W - okr - 1, H - okr - 1
    deska = box(sx0 + 5, sy0 + 5, sx1 - 5, sy1 - 5).buffer(5)
    reg = D["regiony"].set_index("region")
    obrys = na_mm(D["obrys"]).simplify(0.2)
    casti = lambda g: [c for c in (g.geoms if g.geom_type.startswith("Multi") else [g]) if c.geom_type == "LineString"]
    vnitrni = [c for h in spolecne_hranice(reg).values() for c in casti(na_mm(h).simplify(0.2))]
    # vnější obrys se dělí v místech, kde na něj nasedá hranice podregionů
    styky = shapely.union_all([Point(c.coords[q]).buffer(0.2) for c in vnitrni for q in (0, -1)])
    vnejsi = casti(shapely.line_merge(obrys.boundary.difference(styky)))
    # města: otvory
    s = D["sidla"]
    s = s[(s["region"] != "") & (s["stat"] == "CZ") & (s["place"] != "village")].sort_values("obyv", ascending=False)
    mesta = [(q["nazev"], na_mm(q.geometry), 1.7 if q["nazev"] in OKRESNI else 1.15) for _, q in s.iterrows()]
    otvory = shapely.union_all([g.buffer(r) for _, g, r in mesta])
    kolem_mest = shapely.union_all([g.buffer(r + 1.3) for _, g, r in mesta])
    useky_h = [u for c in vnitrni + vnejsi for u in sterbiny_K(c)]
    useky_h = [u for c in useky_h for u in casti(c.difference(kolem_mest)) if u.length > 1.5]
    hranice = shapely.union_all([u.buffer(0.65) for u in useky_h])
    useky_r = []
    for nazev in ("Morava", "Dyje"):
        g = shapely.line_merge(D["reky"][D["reky"]["nazev"] == nazev].geometry.union_all()).intersection(D["obrys"])
        g = na_mm(g).simplify(0.25).difference(hranice.buffer(1.5)).difference(kolem_mest)
        for c in casti(g):
            useky_r += sterbiny_K(c, delka=13.0, mustek=1.8, okraj=0.4)
    reky = shapely.union_all([u.buffer(0.42) for u in useky_r])
    # titul vyříznutý v desce, značky k obkreslení a šipka k severu
    fp_t = FontProperties(family="Montserrat", weight="extra bold")
    titul = pismo_K("SLOVÁCKO", fp_t, 15.5, sx0 + 9, sy1 - 27)
    zx, zy = sx1 - 118, sy0 + 82
    znacky = shapely.union_all([Point(zx + 4, zy).buffer(3.2), Point(zx + 15, zy).buffer(1.9),
                                box(zx + 23, zy - 2.6, zx + 28.2, zy + 2.6),
                                shapely.Polygon([(zx + 34, zy - 2.8), (zx + 40.4, zy - 2.8), (zx + 37.2, zy + 3.0)]),
                                shapely.Polygon([(sx1 - 14, sy1 - 30), (sx1 - 10.6, sy1 - 30), (sx1 - 10.6, sy1 - 18),
                                                 (sx1 - 8, sy1 - 18), (sx1 - 12.3, sy1 - 10), (sx1 - 16.6, sy1 - 18),
                                                 (sx1 - 14, sy1 - 18)])])
    plast = deska.difference(shapely.union_all([hranice, reky, otvory, titul, znacky]))
    # krčky užší než 0,7 mm by se při řezání ulomily: odstraní se i s drobnými ostrůvky, které by vypadly
    plast = plast.buffer(-0.35).buffer(0.35)
    if plast.geom_type != "Polygon":
        kusy = sorted(plast.geoms, key=lambda q: -q.area)
        if kusy[1].area > 3:
            print(f"   šablona se rozpadá: chybí můstek u kusu {kusy[1].area:.0f} mm²")
        plast = kusy[0]

    axv = osy_volne(fig, zorder=2)
    for d, al in ((1.5, 0.07), (0.8, 0.10)):
        kresli(affinity.translate(plast, d, -d), axv, fc="#3a2a1a", ec="none", alpha=al, zorder=2)
    kresli(plast, axv, fc=PLAST_K, ec="none", alpha=0.74, zorder=3)
    kresli(plast.boundary, axv, color=HRANA_K, lw=0.55, alpha=0.9, zorder=3.1)
    # odlesk na plastu: dva šikmé světlé pruhy
    for x, w in ((sx0 + 150, 30), (sx0 + 190, 9)):
        pruh = shapely.Polygon([(x, sy0), (x + w, sy0), (x + w + 95, sy1), (x + 95, sy1)])
        kresli(pruh.intersection(plast), axv, fc="white", ec="none", alpha=0.085, zorder=3.05)
    # tužka: v západní části je už obkresleno
    hotovo = na_mm(shapely.union_all([reg.loc[r, "geometry"] for r in ("Podluží", "Hanácké Slovácko")])).buffer(0.5)
    axv.add_collection(LineCollection([np.array(u.coords) for u in useky_h + useky_r if hotovo.intersects(u)],
                                      colors=[TUHA_K], linewidths=0.75, alpha=0.9, zorder=2.6, capstyle="round"))
    for _, g, r in mesta:
        if hotovo.contains(g):
            axv.add_patch(plt.Circle((g.x, g.y), r - 0.12, fc="none", ec=TUHA_K, lw=0.6, alpha=0.9, zorder=2.6))

    # --- rytý popis na šabloně: přechodná pásma šrafou, názvy podregionů, měst, okrsků a řek
    ax = osy_mapy(fig, (0, 0, W, H), stred, M, zorder=4)
    ax.patch.set_alpha(0)
    ryti = dict(color=RYTI_K, alpha=0.88)
    volne = shapely.union_all([reg.loc[r, "geometry"].buffer(-800) for r in REGIONY])       # dál od štěrbin
    kresli(D["prechod"].intersection(volne), ax, fc="none", ec=RYTI_K, hatch="//////", lw=0, alpha=0.5, zorder=4)
    P = Popisovac(ax, pad=0.5)
    for (x0_, y0_, w_, h_) in ((sx0, sy1 - 46, 128, 46), (sx1 - 124, sy0, 124, 92), (sx0, sy0, sx1 - sx0, 13)):
        P.zaber_mm(axv, x0_, y0_, w_, h_)
    prekazky = shapely.union_all([q.geometry.buffer(2300) for _, q in s.iterrows()]
                                 + [D["reky"][D["reky"]["nazev"].isin(["Morava", "Dyje"])].geometry.union_all().buffer(900)])
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"].buffer(-700).difference(prekazky), NAZVY_K.get(r, r.upper()), M,
                      font=fnad, barva=RYTI_K, max_fs=12.5, min_fs=5.4, weight="demibold", zorder=6, sirka_znaku=0.74,
                      alpha=0.88)
    do_mapy = lambda x, y: ax.transData.inverted().transform(axv.transData.transform((x, y)))
    for nazev, g, r in mesta:
        P.zaber_bod(*do_mapy(g.x, g.y), r / 25.4 * 72)
    for u in useky_h + useky_r:                              # popisky se štěrbinám vyhnou
        for d in np.arange(0, u.length, 1.2):
            q = u.interpolate(d)
            P.zaber_bod(*do_mapy(q.x, q.y), 2.2)
    for nazev, g, r in mesta:
        x, y = do_mapy(g.x, g.y)
        for odstup in (1.2, 5.0):                            # když není místo těsně u otvoru, zkusí se o kus dál
            if P.u_bodu(x, y, zkrat(nazev), odstup=r / 25.4 * 72 + odstup, fontsize=6.0 if r > 1.5 else 5.2,
                        family=font, weight="bold", zorder=6, **ryti) is not None:
                break
    popisy_okrsku(P, ax, D, font=font, barva=lambda r: RYTI_K, fs=5.0, weight="bold", zorder=6, alpha=0.8, vynech=())
    popis_reky(P, ax, D, "Morava", 0.245, fontsize=6.4, family="C059", style="italic", zorder=6, odsun=900, **ryti)
    popis_reky(P, ax, D, "Dyje", 0.72, fontsize=6.4, family="C059", style="italic", zorder=6, odsun=900, **ryti)
    okoli_popisky(P, ax, fnad, barva=RYTI_K, fs=7.2, weight="demibold", zorder=5, jen_kdyz_volno=True, alpha=0.45,
                  staty=False, **VALASSKO_HLEDAT(D))

    axr = osy_volne(fig, zorder=5)
    # titul: pod vyříznutými písmeny rytý podtitul
    axr.text(sx0 + 9.4, sy1 - 32.5, "národopisné podregiony", ha="left", va="center", fontsize=13, family=fnad,
             weight="demibold", zorder=6, **ryti)
    axr.text(sx0 + 9.4, sy1 - 39, f"šablona k obkreslování · 1 : {M:,}".replace(",", " ") + " · štěrbiny: hranice a řeky · "
             "otvory: města", ha="left", va="center", fontsize=6.4, family=font, zorder=6, **ryti)
    axr.text(sx1 - 12.3, sy1 - 7.2, "S", ha="center", va="center", fontsize=8, family=fnad, weight="demibold", zorder=6,
             **ryti)
    # pravítko na spodní hraně: dílek = 1 km skutečnosti
    px0, py0 = sx0 + 8, sy0
    n_km = int((sx1 - 8 - px0) / k / 1000)
    for q in range(n_km + 1):
        d = 4.6 if q % 10 == 0 else 3.2 if q % 5 == 0 else 2.0
        axr.plot([px0 + q * k * 1000] * 2, [py0, py0 + d], lw=0.45 if q % 5 else 0.6, zorder=6, **ryti)
        if q % 10 == 0:
            axr.text(px0 + q * k * 1000, py0 + 5.3, f"{q}", ha="center", va="bottom", fontsize=5.6, family=font,
                     weight="bold", zorder=6, **ryti)
    axr.text(px0 + n_km * k * 1000 + 2.2, py0 + 5.3, "km", ha="left", va="bottom", fontsize=5.6, family=font,
             weight="bold", zorder=6, **ryti)
    axr.text(px0 + 4.4, py0 + 9.6, f"pravítko v kilometrech skutečnosti · 1 : {M:,}".replace(",", " ")
             + f" (při tisku A3) · 1 cm = {M / 100000:g} km".replace(".", ","), ha="left", va="center", fontsize=4.8,
             family=font, zorder=6, **ryti)
    # značky k obkreslení a vysvětlivky
    for x, text in ((zx + 4, "město"), (zx + 15, "dědina"), (zx + 25.6, "stavba"), (zx + 37.2, "vrch")):
        axr.text(x, zy - 5.2, text, ha="center", va="center", fontsize=4.6, family=font, zorder=6, **ryti)
    axr.text(zx + 46, zy + 1.4, "ZNAČKY K OBKRESLENÍ", ha="left", va="center", fontsize=6.0, family=fnad,
             weight="demibold", zorder=6, **ryti)
    axr.text(zx + 46, zy - 2.6, "šrafa: přechodné pásmo nebo tradice přenesená po roce 1945", ha="left", va="center",
             fontsize=4.8, family=font, zorder=6, **ryti)

    # --- lístek s ukázkou: obkresleno tužkou a vybarveno pastelkami
    kx, ky, kw_, kh = sx1 - 119, sy0 + 15, 112, 58
    for d, al in ((1.2, 0.08), (0.6, 0.10)):
        axr.add_patch(Rectangle((kx + d, ky - d), kw_, kh, fc="#3a2a1a", ec="none", alpha=al, zorder=6))
    axr.add_patch(Rectangle((kx, ky), kw_, kh, fc="#fffefb", ec="#d8d2c6", lw=0.4, zorder=6.1))
    Mi = 1250000
    axi = osy_mapy(fig, (kx + 1, ky + 1, 80, kh - 2), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2 - 2500), Mi, zorder=7)
    axi.patch.set_alpha(0)
    rng = np.random.default_rng(4)
    for q, r in enumerate(REGIONY):
        g = reg.loc[r, "geometry"].buffer(-350)
        uhel = (35, -40, 60, -20, 20, -55, 75, 5, -70)[q]
        gb = g.bounds
        cx, cy = (gb[0] + gb[2]) / 2, (gb[1] + gb[3]) / 2
        Rr = math.hypot(gb[2] - gb[0], gb[3] - gb[1]) / 2 + 800
        cary = [LineString([(cx - Rr, cy + t + rng.normal(0, 60)), (cx + Rr, cy + t + rng.normal(0, 60))])
                for t in np.arange(-Rr, Rr, 0.62 * Mi / 1000)]
        tahy = affinity.rotate(shapely.MultiLineString(cary), uhel, origin=(cx, cy)).intersection(g)
        kresli(tahy, axi, color=BARVY_K[r], lw=0.75, alpha=0.8, zorder=3, capstyle="round")
    kresli(shapely.union_all([reg.loc[r, "geometry"].boundary for r in REGIONY]).simplify(250), axi, color=TUHA_K, lw=0.6,
           alpha=0.9, zorder=4, capstyle="round")
    axr.text(kx + 83, ky + kh - 5.5, "Obkresleno\na vybarveno", ha="left", va="top", fontsize=8.5, family="Kalam",
             color=TUHA_K, zorder=8, linespacing=1.0)
    for q, r in enumerate(LEGENDA):
        y = ky + kh - 19 - q * 4.1
        axr.plot([kx + 83, kx + 87.5], [y, y], color=BARVY_K[r], lw=2.2, alpha=0.8, solid_capstyle="round", zorder=8)
        axr.text(kx + 89, y, r, ha="left", va="center", fontsize=5.4, family="Kalam", color=TUHA_K, zorder=8)

    # --- tiráž pod šablonou
    axr.text(okr, okr + pata - 3.2, "KONCEPT K – „šablona“", fontsize=6.2, family="Open Sans", weight="bold", va="center",
             color="#2c2823")
    axr.text(okr + 38, okr + pata - 3.2, "PRACOVNÍ NÁVRH VZHLEDU (prosinec 2026) · tvar je připravený k vyříznutí z jednoho "
             "kusu průhledného plastu; popis se ryje nebo tiskne", fontsize=3.6, family="Open Sans", color="#4a4136",
             va="center")
    blok(axr, okr, okr + pata - 5.6, ZDROJE, (W - 2 * okr) * 0.94, 2.8, va="top", family="Open Sans", color="#555", lh=1.25)
    uloz(fig, "koncept_K_sablona")


# =====================================================================================
# M – „Řezy krajinou“: mapa bez ploch a bez hranic, jen z čar. Každá čára je řez terénem od západu k východu,
#     řezy jdou za sebou od jihu k severu a jsou vidět šikmo shora (kosoúhlé promítání, výšky převýšené).
#     Barva čáry je podregion; hranice vznikne tam, kde čára změní barvu. Kresba je čistě čárová, takže ji
#     vedle tisku zvládne i kreslicí plotr s devíti pery.
# =====================================================================================
BARVY_M = {"Podluží": "#ff5b4f", "Hanácké Slovácko": "#2fd1b2", "Kyjovsko": "#ffc83a", "Strážnicko": "#58a6ff",
           "Uherskohradišťsko": "#a5e04b", "Uherskobrodsko": "#ff9340", "Horňácko": "#b790ff",
           "Moravské Kopanice": "#ead9b4", "Luhačovské Zálesí": "#ff7fbd"}
TMA_M = "#0f1115"        # podklad
OKOLI_M = "#4a505c"      # řezy mimo Slovácko
VODA_M = "#eef4fb"
NAZVY_M = {"Hanácké Slovácko": "HANÁCKÉ\nSLOVÁCKO", "Luhačovské Zálesí": "LUHAČOVSKÉ\nZÁLESÍ",
           "Moravské Kopanice": "MORAVSKÉ\nKOPANICE"}
REZY_M = dict(krok_radku=11, krok_sloupcu=3, zkraceni=0.74, prevyseni=7.0, zakladna=150.0)


def rezy_M(D, krok_radku, krok_sloupcu, zkraceni, prevyseni, zakladna, dosah=16000):
    """Řezy terénem pro kosoúhlý pohled od jihu.
    Vrací (X, Yp, trida, viditelne, promitni): X a Yp jsou souřadnice bodů řezů (řádky od severu k jihu),
    trida je pořadí podregionu + 1 (záporně v přechodném pásmu) a mimo Slovácko -100 až -104 podle vzdálenosti
    od něj; viditelne říká, které body nezakrývá terén před nimi; promitni(x, y) převede bod mapy do souřadnic
    kresby (výšku čte z modelu)."""
    from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
    from rasterio import features
    from rasterio.transform import from_origin
    krok = D["dem_krok"]
    x0, x1, y0, y1 = D["dem_extent"]
    dem = gaussian_filter(D["dem"].astype("float32"), 2.2)
    Z = dem[krok_radku // 2::krok_radku, krok_sloupcu // 2::krok_sloupcu]
    ny, nx = Z.shape
    dx, dy = krok * krok_sloupcu, krok * krok_radku
    xs = x0 + (krok_sloupcu // 2 + 0.5) * krok + np.arange(nx) * dx
    ys = y1 - (krok_radku // 2 + 0.5) * krok - np.arange(ny) * dy
    tr = from_origin(xs[0] - dx / 2, ys[0] + dy / 2, dx, dy)
    reg = D["regiony"].set_index("region")
    trida = features.rasterize(((reg.loc[r, "geometry"], i + 1) for i, r in enumerate(REGIONY)), out_shape=Z.shape,
                               transform=tr, fill=0, dtype="int16")
    pas = features.rasterize([(D["prechod"], 1)], out_shape=Z.shape, transform=tr, fill=0, dtype="uint8")
    trida = np.where(pas == 1, -trida, trida)
    # okolí: čím dál od Slovácka, tím slabší čára (stupně -100, -101 …), za dosahem se nekreslí
    dal = distance_transform_edt(trida == 0, sampling=(dy, dx))
    stupen = np.clip((dal / dosah * 4).astype(int), 0, 4)
    trida = np.where(trida == 0, -100 - stupen, trida)
    X = np.broadcast_to(xs, Z.shape)
    Yp = ys[:, None] * zkraceni + (Z - zakladna) * prevyseni
    # zakrytí: od jihu (vpředu) k severu, obzor je nejvyšší dosud nakreslený bod ve sloupci
    viditelne = np.zeros(Z.shape, bool)
    obzor = np.full(nx, -np.inf)
    for i in range(ny - 1, -1, -1):
        viditelne[i] = Yp[i] > obzor + 1.0
        obzor = np.maximum(obzor, Yp[i])

    def promitni(x, y):
        skalar = np.ndim(x) == 0
        x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
        z = map_coordinates(dem, [(y1 - y) / krok - 0.5, (x - x0) / krok - 0.5], order=1, mode="nearest")
        yp = y * zkraceni + (z - zakladna) * prevyseni
        return (float(x[0]), float(yp[0])) if skalar else (x, yp)

    return X, Yp, trida, viditelne, promitni


def cary_M(X, Yp, trida, viditelne):
    """Rozdělí řezy na souvislé viditelné úseky stejné třídy: {třída: [pole bodů, …]}."""
    out = {}
    for i in range(X.shape[0]):
        t = trida[i, :-1].astype(int).copy()
        t[~(viditelne[i, :-1] & viditelne[i, 1:])] = 9999
        zlomy = np.flatnonzero(np.diff(t)) + 1
        for a, b in zip(np.r_[0, zlomy], np.r_[zlomy, len(t)]):
            if t[a] == 9999 or t[a] <= -104:
                continue
            out.setdefault(int(t[a]), []).append(np.column_stack([X[i, a:b + 1], Yp[i, a:b + 1]]))
    return out


def koncept_M(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(TMA_M)
    okr, pata = 8, 11                    # okraj stránky, tiráž pod mapou (mm)
    M = 262000
    font, fnad = "Open Sans", "Montserrat"
    svetla, seda = "#eef0f3", "#9aa0ab"
    p = REZY_M
    X, Yp, trida, viditelne, promitni = rezy_M(D, **p)
    b = D["obrys"].bounds
    stred = ((b[0] + b[2]) / 2 + 1200, (b[1] + b[3]) / 2 * p["zkraceni"] + 2600)
    ax = osy_mapy(fig, (okr, okr + pata, W - 2 * okr, H - 2 * okr - pata), stred, M)
    ax.set_facecolor(TMA_M)

    # --- řezy: okolí slábnoucí šedou, podregiony barvou, přechodná pásma čárkovaně
    cary = cary_M(X, Yp, trida, viditelne)
    for t, useky in sorted(cary.items()):
        if t <= -100:
            k = (-100 - t) / 4
            ax.add_collection(LineCollection(useky, colors=[OKOLI_M], linewidths=0.32, alpha=0.95 * (1 - k) ** 1.3,
                                             zorder=2, capstyle="round"))
        else:
            c = BARVY_M[REGIONY[abs(t) - 1]]
            ax.add_collection(LineCollection(useky, colors=[c], linewidths=0.62 if t > 0 else 0.55,
                                             linestyles="solid" if t > 0 else [(0, (2.6, 1.7))], zorder=3,
                                             capstyle="round" if t > 0 else "butt"))

    # --- řeky a státní hranice položené na terén
    def na_teren(geom, krok=150):
        casti = [g for g in (geom.geoms if geom.geom_type.startswith("Multi") else [geom]) if g.length > krok]
        out = []
        for g in casti:
            d = np.linspace(0, g.length, max(2, int(g.length / krok)))
            xy = shapely.get_coordinates(shapely.line_interpolate_point(g, d))
            out.append(np.column_stack(promitni(xy[:, 0], xy[:, 1])))
        return out

    okoli = D["obrys"].buffer(3500)
    for nazev, lw in (("Morava", 1.1), ("Dyje", 0.9), ("Olšava", 0.5), ("Kyjovka", 0.5), ("Velička", 0.5),
                      ("Trkmanka", 0.5)):
        g = shapely.line_merge(D["reky"][D["reky"]["nazev"] == nazev].geometry.union_all())
        g = g.intersection(okoli if lw > 0.6 else D["obrys"])
        if g.is_empty:
            continue
        ax.add_collection(LineCollection(na_teren(g), colors=[TMA_M], linewidths=lw + 1.1, zorder=4, capstyle="round"))
        ax.add_collection(LineCollection(na_teren(g), colors=[VODA_M], linewidths=lw, zorder=4.1, capstyle="round"))
    hr = D["cz"].boundary.intersection(D["obrys"].buffer(15000))
    ax.add_collection(LineCollection(na_teren(hr), colors=[seda], linewidths=0.7, linestyles=[(0, (0.4, 2.4))],
                                     zorder=4.2, capstyle="round"))

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.6)
    Lw, Lh = 118, 74
    lx, ly = W - okr - Lw - 1, okr + pata + 2
    P.zaber_mm(axv, lx - 2, ly, Lw + 3, Lh + 2)
    P.zaber_mm(axv, okr + 2, H - okr - 44, 122, 42)

    # --- názvy podregionů a města
    reg = D["regiony"].set_index("region")
    halo = lambda lw: [pe.withStroke(linewidth=lw, foreground=TMA_M, alpha=0.92)]
    for r in REGIONY:
        cx, cy, rr = stred_regionu(reg.loc[r, "geometry"])
        x, y = promitni(cx, cy)
        fs = max(6.4, min(13.5, rr / M * 1000 * 0.80))
        P.volny(float(x), float(y), NAZVY_M.get(r, r.upper()), fontsize=fs, family=fnad, weight="bold",
                color=zesvetli(BARVY_M[r], 0.35), zorder=10, linespacing=1.0, path_effects=halo(3.2))
    s = D["sidla"]
    s = s[(s["region"] != "") & (s["stat"] == "CZ") & (s["place"] != "village")].sort_values("obyv", ascending=False)
    for _, q in s.iterrows():
        x, y = (float(v) for v in promitni(q.geometry.x, q.geometry.y))
        t = P.u_bodu(x, y, zkrat(q["nazev"]), odstup=2.4, fontsize=5.6, family=font, weight="semibold", color=svetla,
                     zorder=9, path_effects=halo(1.8))
        if t is not None:
            ax.plot(x, y, "o", ms=2.2, mfc=TMA_M, mec=svetla, mew=0.7, zorder=8)
            P.zaber_bod(x, y, 1.4)
    # vrcholy: nejvyšší body uvnitř Slovácka a na jeho okraji
    for q in vyber_vrcholy(D, D["obrys"].buffer(1500), n=7, rozestup=11000):
        x, y = (float(v) for v in promitni(q.geometry.x, q.geometry.y))
        t = P.u_bodu(x, y, f"{q['nazev'].split(',')[0]} {q['vyska']:.0f}", odstup=2.2, fontsize=4.8, family=font,
                     style="italic", color="#c3c8d1", zorder=9, path_effects=halo(1.6))
        if t is not None:
            ax.plot(x, y, "^", ms=2.0, mfc="#c3c8d1", mec="none", zorder=8)
    for nazev, kde in (("Morava", 0.30), ("Dyje", 0.5)):
        g = shapely.line_merge(D["reky"][D["reky"]["nazev"] == nazev].geometry.union_all()).intersection(okoli)
        g = max(g.geoms, key=lambda c: c.length) if g.geom_type.startswith("Multi") else g
        q = g.interpolate(kde, normalized=True)
        x, y = (float(v) for v in promitni(q.x, q.y))
        P.u_bodu(x, y, nazev, odstup=3.0, fontsize=6.2, family="C059", style="italic", color=VODA_M, zorder=9,
                 path_effects=halo(1.8))
    for lon, lat, t, st in OKOLI:
        x, y = (float(v) for v in promitni(*lon_lat(lon, lat)))
        if okno(ax).buffer(-6000).contains(Point(x, y)):
            P.volny(x, y, "\u2009".join(t) if "\n" not in t else t, fontsize=7.5, family=fnad, weight="semibold",
                    color="#6d7480", zorder=7, jen_kdyz_volno=True, linespacing=1.1, path_effects=halo(2.0))

    # --- titul vlevo nahoře
    axv.text(okr + 4, H - okr - 12, "SLOVÁCKO", ha="left", va="center", fontsize=42, family=fnad, weight="bold",
             color=svetla, zorder=8)
    axv.text(okr + 4.6, H - okr - 25.5, "krajina v řezech od Dyje po Bílé Karpaty", ha="left", va="center", fontsize=12.5,
             family=fnad, weight="medium", color=BARVY_M["Kyjovsko"], zorder=8)
    blok(axv, okr + 4.6, H - okr - 31, "Národopisné podregiony nakreslené jen čarami. Každá čára je řez terénem od západu "
         "k východu; kde čára změní barvu, začíná jiný podregion.", 108, 6.0, va="top", family=font, color=seda, lh=1.3,
         zorder=8)

    # --- legenda vpravo dole: podregiony s rozpětím nadmořských výšek
    axv.text(lx, ly + Lh - 3, "PODREGIONY A JEJICH NADMOŘSKÁ VÝŠKA", ha="left", va="center", fontsize=6.6, family=fnad,
             weight="bold", color=svetla, zorder=8)
    Zs = D["dem"][p["krok_radku"] // 2::p["krok_radku"], p["krok_sloupcu"] // 2::p["krok_sloupcu"]]
    vysky = {r: Zs[np.abs(trida) == i + 1] for i, r in enumerate(REGIONY)}
    poradi = sorted(REGIONY, key=lambda r: np.median(vysky[r]))
    xg, wg, v0, v1 = lx + 38, Lw - 52, 100, 1000
    na_x = lambda v: xg + (v - v0) / (v1 - v0) * wg
    rh = 4.6
    yt = ly + Lh - 9.5
    for v in range(200, 1001, 200):
        axv.plot([na_x(v)] * 2, [yt - rh * 9 - 0.2, yt + 1.2], color="#2c313a", lw=0.4, zorder=7)
        axv.text(na_x(v), yt - rh * 9 - 1.3, f"{v} m", ha="center", va="top", fontsize=4.4, family=font, color=seda, zorder=8)
    for i, r in enumerate(poradi):
        y = yt - rh * (i + 0.5)
        c = BARVY_M[r]
        lo, me, hi = np.min(vysky[r]), np.median(vysky[r]), np.max(vysky[r])
        axv.text(lx, y, r, ha="left", va="center", fontsize=6.0, family=font, weight="bold", color=c, zorder=8)
        axv.plot([na_x(lo), na_x(hi)], [y, y], color=c, lw=1.5, solid_capstyle="round", zorder=8)
        axv.plot([na_x(me)], [y], "o", ms=3.0, mfc=TMA_M, mec=c, mew=1.0, zorder=9)
        axv.text(na_x(hi) + 1.3, y, f"{lo:.0f}–{hi:.0f}", ha="left", va="center", fontsize=4.4, family=font, color=seda,
                 zorder=8)
    yv = yt - rh * 9 - 6.2
    kw = dict(fontsize=4.8, family=font, color=seda, va="center", zorder=8)
    axv.text(lx, yv, "čára: nejnižší až nejvyšší místo podregionu · kroužek: medián (polovina území leží níž) · "
             "výšky povrchu včetně lesa", **kw)
    yv -= 4.3
    axv.plot([lx, lx + 9], [yv, yv], color=BARVY_M["Uherskobrodsko"], lw=0.62, ls=(0, (2.6, 1.7)), zorder=8)
    axv.text(lx + 11, yv, "přerušovaně: přechodné pásmo nebo tradice přenesená po roce 1945", **kw)
    yv -= 4.3
    axv.plot([lx, lx + 9], [yv, yv], color=OKOLI_M, lw=0.5, zorder=8)
    axv.text(lx + 11, yv, "šedě okolí Slovácka · bíle řeky · tečkovaně státní hranice", **kw)
    yv -= 4.3
    blok(axv, lx, yv + 1.2, f"Řezy jdou po {p['krok_radku'] * D['dem_krok']:.0f} m, výšky jsou {p['prevyseni']:.0f}× "
         f"převýšené. Pohled je šikmý od jihu: vzdálenosti od severu k jihu jsou zkrácené na "
         f"{p['zkraceni'] * 100:.0f} %, měřítko platí od západu k východu.", Lw - 2, 4.8, va="top", family=font,
         color=seda, lh=1.25, zorder=8)
    meritko_graficke(axv, okr + 4, okr + pata + 4.5, M, km=(0, 5, 10, 20), font=font, fs=5.0, barva=svetla, svetla=TMA_M,
                     popis_meritka=False, vyska=1.3)
    axv.text(okr + 4, okr + pata + 2.6, f"1 : {M:,}".replace(",", " ") + " od západu k východu (při tisku A3)", ha="left",
             va="center", fontsize=4.4, family=font, color=seda, zorder=8)

    # --- tiráž pod mapou
    axv.plot([okr, W - okr], [okr + pata + 0.3] * 2, color="#3a3f49", lw=0.4, zorder=7)
    axv.text(okr, okr + pata - 3.2, "KONCEPT M – „řezy krajinou“", fontsize=6.2, family=font, weight="bold", va="center",
             color=svetla)
    axv.text(okr + 44, okr + pata - 3.2, "PRACOVNÍ NÁVRH VZHLEDU (prosinec 2026) · čárová kresba pro tisk i pro kreslicí "
             "plotr", fontsize=3.6, family=font, color=seda, va="center")
    blok(axv, okr, okr + pata - 5.6, ZDROJE, (W - 2 * okr) * 0.94, 2.8, va="top", family=font, color="#8a909b", lh=1.25)
    uloz(fig, "koncept_M_rezy_krajinou")


KONCEPTY = {"A": koncept_A, "B": koncept_B, "C": koncept_C, "D": koncept_D, "E": koncept_E, "F": koncept_F,
            "G": koncept_G, "H": koncept_H, "I": koncept_I, "J": koncept_J, "K": koncept_K, "L": koncept_L,
            "M": koncept_M}


def main():
    D = nacti()
    ktere = [a.upper() for a in sys.argv[1:]] or list(KONCEPTY)
    for k in ktere:
        KONCEPTY[k](D)


if __name__ == "__main__":
    main()
