#!/usr/bin/env python3
"""Koncepty vzhledu mapy Slovácka (náhledy A3, vektorově PDF/SVG + PNG).

Spuštění z kořene projektu:
    .venv/bin/python -I skripty/koncepty.py            # všechny
    .venv/bin/python -I skripty/koncepty.py A C        # jen vybrané (A–L)

Všechny koncepty kreslí stejné hranice podregionů (viz skripty/navrh_regionu.py), liší se vzhledem.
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
                               OKOLI, STATY_POPIS, popisy_nutnych_okrsku, polozky_okrsku, polozky_sidel, sirka_mm,
                               PRECHODNE_REGIONY,
                               ZDROJE, ZDROJE_BEZ_RELIEFU, LICENCE_MAPY, blok, zalom)

A3 = (420, 297)
STRED = (-9750, -3600)        # střed Slovácka v lokálním TM
OKRESNI = {"Hodonín", "Břeclav", "Uherské Hradiště", "Zlín", "Kroměříž", "Vyškov", "Brno", "Vsetín"}
VERZE = "prosinec 2026"         # vydání map, píše se do tiráže
POZN = (f"Verze {VERZE} · hranice podle NÚLK 2000–2003, J. Klvani 1899/1918 a dalších pramenů · "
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


def popis_reky(P, ax, D, nazev, frac, odsun=650, **kw):
    """Jméno řeky podél toku v podílu délky `frac`; když tam není volno, posouvá se po toku až o 0,16 délky."""
    r = D["reky"][D["reky"]["nazev"] == nazev]
    if not len(r):
        return
    casti = [g.intersection(okno(ax)) for g in r.geometry.explode(index_parts=False)]
    casti = [c for g in casti for c in (g.geoms if g.geom_type.startswith("Multi") else [g]) if c.length > 0]
    if not casti:
        return
    g = max(casti, key=lambda c: c.length)
    for posun in (0, 0.02, -0.02, 0.04, -0.04, 0.06, -0.06, 0.08, -0.08, 0.1, -0.1, 0.12, -0.12, 0.14, -0.14, 0.16, -0.16):
        d = g.length * min(max(frac + posun, 0.0), 1.0)
        p, p1, p2 = g.interpolate(d), g.interpolate(max(0, d - 1500)), g.interpolate(min(g.length, d + 1500))
        a = math.degrees(math.atan2(p2.y - p1.y, p2.x - p1.x))
        if a > 90: a -= 180
        if a < -90: a += 180
        ar = math.radians(a + 90)
        for strana in (1, -1):
            if P.volny(p.x + strana * odsun * math.cos(ar), p.y + strana * odsun * math.sin(ar), nazev, rotation=a,
                       rotation_mode="anchor", jen_kdyz_volno=True, **kw) is not None:
                return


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


def polozky_vrcholu(vrcholy, vyska=True, **kw):
    """Popisky vrcholů pro `Popisovac.rozmisti`; trojúhelník se kreslí, jen když se popisek vejde."""
    return [dict(bod=(v.geometry.x, v.geometry.y), znacka=2.2, odstup=2.0, vaha=3, kw=dict(style="italic", **kw),
                 texty=[(f"{v['nazev']} {v['vyska']:.0f}" if vyska else v["nazev"], 0.0)]) for v in vrcholy]


def hlas_nepopsana(polozky, texty):
    """Vypíše sídla Slovácka, na jejichž popisek nezbylo místo."""
    bez = [q["r"]["nazev"] for q, t in zip(polozky, texty) if t is None and q.get("stala")]
    print(f"   sídla Slovácka: {sum(bool(q.get('stala')) for q in polozky)}, bez popisku {len(bez)}", ", ".join(bez))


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
# A – „Podrobná“: katastry jednotlivě, Niederleho krojové okrsky odstínem, každá obec popsaná. Katastr, u kterého
#     pramen krojový typ neuvádí, má jen šedavý tón podregionu a netvoří okrsek.
# =====================================================================================
BARVY_A = {"Podluží": "#e0584f", "Hanácké Slovácko": "#35a08c", "Kyjovsko": "#86b94a", "Strážnicko": "#4f84cf",
           "Uherskohradišťsko": "#e8bf2e", "Uherskobrodsko": "#e58a2f", "Horňácko": "#9c68b8",
           "Moravské Kopanice": "#8d6a4c", "Luhačovské Zálesí": "#de6f9b"}


# u Podluží by nejsvětlejší odstín (Hodonín, Valticko) splýval s bílými hranicemi katastrů, proto užší rozpětí
A_ROZPETI = {"Podluží": 0.38}
A_BEZ_TYPU = ("#cfcfcb", 0.62)       # katastry bez krojového typu: barva podregionu smíchaná s šedou (podíl šedé)


def bez_typu_A(barva):
    s, k = to_rgb(A_BEZ_TYPU[0]), A_BEZ_TYPU[1]
    return tuple(c * (1 - k) + sc * k for c, sc in zip(to_rgb(barva), s))


def koncept_A(D):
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
    typy = pod[pod["podoblast"] != ""]
    # krojový typ, který má víc katastrů v jiném podregionu (Niederle ho řadí k sousednímu), je v legendě s hvězdičkou
    pocty = ku[ku["podoblast"] != ""].groupby(["podoblast", "region"]).size()
    cizi = {(r, p) for (p, r), n in pocty.items() if pocty[p].max() > n}
    odstin = {}
    for r in REGIONY:
        pp = sorted(typy[typy["region"] == r]["podoblast"])
        n = len(pp)
        for i, p in enumerate(pp):
            k = 0.0 if n == 1 else (i / (n - 1))
            odstin[(r, p)] = zesvetli(BARVY_A[r], 0.12 + A_ROZPETI.get(r, 0.52) * k)
        odstin[(r, "")] = bez_typu_A(BARVY_A[r])
    ku["barva"] = [odstin[(r, p)] for r, p in zip(ku["region"], ku["podoblast"])]
    kresli(ku, ax, color=ku["barva"].tolist(), ec="white", lw=0.3, zorder=2)
    kresli(D["prechod_pas"], ax, fc="none", ec="white", hatch="////", lw=0, alpha=0.75, zorder=2.2)
    kresli(D["nove45"], ax, fc="none", ec="white", hatch="....", lw=0, alpha=0.85, zorder=2.2)
    kresli(D["nadrze"], ax, fc="#b5d8f2", ec="#5b9bd5", lw=0.2, zorder=3)
    for t, lw in ((2, 0.3), (3, 0.5), (4, 0.7), (5, 1.1)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#4a90d0", lw=lw, zorder=3, capstyle="round")
    kresli(typy.boundary, ax, color="#ffffff", lw=0.9, zorder=3.4)
    kresli(typy.boundary, ax, color="#555", lw=0.3, ls=(0, (2, 1.2)), zorder=3.5)
    reg = D["regiony"].set_index("region")
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_A[r], 0.5), lw=1.0, zorder=4)
    kresli(D["obrys"].boundary, ax, color="#222", lw=1.3, zorder=4.2)
    hr = D["cz"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#222", lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=4.3)
    P = Popisovac(ax, pad=0.35)
    s = sidla_vyber(D, ax)
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"], DVA_RADKY.get(r, r.upper()), M, font="Open Sans",
                      barva=ztmav(BARVY_A[r], 0.4), max_fs=17, min_fs=5.0, weight="extra bold", alpha=0.30, zorder=5,
                      zabrat=False, sidla=s)

    def styl(r):
        uvnitr = r["region"] != ""
        if r["rad"] == 1 and not uvnitr:
            return None
        ms, fs, wt = {3: (3.0, 7.4, "bold"), 2: (2.4, 6.0, "bold"), 1: (1.5, 5.3, "normal")}[r["rad"]]
        return dict(ms=ms, fontsize=fs, weight=wt, color="#111" if uvnitr else "#757575",
                    path_effects=HALO("white", 1.1, 0.75) if uvnitr else None)

    sidla = polozky_sidel(D, s, styl, family="Open Sans", zorder=10)
    okrsky = polozky_okrsku(D, lambda r: ztmav(BARVY_A[r], 0.32), family="Open Sans", fontsize=5.6, weight="bold", alpha=0.85,
                            zorder=8, path_effects=HALO("white", 1.1, 0.6))
    texty = P.rozmisti(sidla + okrsky)
    hlas_nepopsana(sidla, texty)
    for q, t in zip(sidla, texty):
        if t is not None or q["stala"]:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc="#111" if q["stala"] else "#888", mec="white", mew=0.25, zorder=9)
    okoli_popisky(P, ax, "Open Sans", barva="#9a9a9a", fs=8, weight="bold", zorder=5, jen_kdyz_volno=True, hledat=14000,
                  mimo=D["obrys"].buffer(600), cr=D["cz"])
    # panel s legendou podoblastí
    axv = osy_volne(fig)
    px = W - 8 - pw
    axv.text(px, H - 15, "SLOVÁCKO", fontsize=22, family="Open Sans", weight="extra bold", color="#1b1b1b", va="center")
    axv.text(px, H - 24, "všechny dědiny · regiony a krojové okrsky", fontsize=7, family="Open Sans", color="#222", va="center")
    y = H - 33
    for r in LEGENDA:
        ctverec(axv, px + 2.6, y, 4.4, BARVY_A[r], ztmav(BARVY_A[r], 0.45))
        n_obci = (ob["region"] == r).sum()
        tn = axv.text(px + 7, y, r, fontsize=7.6, family="Open Sans", weight="bold", va="center", color="#111")
        if r in PRECHODNE_REGIONY:
            axv.text(px + 7 + sirka_mm(axv, tn) + 2.2, y - 0.25, PRECHODNE_REGIONY[r][0], fontsize=5.6, family="Open Sans",
                     style="italic", va="center", color=ztmav(BARVY_A[r], 0.55))
        axv.text(px + pw, y, f"{n_obci} obcí", fontsize=5.6, family="Open Sans", va="center", ha="right", color="#444")
        y -= 5.2
        pp = sorted(typy[typy["region"] == r]["podoblast"])
        if ((ku["region"] == r) & (ku["podoblast"] == "")).any():
            pp.append("")
        for j, p in enumerate(pp):
            xx = px + 7 + (j % 2) * 35.5
            if j % 2 == 0 and j > 0:
                y -= 3.9
            axv.add_patch(Rectangle((xx, y - 1.3), 3, 2.6, fc=odstin[(r, p)], ec="#888", lw=0.25))
            axv.text(xx + 4, y, (p + " *" if (r, p) in cizi else p) or "typ v pramenu neuveden", fontsize=5.4,
                     family="Open Sans", va="center", color="#222" if p else "#555", style="normal" if p else "italic")
        y -= 6.2
    y -= 1
    axv.add_patch(Rectangle((px, y - 2.2), 5, 4.4, fc="#bbb", ec="#888", hatch="//////", lw=0.3))
    axv.text(px + 7, y, "přechodné pásmo", fontsize=5.6, family="Open Sans", va="center")
    axv.plot([px + 38, px + 46], [y, y], color="#555", lw=0.5, ls=(0, (2, 1.2)))
    axv.text(px + 48, y, "hranice krojového okrsku", fontsize=5.6, family="Open Sans", va="center")
    y -= 5.6
    axv.add_patch(Rectangle((px, y - 2.2), 5, 4.4, fc="#bbb", ec="#888", hatch="......", lw=0.3))
    axv.text(px + 7, y, "tradice přenesená nebo obnovená po roce 1945", fontsize=5.6, family="Open Sans", va="center")
    y -= 5.6
    axv.text(px, y, "Krojové okrsky podle L. Niederleho a J. Klvani\n(Moravské Slovensko, 1918–1923)."
             + ("\n* typ, který Niederle řadí k sousednímu podregionu" if cizi else ""), fontsize=5.4,
             family="Open Sans", style="italic", va="top", color="#333", linespacing=1.3)
    y = 8 + blok(axv, px, 8, ZDROJE, pw, 5.0, family="Open Sans", color="#333", lh=1.25) + 1.6
    axv.text(px, y, "MAPA A – „podrobná“", fontsize=6.4, family="Open Sans", weight="bold")
    axv.text(px + pw, y, f"Verze {VERZE}", ha="right", fontsize=5.2, family="Open Sans", color="#333")
    meritko_graficke(axv, px, y + 9, M, km=(0, 5, 10, 20), font="Open Sans", fs=5.6)
    uloz(fig, "koncept_A_podrobna")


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
    s = sidla_vyber(D, ax)
    # názvy regionů
    for r in REGIONY:
        t = DVA_RADKY.get(r, r.upper())
        nazev_regionu(P, ax, reg.loc[r, "geometry"], t, M, font="Open Sans", barva=ztmav(BARVY_B[r], 0.36), max_fs=16,
                      min_fs=5.0, weight="extra bold", alpha=0.50, zorder=7, zabrat=False, sidla=s,
                      path_effects=HALO("white", 1.6, 0.45))

    def styl(r):
        uvnitr = r["region"] != ""
        if r["rad"] == 1 and not uvnitr:
            return None
        ms, fs, wt = {3: (3.4, 8.0, "bold"), 2: (2.6, 6.2, "semibold"), 1: (1.6, 5.4, "normal")}[r["rad"]]
        return dict(ms=ms, fontsize=fs, weight=wt, color="#111" if uvnitr else ("#444" if r["stat"] == "CZ" else "#5c5c5c"))

    sidla = polozky_sidel(D, s, styl, family="Open Sans", zorder=10, path_effects=HALO("white", 1.5, 0.85))
    okrsky = polozky_okrsku(D, lambda r: ztmav(BARVY_B[r], 0.38), family="Open Sans", fontsize=5.6, weight="semibold",
                            zorder=8, path_effects=HALO("white", 1.3, 0.7))
    vrcholy = polozky_vrcholu(vyber_vrcholy(D, D["obrys"].buffer(5000), n=12), family="Open Sans", fontsize=5.2,
                              color="#4a3524", zorder=10, path_effects=HALO("white", 1.1, 0.8))
    texty = P.rozmisti(sidla + okrsky + vrcholy)
    hlas_nepopsana(sidla, texty)
    for q, t in zip(sidla, texty):
        if t is not None or q["stala"]:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc="white" if q["r"]["rad"] > 1 else "#222", mec="#222", mew=0.5, zorder=9)
    for q, t in zip(vrcholy, texty[-len(vrcholy):]):
        if t is not None:
            ax.plot(*q["bod"], "^", ms=q["znacka"], mfc="#4a3524", mec="none", zorder=9)
    for n, f in (("Morava", 0.36), ("Morava", 0.80), ("Dyje", 0.7), ("Olšava", 0.55), ("Kyjovka", 0.5), ("Velička", 0.45),
                 ("Svratka", 0.6), ("Trkmanka", 0.5), ("Dřevnice", 0.5), ("Vlára", 0.5)):
        popis_reky(P, ax, D, n, f, fontsize=5.8, family="Noto Serif", style="italic", color="#1f5f9e", zorder=10,
                   path_effects=HALO("white", 1.0, 0.8))
    okoli_popisky(P, ax, "Open Sans", barva="#6b6b6b", fs=8.5, weight="semibold", alpha=0.85, zorder=8,
                  path_effects=HALO("white", 1.2, 0.6), jen_kdyz_volno=True, **VALASSKO_HLEDAT(D))

    axv = osy_volne(fig)
    axv.text(9, 25.8, "SLOVÁCKO", fontsize=27, family="Open Sans", weight="extra bold", color="#2b211c", va="center")
    axv.text(9, 16.2, "národopisné podoblasti moravského Slovácka", fontsize=8.5, family="Noto Serif", style="italic",
             color="#2b211c", va="center")
    x0, wbox = 100, 33
    for i, r in enumerate(LEGENDA):
        xx, yy = x0 + (i % 5) * (wbox + 2), 26.8 - (i // 5) * 8.8
        ctverec(axv, xx + 3.2, yy, 5.4, zesvetli(BARVY_B[r], 0.25), ztmav(BARVY_B[r], 0.5))
        pr = PRECHODNE_REGIONY.get(r)
        axv.text(xx + 8, yy + (1.3 if pr else 0), r, fontsize=6.4, family="Open Sans", va="center", color="#111")
        if pr:
            axv.text(xx + 8, yy - 1.7, pr[0], fontsize=5.2, family="Open Sans", style="italic", va="center", color="#333")
    xx, yy = x0 + 4 * (wbox + 2), 18
    axv.add_patch(Rectangle((xx, yy - 2.6), 6.5, 5.2, fc="#ddd", ec="#777", hatch="////", lw=0.4))
    axv.text(xx + 8, yy, "přechodné pásmo,\nnově po r. 1945", fontsize=5.4, family="Open Sans", va="center", color="#111",
             linespacing=1.0)
    meritko_graficke(axv, 289, 23.2, M, km=(0, 5, 10, 20, 30), font="Open Sans", fs=5.8)
    # tiráž přes celou šířku mapy
    y = 5 + blok(axv, 9, 5, ZDROJE, W - 18, 5.0, family="Open Sans", color="#333", lh=1.2) + 0.7
    axv.text(9, y, POZN, fontsize=5.4, family="Open Sans", color="#222")
    axv.text(W - 9, y, "MAPA B – „atlasová“ s reliéfem", ha="right", fontsize=6.4, family="Open Sans", weight="bold")
    uloz(fig, "koncept_B_atlasova_s_reliefem")


# =====================================================================================
# C – „S rejstříkem“: na výšku, mapa se sítí 10 × 10 km a pod ní abecední rejstřík všech měst a dědin
#     s barvou podregionu a čtvercem sítě (kdo hledá svou dědinu, najde ji i její podregion)
# =====================================================================================
BARVY_C = {"Podluží": "#ee9d94", "Hanácké Slovácko": "#9ed2be", "Kyjovsko": "#f3d67c", "Strážnicko": "#a8c3ec",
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


def koncept_C(D):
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
    kresli(ku, ax, color=[BARVY_C[r] for r in ku["region"]], ec="none", lw=0, zorder=2)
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
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_C[r], 0.5), lw=0.9, zorder=4)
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
    s = sidla_vyber(D, ax)
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"], DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva=ztmav(BARVY_C[r], 0.42), max_fs=15, min_fs=5.0, weight="demibold", alpha=0.34, zorder=5,
                      zabrat=False, sidla=s)

    def styl(r):
        uvnitr = r["region"] != ""
        if r["rad"] == 1 and not uvnitr:
            return None
        ms, fs, wt = {3: (2.8, 7.2, "bold"), 2: (2.2, 6.0, "bold"), 1: (1.4, 5.4, "normal")}[r["rad"]]
        return dict(ms=ms, fontsize=fs, weight=wt, color="#111" if uvnitr else "#757575",
                    path_effects=HALO("white", 1.0, 0.8) if uvnitr else None)

    sidla = polozky_sidel(D, s, styl, family=font, zorder=10)
    texty = P.rozmisti(sidla)
    hlas_nepopsana(sidla, texty)
    rejstrik = []
    for q, t in zip(sidla, texty):
        r = q["r"]
        if t is not None or q["stala"]:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc="#111" if q["stala"] else "#888", mec="white", mew=0.25, zorder=9)
        if q["stala"]:
            rejstrik.append((r["nazev"], r["region"], ctverec(*q["bod"]), r["rad"] >= 2))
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
    axv.text(W - okr, yt, f"verze\n{VERZE}", ha="right", va="center", fontsize=8, family=fnad,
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
        axv.add_patch(Rectangle((x, yl - 1.9), 4.6, 3.8, fc=BARVY_C[r], ec=ztmav(BARVY_C[r], 0.5), lw=0.5))
        axv.text(x + 5.8, yl + 0.1, r, ha="left", va="center", fontsize=6.4, family=font, weight="bold", color="#111")
    yz = yl - 5.6
    axv.add_patch(Rectangle((okr, yz - 1.5), 4.6, 3.0, fc="#c8c8c8", ec="#888", hatch="//////", lw=0.3))
    axv.text(okr + 5.8, yz, "přechodné pásmo", ha="left", va="center", fontsize=5.6, family=font)
    axv.add_patch(Rectangle((okr + 34, yz - 1.5), 4.6, 3.0, fc="#c8c8c8", ec="#888", hatch="......", lw=0.3))
    axv.text(okr + 39.8, yz, "tradice přenesená nebo obnovená po roce 1945", ha="left", va="center", fontsize=5.6,
             family=font)
    axv.text(okr + 112, yz, f"čtverec sítě = {SIT_KM} × {SIT_KM} km", ha="left", va="center", fontsize=5.6, family=font)
    axv.text(okr + 152, yz, "v rejstříku: barva podregionu · název · čtverec sítě; města tučně", ha="left",
             va="center", fontsize=5.6, family=font)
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
            nazev, r, ct, mesto = p
            axv.add_patch(Rectangle((x + 0.2, y - rv * 0.3), rv * 0.6, rv * 0.6, fc=BARVY_C[r],
                                    ec=ztmav(BARVY_C[r], 0.5), lw=0.3))
            axv.text(x + rv * 0.6 + 1.3, y - 0.05, nazev, ha="left", va="center", fontsize=fs, family=font,
                     weight="bold" if mesto else "normal", color="#111")
            axv.text(x + sw - 3.5, y - 0.05, ct, ha="right", va="center", fontsize=fs, family=font, weight="bold",
                     color="#444")
        k += 1
    # měřítko a tiráž
    meritko_graficke(axv, okr + 0.3, okr + 8.6, M, km=(0, 5, 10, 20), font=font, fs=5.6, popis_meritka=False)
    axv.text(okr, okr + 5.2, "MAPA C – „s rejstříkem“", fontsize=6.4, family=font, weight="bold", va="center")
    axv.text(okr, okr + 1.8, f"Verze {VERZE}", fontsize=5.2, family=font, color="#222",
             va="center")
    blok(axv, okr + 70, okr + 13, ZDROJE, W - 2 * okr - 70, 5.2, va="top", family=font, color="#333", lh=1.25)
    uloz(fig, "koncept_C_s_rejstrikem")


# =====================================================================================
# D – „Úsporná“: barevná mapa na bílém papíře s malou spotřebou barvy. Okolí Slovácka, okraje, titul i legenda
#     zůstávají bílé; podregion má světlý plochý tón a sytější lem podél hranice, jinak je barva jen v liniích
#     a písmu. Potištěno je asi 40 % listu, většinou světlými tóny, takže se tiskne za cenu barevné grafiky,
#     ne plnobarevného tisku.
# E – „Úsporná s reliéfem“: tatáž mapa se šedým stínováním terénu, které za hranicí Slovácka během několika
#     kilometrů zeslábne do bílé; potištěná je pořád méně než polovina listu.
# =====================================================================================
BARVY_D = {"Podluží": "#d8402f", "Hanácké Slovácko": "#0f9488", "Kyjovsko": "#6aa51e", "Strážnicko": "#2f73d0",
           "Uherskohradišťsko": "#d9a300", "Uherskobrodsko": "#e8761b", "Horňácko": "#8d55c2",
           "Moravské Kopanice": "#9a5f2e", "Luhačovské Zálesí": "#d9468f"}
TON_D, LEM_D = 0.90, 0.52     # zesvětlení plochy podregionu a lemu podél hranice (0 = plná barva, 1 = bílá)
SIRKA_LEMU_D = 200            # šířka lemu v metrech
TUS_D, SEDA_D, VODA_D, VRCHOL_D = "#1c1c1c", "#787878", "#3a8ed0", "#4a4a4a"
STATY_D = [(17.33, 48.745, "S L O V E N S K O"), (16.76, 48.675, "R A K O U S K O")]   # lon, lat, text
SRAFA_D = dict(roztec=560, uhel=45, lw=0.55)     # šrafa přechodného pásma (rozteč v metrech)
TECKY_D = dict(roztec=520, ms=1.05)               # tečky tradice přenesené po roce 1945
RELIEF_D = dict(podvzorek=2, prevyseni=5.5, vyhlazeni=1.3, sila=1.15, nejvic=0.42, barva=(0.30, 0.29, 0.28),
                presah=3500)


def koncept_D(D):
    usporna(D, "D")


def koncept_E(D):
    usporna(D, "E")


def stin_D(ax, D, plocha, z):
    """Šedé stíny terénu uvnitř plochy; za její hranicí během RELIEF_D["presah"] metrů plynule slábnou do bílé.
    Osvětlené a rovné svahy zůstávají bez barvy."""
    from scipy.ndimage import distance_transform_edt
    from rasterio.features import rasterize
    from rasterio.transform import from_bounds
    hs, _ = stinovani(D, podvzorek=RELIEF_D["podvzorek"], prevyseni=RELIEF_D["prevyseni"],
                      vyhlazeni=RELIEF_D["vyhlazeni"])
    x0, x1, y0, y1 = D["dem_extent"]
    ny, nx = hs.shape
    uvnitr = rasterize([plocha], out_shape=hs.shape, transform=from_bounds(x0, y0, x1, y1, nx, ny),
                       fill=0, default_value=1, dtype="uint8").astype(bool)
    vzdalenost = distance_transform_edt(~uvnitr, sampling=((y1 - y0) / ny, (x1 - x0) / nx))     # v metrech
    rgba = np.zeros(hs.shape + (4,), dtype="float32")
    rgba[..., :3] = RELIEF_D["barva"]
    rgba[..., 3] = (np.clip((0.70 - hs) * RELIEF_D["sila"], 0, RELIEF_D["nejvic"])
                    * np.clip(1 - vzdalenost / RELIEF_D["presah"], 0, 1))
    ax.imshow(rgba, extent=D["dem_extent"], origin="upper", interpolation="bilinear", zorder=z)


def vzorek_D(axv, x, y, w, h, barva, z=8):
    """Vzorek podregionu do legendy: světlý tón se sytějším lemem (x, y = levý dolní roh, mm)."""
    l = min(w, h) * 0.11
    axv.add_patch(Rectangle((x, y), w, h, fc=zesvetli(barva, LEM_D), ec="none", zorder=z))
    axv.add_patch(Rectangle((x + l, y + l), w - 2 * l, h - 2 * l, fc=zesvetli(barva, TON_D), ec="none", zorder=z + 0.1))
    axv.add_patch(Rectangle((x, y), w, h, fc="none", ec=barva, lw=0.6, zorder=z + 0.2))


def usporna(D, k):
    """Koncepty D (ploché tóny) a E (navíc šedé stínování terénu) na bílém papíře."""
    relief = k == "E"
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
        g, c = reg.loc[r, "geometry"], BARVY_D[r]
        kresli(g, ax, fc=zesvetli(c, TON_D), ec="none", zorder=2)
        kresli(g.difference(g.buffer(-SIRKA_LEMU_D)), ax, fc=zesvetli(c, LEM_D), ec="none", zorder=2.1)
    if relief:
        stin_D(ax, D, D["obrys"], 2.2)
    obr = ob[ob["region"] != ""]
    kresli(obr.boundary, ax, color=[zesvetli(BARVY_D[r], 0.45) for r in obr["region"]], lw=0.22, zorder=2.3)
    # přechodná pásma: šrafa v barvě sousedního podregionu; tradice po roce 1945: tečky v barvě podregionu
    pr = ku[ku["prechod"] != ""]
    for (r, kam), gp in pr.groupby(["region", "prechod"]):
        g = gp.geometry.buffer(1).union_all().buffer(-1)
        if kam in BARVY_D:
            kresli(_rastr_linky(g, SRAFA_D["roztec"], SRAFA_D["uhel"]), ax, color=BARVY_D[kam], lw=SRAFA_D["lw"],
                   zorder=2.5, capstyle="butt")
        else:
            x, y = _rastr_body(g, TECKY_D["roztec"], stridave=True)
            ax.plot(x, y, "o", ms=TECKY_D["ms"], mfc=BARVY_D[r], mec="none", ls="none", zorder=2.5)
    kresli(D["nadrze"], ax, fc="#dcebf8", ec=VODA_D, lw=0.25, zorder=3)
    for t, lw in ((2, 0.3), (3, 0.5), (4, 0.75), (5, 1.1)):      # řeky: v okolí světlejší
        rt = D["reky"][D["reky"]["trida"] == t].geometry
        kresli(rt.difference(D["obrys"]), ax, color=zesvetli(VODA_D, 0.4), lw=lw, zorder=1.6, capstyle="round")
        kresli(rt.intersection(D["obrys"]), ax, color=VODA_D, lw=lw, zorder=3, capstyle="round")
    pod = D["podoblasti"]
    vnitrni = shapely.union_all([g.boundary for g in pod.geometry]).difference(
        shapely.union_all([g.boundary for g in reg.geometry]).buffer(5))
    for r in REGIONY:
        kresli(vnitrni.intersection(reg.loc[r, "geometry"]), ax, color=ztmav(BARVY_D[r], 0.8), lw=0.45,
               ls=(0, (2.2, 1.6)), zorder=3.5)
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"].boundary, ax, color=ztmav(BARVY_D[r], 0.72), lw=0.5, zorder=4, joinstyle="round")
    kresli(D["obrys"].boundary, ax, color=TUS_D, lw=0.9, zorder=4.2, joinstyle="round")
    kresli(D["cz"].boundary.intersection(ok.buffer(-10)), ax, color="#666", lw=0.55, ls=(0, (7, 2.2, 1.2, 2.2)), zorder=4.3)

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.45)
    # titul v levém horním rohu rámu, legenda v pravém dolním; obojí na bílém papíře (rozměry v mm)
    Tw, Th = 118, 33
    Tx, Ty = okr, H - okr - Th
    Lw, Lh = 150, 81 if relief else 76
    Lx, Ly = W - okr - Lw - 4, okr + 3
    Bx, By = Lx - 4, Ly + Lh + 3.5                                   # levý a horní okraj pole legendy
    P.zaber_mm(axv, Tx, Ty, Tw, Th)
    P.zaber_mm(axv, Bx, okr, W - okr - Bx, By - okr)
    halo = HALO("white", 1.0, 0.85)
    # v reliéfu je název sytější a má bílý obrys, aby nesplýval se stíny
    nazvy = dict(path_effects=HALO("white", 1.8, 0.8)) if relief else {}
    s = sidla_vyber(D, ax)
    for r in REGIONY:
        nazev_regionu(P, ax, reg.loc[r, "geometry"], DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva=zesvetli(BARVY_D[r], 0.12 if relief else 0.42), max_fs=17, min_fs=5.0, weight="bold",
                      zorder=5, zabrat=False, sirka_znaku=0.80, sidla=s, **nazvy)

    def styl(r):
        uvnitr = r["region"] != ""
        if r["rad"] == 1 and not uvnitr:
            return None
        ms, fs, wt = {3: (3.2, 8.0, "bold"), 2: (2.5, 6.6, "bold"), 1: (1.5, 5.8, "normal")}[r["rad"]]
        return dict(ms=ms, fontsize=fs, weight=wt, color=TUS_D if uvnitr else SEDA_D, path_effects=halo if uvnitr else None)

    sidla = polozky_sidel(D, s, styl, family=font, zorder=10)
    okrsky = polozky_okrsku(D, lambda r: ztmav(BARVY_D[r], 0.62), family=font, fontsize=6.4, weight="bold", zorder=8,
                            path_effects=HALO("white", 1.2, 0.85))
    vrcholy = polozky_vrcholu(vyber_vrcholy(D, D["obrys"], n=10) if relief else [], family=font, fontsize=5.4,
                              color=VRCHOL_D, zorder=10, path_effects=halo)
    texty = P.rozmisti(sidla + okrsky + vrcholy)
    hlas_nepopsana(sidla, texty)
    for q, t in zip(sidla, texty):
        if not q["stala"]:
            if t is not None:
                ax.plot(*q["bod"], "o", ms=q["znacka"] * 0.8, mfc="white", mec=SEDA_D, mew=0.5, zorder=9)
        elif q["r"]["rad"] > 1:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc="white", mec=TUS_D, mew=0.7, zorder=9)
        else:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc=TUS_D, mec="white", mew=0.2, zorder=9)
    for q, t in zip(vrcholy, texty[len(sidla) + len(okrsky):]):
        if t is not None:
            ax.plot(*q["bod"], "^", ms=q["znacka"], mfc=VRCHOL_D, mec="none", zorder=9)
    for n, f in (("Morava", 0.36), ("Morava", 0.80), ("Dyje", 0.7), ("Olšava", 0.55), ("Kyjovka", 0.5), ("Velička", 0.45),
                 ("Svratka", 0.6), ("Trkmanka", 0.5), ("Dřevnice", 0.5), ("Vlára", 0.5)):
        popis_reky(P, ax, D, n, f, fontsize=5.8, family=font, style="italic", color=ztmav(VODA_D, 0.75), zorder=10,
                   path_effects=halo)
    okoli_popisky(P, ax, fnad, barva="#a6a6a6", fs=7.5, weight="medium", zorder=5, jen_kdyz_volno=True, staty=False,
                  hledat=25000, mimo=D["obrys"].buffer(600), cr=D["cz"])
    for lon, lat, t in STATY_D:
        P.volny(*lon_lat(lon, lat), t, fontsize=9.5, family=fnad, weight="medium", color="#a6a6a6", zorder=5,
                jen_kdyz_volno=True)

    # --- rám listu a titul
    cara = dict(color="#555", lw=0.5, solid_capstyle="butt", zorder=2)
    axv.add_patch(Rectangle((okr, okr), W - 2 * okr, H - 2 * okr, fc="none", ec=cara["color"], lw=cara["lw"], zorder=2))
    axv.add_patch(Rectangle((Tx, Ty), Tw, Th, fc="white", ec="none", zorder=1))
    axv.plot([Tx, Tx + Tw, Tx + Tw], [Ty, Ty, Ty + Th], **cara)
    axv.text(Tx + 5, Ty + Th - 13.2, "SLOVÁCKO", ha="left", va="center", fontsize=38, family=fnad, weight="bold",
             color=TUS_D)
    axv.text(Tx + 5.6, Ty + 5.6, "národopisné podregiony, krojové okrsky a všechny dědiny", ha="left", va="center",
             fontsize=9.2, family=fnad, weight="medium", color=TUS_D)
    # --- legenda
    axv.add_patch(Rectangle((Bx, okr), W - okr - Bx, By - okr, fc="white", ec="none", zorder=1))
    axv.plot([Bx, Bx, W - okr], [okr, By, By], **cara)
    y = Ly + Lh - 3
    axv.text(Lx, y, "PODREGIONY", ha="left", va="center", fontsize=6.8, family=fnad, weight="bold", color=TUS_D)
    dx = (Lw + 3) / 3
    for i, r in enumerate(LEGENDA):
        xx, yy = Lx + (i % 3) * dx, y - 7.5 - (i // 3) * 8.2
        vzorek_D(axv, xx, yy - 2.6, 8.4, 5.2, BARVY_D[r])
        pre = PRECHODNE_REGIONY.get(r)
        axv.text(xx + 10.2, yy + 1.15, r, ha="left", va="center", fontsize=7, family=font, weight="bold", color=TUS_D)
        axv.text(xx + 10.2, yy - 1.55, f"{(ob['region'] == r).sum()} obcí" + (f" · {pre[0]}" if pre else ""), ha="left",
                 va="center", fontsize=5.6, family=font, color="#444")
    y -= 31
    axv.plot([Lx, Lx + Lw], [y, y], color="#999", lw=0.3)
    fz = dict(ha="left", va="center", fontsize=5.8, family=font, color=TUS_D, linespacing=1.0)
    c1, c2 = BARVY_D["Kyjovsko"], BARVY_D["Podluží"]
    radky = [y - 4.6 - i * 5.3 for i in range(4)]
    vw, vh = 8.4, 3.8
    # 1. sloupec: plochy a hranice okrsků
    xx = Lx
    vz = box(xx, radky[0] - vh / 2, xx + vw, radky[0] + vh / 2)
    axv.add_patch(Rectangle((xx, radky[0] - vh / 2), vw, vh, fc=zesvetli(c1, TON_D), ec=c1, lw=0.4, zorder=8))
    kresli(_rastr_linky(vz, SRAFA_D["roztec"] * 1000 / M, SRAFA_D["uhel"]), axv, color=c2, lw=SRAFA_D["lw"], zorder=8.1,
           capstyle="butt")
    axv.text(xx + 10.2, radky[0], "přechodné pásmo: šrafa v barvě\nsousedního podregionu", **fz)
    axv.add_patch(Rectangle((xx, radky[1] - vh / 2), vw, vh, fc=zesvetli(c2, TON_D), ec=c2, lw=0.4, zorder=8))
    tx, ty = _rastr_body(vz.buffer(-0.5), TECKY_D["roztec"] * 1000 / M, stridave=True)
    axv.plot(tx, ty - radky[0] + radky[1], "o", ms=TECKY_D["ms"], mfc=c2, mec="none", ls="none", zorder=8.1)
    axv.text(xx + 10.2, radky[1], "tradice přenesená nebo\nobnovená po roce 1945", **fz)
    axv.plot([xx, xx + vw], [radky[2]] * 2, color=ztmav(c1, 0.8), lw=0.45, ls=(0, (2.2, 1.6)))
    axv.text(xx + 10.2, radky[2], "hranice krojového okrsku podle\nL. Niederleho a J. Klvani (1918–1923)", **fz)
    # 2. sloupec: sídla a názvy
    xx = Lx + dx
    axv.plot(xx + 2.2, radky[0], "o", ms=3.0, mfc="white", mec=TUS_D, mew=0.7)
    axv.plot(xx + 6.2, radky[0], "o", ms=2.3, mfc="white", mec=TUS_D, mew=0.7)
    axv.text(xx + 10.2, radky[0], "okresní město, město", **fz)
    axv.plot(xx + 4.2, radky[1], "o", ms=1.15, mfc=TUS_D, mec="none")
    axv.text(xx + 10.2, radky[1], "dědina", **fz)
    axv.text(xx + 4.2, radky[2], "Veselsko", ha="center", va="center", fontsize=6.0, family=font, weight="bold",
             style="italic", color=ztmav(BARVY_D["Strážnicko"], 0.62))
    axv.text(xx + 10.2, radky[2], "název krojového okrsku", **fz)
    # 3. sloupec: linie
    xx = Lx + 2 * dx
    axv.plot([xx, xx + vw], [radky[0]] * 2, color=TUS_D, lw=0.9)
    axv.text(xx + 10.2, radky[0], "hranice Slovácka", **fz)
    axv.plot([xx, xx + vw], [radky[1]] * 2, color="#666", lw=0.55, ls=(0, (7, 2.2, 1.2, 2.2)))
    axv.text(xx + 10.2, radky[1], "státní hranice", **fz)
    axv.plot([xx, xx + vw], [radky[2]] * 2, color=VODA_D, lw=0.75)
    axv.text(xx + 10.2, radky[2], "řeka", **fz)
    if relief:
        axv.plot(xx + 4.2, radky[3], "^", ms=2.0, mfc=VRCHOL_D, mec="none")
        axv.text(xx + 10.2, radky[3], "vrchol, nadmořská výška v metrech", **fz)
        axv.text(Lx, radky[3], "Šedé stínování ukazuje terén: světlo dopadá od severozápadu.", **fz)
    y = radky[3 if relief else 2] - 4.2
    axv.plot([Lx, Lx + Lw], [y, y], color="#999", lw=0.3)
    meritko_graficke(axv, Lx + 0.3, y - 6.2, M, km=(0, 5, 10, 20), font=font, fs=5.6, barva=TUS_D, vyska=1.2,
                     popis_meritka=False)
    axv.text(Lx + 0.3 + 20e6 / M + 9, y - 5.6, f"1 : {M:,}".replace(",", " ") + " při tisku na A3", ha="left",
             va="center", fontsize=5.4, family=font, color="#444")
    nazev = "úsporná s reliéfem" if relief else "úsporná"
    axv.text(Lx + Lw, y - 3.0, f"MAPA {k} – „{nazev}“", ha="right", va="center", fontsize=6.4, family=font,
             weight="bold", color=TUS_D)
    axv.text(Lx + Lw, y - 6.2, f"Verze {VERZE}", ha="right", va="center", fontsize=5.2,
             family=font, color="#333")
    blok(axv, Lx, y - 9, ZDROJE, Lw, 5.1, va="top", family=font, color="#444", lh=1.2)
    uloz(fig, "koncept_E_usporna_s_reliefem" if relief else "koncept_D_usporna")


# =====================================================================================
# F – „Černobílá“: mapa černě na bílém papíře pro černobílé tiskárny; podregiony se liší technickým
#     rastrem (čáry, tečky, křížky, kroužky), který vydrží i laciný tisk a kopírku.
# =====================================================================================
CERNA, PAPIR = "#000000", "#ffffff"
# rastry konceptu F: (druh, rozteč v metrech, velikost značky nebo síla linky v bodech[, úhel])
RASTRY_F = {"Podluží": ("tecky", 430, 0.75), "Hanácké Slovácko": ("linky", 470, 0.36, 0),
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


def rastr_F(ax, geom, vzor, k=1.0, z=3, barva=CERNA):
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


def koncept_F(D):
    POZ, KR = PAPIR, CERNA
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(POZ)
    okr, pata = 8, 7.6                     # okraj stránky, tiráž (mm)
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
    # podregiony: plocha vyříznutá z okolí, rastr končí kousek před hranicí
    reg = D["regiony"].set_index("region")
    kresli(D["obrys"], ax, fc=POZ, ec="none", zorder=2.5)
    for r in REGIONY:
        rastr_F(ax, reg.loc[r, "geometry"].buffer(-420), RASTRY_F[r], z=3, barva=KR)
    for t, lw in ((4, 1.5), (5, 1.9)):                      # hlavní řeky uvnitř: průsek v rastru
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
    Lw, Lh = 118, 47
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
            ms, fs, wt, txt = 2.2, 5.6, "normal", zkrat(r["nazev"])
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
    axv.text(okr + 6.5, H - okr - 26.5, "národopisné podregiony · černobílý tisk",
             ha="left", va="center", fontsize=10.5, family=fnad, color=KR, zorder=8)
    # --- legenda vpravo dole: vzorek a název podregionu
    axv.add_patch(Rectangle((lx, ly), Lw, Lh, fc=POZ, ec=KR, lw=0.9, zorder=7))
    axv.add_patch(Rectangle((lx + 1.1, ly + 1.1), Lw - 2.2, Lh - 2.2, fc="none", ec=KR, lw=0.3, zorder=7.1))
    axv.text(lx + 5, ly + Lh - 6, "PODREGIONY SE LIŠÍ RASTREM", ha="left",
             va="center", fontsize=7.4, family=fnad, weight="demibold", color=KR, zorder=8)
    vw, vh, dx, dy = 11, 6.2, 37.5, 9.4
    for i, r in enumerate(REGIONY):
        x, y = lx + 5 + (i % 3) * dx, ly + Lh - 16.5 - (i // 3) * dy
        rastr_F(axv, box(x, y - vh / 2, x + vw, y + vh / 2), RASTRY_F[r], k=1000 / M, z=8, barva=KR)
        axv.add_patch(Rectangle((x, y - vh / 2), vw, vh, fc="none", ec=KR, lw=0.6, zorder=8.2))
        axv.text(x + vw + 1.6, y, NAZVY_KARET.get(r, r), ha="left", va="center", fontsize=6.0, family=font,
                 weight="bold", color=KR, zorder=8, linespacing=1.0)
    meritko_graficke(axv, lx + 5, ly + 3.2, M, km=(0, 5, 10, 15), font=font, fs=5.8, barva=KR, svetla=POZ,
                     popis_meritka=False, vyska=1.3)
    axv.text(lx + Lw - 5, ly + 4.4, "MAPA F – „černobílá“", ha="right",
             va="center", fontsize=6, family=font, weight="bold", color=KR, zorder=8)
    # --- tiráž pod linkou
    axv.plot([okr, W - okr], [okr + pata + 0.6] * 2, color=KR, lw=0.6, zorder=7.2)
    tiraz = f"Verze {VERZE} · "
    blok(axv, okr, okr + pata - 0.6, tiraz + ZDROJE, W - 2 * okr, 5.2, va="top", family=font, color=KR, lh=1.2)
    for d, lw in ((okr - 3.4, 1.1), (okr - 2.0, 0.35)):
        axv.add_patch(Rectangle((d, d), W - 2 * d, H - 2 * d, fc="none", ec=KR, lw=lw, zorder=9))
    uloz(fig, "koncept_F_cernobila")


# =====================================================================================
# G – „Jednoduchá“: devět barevných ploch s názvem uvnitř (bez legendy), hlavní města a řeky. List je A5 na šířku,
#     písmo je vzhledem k mapě velké a hranice zjednodušené, takže mapa zůstane čitelná i na pohlednici (A6),
#     v brožuře, prezentaci nebo jako obrázek v článku; z vektoru jde vytisknout i velká.
# =====================================================================================
A5 = (210, 148)
BARVY_G = {"Podluží": "#f0897b", "Hanácké Slovácko": "#7fc8b8", "Kyjovsko": "#b4d678", "Strážnicko": "#8db3e6",
           "Uherskohradišťsko": "#f9dc70", "Uherskobrodsko": "#f5ae66", "Horňácko": "#c5a3dc",
           "Moravské Kopanice": "#cdb096", "Luhačovské Zálesí": "#f3a9c6"}
TUS_G, SEDA_G, VODA_G = "#1f1f1f", "#8a8a8a", "#3f86c4"
NAZVY_G = {  # text, střed (km v lokálním TM), velikost písma
    "Podluží": ("Podluží", -35.0, -16.4, 11), "Hanácké Slovácko": ("Hanácké\nSlovácko", -43.5, 0.8, 11),
    "Kyjovsko": ("Kyjovsko", -21.0, 1.0, 11), "Strážnicko": ("Strážnicko", -7.9, -8.8, 10.5),
    "Uherskohradišťsko": ("Uherskohradišťsko", -0.6, 18.8, 11), "Uherskobrodsko": ("Uherskobrodsko", 16.9, 3.0, 11),
    "Horňácko": ("Horňácko", 6.7, -10.4, 10.5), "Moravské Kopanice": ("Moravské\nKopanice", 28.15, -0.1, 7.6),
    "Luhačovské Zálesí": ("Luhačovské\nZálesí", 21.6, 22.0, 10.5)}
MESTA_G = {  # popisek, strana značky (vodorovně, svisle), posun v bodech; nemá přecházet přes hranici ani řeku
    "Uherské Hradiště": ("Uh. Hradiště", 0, -1, 4.5, 0), "Hodonín": ("Hodonín", -1, 0, 0, 0),
    "Břeclav": ("Břeclav", -1, 0, 0, 0), "Kyjov": ("Kyjov", 1, 0, 0, 0), "Uherský Brod": ("Uh. Brod", 0, 1, 6.5, 2.4),
    "Veselí nad Moravou": ("Veselí\nn. Mor.", 1, -1, -1.8, 0), "Strážnice": ("Strážnice", 1, 0, 0, 0),
    "Hustopeče": ("Hustopeče", 0, -1, 0, 0), "Klobouky u Brna": ("Klobouky u Brna", 0, 1, 0, 0),
    "Luhačovice": ("Luhačovice", 0, 1, 0, 0), "Velká nad Veličkou": ("Velká n. Vel.", 0, 1, 0, 0),
    "Bzenec": ("Bzenec", 0, 1, 0, 0), "Lanžhot": ("Lanžhot", 0, 1, 0, 0), "Napajedla": ("Napajedla", -1, 0, 0, 0),
    "Bojkovice": ("Bojkovice", -1, 1, 0, 0)}
OKOLI_G = [("Haná", -18.0, 27.5), ("Valašsko", 34.0, 31.0), ("Slovensko", 2.0, -23.0), ("Rakousko", -57.0, -31.5)]


def zaobli(c, kroky=3):
    """Zaoblí lomenou čáru ořezáváním rohů (Chaikin); krajní body zůstávají na místě."""
    c = np.asarray(c)
    for _ in range(kroky if len(c) > 2 else 0):
        rohy = np.stack([0.75 * c[:-1] + 0.25 * c[1:], 0.25 * c[:-1] + 0.75 * c[1:]], axis=1).reshape(-1, 2)
        c = np.vstack([c[:1], rohy[1:-1], c[-1:]])
    return shapely.LineString(c)


def hladke_regiony(D, tolerance):
    """Zjednodušené a zaoblené plochy podregionů {podregion: plocha}. Upravují se společné úseky hranic mezi
    styčnými body, takže sousední plochy na sebe dál přesně navazují."""
    ku = D["ku"][D["ku"]["region"] != ""]
    reg = {r: shapely.coverage_union_all(g.geometry.values) for r, g in ku.groupby("region")}
    hrube = shapely.coverage_simplify(list(reg.values()), tolerance)        # podle plochy: úzké výběžky zmizí
    cary = shapely.line_merge(shapely.union_all([g.boundary for g in hrube]))
    useky = [zaobli(u.coords) for u in shapely.get_parts(cary)]
    plochy = shapely.get_parts(shapely.polygonize([shapely.union_all(useky)]))
    return {r: shapely.union_all([p for p in plochy if p.intersection(g).area > 0.5 * p.area]) for r, g in reg.items()}


def hladka_reka(D, nazev, hranice, tolerance, dosah):
    """Zjednodušený tok; kde teče nejvýš `dosah` metrů od hranice, vede se přesně po ní."""
    casti = []
    for u in shapely.get_parts(shapely.line_merge(D["reky"][D["reky"]["nazev"] == nazev].geometry.union_all())):
        c = []
        for x, y in u.simplify(tolerance).segmentize(250).coords:
            q = Point(x, y)
            d = hranice.distance(q)
            if d < dosah:
                q = hranice.interpolate(hranice.project(q))
            c.append((q.x, q.y))
        casti.append(zaobli(shapely.LineString(c).simplify(30).coords, 2))
    return shapely.union_all(casti)


def koncept_G(D):
    W, H = A5
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor("white")
    M = 500000
    b = D["obrys"].bounds
    ax = osy_mapy(fig, (0, 0, W, H), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), M)
    ax.set_facecolor("white")
    font = "Montserrat"
    reg = hladke_regiony(D, 1000)
    obrys = shapely.union_all(list(reg.values()))
    # státní hranice jen mimo Slovácko; jinde ji tvoří okraj barevných ploch
    hr = D["cz"].boundary.intersection(okno(ax)).simplify(300).difference(obrys.buffer(900))
    kresli([zaobli(u.coords) for u in shapely.get_parts(shapely.line_merge(hr)) if u.length > 3000], ax, color="#a8a8a8",
           lw=0.6, ls=(0, (5, 2, 1, 2)), zorder=1)
    for r in REGIONY:
        kresli(reg[r], ax, fc=BARVY_G[r], ec="white", lw=1.5, zorder=2, joinstyle="round")
    kresli(obrys.boundary, ax, color=TUS_G, lw=0.8, zorder=3, joinstyle="round")
    for n, lw, dosah in (("Morava", 1.3, 800), ("Dyje", 1.1, 800), ("Olšava", 0.6, 0)):
        reka = hladka_reka(D, n, obrys.boundary, 250, dosah)
        kresli(reka if dosah else reka.intersection(obrys), ax, color=VODA_G, lw=lw, zorder=4, capstyle="round",
               joinstyle="round")

    P = Popisovac(ax, pad=0.5)
    for r, (text, x, y, fs) in NAZVY_G.items():
        P.volny(x * 1000, y * 1000, text, fontsize=fs, family=font, weight="bold", color=TUS_G, linespacing=1.0, zorder=10,
                path_effects=HALO(BARVY_G[r], 2.4, 1))
    s = D["sidla"]
    s = s[(s["region"] != "") & s["nazev"].isin(MESTA_G)].drop_duplicates("nazev").set_index("nazev")
    for n, (text, dx, dy, px, py) in MESTA_G.items():
        x, y, r = s.loc[n, "geometry"].x, s.loc[n, "geometry"].y, s.loc[n, "region"]
        o = 1.9 if dx and dy else 2.6                       # odstup popisku od středu značky (body)
        ax.annotate(text, (x, y), xytext=(dx * o + px, dy * o + py), textcoords="offset points", fontsize=6.5,
                    family=font, weight="medium", color=TUS_G, linespacing=1.0, ha={1: "left", 0: "center", -1: "right"}[dx],
                    va={1: "bottom", 0: "center", -1: "top"}[dy], zorder=9, path_effects=HALO(BARVY_G[r], 1.6, 1))
        ax.plot(x, y, "o", ms=2.7, mfc="white", mec=TUS_G, mew=0.8, zorder=11)
    for text, x, y in OKOLI_G:
        P.volny(x * 1000, y * 1000, text, fontsize=8, family=font, weight="medium", color=SEDA_G, zorder=5)

    axv = osy_volne(fig)
    axv.text(9, H - 14, "Slovácko", ha="left", va="center", fontsize=30, family=font, weight="extra bold", color=TUS_G)
    axv.text(9.6, H - 23.5, "národopisné podregiony", ha="left", va="center", fontsize=9, family=font, weight="medium",
             color=TUS_G)
    xt = 112                                                # blok měřítka a tiráže vpravo dole (mm)
    y = 5 + blok(axv, xt, 5, ZDROJE_BEZ_RELIEFU + " · " + LICENCE_MAPY, W - xt - 6, 5.0, family=font, color="#444", lh=1.2)
    axv.text(xt, y + 1.2, f"Mapa G – „jednoduchá“ · verze {VERZE}", ha="left", va="bottom", fontsize=5.2,
             family=font, weight="semibold", color="#333")
    meritko_graficke(axv, xt, y + 5.6, M, km=(0, 10, 20), font=font, fs=6, barva=TUS_G, vyska=1.2, popis_meritka=False)
    uloz(fig, "koncept_G_jednoducha", dpi=400)


# =====================================================================================
# H – „Nástěnná“: barvy krojových nití, plochy prošité předním stehem, tmavý titulní pás, legenda jako
#     barevné karty v rohu mapy.
# =====================================================================================
BARVY_H = {"Podluží": "#a3243b", "Hanácké Slovácko": "#2e7d74", "Kyjovsko": "#dc9a2e", "Strážnicko": "#ecd496",
           "Uherskohradišťsko": "#e3a58a", "Uherskobrodsko": "#a95a2c", "Horňácko": "#33508e",
           "Moravské Kopanice": "#7a4a8c", "Luhačovské Zálesí": "#7b8a33"}
# legenda: nahoře podregiony Dolňácka, dole ostatní; v řadě od západu k východu
LEGENDA_H = [["Kyjovsko", "Strážnicko", "Uherskohradišťsko", "Uherskobrodsko"],
             ["Hanácké Slovácko", "Podluží", "Horňácko", "Luhačovské Zálesí", "Moravské Kopanice"]]
NAZVY_KARET = {"Hanácké Slovácko": "Hanácké\nSlovácko", "Luhačovské Zálesí": "Luhačovské\nZálesí",
               "Moravské Kopanice": "Moravské\nKopanice", "Uherskohradišťsko": "Uhersko-\nhradišťsko",
               "Uherskobrodsko": "Uhersko-\nbrodsko"}
PLATNO = "#f4eee2"     # lněné plátno
NIT = "#3a2c22"        # tmavá nit (písmo, linky)
TUS_H, SEDA_H = "#1f1712", "#6b5d50"     # popisky sídel v Česku a v okolí


def koncept_H(D):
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
        kresli(tvary[r], ax, fc=BARVY_H[r], ec=PLATNO, lw=1.3, zorder=3, joinstyle="round")
    # přechodná pásma a tradice přenesená po roce 1945: zesvětlená plocha se šrafou v barvě regionu
    for r, gp in D["prechod_reg"].items():
        g = gp.buffer(200).intersection(tvary[r].buffer(-300))
        kresli(g, ax, fc=zesvetli(BARVY_H[r], 0.72), ec="none", zorder=3.1)
        kresli(g, ax, fc="none", ec=BARVY_H[r], hatch="//////", lw=0, zorder=3.2)
    # přední steh podél hranice podregionu (nit tmavšího, u tmavých ploch světlejšího odstínu)
    for r in REGIONY:
        st = tvary[r].buffer(-700)
        if st.is_empty:
            continue
        c = BARVY_H[r]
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
    tx, tw, th = okr + 2.5, 102, 41
    P.zaber_mm(axv, lx, ly, Lw, Lh)                                 # legenda
    P.zaber_mm(axv, tx, okr + 2.5, tw, th)                          # měřítko a tiráž
    font, fnad = "Nimbus Sans Narrow", "URW Gothic"
    s = sidla_vyber(D, ax)
    for r in REGIONY:
        c = BARVY_H[r]
        nazev_regionu(P, ax, tvary[r], DVA_RADKY.get(r, r.upper()), M, font=fnad,
                      barva="white" if jas(c) < 0.6 else NIT, max_fs=11.5, min_fs=5.0, weight="demibold",
                      zorder=10, sirka_znaku=0.72, alpha=0.92, sidla=s)

    def styl(r):
        cz = r["stat"] == "CZ"
        if r["rad"] == 1 and r["region"] == "":
            return None                                      # dědiny v okolí až nakonec, kam se vejdou
        ms, fs, wt = {3: (3.4, 8.4, "bold"), 2: (2.6, 6.6, "bold"), 1: (1.6, 5.4, "normal")}[r["rad"]]
        return dict(ms=ms, uprava=str.upper if r["rad"] == 3 else str, fontsize=fs if cz else fs * 0.9, weight=wt,
                    color=TUS_H if cz else SEDA_H, path_effects=HALO(PLATNO, 1.4, 0.9))

    def znacka(bod, ms, mesto, barva):
        ax.plot(*bod, "s" if mesto == 3 else "o", ms=ms, mfc=PLATNO, mec=barva, mew=0.5 if mesto > 1 else 0.35, zorder=8)

    sidla = polozky_sidel(D, s, styl, family=font, zorder=9)
    okrsky = polozky_okrsku(D, lambda r: "white" if jas(BARVY_H[r]) < 0.6 else NIT, family=font, fontsize=5.8,
                            weight="bold", zorder=9)
    texty = P.rozmisti(sidla + okrsky)
    hlas_nepopsana(sidla, texty)
    for q, t in zip(sidla, texty):
        if t is not None or q["stala"]:
            znacka(q["bod"], q["znacka"], q["r"]["rad"], TUS_H if q["r"]["stat"] == "CZ" else SEDA_H)
    for _, r in s[(s["rad"] == 1) & (s["region"] == "")].iterrows():
        bod, barva = (r.geometry.x, r.geometry.y), SEDA_H
        if P.u_bodu(*bod, zkrat(r["nazev"]), odstup=1.4, fontsize=5.0, family=font, color=barva, zorder=9,
                    path_effects=HALO(PLATNO, 1.0, 0.8)) is not None:
            znacka(bod, 1.3, 1, barva)
            P.zaber_bod(*bod, 0.65)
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
    axv.text(W - okr - 8, yb + ban / 2, f"verze\n{VERZE}", ha="right", va="center", fontsize=8,
             family=fnad, color="#cbb89a", zorder=8, linespacing=1.25)

    # --- legenda: karty v barvě podregionu
    axv.add_patch(FancyBboxPatch((lx, ly), Lw, Lh, boxstyle="round,pad=0,rounding_size=2", fc=PLATNO,
                                 ec="#5b4636", lw=0.6, alpha=0.96, zorder=7))
    axv.text(lx + 4, ly + Lh - 4.6, "NÁRODOPISNÉ PODREGIONY", ha="left", va="center", fontsize=8, family=fnad,
             weight="demibold", color=NIT, zorder=8)

    def karta(x, y, r):
        c = BARVY_H[r]
        axv.add_patch(FancyBboxPatch((x, y), kw_, kh, boxstyle="round,pad=0,rounding_size=1.2", fc=c, ec="none",
                                     zorder=8))
        tc = "white" if jas(c) < 0.6 else NIT
        pr = PRECHODNE_REGIONY.get(r)
        axv.text(x + 3.2, y + kh / 2 + (1.6 if pr else 0), NAZVY_KARET.get(r, r), ha="left", va="center",
                 fontsize=7, family=fnad, weight="demibold", color=tc, zorder=9, linespacing=1.05)
        if pr:
            axv.text(x + 3.2, y + 2.6, pr[0], ha="left", va="center", fontsize=5.8, family=font,
                     style="italic", color=tc, zorder=9)

    y1 = ly + Lh - 10 - 3.5 - kh
    x1 = lx + 4
    for i, r in enumerate(LEGENDA_H[0]):
        karta(x1 + i * (kw_ + mez), y1, r)
    # Dolňácko: linka nad jeho čtyřmi kartami
    xd0, xd1 = x1, x1 + 4 * kw_ + 3 * mez
    axv.plot([xd0, xd0, xd1, xd1], [y1 + kh + 1.2, y1 + kh + 2.4, y1 + kh + 2.4, y1 + kh + 1.2], color=NIT, lw=0.55,
             zorder=8)
    axv.text((xd0 + xd1) / 2, y1 + kh + 2.4, " D O L Ň Á C K O ", ha="center", va="center", fontsize=6,
             family=fnad, color=NIT, zorder=9, bbox=dict(fc=PLATNO, ec="none", pad=0.4))
    y2 = y1 - mez - kh
    for i, r in enumerate(LEGENDA_H[1]):
        karta(x1 + i * (kw_ + mez), y2, r)
    yk = y2 - 5.2
    axv.add_patch(Rectangle((x1, yk - 1.8), 9, 3.6, fc=zesvetli("#a95a2c", 0.72), ec="none", zorder=8))
    axv.add_patch(Rectangle((x1, yk - 1.8), 9, 3.6, fc="none", ec="#a95a2c", hatch="//////", lw=0, zorder=8.1))
    axv.text(x1 + 11, yk, "přechodné pásmo nebo tradice přenesená po roce 1945", ha="left", va="center",
             fontsize=5.8, family=font, color=NIT, zorder=9)
    axv.plot([x1 + 92, x1 + 101], [yk, yk], color=ztmav("#dc9a2e", 0.55), lw=0.8, ls=(0, (3.4, 2.2)), zorder=9)
    axv.text(x1 + 103, yk, "steh podél hranice podregionu", ha="left", va="center", fontsize=5.8, family=font,
             color=NIT, zorder=9)
    axv.text(x1 + 148, yk, "kurzívou krojové okrsky", ha="left", va="center", fontsize=5.8, family=font,
             style="italic", color=NIT, zorder=9)

    # --- měřítko a tiráž vlevo dole
    y = okr + 2.5 + 1.6
    sw = tw - 4
    y += blok(axv, tx + 2, y, ZDROJE, sw, 5.0, family=font, color="#3f3329", lh=1.2, zorder=8) + 1.0
    y += blok(axv, tx + 2, y, POZN, sw, 5.2, family=font, color=NIT, lh=1.2, zorder=8) + 3.0
    meritko_graficke(axv, tx + 4, y + 2.2, M, km=(0, 5, 10, 15), font=font, fs=5.8, barva=NIT, svetla=PLATNO)
    axv.text(tx + tw - 2, y + 3.0, "MAPA H – „nástěnná“", ha="right", va="center", fontsize=6.4, family=font,
             weight="bold", color=NIT, zorder=8)
    y += 8.6
    axv.add_patch(FancyBboxPatch((tx, okr + 2.5), tw, y - okr - 2.5, boxstyle="round,pad=0,rounding_size=2",
                                 fc=PLATNO, ec="#5b4636", lw=0.6, alpha=0.94, zorder=7))
    # rám stránky: dvojitá linka
    for d, lw in ((okr - 3.2, 1.2), (okr - 1.8, 0.4)):
        axv.add_patch(Rectangle((d, d), W - 2 * d, H - 2 * d, fc="none", ec=NIT, lw=lw, zorder=9))
    uloz(fig, "koncept_H_nastenna")


# =====================================================================================
# I – „Moderní plakát“: na výšku, ploché syté barvy, velká typografie, karty regionů
# =====================================================================================
BARVY_I = {"Podluží": "#cf1f2e", "Hanácké Slovácko": "#2c8c57", "Kyjovsko": "#f3b61a", "Strážnicko": "#1f4fa3",
           "Uherskohradišťsko": "#ee7a22", "Uherskobrodsko": "#8b1c3f", "Horňácko": "#232323",
           "Moravské Kopanice": "#28a3a3", "Luhačovské Zálesí": "#e7769c"}
KARTY = {  # střediska; typické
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


def koncept_I(D):
    W, H = 297, 420
    fig = plt.figure(figsize=(mm(W), mm(H)))
    krem = "#f6f0e4"
    fig.patch.set_facecolor(krem)
    F = "Montserrat"
    axv = osy_volne(fig, zorder=1)
    axv.text(16, H - 36, "SLOVÁCKO", fontsize=71, family=F, weight="black", color="#1c1c1c", va="center")
    axv.add_patch(Rectangle((17, H - 56), 60, 1.6, fc=BARVY_I["Podluží"], ec="none"))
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
        kresli(g, ax, fc=BARVY_I[r], ec=krem, lw=2.4, zorder=3, joinstyle="round")
    for r, gp in D["prechod_reg"].items():
        kresli(vyhlad2(gp.buffer(350), 600).intersection(tvary[r].buffer(-380)), ax, fc="none", ec=krem,
               hatch="\\\\\\\\", lw=0, zorder=3.2)
    for n, lw in (("Morava", 1.5), ("Dyje", 1.2), ("Olšava", 0.8)):
        kresli(D["reky"][D["reky"]["nazev"] == n].simplify(120).intersection(D["obrys"]), ax, color=krem, lw=lw, alpha=0.75,
               zorder=3.5, capstyle="round")
    P = Popisovac(ax, pad=0.6)
    s = sidla_vyber(D, ax, jen_cz=True)
    s = s[s["nazev"].isin(HLAVNI_MESTA)].drop_duplicates("nazev")
    for r in REGIONY:
        svetly = jas(BARVY_I[r]) < 0.62
        nazev_regionu(P, ax, tvary[r], DVA_RADKY.get(r, r.upper()), M, font=F, barva="white" if svetly else "#1c1c1c",
                      max_fs=13.5, min_fs=5.0, weight="extra bold", zorder=11, sirka_znaku=0.74, sidla=s)
    popisy_nutnych_okrsku(P, D, F, lambda r: "white" if jas(BARVY_I[r]) < 0.62 else "#1c1c1c", 5.6, posun=(-500, 300),
                          weight="semibold", zorder=10)

    def styl(r):
        c = BARVY_I.get(r["region"], krem)                   # obrys v barvě plochy oddělí popisek od šrafy a řek
        return dict(ms=2.6, color="#666" if r["region"] == "" else "white" if jas(c) < 0.62 else "#1c1c1c",
                    path_effects=HALO(c, 1.8, 1))

    sidla = polozky_sidel(D, s, styl, cena_presahu=15, family=F, fontsize=6, weight="semibold", zorder=10)
    texty = P.rozmisti(sidla)
    hlas_nepopsana(sidla, texty)
    for q, t in zip(sidla, texty):
        if t is not None:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc=krem if q["stala"] else "#888", mec=q["kw"]["color"], mew=0.7, zorder=9)
    okoli_popisky(P, ax, F, barva="#b3ab9b", fs=8, weight="bold", zorder=4, jen_kdyz_volno=True, **VALASSKO_HLEDAT(D))
    # karty regionů 3 × 3
    kw_, kh, x0, y0 = 86, 36, 16, 26
    for i, r in enumerate(LEGENDA):
        cx, cy = x0 + (i % 3) * (kw_ + 3.5), y0 + (2 - i // 3) * (kh + 3.5)
        b = BARVY_I[r]
        axv.add_patch(FancyBboxPatch((cx, cy), kw_, kh, boxstyle="round,pad=0,rounding_size=2.2", fc="white", ec="none", zorder=5))
        axv.add_patch(FancyBboxPatch((cx, cy), 27, kh, boxstyle="round,pad=0,rounding_size=2.2", fc=b, ec="none", zorder=5.5))
        axv.add_patch(Rectangle((cx + 20, cy), 7, kh, fc=b, ec="none", zorder=5.5))
        axv.text(cx + 31, cy + kh - 8.5, r, fontsize=10, family=F, weight="bold", color="#1c1c1c", va="center", zorder=7)
        axv.text(cx + 31, cy + kh - 16.5, KARTY[r][0], fontsize=6, family=F, weight="medium", color="#333", va="center", zorder=7)
        axv.text(cx + 31, cy + kh - 23, KARTY[r][1], fontsize=6, family=F, style="italic", color="#444", va="center", zorder=7)
        if r in PRECHODNE_REGIONY:
            axv.text(cx + 31, cy + kh - 28.6, PRECHODNE_REGIONY[r][1], fontsize=5, family=F, weight="semibold",
                     color=ztmav(b, 0.7), va="center", zorder=7)
    meritko_graficke(axv, 17, 152.5, M, km=(0, 10, 20, 30), font=F, fs=5.6, barva="#333", svetla=krem, popis_meritka=False)
    y = 5.5 + blok(axv, 16, 5.5, ZDROJE, W - 32, 5.0, family=F, color="#444", lh=1.2) + 0.8
    axv.text(16, y, POZN, fontsize=5.0, family=F, color="#333")
    axv.text(W - 16, y, "MAPA I – „moderní plakát“", ha="right", fontsize=6, family=F, weight="bold", color="#1c1c1c")
    uloz(fig, "koncept_I_moderni_plakat")


# =====================================================================================
# J – „Stará mapa“: pergamen, kopečky, akvarelové lemování hranic, kartuš
# =====================================================================================
BARVY_J = {"Podluží": "#c4513f", "Hanácké Slovácko": "#5f9a86", "Kyjovsko": "#9aad52", "Strážnicko": "#5c82b3",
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


def koncept_J(D):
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
        kresli(g, ax, fc=BARVY_J[r], ec="none", alpha=0.16, zorder=2)
        for k, a in ((1, 0.62), (2, 0.40), (3, 0.24), (4, 0.12)):
            pas = g.buffer(-(k - 1) * 330).difference(g.buffer(-k * 330))
            kresli(pas, ax, fc=BARVY_J[r], ec="none", alpha=a, zorder=2.1)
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
        kresli(vyhlad(reg.loc[r, "geometry"], 180).boundary, ax, color=ztmav(BARVY_J[r], 0.55), lw=0.5,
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
    s = sidla_vyber(D, ax)
    for r in REGIONY:
        t = DVA_RADKY.get(r, r.upper())
        nazev_regionu(P, ax, reg.loc[r, "geometry"], t, M, font="P052", barva=ztmav(BARVY_J[r], 0.42), max_fs=16,
                      min_fs=5.0, weight="bold", style="italic", zorder=7, sirka_znaku=0.72, alpha=0.8, zabrat=False, sidla=s,
                      path_effects=HALO("#f4ead0", 1.6, 0.5))

    def styl(r):
        uvnitr = r["region"] != ""
        if r["rad"] == 1 and not uvnitr:
            return None
        ms, fs, kw = {3: (3.6, 8.2, dict(weight="bold", uprava=str.upper)), 2: (2.8, 6.6, dict(weight="bold")),
                      1: (1.6, 5.8, dict(style="italic"))}[r["rad"]]
        return dict(ms=ms, fontsize=fs, color="#2e2115" if uvnitr else "#6d5a45", **kw)

    sidla = polozky_sidel(D, s, styl, family="P052", zorder=10, path_effects=HALO("#f4ead0", 1.2, 0.8))
    okrsky = polozky_okrsku(D, lambda r: ztmav(BARVY_J[r], 0.36), family="P052", fontsize=6.2, zorder=8,
                            path_effects=HALO("#f4ead0", 1.3, 0.7))
    vrcholy = polozky_vrcholu(vyber_vrcholy(D, D["obrys"].buffer(4000), n=9), vyska=False, family="Z003", fontsize=6.0,
                              color=SEPIE, zorder=10, path_effects=HALO("#f4ead0", 0.9, 0.7))
    texty = P.rozmisti(sidla + okrsky + vrcholy)
    hlas_nepopsana(sidla, texty)
    for q, t in zip(sidla, texty):
        if t is None and not q["stala"]:
            continue
        if q["r"]["rad"] >= 2:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc="#f4ead0", mec=SEPIE, mew=0.5, zorder=9)
            ax.plot(*q["bod"], "o", ms=q["znacka"] * 0.38, mfc="#9b2c22", mec="none", zorder=9.1)
        else:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc="none", mec=SEPIE, mew=0.4, zorder=9)
    for n, f in (("Morava", 0.36), ("Morava", 0.80), ("Dyje", 0.7), ("Olšava", 0.55), ("Kyjovka", 0.5), ("Velička", 0.45),
                 ("Svratka", 0.6)):
        popis_reky(P, ax, D, n, f, fontsize=6.5, family="Z003", color="#3d5869", zorder=10,
                   path_effects=HALO("#f4ead0", 1.0, 0.7))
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
            axt.text(xm, H - okr + 2.6, f"{d}°{m_:02d}′", ha="center", va="bottom", fontsize=5.6, family="P052", color=SEPIE)
    for lat in np.arange(48.5, 49.51, 1 / 6):
        _, ys = LL2TM.transform(17.45, lat)
        ym = okr + (ys - ax.get_ylim()[0]) / M * 1000
        if okr + 6 < ym < H - okr - 6:
            d, m_ = int(lat + 1e-6), int(round((lat - int(lat + 1e-6)) * 60))
            axt.text(okr - 2.6, ym, f"{d}°{m_:02d}′", ha="right", va="center", fontsize=5.6, family="P052", color=SEPIE,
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
    axt.text(kx + 22, ky + 20.5, "přechodné pásmo nebo tradice přenesená po roce 1945", va="center", fontsize=5.6,
             family="P052", style="italic", color=SEPIE)
    for i, (r, pr) in enumerate(PRECHODNE_REGIONY.items()):
        axt.add_patch(Rectangle((kx + 14, ky + 15.0 - i * 4), 6, 3.0, fc=BARVY_J[r], ec=ztmav(BARVY_J[r], 0.55), lw=0.3, alpha=0.6))
        axt.text(kx + 22, ky + 16.5 - i * 4, f"{r}: {pr[1]}", va="center", fontsize=5.6, family="P052", style="italic",
                 color=SEPIE)
    meritko_graficke(axt, kx + 16, ky + 9, M, km=(0, 5, 10, 20), font="P052", fs=5.8, barva=SEPIE, svetla="#f6edd6",
                     popis_meritka=False)
    axt.text(kx + kw_ / 2, ky + 4.2, f"měřítko 1 : {M:,} · mapa J – „stará mapa“ · verze {VERZE}".replace(",", " "),
             ha="center", va="center", fontsize=5.4, family="P052", style="italic", color=SEPIE)
    ruzice(axt, okr + 21, okr + 20, 13, barva=SEPIE, svetla="#f6edd6")
    blok(axt, W / 2, 5.2, ZDROJE, W - 2 * okr, 5.2, ha="center", family="P052", color=SEPIE, lh=1.2)
    uloz(fig, "koncept_J_stara_mapa")


# =====================================================================================
# K – „Ze jmen“: typografická mapa. Každý katastr nese jméno své dědiny nebo města, velikost písma určuje počet
#     obyvatel katastru (sčítání 2021), barvu podregion. Jméno stojí ve svém katastru; kde se tam nevejde,
#     přesahuje do volného místa kolem v témž podregionu. Hranice se nekreslí: podregiony vzniknou z barvy písma.
# =====================================================================================
BARVY_K = {"Podluží": "#c0392b", "Hanácké Slovácko": "#1e8573", "Kyjovsko": "#b9860b", "Strážnicko": "#2f62b5",
           "Uherskohradišťsko": "#5f8f1f", "Uherskobrodsko": "#d0651a", "Horňácko": "#6d4aa3",
           "Moravské Kopanice": "#7a5236", "Luhačovské Zálesí": "#c2447e"}
PAPIR_K = "#fbfaf5"
PISMO_K = "Nimbus Sans Narrow"
# názvy podregionů stojí vně mapy: (x, y v mm stránky A3, zarovnání); vodicí linka vede k nejbližšímu místu plochy
POPISKY_K = {"Podluží": (40, 60, "left"), "Hanácké Slovácko": (42, 236, "left"), "Kyjovsko": (160, 236, "left"),
             "Strážnicko": (222, 96, "left"), "Uherskohradišťsko": (182, 273, "left"),
             "Uherskobrodsko": (311, 118, "left"), "Horňácko": (262, 92, "left"),
             "Moravské Kopanice": (352, 146, "left"), "Luhačovské Zálesí": (340, 281, "left")}
VODA_K, VODA_PISMO_K = "#a9cbe8", "#4f8fc6"
# velikost jména podle počtu obyvatel katastru: mocninná stupnice daná dvěma body (obyvatel, pt), nejméně `min` pt
VELIKOST_K = dict(body=((200, 5.0), (20000, 24.0)), min=5.0)
VELIKOSTI_LEGENDA_K = (200, 1000, 5000, 20000)
# jak daleko za hranici svého katastru (m) smí jméno přesáhnout; zkouší se postupně
DOSAHY_K = (0, 500, 1000, 1800, 3000, 4500)
# cena umístění: sklon (|úhel| / 90) ** 1,2, každý další řádek a přesah (za každou výšku písma, o kterou jméno
# smí přesáhnout katastr); vyhraje nejlevnější umístění, při kterém se jméno vejde
CENA_RADKU_K, CENA_PRESAHU_K = 0.45, 0.25
MEZERA_K = 0.2           # volný pruh kolem jména v násobcích velikosti písma
OKRAJ_PODREGIONU_K = 150  # jméno nesahá blíž než tolik metrů k hranici podregionu
# řeky psané jménem: (název, od, do, odsun) – v jakém podílu délky toku se hledá místo pro jméno a jak daleko
# od linky stojí účaří (v násobcích velikosti písma; záporně = pod linkou, tedy na vnější straně hraniční Moravy)
REKY_K = (("Morava", 0.05, 0.50, -0.95), ("Morava", 0.55, 0.98, 0.3), ("Dyje", 0.0, 1.0, 0.3), ("Olšava", 0.0, 1.0, 0.3),
          ("Kyjovka", 0.0, 1.0, 0.3), ("Velička", 0.0, 1.0, 0.3), ("Trkmanka", 0.0, 1.0, 0.3), ("Svratka", 0.0, 1.0, 0.3),
          ("Vlára", 0.0, 1.0, 0.3))


def jmena_K(D):
    """Katastry Slovácka se jménem, které se do nich píše: jméno sídla (OSM), které v katastru leží, jinak název
    katastru bez přívlastku („u Kyjova“). Katastry bez vlastního sídla, které jsou jen další částí téže obce
    (Předměstí, II), se spojí s jejím hlavním katastrem a přičtou se mu jejich obyvatelé."""
    import re
    ku = D["ku"]
    sl = ku[ku["region"] != ""][["KOD", "NAZEV", "OBEC", "region", "prechod", "obyv", "geometry"]].copy()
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
            sl.at[hl[0], "obyv"] += r["obyv"]
            sl = sl.drop(i)
    return sl.reset_index(drop=True)


_METRIKY_K = {}


def _radek_K(text, fp):
    """Rozsah kresby řádku písma velikosti 1: (x0, x1, y0, y1) od počátku účaří."""
    from matplotlib.textpath import TextPath
    klic = (text, hash(fp))
    if klic not in _METRIKY_K:
        v = TextPath((0, 0), text, size=1, prop=fp).vertices
        _METRIKY_K[klic] = (v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max())
    return _METRIKY_K[klic]


def _rozdeleni_K(jmeno, nejvic=3):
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


def _vepis_K(g, obd, stredy, kroky=12):
    """Největší velikost písma, při které se obdélníky řádků `obd` (násobky velikosti, od středu bloku) vejdou
    do plochy g, a ze `stredy` (pole x, pole y) ten, kde je největší. Vrací (velikost, x, y)."""
    b = g.bounds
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


def velikost_K(obyv):
    """Velikost písma jména (pt) pro katastr s `obyv` obyvateli."""
    (p0, v0), (p1, v1) = VELIKOST_K["body"]
    return max(VELIKOST_K["min"], v0 * (max(obyv, 1) / p0) ** (math.log(v1 / v0) / math.log(p1 / p0)))


def umisti_jmeno_K(geom, jmeno, fp, vel, volno, roztec=0.94, okraj=50):
    """Umístí jméno o velikosti `vel` (m) do katastru `geom`. Jméno smí jen do plochy `volno` (volná část
    podregionu) a nejvýš o přesah z DOSAHY_K za hranici katastru; střed jména zůstává v katastru nebo nejvýš
    o polovinu přesahu za ním. Ze sklonů, rozdělení na řádky a přesahů, při kterých se jméno vejde, vezme to
    nejlevnější (CENA_RADKU_K, CENA_PRESAHU_K: velké jméno raději trochu přesáhne, než by se stočilo, malé zůstane
    ve svém katastru) a postaví ho tam, kde má kolem sebe nejvíc místa. Kde se nevejde vůbec, zmenší se.
    Vrací (velikost v metrech, úhel, [(text, x, y počátku účaří)], [obdélníky řádků], přesah v metrech
    nebo None u zmenšeného jména)."""
    from shapely import affinity
    jadro = max(geom.geoms, key=lambda q: q.area) if geom.geom_type == "MultiPolygon" else geom
    o = jadro.centroid
    c = list(jadro.minimum_rotated_rectangle.exterior.coords)
    e = max(((c[i], c[i + 1]) for i in range(4)), key=lambda p: math.dist(p[0], p[1]))
    th = (math.degrees(math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0])) + 90) % 180 - 90
    uhly = sorted({0.0, float(round(th)) if abs(th) <= 68 else 90.0} | {float(a) for a in range(-75, 91, 15)},
                  key=abs)                                  # svislá jména se čtou vždy zdola nahoru
    varianty = []
    for radky in _rozdeleni_K(jmeno):
        m = [_radek_K(t, fp) for t in radky]
        horni, dolni = m[0][3], -(len(radky) - 1) * roztec + m[-1][2]
        yc = (horni + dolni) / 2
        obd = [(-(x1 - x0) / 2, (x1 - x0) / 2, -i * roztec + y0 - yc, -i * roztec + y1 - yc)
               for i, (x0, x1, y0, y1) in enumerate(m)]
        varianty.append((radky, m, obd, yc))

    def stredy(plocha, dosah, n=15):
        """Kandidáti na střed jména: pravidelná síť v katastru (rozšířeném o polovinu přesahu) a ve volné ploše."""
        kde = (jadro.buffer(-okraj) if dosah == 0 else jadro.buffer(dosah / 2)).intersection(plocha)
        if kde.is_empty:
            return None
        bb = kde.bounds
        X, Y = np.meshgrid(np.linspace(bb[0], bb[2], n + 2)[1:-1], np.linspace(bb[1], bb[3], n + 2)[1:-1])
        X, Y = X.ravel(), Y.ravel()
        v = shapely.contains_xy(kde, X, Y)
        p = kde.representative_point()
        return np.append(X[v], p.x), np.append(Y[v], p.y)

    nej = nejvetsi = None                                   # nejlevnější umístění; záloha, když se nevejde nikam
    for dosah in DOSAHY_K:
        cena_presahu = CENA_PRESAHU_K * dosah / vel
        if nej is not None and cena_presahu >= nej[0]:
            break
        plocha = volno.intersection(jadro.buffer(-okraj) if dosah == 0 else jadro.buffer(dosah))
        if plocha.is_empty or (st := stredy(plocha, dosah)) is None:
            continue
        for uhel in uhly:
            g = affinity.rotate(plocha, -uhel, origin=o)
            shapely.prepare(g)
            r = np.radians(-uhel)
            cx = o.x + (st[0] - o.x) * np.cos(r) - (st[1] - o.y) * np.sin(r)
            cy = o.y + (st[0] - o.x) * np.sin(r) + (st[1] - o.y) * np.cos(r)
            for radky, m, obd, yc in varianty:
                cena = (abs(uhel) / 90) ** 1.2 + CENA_RADKU_K * (len(radky) - 1) + cena_presahu
                if nej is not None and cena >= nej[0]:
                    continue
                ok = np.ones(len(cx), bool)
                for x0, x1, y0, y1 in obd:
                    ok &= shapely.contains(g, shapely.box(cx + vel * x0, cy + vel * y0, cx + vel * x1, cy + vel * y1))
                if ok.any():
                    nej = (cena, uhel, radky, m, obd, yc, g, (cx[ok], cy[ok]), dosah)
                elif nej is None and dosah == DOSAHY_K[-1]:
                    s, sx, sy = _vepis_K(g, obd, (cx, cy))
                    if nejvetsi is None or s > nejvetsi[0]:
                        nejvetsi = (s, uhel, radky, m, obd, yc, (sx, sy))
    if nej is None:
        if nejvetsi is None or nejvetsi[0] <= 0:
            return None
        s, uhel, radky, m, obd, yc, (cx, cy) = nejvetsi
        vel, dosah = s, None
    else:
        _, uhel, radky, m, obd, yc, g, st, dosah = nej
        # střed tam, kde má jméno kolem sebe nejvíc místa; pak zpřesnit jemnější sítí kolem něj
        s, cx, cy = _vepis_K(g, obd, st)
        d = vel / 2
        X, Y = np.meshgrid(cx + np.linspace(-d, d, 9), cy + np.linspace(-d, d, 9))
        s2, cx2, cy2 = _vepis_K(g, obd, (X.ravel(), Y.ravel()))
        if s2 > s:
            cx, cy = cx2, cy2
    out = []
    for i, (t, (x0, x1, y0, y1)) in enumerate(zip(radky, m)):
        p = affinity.rotate(Point(cx - vel * (x0 + x1) / 2, cy + vel * (-i * roztec - yc)), uhel, origin=o)
        out.append((t, p.x, p.y))
    plochy = [affinity.rotate(box(cx + vel * a0, cy + vel * b0, cx + vel * a1, cy + vel * b1), uhel, origin=o)
              for a0, a1, b0, b1 in obd]
    return vel, uhel, out, plochy, dosah


def text_po_care_K(ax, cara, text, vel_pt, meritko, fp, rozsah=(0.0, 1.0), obsazeno=None, odsun=0.3, proklad=0.25, **kw):
    """Napíše text podél čáry znak po znaku, zleva doprava. Střed textu hledá v podílu délky `rozsah` tak, aby text
    co nejméně zakryl plochu `obsazeno`; když by z ní zakryl víc než 3 %, nenapíše nic. Místa, kde se čára mezi
    sousedními znaky stočí o víc než 35°, vynechá (znaky by se v ohybu překryly). `odsun` zvedá účaří nad čáru
    (záporný ji spouští pod ni) a `proklad` rozšiřuje mezery mezi znaky (v násobcích velikosti písma)."""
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

    def smery(d0):
        """Počátek a úhel účaří každého znaku, když text začíná ve vzdálenosti d0 od začátku čáry."""
        out = []
        for i in range(len(text)):
            p1 = cara.interpolate(d0 + (zac[i] + i * proklad) * k)
            p2 = cara.interpolate(d0 + (konce[i] + i * proklad) * k)
            out.append((p1, math.atan2(p2.y - p1.y, p2.x - p1.x)))
        return out

    nej = None
    for kde in np.linspace(rozsah[0], rozsah[1], 60):
        d0 = kde * cara.length - delka / 2
        if d0 < 0 or d0 + delka > cara.length:
            continue
        uhly = [u for _, u in smery(d0)]
        stoceni = [abs((b - a + math.pi) % (2 * math.pi) - math.pi) for a, b in zip(uhly, uhly[1:])]
        if max(stoceni, default=0) > math.radians(35):
            continue
        zakryto = 0.0
        if obsazeno is not None:
            pas = substring(cara, d0, d0 + delka).buffer(math.copysign(1.15 * k, odsun), single_sided=True)
            zakryto = pas.intersection(obsazeno).area / max(pas.area, 1.0)
        cena = (round(zakryto, 2), abs(kde - sum(rozsah) / 2))
        if nej is None or cena < nej[0]:
            nej = (cena, d0)
    if nej is None or nej[0][0] > 0.03:
        return False
    for z, (p1, uh) in zip(text, smery(nej[1])):
        ax.text(p1.x - odsun * k * math.sin(uh), p1.y + odsun * k * math.cos(uh), z, fontsize=vel_pt, fontproperties=fp,
                rotation=math.degrees(uh), rotation_mode="anchor", ha="left", va="baseline", clip_on=True, **kw)
    return True


def koncept_K(D):
    from matplotlib.font_manager import FontProperties
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(PAPIR_K)
    okr, pata = 8, 11                    # okraj stránky, tiráž pod mapou (mm)
    M = 262000
    b = D["obrys"].bounds
    ax = osy_mapy(fig, (okr, okr + pata, W - 2 * okr, H - 2 * okr - pata),
                  ((b[0] + b[2]) / 2 + 1500, (b[1] + b[3]) / 2 - 600), M)
    ax.set_facecolor(PAPIR_K)
    ok = okno(ax)
    font, fnad = PISMO_K, "URW Gothic"
    tmava = "#2b2722"
    reg = D["regiony"].set_index("region")
    # podklad: velmi světlý tón podregionu, státní hranice tečkovaně; žádné hranice katastrů
    for r in REGIONY:
        kresli(reg.loc[r, "geometry"], ax, fc=zesvetli(BARVY_K[r], 0.90), ec=PAPIR_K, lw=1.1, zorder=2,
               joinstyle="round")
    kresli(D["cz"].boundary.intersection(ok.buffer(-10)), ax, color="#b5ada0", lw=0.7, ls=(0, (0.6, 2.6)), zorder=1.5,
           capstyle="round")
    # řeky: světlá linka; jméno se píše podél ní až po jménech katastrů, do místa, kde je nezakryje
    for t, lw in ((3, 0.5), (4, 0.7), (5, 1.0)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color=VODA_K, lw=lw, zorder=2.4, capstyle="round")

    # --- jména katastrů
    K = jmena_K(D)
    sousede = gpd.sjoin(K[["geometry"]], K[["geometry"]], predicate="intersects")
    ton = {}
    for i in K.geometry.area.sort_values(ascending=False).index:          # tři tóny, sousedé se střídají
        obsazene = [ton[j] for j in sousede.loc[[i], "index_right"] if j in ton]
        ton[i] = min(range(3), key=lambda t: (obsazene.count(t), t))
    TONY = (lambda c: ztmav(c, 0.80), lambda c: c, lambda c: zesvetli(ztmav(c, 0.95), 0.22))
    # jména od nejlidnatějšího katastru (a před nimi `prednost`); každé zabere své místo ve volné ploše podregionu
    pt = M / 1000 * 0.3528                                  # metrů na bod písma
    pismo_K = lambda r: FontProperties(family=font, weight="bold", style="italic" if r["prechod"] != "" else "normal")
    poradi, prednost = K["obyv"].sort_values(ascending=False, kind="stable").index, []
    for _ in range(8):
        volno = {r: reg.loc[r, "geometry"].buffer(-OKRAJ_PODREGIONU_K) for r in REGIONY}
        umisteno = {}
        for i in prednost + [i for i in poradi if i not in prednost]:
            r = K.loc[i]
            v = umisti_jmeno_K(r.geometry, r["jmeno"].upper(), pismo_K(r), velikost_K(r["obyv"]) * pt, volno[r["region"]])
            umisteno[i] = v
            if v is not None:
                volno[r["region"]] = volno[r["region"]].difference(shapely.union_all(v[3]).buffer(MEZERA_K * v[0]))
        # jméno, na které zbylo málo místa, by bylo nečitelně malé: příště se umístí před ostatními
        male = [i for i, v in umisteno.items() if i not in prednost and
                (v is None or v[0] < max(VELIKOST_K["min"], 0.8 * velikost_K(K.at[i, "obyv"])) * pt - 1e-6)]
        if not male:
            break
        prednost += male
    obsazeno, presahy, zmensena = [], 0, []
    for i, v in umisteno.items():
        r = K.loc[i]
        if v is None:
            print("   jméno se nevešlo:", r["jmeno"])
            continue
        s, uhel, radky, plochy, dosah = v
        if dosah is None:
            zmensena.append(f"{r['jmeno']} ({s / pt / velikost_K(r['obyv']):.0%})")
        elif dosah:
            presahy += 1
        obsazeno += plochy
        barva = TONY[ton[i]](BARVY_K[r["region"]])
        if r["mesto"]:
            barva = ztmav(BARVY_K[r["region"]], 0.62)
        for t, x, y in radky:
            ax.text(x, y, t, fontsize=s / pt, fontproperties=pismo_K(r), color=barva, rotation=uhel, rotation_mode="anchor",
                    ha="left", va="baseline", zorder=5, clip_on=True)
    print(f"   za hranici katastru přesahuje {presahy} jmen z {len(K)}")
    if zmensena:
        print(f"   zmenšená jména ({len(zmensena)}): {', '.join(zmensena)}")

    obsazeno = shapely.union_all(obsazeno).buffer(0.4 * pt)       # jméno řeky nejblíž 0,4 bodu od jmen sídel
    fp_r = FontProperties(family="C059", style="italic")
    for nazev, od, do, odsun in REKY_K:
        g = shapely.line_merge(D["reky"][D["reky"]["nazev"] == nazev].geometry.union_all()).intersection(ok.buffer(-2500))
        casti = [c for c in (g.geoms if g.geom_type.startswith("Multi") else [g]) if c.geom_type == "LineString"]
        if not casti:
            continue
        c = max(casti, key=lambda q: q.length).simplify(700)
        if not text_po_care_K(ax, c, nazev, 8.0 if nazev in ("Morava", "Dyje") else 6.2, M, fp_r, rozsah=(od, do),
                              obsazeno=obsazeno, odsun=odsun, color=VODA_PISMO_K, zorder=2.6):
            print("   jméno řeky se nevešlo:", nazev)

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.6)
    # --- názvy podregionů vně mapy s vodicí linkou
    obce = D["obce"]
    for r in REGIONY:
        x, y, ha = POPISKY_K[r]
        c = BARVY_K[r]
        t1 = axv.text(x, y, r.upper(), ha=ha, va="bottom", fontsize=12.5, family=fnad, weight="demibold", color=ztmav(c, 0.8),
                      zorder=8)
        dov = f"{int((obce['region'] == r).sum())} obcí"
        if r in PRECHODNE_REGIONY:
            dov += " · " + PRECHODNE_REGIONY[r][0]
        axv.text(x, y - 1.2, dov, ha=ha, va="top", fontsize=6.4, family=font, color=tmava, zorder=8)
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
        axv.plot([cx], [cy], "o", ms=2.2, mfc=ztmav(c, 0.8), mec=PAPIR_K, mew=0.5, zorder=7.6)

    Lw, Lh = 104, 54
    lx, ly = W - okr - Lw - 2, okr + pata + 2
    P.zaber_mm(axv, lx, ly, Lw, Lh)
    P.zaber_mm(axv, okr + 2, H - okr - 36, 132, 34)
    # --- okolí: města mimo Slovácko jen jménem, okolní oblasti
    s = sidla_vyber(D, ax)
    for _, r in s[(s["region"] == "") & (s["rad"] >= 2)].iterrows():
        P.volny(r.geometry.x, r.geometry.y, zkrat(r["nazev"]).upper(), fontsize=7 if r["rad"] == 3 else 5.8, family=font,
                color="#857c6e", jen_kdyz_volno=True, zorder=4)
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
    vz = BARVY_K["Kyjovsko"]
    # stupnice: počty obyvatel napsané tou velikostí písma, kterou jméno s tolika obyvateli má na mapě
    x, yv = lx + 2, ly + Lh - 14
    for n in VELIKOSTI_LEGENDA_K:
        t = axv.text(x, yv, f"{n:,}".replace(",", " "), ha="left", va="baseline", fontsize=velikost_K(n), family=font,
                     weight="bold", color=vz, zorder=8)
        x += sirka_mm(axv, t) + 3.2
    axv.text(x - 1.2, yv, "obyvatel", ha="left", va="baseline", fontsize=5.4, family=font, color=tmava, zorder=8)
    rt = zalom(axv, "velikost jména podle počtu obyvatel katastru (sčítání 2021); jméno stojí ve svém katastru, "
               "kde se tam nevejde, přesahuje k sousedům", Lw - 4, 5.4, family=font)
    axv.text(lx + 2, yv - 2.2, "\n".join(rt), ha="left", va="top", fontsize=5.4, family=font, color=tmava, zorder=8,
             linespacing=1.12)
    yv -= 10
    radky = [("MĚSTO", "normal", ztmav(vz, 0.62), "tmavším odstínem města"),
             ("DĚDINA", "italic", vz, "kurzívou přechodné pásmo nebo tradice přenesená po roce 1945"),
             ("BARVA", "normal", BARVY_K["Strážnicko"],
              "barva písma je podregion; odstíny se střídají jen proto, aby se sousední jména nespojila")]
    for vzor, styl, c, text in radky:
        axv.text(lx + 2, yv, vzor, ha="left", va="center", fontsize=8.2, family=font, weight="bold", style=styl, color=c,
                 zorder=8)
        rt = zalom(axv, text, Lw - 22, 5.4, family=font)
        axv.text(lx + 19, yv, "\n".join(rt), ha="left", va="center", fontsize=5.4, family=font, color=tmava, zorder=8,
                 linespacing=1.12)
        yv -= 6.4
    axv.text(lx + 2, yv, "Morava", ha="left", va="center", fontsize=7.6, family="C059", style="italic", color=VODA_PISMO_K,
             zorder=8)
    axv.text(lx + 19, yv, "řeky jsou napsané svým jménem · šedě města a oblasti mimo Slovácko", ha="left", va="center",
             fontsize=5.4, family=font, color=tmava, zorder=8)
    meritko_graficke(axv, lx + 2, ly + 1.8, M, km=(0, 5, 10, 15), font=font, fs=5.2, barva=tmava, svetla=PAPIR_K,
                     popis_meritka=False, vyska=1.3)
    # --- tiráž pod mapou
    axv.plot([okr, W - okr], [okr + pata + 0.3] * 2, color="#b5ada0", lw=0.4, zorder=7)
    axv.text(okr, okr + pata - 3.2, "MAPA K – „ze jmen“", fontsize=6.2, family=font, weight="bold", va="center",
             color=tmava)
    blok(axv, okr, okr + pata - 4.9, f"Verze {VERZE} · jména sídel z OpenStreetMap, "
         "u katastrů bez vlastního sídla název katastru · počty obyvatel: ČSÚ, Sčítání lidu, domů a bytů 2021, "
         "CC BY 4.0, https://csu.gov.cz/podminky_pro_vyuzivani_a_dalsi_zverejnovani_statistickych_udaju_csu; "
         "sečteno po katastrech (odvozený údaj) · " + ZDROJE, W - 2 * okr, 5.2, va="top", family=font, color="#444", lh=1.2)
    uloz(fig, "koncept_K_ze_jmen")


# =====================================================================================
# L – „Řezy krajinou“: mapa bez ploch a bez hranic, jen z čar. Každá čára je řez terénem od západu k východu,
#     řezy jdou za sebou od jihu k severu a jsou vidět šikmo shora (kosoúhlé promítání, výšky převýšené).
#     Barva čáry je podregion; hranice vznikne tam, kde čára změní barvu. Kresba je čistě čárová, takže ji
#     vedle tisku zvládne i kreslicí plotr s devíti pery.
# =====================================================================================
BARVY_L = {"Podluží": "#ff5b4f", "Hanácké Slovácko": "#2fd1b2", "Kyjovsko": "#ffc83a", "Strážnicko": "#58a6ff",
           "Uherskohradišťsko": "#a5e04b", "Uherskobrodsko": "#ff9340", "Horňácko": "#b790ff",
           "Moravské Kopanice": "#ead9b4", "Luhačovské Zálesí": "#ff7fbd"}
TMA_L = "#0f1115"        # podklad
OKOLI_L = "#4a505c"      # řezy mimo Slovácko
VODA_L = "#eef4fb"
NAZVY_L = {"Hanácké Slovácko": "HANÁCKÉ\nSLOVÁCKO", "Luhačovské Zálesí": "LUHAČOVSKÉ\nZÁLESÍ",
           "Moravské Kopanice": "MORAVSKÉ\nKOPANICE"}
REZY_L = dict(krok_radku=11, krok_sloupcu=3, zkraceni=0.74, prevyseni=7.0, zakladna=150.0)


def rezy_L(D, krok_radku, krok_sloupcu, zkraceni, prevyseni, zakladna, dosah=16000):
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


def cary_L(X, Yp, trida, viditelne):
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


def koncept_L(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor(TMA_L)
    okr, pata = 8, 12                    # okraj stránky, tiráž pod mapou (mm)
    M = 262000
    font, fnad = "Open Sans", "Montserrat"
    svetla, seda = "#eef0f3", "#9aa0ab"
    p = REZY_L
    X, Yp, trida, viditelne, promitni = rezy_L(D, **p)
    b = D["obrys"].bounds
    stred = ((b[0] + b[2]) / 2 + 1200, (b[1] + b[3]) / 2 * p["zkraceni"] + 2600)
    ax = osy_mapy(fig, (okr, okr + pata, W - 2 * okr, H - 2 * okr - pata), stred, M)
    ax.set_facecolor(TMA_L)

    # --- řezy: okolí slábnoucí šedou, podregiony barvou, přechodná pásma čárkovaně
    cary = cary_L(X, Yp, trida, viditelne)
    for t, useky in sorted(cary.items()):
        if t <= -100:
            k = (-100 - t) / 4
            ax.add_collection(LineCollection(useky, colors=[OKOLI_L], linewidths=0.32, alpha=0.95 * (1 - k) ** 1.3,
                                             zorder=2, capstyle="round"))
        else:
            c = BARVY_L[REGIONY[abs(t) - 1]]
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
        ax.add_collection(LineCollection(na_teren(g), colors=[TMA_L], linewidths=lw + 1.1, zorder=4, capstyle="round"))
        ax.add_collection(LineCollection(na_teren(g), colors=[VODA_L], linewidths=lw, zorder=4.1, capstyle="round"))
    hr = D["cz"].boundary.intersection(D["obrys"].buffer(15000))
    ax.add_collection(LineCollection(na_teren(hr), colors=[seda], linewidths=0.7, linestyles=[(0, (0.4, 2.4))],
                                     zorder=4.2, capstyle="round"))

    axv = osy_volne(fig)
    P = Popisovac(ax, pad=0.6)
    Lw, Lh = 118, 79
    lx, ly = W - okr - Lw - 1, okr + pata + 2
    P.zaber_mm(axv, lx - 2, ly, Lw + 3, Lh + 2)
    P.zaber_mm(axv, okr + 2, H - okr - 44, 122, 42)

    # --- názvy podregionů a města
    reg = D["regiony"].set_index("region")
    halo = lambda lw: [pe.withStroke(linewidth=lw, foreground=TMA_L, alpha=0.92)]
    for r in REGIONY:
        cx, cy, rr = stred_regionu(reg.loc[r, "geometry"])
        x, y = promitni(cx, cy)
        fs = max(6.4, min(13.5, rr / M * 1000 * 0.80))
        P.volny(float(x), float(y), NAZVY_L.get(r, r.upper()), fontsize=fs, family=fnad, weight="bold",
                color=zesvetli(BARVY_L[r], 0.35), zorder=10, linespacing=1.0, path_effects=halo(3.2))
    s = D["sidla"]
    s = s[(s["region"] != "") & (s["stat"] == "CZ") & (s["place"] != "village")].sort_values("obyv", ascending=False)
    for _, q in s.iterrows():
        x, y = (float(v) for v in promitni(q.geometry.x, q.geometry.y))
        t = P.u_bodu(x, y, zkrat(q["nazev"]), odstup=2.4, fontsize=6.2, family=font, weight="semibold", color=svetla,
                     zorder=9, path_effects=halo(1.8))
        if t is not None:
            ax.plot(x, y, "o", ms=2.2, mfc=TMA_L, mec=svetla, mew=0.7, zorder=8)
            P.zaber_bod(x, y, 1.4)
    # vrcholy: nejvyšší body uvnitř Slovácka a na jeho okraji
    for q in vyber_vrcholy(D, D["obrys"].buffer(1500), n=7, rozestup=11000):
        x, y = (float(v) for v in promitni(q.geometry.x, q.geometry.y))
        t = P.u_bodu(x, y, f"{q['nazev'].split(',')[0]} {q['vyska']:.0f}", odstup=2.2, fontsize=5.6, family=font,
                     style="italic", color="#d3d7de", zorder=9, path_effects=halo(1.6))
        if t is not None:
            ax.plot(x, y, "^", ms=2.0, mfc="#c3c8d1", mec="none", zorder=8)
    for nazev, kde in (("Morava", 0.30), ("Dyje", 0.5)):
        g = shapely.line_merge(D["reky"][D["reky"]["nazev"] == nazev].geometry.union_all()).intersection(okoli)
        g = max(g.geoms, key=lambda c: c.length) if g.geom_type.startswith("Multi") else g
        q = g.interpolate(kde, normalized=True)
        x, y = (float(v) for v in promitni(q.x, q.y))
        P.u_bodu(x, y, nazev, odstup=3.0, fontsize=6.2, family="C059", style="italic", color=VODA_L, zorder=9,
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
             family=fnad, weight="medium", color=BARVY_L["Kyjovsko"], zorder=8)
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
        axv.text(na_x(v), yt - rh * 9 - 1.3, f"{v} m", ha="center", va="top", fontsize=5.4, family=font, color=seda, zorder=8)
    for i, r in enumerate(poradi):
        y = yt - rh * (i + 0.5)
        c = BARVY_L[r]
        lo, me, hi = np.min(vysky[r]), np.median(vysky[r]), np.max(vysky[r])
        axv.text(lx, y, r, ha="left", va="center", fontsize=6.2, family=font, weight="bold", color=c, zorder=8)
        axv.plot([na_x(lo), na_x(hi)], [y, y], color=c, lw=1.5, solid_capstyle="round", zorder=8)
        axv.plot([na_x(me)], [y], "o", ms=3.0, mfc=TMA_L, mec=c, mew=1.0, zorder=9)
        axv.text(na_x(hi) + 1.3, y, f"{lo:.0f}–{hi:.0f}", ha="left", va="center", fontsize=5.4, family=font, color=seda,
                 zorder=8)
    yv = yt - rh * 9 - 6.6
    kw = dict(family=font, color="#b4b9c2", zorder=8)
    yv -= blok(axv, lx, yv, "čára: nejnižší až nejvyšší místo podregionu · kroužek: medián (polovina území leží níž) · "
               "výšky povrchu včetně lesa", Lw - 2, 5.4, va="top", lh=1.2, **kw) + 2.4
    for barva, styl, sila, text in (
            (BARVY_L["Uherskobrodsko"], (0, (2.6, 1.7)), 0.62,
             "přerušovaně: přechodné pásmo nebo tradice přenesená po roce 1945"),
            (OKOLI_L, "-", 0.5, "šedě okolí Slovácka · bíle řeky · tečkovaně státní hranice")):
        axv.plot([lx, lx + 9], [yv, yv], color=barva, lw=sila, ls=styl, zorder=8)
        axv.text(lx + 11, yv, text, va="center", fontsize=5.4, **kw)
        yv -= 4.3
    blok(axv, lx, yv + 1.6, f"Řezy jdou po {p['krok_radku'] * D['dem_krok']:.0f} m, výšky jsou {p['prevyseni']:.0f}× "
         f"převýšené. Pohled je šikmý od jihu: vzdálenosti od severu k jihu jsou zkrácené na "
         f"{p['zkraceni'] * 100:.0f} %, měřítko platí od západu k východu.", Lw - 2, 5.4, va="top", lh=1.2, **kw)
    meritko_graficke(axv, okr + 4, okr + pata + 4.5, M, km=(0, 5, 10, 20), font=font, fs=5.8, barva=svetla, svetla=TMA_L,
                     popis_meritka=False, vyska=1.3)
    axv.text(okr + 4, okr + pata + 2.6, f"1 : {M:,}".replace(",", " ") + " od západu k východu (při tisku A3)", ha="left",
             va="center", fontsize=5.4, family=font, color="#b4b9c2", zorder=8)

    # --- tiráž pod mapou
    axv.plot([okr, W - okr], [okr + pata + 0.3] * 2, color="#3a3f49", lw=0.4, zorder=7)
    axv.text(okr, okr + pata - 3.2, "MAPA L – „řezy krajinou“", fontsize=6.2, family=font, weight="bold", va="center",
             color=svetla)
    axv.text(okr + 46, okr + pata - 3.2, f"Verze {VERZE} · čárová kresba pro tisk i pro kreslicí "
             "plotr", fontsize=5.4, family=font, color="#b4b9c2", va="center")
    blok(axv, okr, okr + pata - 5.2, ZDROJE, W - 2 * okr, 5.2, va="top", family=font, color="#b4b9c2", lh=1.2, zorder=8)
    uloz(fig, "koncept_L_rezy_krajinou")


KONCEPTY = {"A": koncept_A, "B": koncept_B, "C": koncept_C, "D": koncept_D, "E": koncept_E, "F": koncept_F,
            "G": koncept_G, "H": koncept_H, "I": koncept_I, "J": koncept_J, "K": koncept_K, "L": koncept_L}


def main():
    D = nacti()
    ktere = [a.upper() for a in sys.argv[1:]] or list(KONCEPTY)
    for k in ktere:
        KONCEPTY[k](D)


if __name__ == "__main__":
    main()
