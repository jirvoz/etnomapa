#!/usr/bin/env python3
"""Koncepty vzhledu mapy Slovácka (náhledy A3, vektorově PDF/SVG + PNG).

Spuštění z kořene projektu:
    .venv/bin/python -I skripty/koncepty.py            # všechny
    .venv/bin/python -I skripty/koncepty.py A C        # jen vybrané (A–I)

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
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon as MplPolygon, Circle
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgb, LinearSegmentedColormap
from koncepty_spolecne import *  # noqa: F401,F403
from koncepty_spolecne import (nacti, osy_mapy, osy_volne, kresli, okno, vyhlad, vyhlad2, stinovani, stin_rgba,
                               Popisovac, HALO, zkrat, stred_regionu, uhel_regionu, meritko_graficke, ruzice,
                               papir, uloz, mm, LL2TM, REGIONY, LEGENDA, DOLNACKO,
                               OKOLI, STATY_POPIS, popisy_okrsku, sirka_mm, POPISY_NUTNE, PRECHODNE_REGIONY,
                               ZDROJE, blok, zalom)
from vysivky import (VZORY, EMBLEMY, PASY_OBTAH, motiv, mono, dynko, znak, pas_obtah,
                     pas_krizky_obtah, popis_ornamentu)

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


# =====================================================================================
# A – „Krojová“: barvy krojových nití, plochy prošité předním stehem, titulní pás s pruhem obtažených
#     výšivek, legenda jako karty se znaky v rohu mapy.
# =====================================================================================
BARVY_A = {"Podluží": "#a3243b", "Hanácké Slovácko": "#2e7d74", "Kyjovsko": "#dc9a2e", "Strážnicko": "#ecd496",
           "Uherskohradišťsko": "#e3a58a", "Uherskobrodsko": "#a95a2c", "Horňácko": "#33508e",
           "Moravské Kopanice": "#7a4a8c", "Luhačovské Zálesí": "#7b8a33"}
# legenda: nahoře podregiony Dolňácka, dole ostatní; v řadě od západu k východu
LEGENDA_A = [["Kyjovsko", "Strážnicko", "Uherskohradišťsko", "Uherskobrodsko"],
             ["Hanácké Slovácko", "Podluží", "Horňácko", "Luhačovské Zálesí", "Moravské Kopanice"]]
PRUH_A = ["Hanácké Slovácko", "Podluží", "Kyjovsko", "Strážnicko", "Uherskohradišťsko", "Horňácko",
          "Uherskobrodsko", "Luhačovské Zálesí", "Moravské Kopanice"]
NAZVY_KARET = {"Hanácké Slovácko": "Hanácké\nSlovácko", "Luhačovské Zálesí": "Luhačovské\nZálesí",
               "Moravské Kopanice": "Moravské\nKopanice", "Uherskohradišťsko": "Uhersko-\nhradišťsko",
               "Uherskobrodsko": "Uhersko-\nbrodsko"}
PLATNO = "#f4eee2"     # lněné plátno
NIT = "#3a2c22"        # tmavá nit (písmo, linky)


def koncept_A(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(PLATNO)
    okr, ban, pruh = 8, 27, 7            # okraj stránky, titulní pás, pruh výšivek (mm)
    M = 300000
    b = D["obrys"].bounds
    ax = osy_mapy(fig, (okr, okr, W - 2 * okr, H - 2 * okr - ban - pruh),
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
        kresli(tvary[r], ax, fc=BARVY_A[r], ec=PLATNO, lw=1.3, zorder=3, joinstyle="round")
    # přechodná pásma a tradice přenesená po roce 1945: zesvětlená plocha se šrafou v barvě regionu
    for r, gp in D["prechod_reg"].items():
        g = gp.buffer(200).intersection(tvary[r].buffer(-300))
        kresli(g, ax, fc=zesvetli(BARVY_A[r], 0.72), ec="none", zorder=3.1)
        kresli(g, ax, fc="none", ec=BARVY_A[r], hatch="//////", lw=0, zorder=3.2)
    # přední steh podél hranice podregionu (nit tmavšího, u tmavých ploch světlejšího odstínu)
    for r in REGIONY:
        st = tvary[r].buffer(-700)
        if st.is_empty:
            continue
        c = BARVY_A[r]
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
        c = BARVY_A[r]
        nazev_regionu(P, ax, tvary[r].difference(mesta), DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva="white" if jas(c) < 0.6 else NIT, max_fs=11.5, min_fs=5.0, weight="demibold",
                      zorder=10, sirka_znaku=0.72, alpha=0.92)
    popisy_okrsku(P, ax, D, font=font, barva=lambda r: "white" if jas(BARVY_A[r]) < 0.6 else NIT, fs=5.4,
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

    # --- titulní pás a pod ním pruh výšivek, každý díl z jiného podregionu (od západu k východu)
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
    yp = yb - pruh
    dw = (W - 2 * okr) / len(PRUH_A)
    for i, r in enumerate(PRUH_A):
        pas_obtah(axv, okr + i * dw, yp, dw, pruh, PASY_OBTAH[r][0], vnejsi="nahore", z=7, posun=0.13 * i)
        axv.add_patch(Rectangle((okr + i * dw, yp), dw, pruh, fc="none", ec=PLATNO, lw=0.9, zorder=7.2))
    axv.plot([okr, W - okr], [yp, yp], color=NIT, lw=0.8, zorder=7.3)

    # --- legenda: karty se znakem (dýnko v původních barvách výšivky) na barvě podregionu
    axv.add_patch(FancyBboxPatch((lx, ly), Lw, Lh, boxstyle="round,pad=0,rounding_size=2", fc=PLATNO,
                                 ec="#5b4636", lw=0.6, alpha=0.96, zorder=7))
    axv.text(lx + 4, ly + Lh - 4.6, "NÁRODOPISNÉ PODREGIONY", ha="left", va="center", fontsize=8, family=fnad,
             weight="demibold", color=NIT, zorder=8)

    def karta(x, y, r):
        c = BARVY_A[r]
        axv.add_patch(FancyBboxPatch((x, y), kw_, kh, boxstyle="round,pad=0,rounding_size=1.2", fc=c, ec="none",
                                     zorder=8))
        znak(axv, r, x + kh / 2, y + kh / 2, kh - 3.2, z=8.5)
        tc = "white" if jas(c) < 0.6 else NIT
        pr = PRECHODNE_REGIONY.get(r)
        axv.text(x + kh + 0.4, y + kh / 2 + (1.6 if pr else 0), NAZVY_KARET.get(r, r), ha="left", va="center",
                 fontsize=6.6, family=fnad, weight="demibold", color=tc, zorder=9, linespacing=1.05)
        if pr:
            axv.text(x + kh + 0.4, y + 2.6, pr[0], ha="left", va="center", fontsize=4.8, family=font,
                     style="italic", color=tc, zorder=9)

    y1 = ly + Lh - 10 - 3.5 - kh
    x1 = lx + 4
    for i, r in enumerate(LEGENDA_A[0]):
        karta(x1 + i * (kw_ + mez), y1, r)
    # Dolňácko: linka nad jeho čtyřmi kartami
    xd0, xd1 = x1, x1 + 4 * kw_ + 3 * mez
    axv.plot([xd0, xd0, xd1, xd1], [y1 + kh + 1.2, y1 + kh + 2.4, y1 + kh + 2.4, y1 + kh + 1.2], color=NIT, lw=0.55,
             zorder=8)
    axv.text((xd0 + xd1) / 2, y1 + kh + 2.4, " D O L Ň Á C K O ", ha="center", va="center", fontsize=5.6,
             family=fnad, color=NIT, zorder=9, bbox=dict(fc=PLATNO, ec="none", pad=0.4))
    y2 = y1 - mez - kh
    for i, r in enumerate(LEGENDA_A[1]):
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
    y += blok(axv, tx + 2, y, POZN, sw, 3.4, family=font, color=NIT, zorder=8) + 1.0
    y += blok(axv, tx + 2, y, popis_ornamentu() + " · znak podregionu má tvar vyšívaného dýnka čepce", sw, 3.0,
              family=font, color="#7a3b2e", zorder=8) + 2.6
    meritko_graficke(axv, tx + 4, y + 2.2, M, km=(0, 5, 10, 15), font=font, fs=5.5, barva=NIT, svetla=PLATNO)
    axv.text(tx + tw - 2, y + 3.0, "KONCEPT A – „krojová“", ha="right", va="center", fontsize=6, family=font,
             weight="bold", color=NIT, zorder=8)
    y += 8.6
    axv.add_patch(FancyBboxPatch((tx, okr + 2.5), tw, y - okr - 2.5, boxstyle="round,pad=0,rounding_size=2",
                                 fc=PLATNO, ec="#5b4636", lw=0.6, alpha=0.94, zorder=7))
    # rám stránky: dvojitá linka
    for d, lw in ((okr - 3.2, 1.2), (okr - 1.8, 0.4)):
        axv.add_patch(Rectangle((d, d), W - 2 * d, H - 2 * d, fc="none", ec=NIT, lw=lw, zorder=9))
    uloz(fig, "koncept_A_krojova")


# ---------------------------------------------------------------------- společné pro B–F
DVA_RADKY = {"Hanácké Slovácko": "HANÁCKÉ\nSLOVÁCKO", "Luhačovské Zálesí": "LUHAČOVSKÉ\nZÁLESÍ",
             "Moravské Kopanice": "MORAVSKÉ\nKOPANICE"}


def ztmav(barva, k=0.6):
    r, g, b = to_rgb(barva)
    return (r * k, g * k, b * k)


def zesvetli(barva, k=0.5):
    r, g, b = to_rgb(barva)
    return (r + (1 - r) * k, g + (1 - g) * k, b + (1 - b) * k)


def smichej(a, b, k):
    """Barva a smíchaná s b v poměru k (0 = a, 1 = b)."""
    a, b = np.array(to_rgb(a)), np.array(to_rgb(b))
    return tuple(a * (1 - k) + b * k)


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


# =====================================================================================
# B – „Atlasová“: stínovaný reliéf, tlumené barvy, všechny obce, klasická kartografie
# =====================================================================================
BARVY_B = {"Podluží": "#de7565", "Hanácké Slovácko": "#62b3a4", "Kyjovsko": "#9cc565", "Strážnicko": "#7aa0d8",
           "Uherskohradišťsko": "#efd04f", "Uherskobrodsko": "#e99b45", "Horňácko": "#b385c4",
           "Moravské Kopanice": "#a08064", "Luhačovské Zálesí": "#e68aae"}


def koncept_B(D):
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
        kresli(g, ax, fc=BARVY_B[r], ec="none", alpha=0.66, zorder=3)
        kresli(g.difference(g.buffer(-750)), ax, fc=ztmav(BARVY_B[r], 0.78), ec="none", alpha=0.55, zorder=3.2)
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
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_B[r], 0.45), lw=0.55, zorder=6)
    kresli(D["obrys"].boundary, ax, color="white", lw=2.4, zorder=6.1, alpha=0.9)
    kresli(D["obrys"].boundary, ax, color="#3a2a22", lw=1.0, zorder=6.2)
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#7d3c8c", lw=2.6, alpha=0.25, zorder=6.3)
    kresli(hr, ax, color="#5b2a68", lw=0.7, ls=(0, (7, 2, 1.2, 2)), zorder=6.4)

    P = Popisovac(ax, pad=0.5)
    # názvy regionů
    for r in REGIONY:
        t = DVA_RADKY.get(r, r.upper())
        nazev_regionu(P, ax, reg.loc[r, "geometry"], t, M, font="Open Sans", barva=ztmav(BARVY_B[r], 0.36), max_fs=16,
                      min_fs=4.6, weight="extra bold", alpha=0.62, zorder=7, zabrat=False,
                      path_effects=HALO("white", 1.6, 0.45))
    popisy_okrsku(P, ax, D, font="Open Sans", barva=lambda r: ztmav(BARVY_B[r], 0.38), fs=5.0, weight="semibold", zorder=8,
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
        znak(axv, r, xx + 3.2, yy, 7.4, barva=zesvetli(BARVY_B[r], 0.25), tmava=ztmav(BARVY_B[r], 0.5))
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
    axv.text(W - 9, y, "KONCEPT B – „atlasová“ s reliéfem", ha="right", fontsize=6.2, family="Open Sans", weight="bold")
    blok(axv, 9, 1.6, popis_ornamentu() + " · znak regionu má tvar vyšívaného dýnka čepce", 190, 3.0,
         family="Open Sans", color="#7a3b2e")
    uloz(fig, "koncept_B_atlasova_s_reliefem")


# =====================================================================================
# C – „Stará mapa“: pergamen, kopečky, akvarelové lemování hranic, kartuš
# =====================================================================================
BARVY_C = {"Podluží": "#c4513f", "Hanácké Slovácko": "#5f9a86", "Kyjovsko": "#9aad52", "Strážnicko": "#5c82b3",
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


def koncept_C(D):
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
        kresli(g, ax, fc=BARVY_C[r], ec="none", alpha=0.16, zorder=2)
        for k, a in ((1, 0.62), (2, 0.40), (3, 0.24), (4, 0.12)):
            pas = g.buffer(-(k - 1) * 330).difference(g.buffer(-k * 330))
            kresli(pas, ax, fc=BARVY_C[r], ec="none", alpha=a, zorder=2.1)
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
        kresli(vyhlad(reg.loc[r, "geometry"], 180).boundary, ax, color=ztmav(BARVY_C[r], 0.55), lw=0.5,
               ls=(0, (1.2, 1.4)), zorder=5)
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#7a2f2a", lw=2.8, alpha=0.22, zorder=5.2)
    kresli(hr, ax, color=SEPIE, lw=0.8, ls=(0, (5, 1.5, 1, 1.5)), zorder=5.3)
    # zeměpisná síť po 10'
    from pyproj import Transformer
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
        nazev_regionu(P, ax, reg.loc[r, "geometry"], t, M, font="P052", barva=ztmav(BARVY_C[r], 0.42), max_fs=16,
                      min_fs=4.8, weight="bold", style="italic", zorder=7, sirka_znaku=0.72, alpha=0.8, zabrat=False,
                      path_effects=HALO("#f4ead0", 1.6, 0.5))
    popisy_okrsku(P, ax, D, font="P052", barva=lambda r: ztmav(BARVY_C[r], 0.36), fs=5.6, zorder=8,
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
        axt.add_patch(Rectangle((kx + 14, ky + 15.0 - i * 4), 6, 3.0, fc=BARVY_C[r], ec=ztmav(BARVY_C[r], 0.55), lw=0.3, alpha=0.6))
        axt.text(kx + 22, ky + 16.5 - i * 4, f"{r}: {pr[1]}", va="center", fontsize=4.9, family="P052", style="italic",
                 color=SEPIE)
    meritko_graficke(axt, kx + 16, ky + 9, M, km=(0, 5, 10, 20), font="P052", fs=5.2, barva=SEPIE, svetla="#f6edd6",
                     popis_meritka=False)
    axt.text(kx + kw_ / 2, ky + 4.2, f"měřítko 1 : {M:,} · koncept C – „stará mapa“ · pracovní návrh hranic".replace(",", " "),
             ha="center", va="center", fontsize=4, family="P052", style="italic", color=SEPIE)
    ruzice(axt, okr + 21, okr + 20, 13, barva=SEPIE, svetla="#f6edd6")
    # ornamenty z lanžhotských výšivek (Wanklová 1890: obojek z titulního listu, šatka z tab. I) v původních barvách,
    # bez podkladu předlohy (role „a“), aby prosvítal pergamen
    for x, y in ((okr / 2, okr / 2), (W - okr / 2, okr / 2), (okr / 2, H - okr / 2), (W - okr / 2, H - okr / 2)):
        motiv(axt, "lanzhot_obojek_vir", x, y, okr - 1.2, barvy={"a": None}, z=7)
    for dx, zr in ((-37, 1), (37, -1)):
        motiv(axt, "lanzhot_satka_karafiat", kx + kw_ / 2 + dx, ky + kh - 14.5, 16, rot=zr * 12, barvy={"a": None}, z=7)
    y = 1.4 + blok(axt, W / 2, 1.4, ZDROJE, W - 2 * okr - 16, 3.0, ha="center", family="P052", color=SEPIE) + 0.6
    blok(axt, W / 2, y, popis_ornamentu(), W - 2 * okr - 16, 3.0, ha="center", family="P052", style="italic", color=SEPIE)
    uloz(fig, "koncept_C_stara_mapa")


# =====================================================================================
# D – „Moderní plakát“: na výšku, ploché syté barvy, velká typografie, karty regionů
# =====================================================================================
BARVY_D = {"Podluží": "#cf1f2e", "Hanácké Slovácko": "#2c8c57", "Kyjovsko": "#f3b61a", "Strážnicko": "#1f4fa3",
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


def koncept_D(D):
    W, H = 297, 420
    fig = plt.figure(figsize=(mm(W), mm(H)))
    krem = "#f6f0e4"
    fig.patch.set_facecolor(krem)
    F = "Montserrat"
    axv = osy_volne(fig, zorder=1)
    axv.text(16, H - 36, "SLOVÁCKO", fontsize=71, family=F, weight="black", color="#1c1c1c", va="center")
    axv.add_patch(Rectangle((17, H - 56), 60, 1.6, fc=BARVY_D["Podluží"], ec="none"))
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
        kresli(g, ax, fc=BARVY_D[r], ec=krem, lw=2.4, zorder=3, joinstyle="round")
    for r, gp in D["prechod_reg"].items():
        kresli(vyhlad2(gp.buffer(350), 600).intersection(tvary[r].buffer(-380)), ax, fc="none", ec=krem,
               hatch="\\\\\\\\", lw=0, zorder=3.2)
    for n, lw in (("Morava", 1.5), ("Dyje", 1.2), ("Olšava", 0.8)):
        kresli(D["reky"][D["reky"]["nazev"] == n].simplify(120).intersection(D["obrys"]), ax, color=krem, lw=lw, alpha=0.75,
               zorder=3.5, capstyle="round")
    P = Popisovac(ax, pad=0.6)
    for r in REGIONY:
        svetly = jas(BARVY_D[r]) < 0.62
        nazev_regionu(P, ax, tvary[r], DVA_RADKY.get(r, r.upper()), M, font=F, barva="white" if svetly else "#1c1c1c",
                      max_fs=13.5, min_fs=5.0, weight="extra bold", zorder=11, sirka_znaku=0.74)
    popisy_okrsku(P, ax, D, font=F, barva=lambda r: "white" if jas(BARVY_D[r]) < 0.62 else "#1c1c1c", fs=5.0,
                  weight="semibold", zorder=10, jen=POPISY_NUTNE, posun=(-500, 300), zalomit=True)
    s = D["sidla"]
    s = s[s["nazev"].isin(HLAVNI_MESTA) & (s["stat"] == "CZ") & s.within(ok)].drop_duplicates("nazev")
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        uvnitr = r["region"] != ""
        svetly = uvnitr and jas(BARVY_D[r["region"]]) < 0.62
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
        b = BARVY_D[r]
        axv.add_patch(FancyBboxPatch((cx, cy), kw_, kh, boxstyle="round,pad=0,rounding_size=2.2", fc="white", ec="none", zorder=5))
        axv.add_patch(FancyBboxPatch((cx, cy), 27, kh, boxstyle="round,pad=0,rounding_size=2.2", fc=b, ec="none", zorder=5.5))
        axv.add_patch(Rectangle((cx + 20, cy), 7, kh, fc=b, ec="none", zorder=5.5))
        kl = EMBLEMY[r]
        c1 = "white" if jas(b) < 0.62 else "#1c1c1c"
        motiv(axv, kl, cx + 13.5, cy + kh / 2, 19, barvy=mono(kl, c1, smichej(c1, b, 0.62)), z=6)
        axv.text(cx + 31, cy + kh - 8.5, r, fontsize=10, family=F, weight="bold", color="#1c1c1c", va="center", zorder=7)
        axv.text(cx + 31, cy + kh - 16.5, KARTY[r][0], fontsize=5.4, family=F, weight="medium", color="#444", va="center", zorder=7)
        axv.text(cx + 31, cy + kh - 23, KARTY[r][1], fontsize=5.4, family=F, style="italic", color="#666", va="center", zorder=7)
        if r in PRECHODNE_REGIONY:
            axv.text(cx + 31, cy + kh - 28.6, PRECHODNE_REGIONY[r][1], fontsize=4.5, family=F, weight="semibold",
                     color=ztmav(b, 0.7), va="center", zorder=7)
        if kl in VZORY:
            v = VZORY[kl]
            axv.text(cx + 31, cy + 4.6, f"ornament: {v['nazev'].split(',')[0]} · {v['obec'].split(' (')[0]}", fontsize=3.8, family=F, color="#999",
                     va="center", zorder=7)
    meritko_graficke(axv, 17, 152.5, M, km=(0, 10, 20, 30), font=F, fs=5, barva="#555", svetla=krem, popis_meritka=False)
    y = 2.4 + blok(axv, W - 16, 2.4, ZDROJE, W - 32, 2.9, ha="right", family=F, color="#777") + 0.8
    y += blok(axv, W - 16, y, POZN + " · texty na kartách jsou jen ukázka rozvržení", W - 32, 3.3, ha="right", family=F,
              color="#555") + 0.9
    axv.text(W - 16, y, "KONCEPT D – „moderní plakát“ (na výšku)", ha="right", fontsize=6, family=F, weight="bold", color="#1c1c1c")
    blok(axv, W - 16, y + 3.4, popis_ornamentu(), W - 32, 3.0, ha="right", family=F, color="#8a5a4a")
    uloz(fig, "koncept_D_moderni_plakat")


# =====================================================================================
# E – „Všechny dědiny“: katastry jednotlivě, krojové podoblasti odstínem, každá obec popsaná
# =====================================================================================
BARVY_E = {"Podluží": "#e0584f", "Hanácké Slovácko": "#35a08c", "Kyjovsko": "#86b94a", "Strážnicko": "#4f84cf",
           "Uherskohradišťsko": "#e8bf2e", "Uherskobrodsko": "#e58a2f", "Horňácko": "#9c68b8",
           "Moravské Kopanice": "#8d6a4c", "Luhačovské Zálesí": "#de6f9b"}


# u Podluží by nejsvětlejší odstín (Hodonín, Valticko) splýval s bílými hranicemi katastrů, proto užší rozpětí
E_ROZPETI = {"Podluží": 0.38}


def koncept_E(D):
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
            odstin[(r, p)] = zesvetli(BARVY_E[r], 0.12 + E_ROZPETI.get(r, 0.52) * k)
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
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_E[r], 0.5), lw=1.0, zorder=4)
    kresli(D["obrys"].boundary, ax, color="#222", lw=1.3, zorder=4.2)
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#222", lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=4.3)
    P = Popisovac(ax, pad=0.35)
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"], DVA_RADKY.get(r, r.upper()), M, font="Open Sans",
                      barva=ztmav(BARVY_E[r], 0.4), max_fs=17, min_fs=4.6, weight="extra bold", alpha=0.30, zorder=5,
                      zabrat=False)
    popisy_okrsku(P, ax, D, font="Open Sans", barva=lambda r: ztmav(BARVY_E[r], 0.32), fs=5.2, weight="bold", alpha=0.85,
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
        znak(axv, r, px + 2.6, y, 6.0, barva=BARVY_E[r], tmava=ztmav(BARVY_E[r], 0.45))
        n_obci = (ob["region"] == r).sum()
        tn = axv.text(px + 7, y, r, fontsize=7.2, family="Open Sans", weight="bold", va="center", color="#111")
        if r in PRECHODNE_REGIONY:
            axv.text(px + 7 + sirka_mm(axv, tn) + 2.2, y - 0.25, PRECHODNE_REGIONY[r][0], fontsize=5.4, family="Open Sans",
                     style="italic", va="center", color=ztmav(BARVY_E[r], 0.55))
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
    blok(axv, px, 31.0, popis_ornamentu(), W - px - 8, 3.0, family="Open Sans", color="#7a3b2e")
    axv.text(px, 14.5, "KONCEPT E – „všechny dědiny“", fontsize=6.2, family="Open Sans", weight="bold")
    axv.text(px, 11.6, "PRACOVNÍ NÁVRH · hranice jsou předběžné", fontsize=3.8, family="Open Sans", color="#333")
    blok(axv, px, 9.6, ZDROJE, W - px - 8, 2.8, va="top", family="Open Sans", color="#555", lh=1.25)
    uloz(fig, "koncept_E_vsechny_dediny")


# =====================================================================================
# F – „Vyšívaná“: mapa z křížkových stehů na plátně
# =====================================================================================
def platno(shape=(420, 594), seed=2):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    vazba = 0.5 + 0.5 * np.sin(xx * 2.2) * np.sin(yy * 2.2)
    t = np.clip(0.55 * vazba + rng.normal(0, 0.12, shape) + 0.25, 0, 1)[..., None]
    return np.array(to_rgb("#f3ead7")) * (1 - t * 0.5) + np.array(to_rgb("#e0d2b4")) * t * 0.5


def koncept_F(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    axv = osy_volne(fig, zorder=0)
    axv.imshow(platno((594, 840)), extent=(0, W, 0, H), aspect="auto", interpolation="bilinear", zorder=0)
    M = 292000
    okr = 17
    ax = osy_mapy(fig, (okr, okr, W - 2 * okr, H - 2 * okr), (STRED[0] - 2500, STRED[1] - 2500), M)
    ax.patch.set_alpha(0)
    ok = okno(ax)
    bunka = 900.0
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    xs = np.arange(x0 + bunka / 2, x1, bunka)
    ys = np.arange(y0 + bunka / 2, y1, bunka)
    XX, YY = np.meshgrid(xs, ys)
    reg = D["regiony"].set_index("region")
    rng = np.random.default_rng(7)
    h = bunka * 0.40
    for r in REGIONY:
        m = shapely.contains_xy(reg.loc[r, "geometry"], XX, YY)
        if not D["prechod"].is_empty:
            pm = shapely.contains_xy(D["prechod"], XX, YY)
            ii, jj = np.indices(XX.shape)
            m &= ~(pm & ((ii + jj) % 2 == 0))
        cx, cy = XX[m], YY[m]
        segs = np.concatenate([np.stack([np.column_stack([cx - h, cy - h]), np.column_stack([cx + h, cy + h])], 1),
                               np.stack([np.column_stack([cx - h, cy + h]), np.column_stack([cx + h, cy - h])], 1)])
        zakl = np.array(to_rgb(BARVY_D[r]))
        j = rng.normal(0, 0.035, (len(cx), 1))
        barvy = np.clip(np.concatenate([zakl + j, zakl * 0.82 + j]), 0, 1)
        ax.add_collection(LineCollection(segs, colors=barvy, linewidths=1.55, capstyle="round", zorder=3))
    # státní hranice a řeky jako přední steh
    hr = D["cz"].boundary.intersection(ok.buffer(-10)).simplify(400)
    kresli(hr, ax, color="#3a2f25", lw=1.1, ls=(0, (2.6, 1.8)), zorder=4, capstyle="round")
    for n, lw in (("Morava", 1.6), ("Dyje", 1.4), ("Olšava", 1.0), ("Svratka", 1.0)):
        g = D["reky"][D["reky"]["nazev"] == n].simplify(350)
        kresli(g, ax, color="#f3ead7", lw=lw + 1.2, zorder=4.1, capstyle="round")
        kresli(g, ax, color="#2f6fb5", lw=lw, ls=(0, (2.2, 1.3)), zorder=4.2, capstyle="round")
    P = Popisovac(ax, pad=0.6)
    axt = osy_volne(fig, zorder=6)
    P.zaber_mm(axt, W - okr - 112, okr + 3, 110, 46)
    for r in REGIONY:
        t = DVA_RADKY.get(r, r)
        t = t.title() if t.isupper() else t
        nazev_regionu(P, ax, reg.loc[r, "geometry"], t, M, font="Kalam", barva="#1e1a16", max_fs=17, min_fs=7.0,
                      weight="bold", zorder=11, proklad=False, sirka_znaku=0.58,
                      path_effects=HALO("#f3ead7", 2.6, 0.92))
    popisy_okrsku(P, ax, D, font="Kalam", barva=lambda r: "#1e1a16", fs=6.0, zorder=10, jen=POPISY_NUTNE,
                  posun=(-900, 350), path_effects=HALO("#f3ead7", 1.8, 0.9))
    s = D["sidla"]
    s = s[s["nazev"].isin(HLAVNI_MESTA) & (s["stat"] == "CZ") & s.within(ok)].drop_duplicates("nazev")
    for _, r in s.iterrows():
        x, y = round((r.geometry.x - x0) / bunka - 0.5) * bunka + x0 + bunka / 2, round((r.geometry.y - y0) / bunka - 0.5) * bunka + y0 + bunka / 2
        ax.add_patch(Rectangle((x - bunka * 0.95, y - bunka * 0.95), bunka * 1.9, bunka * 1.9, fc="#f3ead7", ec="#1e1a16", lw=0.7, zorder=8))
        ax.add_collection(LineCollection([[(x - h * 1.5, y - h * 1.5), (x + h * 1.5, y + h * 1.5)], [(x - h * 1.5, y + h * 1.5), (x + h * 1.5, y - h * 1.5)]],
                                         colors="#1e1a16", linewidths=1.5, capstyle="round", zorder=8.1))
        P.zaber_bod(x, y, 3.2)
        P.u_bodu(x, y, zkrat(r["nazev"]), odstup=4.2, fontsize=6.3, family="Kalam", color="#1e1a16", zorder=10,
                 path_effects=HALO("#f3ead7", 1.8, 0.9))
    okoli_popisky(P, ax, "Kalam", barva="#9c8f78", fs=10, weight="bold", zorder=5, jen_kdyz_volno=True, **VALASSKO_HLEDAT(D))
    # vyšívaný lem křížkovým stehem: obtažené pásy slováckých výšivek převedené na počítanou mřížku, v původních barvách
    lem = ["vlcnov_naramek", "veseli_obojek", "uh_uvodnice_pas", "kyjov_zasterka_pas", "lanzhot_satka", "kobyli_vlnovka",
           "hrozna_lhota_obojek", "sumice_hvezdicka", "dubnany_obojek"]
    for i, (yy, vn) in enumerate(((2.5, "dole"), (H - okr + 1.5, "nahore"))):
        pas_krizky_obtah(axt, 4, yy, W - 8, okr - 4, lem[i * 4:] + lem[:i * 4], vnejsi=vn, z=2, lw=0.75)
    for i, (xx, vn) in enumerate(((2.5, "vlevo"), (W - okr + 1.5, "vpravo"))):
        pas_krizky_obtah(axt, xx, okr, okr - 4, H - 2 * okr, lem[2 + i * 4:] + lem[:2 + i * 4], vnejsi=vn, z=2, lw=0.75)
    # kartuše: zdola tiráž (zdroje dat, ornamenty), měřítko a popis konceptu, legenda, podtitul a titul
    kx, kw = W - okr - 112, 110
    y = okr + 4.6
    y += blok(axt, kx + 4, y, ZDROJE, kw - 8, 2.7, family="Open Sans", color="#555", zorder=8, lh=1.25) + 0.7
    y += blok(axt, kx + 4, y, popis_ornamentu(), kw - 8, 2.7, family="Open Sans", color="#7a3b2e", zorder=8, lh=1.25) + 2.2
    meritko_graficke(axt, kx + 5, y + 1.0, M, km=(0, 5, 10, 15), font="Kalam", fs=6, barva="#1e1a16", svetla="#f3ead7",
                     popis_meritka=False, zorder=8)
    axt.text(W - okr - 5, y + 0.4, "1 křížek = 900 m", ha="right", fontsize=4, family="Open Sans", zorder=8)
    axt.text(W - okr - 5, y + 2.8, "pracovní návrh · hranice předběžné", ha="right", fontsize=4, family="Open Sans", zorder=8)
    axt.text(W - okr - 5, y + 6.0, "KONCEPT F – „vyšívaná“", ha="right", fontsize=6, family="Open Sans", weight="bold", zorder=8)
    y += 10.8
    axt.text(W - okr - 57, y, "řídké stehy: přechodné pásmo nebo tradice přenesená po roce 1945 · " +
             " · ".join(f"{r} je {pr[0]}" for r, pr in PRECHODNE_REGIONY.items()),
             ha="center", va="center", fontsize=4.6, family="Kalam", color="#1e1a16", zorder=8)
    axt.text(W - okr - 57, y + 5.2, "vyšívaná mapa národopisných regionů", ha="center", va="center", fontsize=9.5, family="Kalam",
             color="#1e1a16", zorder=8)
    axt.text(W - okr - 57, y + 18.7, "Slovácko", ha="center", va="center", fontsize=40, family="Lobster", color="#b5121b", zorder=8)
    axt.add_patch(Rectangle((kx, okr + 3), kw, y + 31 - (okr + 3), fc="#f3ead7", ec="#b5121b", lw=1.0, ls=(0, (3, 1.5)), zorder=7))
    uloz(fig, "koncept_F_vysivana")


# =====================================================================================
# G – „S rejstříkem“: na výšku, mapa se sítí 10 × 10 km a pod ní abecední rejstřík všech měst a dědin
#     s barvou podregionu a čtvercem sítě (kdo hledá svou dědinu, najde ji i její podregion)
# =====================================================================================
BARVY_G = {"Podluží": "#ee9d94", "Hanácké Slovácko": "#9ed2be", "Kyjovsko": "#f3d67c", "Strážnicko": "#a8c3ec",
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


def koncept_G(D):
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
    kresli(ku, ax, color=[BARVY_G[r] for r in ku["region"]], ec="none", lw=0, zorder=2)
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
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_G[r], 0.5), lw=0.9, zorder=4)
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
                      barva=ztmav(BARVY_G[r], 0.42), max_fs=15, min_fs=4.6, weight="demibold", alpha=0.34, zorder=5,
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
        axv.add_patch(Rectangle((x, yl - 1.9), 4.6, 3.8, fc=BARVY_G[r], ec=ztmav(BARVY_G[r], 0.5), lw=0.5))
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
            axv.add_patch(Rectangle((x + 0.2, y - rv * 0.3), rv * 0.6, rv * 0.6, fc=BARVY_G[r],
                                    ec=ztmav(BARVY_G[r], 0.5), lw=0.3))
            axv.text(x + rv * 0.6 + 1.3, y - 0.05, nazev, ha="left", va="center", fontsize=fs, family=font,
                     weight="bold" if mesto else "normal", color="#111")
            axv.text(x + sw - 3.5, y - 0.05, ct, ha="right", va="center", fontsize=fs, family=font, weight="bold",
                     color="#444")
        k += 1
    # měřítko a tiráž
    meritko_graficke(axv, okr + 0.3, okr + 7.2, M, km=(0, 5, 10, 20), font=font, fs=5, popis_meritka=False)
    axv.text(okr, okr + 4.2, "KONCEPT G – „s rejstříkem“", fontsize=6.2, family=font, weight="bold", va="center")
    axv.text(okr, okr + 1.2, "PRACOVNÍ NÁVRH · hranice jsou předběžné", fontsize=3.8, family=font, color="#333",
             va="center")
    blok(axv, okr + 74, okr + 12.4, ZDROJE, W - 2 * okr - 74, 2.8, va="top", family=font, color="#555", lh=1.25)
    uloz(fig, "koncept_G_s_rejstrikem")


# =====================================================================================
# H – „Plynulé přechody“: podregiony jako barevné skvrny bez ostrých hranic. Jádra jsou sytá, v přechodných
#     a sporných pásmech se barvy sousedů prolínají, na okraji k Valašsku a Hané barva bledne.
# =====================================================================================
BARVY_H = {"Podluží": "#c9473d", "Hanácké Slovácko": "#3c9b88", "Kyjovsko": "#e3ab35", "Strážnicko": "#4877c2",
           "Uherskohradišťsko": "#86ad45", "Uherskobrodsko": "#dc7a3a", "Horňácko": "#8259ad",
           "Moravské Kopanice": "#8b6449", "Luhačovské Zálesí": "#d8689b"}
PAPIR_H = "#f8f4ea"
# kmeny názvů podregionů, podle kterých se v poznámce o sporu pozná druhý podregion
KMENY_H = {"podluží": "Podluží", "hanáck": "Hanácké Slovácko", "kyjovsk": "Kyjovsko", "strážnick": "Strážnicko",
           "uherskohradišťsk": "Uherskohradišťsko", "uherskobrodsk": "Uherskobrodsko", "horňáck": "Horňácko",
           "kopanic": "Moravské Kopanice", "zálesí": "Luhačovské Zálesí"}


def clenstvi_H(region, prechod, sporne):
    """Váhy podregionů v katastru (součet < 1 = barva bledne do papíru).
    přechodné pásmo k jinému podregionu 55 : 45, spor mezi dvěma podregiony 65 : 35, přechod ven ze Slovácka
    nebo tradice přenesená po roce 1945 polovina, jiná nejistota 70 %."""
    if prechod in REGIONY and prechod != region:
        return {region: 0.55, prechod: 0.45}
    if prechod == "po roce 1945":
        return {region: 0.5}
    if prechod:
        return {region: 0.55}
    if sporne:
        t = sporne.lower()
        dalsi = [r for k, r in KMENY_H.items() if k in t and r != region]
        if dalsi:
            return {region: 0.65, **{r: 0.35 / len(dalsi) for r in dalsi}}
        return {region: 0.7}
    return {region: 1.0}


def koncept_H(D):
    from scipy.ndimage import gaussian_filter
    from rasterio import features
    from rasterio.transform import from_origin
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(PAPIR_H)
    okr, pata = 8, 11                    # okraj stránky, tiráž pod mapou (mm)
    M = 275000
    b = D["obrys"].bounds
    ax = osy_mapy(fig, (okr, okr + pata, W - 2 * okr, H - 2 * okr - pata),
                  ((b[0] + b[2]) / 2 + 800, (b[1] + b[3]) / 2 - 300), M, ramecek={"lw": 0.5, "barva": "#8a8275"})
    ax.set_facecolor("#ebe6da")
    ok = okno(ax)
    font, fnad = "Nimbus Sans Narrow", "C059"
    hs, _ = stinovani(D, podvzorek=3, prevyseni=7, vyhlazeni=1.0)
    kresli(D["cz"], ax, fc=PAPIR_H, ec="none", zorder=1)
    ax.imshow(stin_rgba(hs, 0.15, 0.10, (0.36, 0.31, 0.24)), extent=D["dem_extent"], origin="upper",
              interpolation="bilinear", zorder=1.2)
    # --- barevné pole: váhy podregionů po katastrech, rozostřené, složené do jedné vrstvy
    krok = 120.0
    (xa, xb), (ya, yb) = ax.get_xlim(), ax.get_ylim()
    nx, ny = int(round((xb - xa) / krok)), int(round((yb - ya) / krok))
    ku = D["ku"].reset_index(drop=True)
    idx = features.rasterize(((g, i + 1) for i, g in enumerate(ku.geometry) if g is not None and not g.is_empty),
                             out_shape=(ny, nx), transform=from_origin(xa, yb, krok, krok), fill=0, dtype="int32")
    vahy = np.zeros((len(ku) + 1, len(REGIONY)), dtype="float32")
    nejiste = np.zeros(len(ku), dtype=bool)
    for i, r in enumerate(ku.itertuples()):
        if not r.region:
            continue
        cl = clenstvi_H(r.region, r.prechod, r.sporne)
        nejiste[i] = len(cl) > 1 or cl[r.region] < 1
        for reg_, w in cl.items():
            vahy[i + 1, REGIONY.index(reg_)] = w
    pole = vahy[idx]                                        # (ny, nx, 9)
    sigma = 1100 / krok
    pole = np.stack([gaussian_filter(pole[..., k], sigma) for k in range(len(REGIONY))], -1)
    soucet = pole.sum(-1)
    barvy = np.array([to_rgb(BARVY_H[r]) for r in REGIONY], dtype="float32")
    rgba = np.zeros((ny, nx, 4), dtype="float32")
    rgba[..., :3] = (pole @ barvy) / np.maximum(soucet, 1e-6)[..., None]
    rgba[..., 3] = np.clip(soucet, 0, 1) * 0.93
    ax.imshow(rgba, extent=(xa, xb, ya, yb), origin="upper", interpolation="bilinear", zorder=2)
    ax.imshow(stin_rgba(hs, 0.13, 0.07, (0.20, 0.16, 0.12)), extent=D["dem_extent"], origin="upper",
              interpolation="bilinear", zorder=2.2)
    # --- vodstvo, hranice
    kresli(D["nadrze"], ax, fc="#b4d0e4", ec="#5886b0", lw=0.2, zorder=3)
    for t, lw in ((2, 0.3), (3, 0.5), (4, 0.75), (5, 1.1)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#4f7fae", lw=lw, zorder=3, capstyle="round")
    reg = D["regiony"].set_index("region")
    hranice = shapely.union_all([reg.loc[r, "geometry"].boundary for r in REGIONY])
    kresli(hranice, ax, color=PAPIR_H, lw=1.3, alpha=0.45, zorder=3.4)
    kresli(hranice, ax, color="#3b352d", lw=0.5, ls=(0, (0.9, 2.4)), zorder=3.5, capstyle="round")
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#d8cdb6", lw=3.0, alpha=0.8, zorder=3.6, capstyle="round")
    kresli(hr, ax, color="#6b6052", lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=3.7)

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.5)
    Lw, Lh = 128, 66
    lx, ly = W - okr - Lw - 2.5, okr + pata + 2.5
    P.zaber_mm(axv, lx, ly, Lw, Lh)                                   # legenda
    P.zaber_mm(axv, okr + 2, H - okr - 31, 150, 29)                   # titul
    # --- popisky: názvy podregionů v jádrech, města, a dědiny v přechodných a sporných pásmech jmenovitě
    s = sidla_vyber(D, ax)
    mesta = shapely.union_all([g.buffer(3500) for g in s[(s["rad"] == 3) & (s["stat"] == "CZ")].geometry]
                              + [g.buffer(2300) for g in s[(s["rad"] == 2) & (s["region"] != "")].geometry])
    pasma = ku[nejiste].geometry.buffer(1).union_all().buffer(-1)
    for r in REGIONY:
        jadro = reg.loc[r, "geometry"].difference(pasma.buffer(300)).difference(mesta)
        if jadro.is_empty:
            jadro = reg.loc[r, "geometry"]
        nazev_regionu(P, ax, jadro, DVA_RADKY.get(r, r.upper()), M, font=fnad, barva=ztmav(BARVY_H[r], 0.42),
                      max_fs=12.5, min_fs=5.0, weight="bold", zorder=10, sirka_znaku=0.74,
                      path_effects=HALO(PAPIR_H, 1.4, 0.45))
    popisy_okrsku(P, ax, D, font=fnad, barva=lambda r: ztmav(BARVY_H[r], 0.38), fs=5.2, zorder=9,
                  path_effects=HALO(PAPIR_H, 1.0, 0.5))
    v_pasmu = shapely.contains_xy(pasma, s.geometry.x.values, s.geometry.y.values)
    for (_, r), vp in zip(s.iterrows(), v_pasmu):
        x, y = r.geometry.x, r.geometry.y
        cz = r["stat"] == "CZ"
        if r["rad"] == 3:
            ms, fs, wt, txt = 3.0, 7.6, "bold", zkrat(r["nazev"])
        elif r["rad"] == 2:
            ms, fs, wt, txt = 2.3, 5.8, "bold", zkrat(r["nazev"])
        elif vp:
            ms, fs, wt, txt = 1.3, 3.9, "normal", zkrat(r["nazev"])
        else:
            continue
        barva = "#2a241d" if cz else "#7c7264"
        t = P.u_bodu(x, y, txt, odstup=ms * 0.75 + 0.4, nutny=(r["rad"] == 3 and cz), fontsize=fs * (1 if cz else 0.9),
                     family=font, weight=wt, color=barva, zorder=9, path_effects=HALO(PAPIR_H, 1.0, 0.75))
        if t is not None:
            ax.plot(x, y, "o", ms=ms, mfc=PAPIR_H, mec=barva, mew=0.5 if r["rad"] > 1 else 0.35, zorder=8)
            P.zaber_bod(x, y, ms / 2)
    for nazev, frac in (("Morava", 0.30), ("Dyje", 0.5), ("Olšava", 0.55), ("Kyjovka", 0.45), ("Velička", 0.5)):
        popis_reky(P, ax, D, nazev, frac, fontsize=4.6, family=fnad, style="italic", color="#3f6f9e",
                   jen_kdyz_volno=True, zorder=7)
    okoli_popisky(P, ax, fnad, barva="#a09480", fs=8, weight="bold", zorder=4, jen_kdyz_volno=True,
                  path_effects=HALO(PAPIR_H, 1.0, 0.6), **VALASSKO_HLEDAT(D))

    # --- titul vlevo nahoře
    axv.text(okr + 6, H - okr - 12.5, "Slovácko", ha="left", va="center", fontsize=40, family=fnad, weight="bold",
             color="#2a241d", zorder=8, path_effects=HALO(PAPIR_H, 2.5, 0.7))
    axv.text(okr + 6.6, H - okr - 25.5, "národopisné podregiony bez ostrých hranic", ha="left", va="center",
             fontsize=11.5, family=fnad, style="italic", color="#4a4136", zorder=8, path_effects=HALO(PAPIR_H, 2.0, 0.7))

    # --- legenda vpravo dole
    axv.add_patch(FancyBboxPatch((lx, ly), Lw, Lh, boxstyle="round,pad=0,rounding_size=2", fc=PAPIR_H, ec="#8a8275",
                                 lw=0.6, alpha=0.95, zorder=7))
    axv.text(lx + 4, ly + Lh - 5, "Jak mapu číst", ha="left", va="center", fontsize=9, family=fnad, weight="bold",
             color="#2a241d", zorder=8)

    def prechod_vz(x, y, w, h, c1, c2):
        t = np.linspace(0, 1, 60)[None, :, None]
        t = np.clip((t - 0.25) / 0.5, 0, 1)
        t = t * t * (3 - 2 * t)
        img = np.array(to_rgb(c1))[None, None, :] * (1 - t) + np.array(to_rgb(c2))[None, None, :] * t
        axv.imshow(np.repeat(img, 2, 0), extent=(x, x + w, y, y + h), interpolation="bilinear", aspect="auto", zorder=8)
        axv.add_patch(Rectangle((x, y), w, h, fc="none", ec="#8a8275", lw=0.3, zorder=8.1))

    yv = ly + Lh - 12.5
    vz_w, vz_h = 17, 5
    radky = [(BARVY_H["Kyjovsko"], BARVY_H["Kyjovsko"], "sytá barva: jádro podregionu, kde prameny spor nezaznamenávají"),
             (BARVY_H["Strážnicko"], BARVY_H["Uherskohradišťsko"],
              "barvy se prolínají: přechodné nebo sporné pásmo mezi dvěma podregiony; dědiny v něm jsou vypsané"),
             (BARVY_H["Luhačovské Zálesí"], PAPIR_H,
              "barva bledne: přechod k Valašsku a Hané, slabě doložený okraj nebo tradice přenesená po roce 1945")]
    for c1, c2, text in radky:
        prechod_vz(lx + 4, yv - vz_h / 2, vz_w, vz_h, c1, c2)
        radky_t = zalom(axv, text, Lw - vz_w - 11, 5.6, family=font)
        axv.text(lx + vz_w + 6.5, yv, "\n".join(radky_t), ha="left", va="center", fontsize=5.6, family=font,
                 color="#2a241d", zorder=8, linespacing=1.15)
        yv -= 8.2
    axv.plot([lx + 4, lx + 4 + vz_w], [yv + 1.2, yv + 1.2], color="#3b352d", lw=0.6, ls=(0, (0.9, 2.4)), zorder=8,
             solid_capstyle="round")
    axv.text(lx + vz_w + 6.5, yv + 1.2, "tečkovaně: kudy vede hranici pracovní návrh · kurzívou krojové okrsky",
             ha="left", va="center", fontsize=5.6, family=font, color="#2a241d", zorder=8)
    yv -= 6.6
    for i, r in enumerate(REGIONY):
        x, y = lx + 4 + (i % 3) * 41, yv - (i // 3) * 7.4
        znak(axv, r, x + 3, y, 5.6, z=8.5, barva=BARVY_H[r], tmava=ztmav(BARVY_H[r], 0.42))
        axv.text(x + 7.2, y, r, ha="left", va="center", fontsize=6.4, family=font, weight="bold", color="#2a241d",
                 zorder=8)
    meritko_graficke(axv, lx - 62, ly + 2.8, M, km=(0, 5, 10, 15), font=font, fs=5.2, barva="#3b352d", svetla=PAPIR_H,
                     popis_meritka=False)
    # --- tiráž pod mapou
    axv.text(okr, okr + pata - 3.2, "KONCEPT H – „plynulé přechody“", fontsize=6.2, family=font, weight="bold",
             va="center", color="#2a241d")
    axv.text(okr + 47, okr + pata - 3.2, "PRACOVNÍ NÁVRH (prosinec 2026) · hranice jsou předběžné · " + popis_ornamentu(),
             fontsize=3.6, family=font, color="#4a4136", va="center")
    blok(axv, okr, okr + pata - 5.6, ZDROJE, (W - 2 * okr) * 0.94, 2.8, va="top", family=font, color="#555", lh=1.25)
    uloz(fig, "koncept_H_plynule_prechody")


# =====================================================================================
# I – „Modrobílá“: jediná barva bez polotónů (bílá kresba na indigu). Podregiony se liší rastrem, ne barvou,
#     takže mapa jde tisknout jednou barvou: sítotisk, textil, razítko, gravírování, domácí tiskárna.
# =====================================================================================
MODRA, BILA = "#1b2f6e", "#fbf8f0"
# rastry: (druh, rozteč v metrech, velikost značky nebo síla linky v bodech[, úhel]) – technické rastry, ne ornamenty
RASTRY_I = {"Podluží": ("tecky", 430, 0.75), "Hanácké Slovácko": ("linky", 470, 0.36, 0),
            "Kyjovsko": ("linky", 470, 0.36, 45), "Strážnicko": ("tecky_stridave", 760, 1.5),
            "Uherskohradišťsko": ("linky", 470, 0.36, 90), "Uherskobrodsko": ("linky", 470, 0.36, -45),
            "Horňácko": ("mrizka", 700, 0.3, 45), "Moravské Kopanice": ("krizky", 640, 1.7),
            "Luhačovské Zálesí": ("krouzky", 800, 1.7)}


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


def rastr_I(ax, geom, vzor, k=1.0, z=3, barva=BILA):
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


def koncept_I(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(MODRA)
    okr, pata, pruh = 8, 6.5, 8.5          # okraj stránky, tiráž, pruh výšivek (mm)
    M = 275000
    b = D["obrys"].bounds
    ym = okr + pata + pruh + 1.6
    ax = osy_mapy(fig, (okr, ym, W - 2 * okr, H - okr - ym), ((b[0] + b[2]) / 2 + 800, (b[1] + b[3]) / 2 - 300), M)
    ax.set_facecolor(MODRA)
    ok = okno(ax)
    font, fnad = "Nimbus Sans Narrow", "URW Gothic"
    obrys_tah = [pe.withStroke(linewidth=2.4, foreground=MODRA)]
    # okolí: jen řeky a státní hranice
    for t, lw in ((3, 0.35), (4, 0.6), (5, 0.9)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color=BILA, lw=lw, zorder=2, capstyle="round")
    kresli(D["cz"].boundary.intersection(ok.buffer(-10)), ax, color=BILA, lw=0.7, ls=(0, (7, 2.2, 1.2, 2.2)), zorder=2.2)
    # podregiony: plocha vyříznutá z okolí, rastr končí kousek před hranicí
    reg = D["regiony"].set_index("region")
    kresli(D["obrys"], ax, fc=MODRA, ec="none", zorder=2.5)
    for r in REGIONY:
        rastr_I(ax, reg.loc[r, "geometry"].buffer(-420), RASTRY_I[r], z=3)
    for t, lw in ((4, 1.5), (5, 1.9)):                      # hlavní řeky uvnitř: modrý průsek v rastru
        kresli(D["reky"][D["reky"]["trida"] == t].intersection(D["obrys"]), ax, color=MODRA, lw=lw + 1.3, zorder=3.2,
               capstyle="round")
        kresli(D["reky"][D["reky"]["trida"] == t].intersection(D["obrys"]), ax, color=BILA, lw=lw * 0.5, zorder=3.3,
               capstyle="round")
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"].boundary, ax, color=BILA, lw=0.9, zorder=4, joinstyle="round")
    kresli(D["obrys"].boundary, ax, color=MODRA, lw=4.2, zorder=4.1, joinstyle="round")
    kresli(D["obrys"].boundary, ax, color=BILA, lw=2.0, zorder=4.2, joinstyle="round")

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.5)
    Lw, Lh = 118, 47
    lx, ly = W - okr - Lw - 3, ym + 3
    P.zaber_mm(axv, lx, ly, Lw, Lh)                                   # legenda
    P.zaber_mm(axv, okr + 2, H - okr - 33, 138, 31)                   # titul
    s = sidla_vyber(D, ax)
    mesta = shapely.union_all([g.buffer(3500) for g in s[(s["rad"] == 3) & (s["stat"] == "CZ")].geometry]
                              + [g.buffer(2300) for g in s[(s["rad"] == 2) & (s["region"] != "")].geometry])
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"].difference(mesta), DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva=BILA, max_fs=13, min_fs=5.2, weight="demibold", zorder=10, sirka_znaku=0.74,
                      path_effects=[pe.withStroke(linewidth=3.4, foreground=MODRA)])
    for _, r in s.iterrows():
        x, y = r.geometry.x, r.geometry.y
        cz, uvnitr = r["stat"] == "CZ", r["region"] != ""
        if r["rad"] == 3:
            ms, fs, wt, txt = 3.4, 7.8, "bold", zkrat(r["nazev"])
        elif r["rad"] == 2 and (uvnitr or not cz):
            ms, fs, wt, txt = 2.5, 5.9, "bold", zkrat(r["nazev"])
        elif r["rad"] == 2:
            ms, fs, wt, txt = 2.2, 5.2, "normal", zkrat(r["nazev"])
        else:
            continue
        t = P.u_bodu(x, y, txt, odstup=ms * 0.75 + 0.5, nutny=(r["rad"] == 3 and cz), fontsize=fs, family=font,
                     weight=wt, color=BILA, zorder=9, path_effects=obrys_tah)
        if t is not None:
            ax.plot(x, y, "o", ms=ms, mfc=BILA if uvnitr else MODRA, mec=MODRA if uvnitr else BILA,
                    mew=0.9 if uvnitr else 0.6, zorder=8)
            P.zaber_bod(x, y, ms / 2)
    okoli_popisky(P, ax, fnad, barva=BILA, fs=7.5, zorder=5, jen_kdyz_volno=True, path_effects=obrys_tah,
                  **VALASSKO_HLEDAT(D))

    # --- titul vlevo nahoře (na čisté ploše)
    axv.add_patch(Rectangle((okr + 2, H - okr - 33), 138, 31, fc=MODRA, ec="none", zorder=7))
    axv.text(okr + 6, H - okr - 13, "SLOVÁCKO", ha="left", va="center", fontsize=41, family=fnad, weight="demibold",
             color=BILA, zorder=8)
    axv.text(okr + 6.5, H - okr - 26.5, "národopisné podregiony · jednobarevný tisk", ha="left", va="center",
             fontsize=10.5, family=fnad, color=BILA, zorder=8)
    # --- legenda vpravo dole: vzorek rastru a název
    axv.add_patch(Rectangle((lx, ly), Lw, Lh, fc=MODRA, ec=BILA, lw=0.9, zorder=7))
    axv.add_patch(Rectangle((lx + 1.1, ly + 1.1), Lw - 2.2, Lh - 2.2, fc="none", ec=BILA, lw=0.3, zorder=7.1))
    axv.text(lx + 5, ly + Lh - 6, "PODREGIONY SE LIŠÍ RASTREM", ha="left", va="center", fontsize=7.4, family=fnad,
             weight="demibold", color=BILA, zorder=8)
    vw, vh = 11, 6.2
    for i, r in enumerate(REGIONY):
        x, y = lx + 5 + (i % 3) * 37.5, ly + Lh - 16.5 - (i // 3) * 9.4
        rastr_I(axv, box(x, y - vh / 2, x + vw, y + vh / 2), RASTRY_I[r], k=1000 / M, z=8)
        axv.add_patch(Rectangle((x, y - vh / 2), vw, vh, fc="none", ec=BILA, lw=0.6, zorder=8.2))
        axv.text(x + vw + 1.6, y, NAZVY_KARET.get(r, r), ha="left", va="center", fontsize=6.0, family=font,
                 weight="bold", color=BILA, zorder=8, linespacing=1.0)
    meritko_graficke(axv, lx + 5, ly + 3.2, M, km=(0, 5, 10, 15), font=font, fs=5.2, barva=BILA, svetla=MODRA,
                     popis_meritka=False, vyska=1.3)
    axv.text(lx + Lw - 5, ly + 4.4, "KONCEPT I – „modrobílá“", ha="right", va="center", fontsize=6, family=font,
             weight="bold", color=BILA, zorder=8)
    # --- pruh obtažených výšivek (jednou barvou) od západu k východu a tiráž
    yp = okr + pata
    dw = (W - 2 * okr) / len(PRUH_A)
    for i, r in enumerate(PRUH_A):
        pas_obtah(axv, okr + i * dw, yp, dw, pruh, PASY_OBTAH[r][0], vnejsi="nahore", z=7, posun=0.13 * i,
                  jedna_barva=BILA, podklad=MODRA)
        axv.add_patch(Rectangle((okr + i * dw, yp), dw, pruh, fc="none", ec=BILA, lw=0.6, zorder=7.2))
    blok(axv, okr, okr + pata - 1.4, "PRACOVNÍ NÁVRH (prosinec 2026), hranice jsou předběžné · " + popis_ornamentu()
         + " (zde jednou barvou) · " + ZDROJE, (W - 2 * okr) * 0.94, 2.6, va="top", family=font, color=BILA, lh=1.2)
    for d, lw in ((okr - 3.4, 1.1), (okr - 2.0, 0.35)):
        axv.add_patch(Rectangle((d, d), W - 2 * d, H - 2 * d, fc="none", ec=BILA, lw=lw, zorder=9))
    uloz(fig, "koncept_I_modrobila")


KONCEPTY = {"A": koncept_A, "B": koncept_B, "C": koncept_C, "D": koncept_D, "E": koncept_E, "F": koncept_F, "G": koncept_G, "H": koncept_H, "I": koncept_I}


def main():
    D = nacti()
    ktere = [a.upper() for a in sys.argv[1:]] or list(KONCEPTY)
    for k in ktere:
        KONCEPTY[k](D)


if __name__ == "__main__":
    main()
