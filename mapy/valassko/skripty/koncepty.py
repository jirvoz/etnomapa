#!/usr/bin/env python3
"""Podoby mapy Valašska (PNG + PDF + SVG).

Spuštění z kořene projektu:
    .venv/bin/python -I mapy/valassko/skripty/koncepty.py            # všechny
    .venv/bin/python -I mapy/valassko/skripty/koncepty.py A C        # jen vybrané

Všechny podoby kreslí stejné hranice podoblastí (seznamy_obci/zarazeni_KU.csv), liší se vzhledem.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import matplotlib.pyplot as plt
import shapely
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
import katalog
from koncepty_spolecne import (HALO, LICENCE_MAPY, ZDROJE, ZDROJE_BEZ_RELIEFU, Popisovac, blok, ctverec, hladka_reka,
                               hladke_regiony, hlas_nepopsana, kresli, meritko_graficke, mm, nacti, nazev_regionu, okno,
                               okoli_popisky, osy_mapy, osy_volne, polozky_okrsku, polozky_sidel, polozky_vrcholu, popis_reky,
                               sidla_vyber, stin_rgba, stinovani, uloz, vyber_vrcholy, zaobli, zesvetli, ztmav)

MAPA = katalog.mapa_skriptu(__file__)
REGIONY, LEGENDA, BARVY, VERZE = MAPA.REGIONY, MAPA.LEGENDA, MAPA.BARVY, MAPA.VERZE
A3, A5 = (420, 297), (210, 148)
STRED = (-835, -2440)         # střed Valašska v místním TM
FONT, KURZIVA = "Open Sans", "Noto Serif"
DVA_RADKY = {"Frenštátsko a Hodslavsko": "FRENŠTÁTSKO\nA HODSLAVSKO", "Valašskomeziříčsko": "VALAŠSKO-\nMEZIŘÍČSKO",
             "Valašskokloboucko": "VALAŠSKO-\nKLOBOUCKO", "Údolí Senice": "ÚDOLÍ\nSENICE"}
PRAMENY = "M. Václavka (1898), J. Klvani (1916), A. Kubeši (1947) a Valašského muzea v přírodě (2015)"
POZN = (f"Verze {VERZE} · podoblasti podle {PRAMENY}, složené z katastrálních území · "
        "šrafa: okraj, který část pramenů k Valašsku nepočítá")


def nazvy_regionu(P, ax, D, M, s, **kw):
    for r, g in D["regiony"].set_index("region").geometry.items():
        nazev_regionu(P, ax, g, DVA_RADKY.get(r, r.upper()), M, font=FONT, min_fs=5.0, weight="extra bold", zabrat=False, sidla=s,
                      barva=ztmav(BARVY[r], 0.36), **kw)


def znacky_sidel(ax, sidla, texty, duta=False):
    for q, t in zip(sidla, texty):
        if t is not None or q["stala"]:
            plna = "#111" if q["stala"] else "#888"
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc="white" if duta and q["r"]["rad"] > 1 else plna, mec=plna if duta else "white",
                    mew=0.5 if duta else 0.25, zorder=9)


# =====================================================================================
# A – „Podrobná“: katastry jednotlivě, menší skupiny obcí (okrsky), každá obec popsaná
# =====================================================================================
def koncept_A(D):
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    M, pw = 232000, 78
    ax = osy_mapy(fig, (8, 8, W - 20 - pw, H - 16), STRED, M, ramecek={"lw": 0.5, "barva": "#666"})
    ax.set_facecolor("#e3e3e1")
    ok = okno(ax)
    ob = D["obce"]
    kresli(ob[ob["region"] == ""], ax, fc="#f4f4f2", ec="white", lw=0.35, zorder=1)
    ku = D["ku"][D["ku"]["region"] != ""]
    # okrsky mají světlejší nebo sytější odstín barvy své podoblasti
    odstin = {(r, ""): zesvetli(BARVY[r], 0.10) for r in REGIONY}
    for r in REGIONY:
        for i, o in enumerate(sorted(D["okrsky"].loc[D["okrsky"]["region"] == r, "okrsek"])):
            odstin[r, o] = zesvetli(BARVY[r], (0.42, 0.28, 0.55)[i])
    kresli(ku, ax, color=[odstin[k] for k in zip(ku["region"], ku["okrsek"])], ec="white", lw=0.3, zorder=2)
    kresli(D["prechod_pas"], ax, fc="none", ec="white", hatch="////", lw=0, alpha=0.75, zorder=2.2)
    kresli(D["nadrze"], ax, fc="#b5d8f2", ec="#5b9bd5", lw=0.2, zorder=3)
    for t, lw in ((2, 0.3), (3, 0.5), (4, 0.8), (5, 1.1)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#4a90d0", lw=lw, zorder=3, capstyle="round")
    kresli(D["okrsky"].boundary, ax, color="white", lw=0.9, zorder=3.4)
    kresli(D["okrsky"].boundary, ax, color="#555", lw=0.35, ls=(0, (2, 1.2)), zorder=3.5)
    for r, g in D["regiony"].set_index("region").geometry.items():
        kresli(g.boundary, ax, color=ztmav(BARVY[r], 0.5), lw=1.0, zorder=4)
    kresli(D["obrys"].boundary, ax, color="#222", lw=1.3, zorder=4.2)
    kresli(D["staty"].boundary.intersection(ok.buffer(-10)), ax, color="#222", lw=0.6, ls=(0, (6, 2, 1, 2)), zorder=4.3)
    P = Popisovac(ax, pad=0.35)
    s = sidla_vyber(D, ax)
    nazvy_regionu(P, ax, D, M, s, max_fs=18, alpha=0.32, zorder=5)

    def styl(r):
        uvnitr = r["region"] != ""
        if r["rad"] == 1 and not uvnitr:
            return None
        ms, fs, wt = {3: (3.2, 8.0, "bold"), 2: (2.5, 6.4, "bold"), 1: (1.6, 5.6, "normal")}[r["rad"]]
        return dict(ms=ms, fontsize=fs, weight=wt, color="#111" if uvnitr else "#757575",
                    path_effects=HALO("white", 1.1, 0.75) if uvnitr else None)

    sidla = polozky_sidel(D, s, styl, family=FONT, zorder=10)
    okrsky = polozky_okrsku(D, lambda r: ztmav(BARVY[r], 0.34), family=FONT, fontsize=6.0, weight="bold", alpha=0.9, zorder=8,
                            path_effects=HALO("white", 1.1, 0.6))
    texty = P.rozmisti(sidla + okrsky)
    hlas_nepopsana(sidla, texty)
    znacky_sidel(ax, sidla, texty)
    okoli_popisky(P, ax, D, FONT, barva="#9a9a9a", fs=9, weight="bold", zorder=5, jen_kdyz_volno=True, hledat=14000,
                  mimo=D["obrys"].buffer(600), cr=D["cz"])

    axv = osy_volne(fig)
    x, y = W - 8 - pw, H - 33
    axv.text(x, H - 15, "VALAŠSKO", fontsize=22, family=FONT, weight="extra bold", color="#1b1b1b", va="center")
    axv.text(x, H - 24, "všechny dědiny · podoblasti a menší skupiny obcí", fontsize=7, family=FONT, color="#222", va="center")
    for r in LEGENDA:
        ctverec(axv, x + 2.6, y, 4.4, odstin[r, ""], ztmav(BARVY[r], 0.45))
        axv.text(x + 7, y, r, fontsize=7.4, family=FONT, weight="bold", va="center", color="#111")
        axv.text(x + pw, y, f"{(ob['region'] == r).sum()} obcí", fontsize=5.6, family=FONT, va="center", ha="right", color="#444")
        for j, o in enumerate(sorted(o for q, o in odstin if q == r and o)):
            if j % 2 == 0:
                y -= 4.6 if j == 0 else 3.9
            xx = x + 7 + (j % 2) * 35.5
            axv.add_patch(Rectangle((xx, y - 1.3), 3, 2.6, fc=odstin[r, o], ec="#888", lw=0.25))
            axv.text(xx + 4, y, o, fontsize=5.6, family=FONT, va="center", color="#222")
        y -= 6.6
    y -= 1
    axv.add_patch(Rectangle((x, y - 2.2), 5, 4.4, fc="#bbb", ec="white", hatch="//////", lw=0))
    axv.text(x + 7, y, "okraj, který část pramenů\nk Valašsku nepočítá", fontsize=5.6, family=FONT, va="center", linespacing=1.1)
    axv.plot([x + 43, x + 49], [y, y], color="#555", lw=0.5, ls=(0, (2, 1.2)))
    axv.text(x + 51, y, "menší skupina obcí", fontsize=5.6, family=FONT, va="center")
    blok(axv, x, y - 5, f"Podoblasti a skupiny obcí podle {PRAMENY}.", pw, 5.4, va="top", family=FONT, style="italic", color="#333",
         lh=1.3)
    y = 8 + blok(axv, x, 8, ZDROJE, pw, 5.0, family=FONT, color="#333", lh=1.25) + 1.6
    axv.text(x, y, "MAPA A – „podrobná“", fontsize=6.4, family=FONT, weight="bold")
    axv.text(x + pw, y, f"Verze {VERZE}", ha="right", fontsize=5.2, family=FONT, color="#333")
    meritko_graficke(axv, x, y + 9, M, km=(0, 5, 10, 15), font=FONT, fs=5.6)
    uloz(fig, MAPA.KONCEPTY / "koncept_A_podrobna")


# =====================================================================================
# B – „Atlasová“: na výšku, stínovaný reliéf, vrcholy, silnice a železnice
# =====================================================================================
def koncept_B(D):
    W, H = A3[1], A3[0]
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor("white")
    M, pata = 226000, 62
    ax = osy_mapy(fig, (9, pata, W - 18, H - pata - 9), STRED, M, ramecek={"lw": 0.7, "barva": "#333"})
    ok = okno(ax)
    hs, dem = stinovani(D, podvzorek=2, prevyseni=3.6, vyhlazeni=1.0)
    hyps = LinearSegmentedColormap.from_list("hyps", ["#dfe9d3", "#eef0dc", "#f2e7c9", "#e3cfa6", "#cdb48f", "#b89d82"])
    ax.imshow(dem, cmap=hyps, vmin=180, vmax=1150, extent=D["dem_extent"], origin="upper", interpolation="bilinear", zorder=1)
    kresli(ok.difference(D["obrys"]), ax, fc="white", ec="none", alpha=0.42, zorder=2)
    reg = D["regiony"].set_index("region").geometry
    for r, g in reg.items():
        kresli(g, ax, fc=BARVY[r], ec="none", alpha=0.62, zorder=3)
        kresli(g.difference(g.buffer(-600)), ax, fc=ztmav(BARVY[r], 0.78), ec="none", alpha=0.5, zorder=3.2)
    kresli(D["prechod"], ax, fc="none", ec="white", hatch="////", lw=0, alpha=0.7, zorder=3.3)
    ax.imshow(stin_rgba(hs, 0.42, 0.25), extent=D["dem_extent"], origin="upper", interpolation="bilinear", zorder=4)
    kresli(D["nadrze"], ax, fc="#a9d1ee", ec="#4b8fc7", lw=0.25, zorder=5)
    for t, lw in ((1, 0.25), (2, 0.4), (3, 0.65), (4, 1.0), (5, 1.3)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#3f88c5", lw=lw, zorder=5, capstyle="round")
    sil = D["silnice"].set_index("typ")
    for typ, lw in (("primary", 0.45), ("trunk", 0.8), ("motorway", 0.8)):
        if typ in sil.index:
            cara = gpd.GeoSeries([sil.loc[typ, "geometry"]])
            kresli(cara, ax, color="white", lw=lw + 0.5, zorder=5.4, alpha=0.8)
            kresli(cara, ax, color="#8a6f5a", lw=lw, zorder=5.5)
    kresli(D["zeleznice"], ax, color="#555", lw=0.3, ls=(0, (6, 2)), zorder=5.5)
    for r, g in reg.items():
        kresli(g.boundary, ax, color=ztmav(BARVY[r], 0.45), lw=0.6, zorder=6)
    kresli(D["obrys"].boundary, ax, color="white", lw=2.4, zorder=6.1, alpha=0.9)
    kresli(D["obrys"].boundary, ax, color="#3a2a22", lw=1.0, zorder=6.2)
    hr = D["staty"].boundary.intersection(ok.buffer(-10))
    kresli(hr, ax, color="#7d3c8c", lw=2.6, alpha=0.25, zorder=6.3)
    kresli(hr, ax, color="#5b2a68", lw=0.7, ls=(0, (7, 2, 1.2, 2)), zorder=6.4)

    P = Popisovac(ax, pad=0.5)
    s = sidla_vyber(D, ax)
    nazvy_regionu(P, ax, D, M, s, max_fs=16, alpha=0.55, zorder=7, path_effects=HALO("white", 1.6, 0.45))

    def styl(r):
        uvnitr = r["region"] != ""
        if r["rad"] == 1 and not uvnitr:
            return None
        ms, fs, wt = {3: (3.4, 8.2, "bold"), 2: (2.6, 6.4, "semibold"), 1: (1.6, 5.4, "normal")}[r["rad"]]
        return dict(ms=ms, fontsize=fs, weight=wt, color="#111" if uvnitr else ("#444" if r["stat"] == "CZ" else "#5c5c5c"))

    sidla = polozky_sidel(D, s, styl, family=FONT, zorder=10, path_effects=HALO("white", 1.5, 0.85))
    vrcholy = polozky_vrcholu(vyber_vrcholy(D, D["obrys"].buffer(4000), n=22, rozestup=5500), family=FONT, fontsize=5.4,
                              color="#4a3524", zorder=10, path_effects=HALO("white", 1.1, 0.8))
    texty = P.rozmisti(sidla + vrcholy)
    hlas_nepopsana(sidla, texty)
    znacky_sidel(ax, sidla, texty, duta=True)
    for q, t in zip(vrcholy, texty[len(sidla):]):
        if t is not None:
            ax.plot(*q["bod"], "^", ms=q["znacka"], mfc="#4a3524", mec="none", zorder=9)
    for n, f in (("Vsetínská Bečva", 0.25), ("Vsetínská Bečva", 0.75), ("Rožnovská Bečva", 0.35), ("Bečva", 0.2), ("Dřevnice", 0.35),
                 ("Senice", 0.5), ("Vlára", 0.4), ("Brumovka", 0.4), ("Juhyně", 0.4), ("Lubina", 0.25), ("Olšava", 0.3), ("Morava", 0.55)):
        popis_reky(P, ax, D, n, f, odsun=450, fontsize=5.8, family=KURZIVA, style="italic", color="#1f5f9e", zorder=10,
                   path_effects=HALO("white", 1.0, 0.8))
    okoli_popisky(P, ax, D, FONT, barva="#6b6b6b", fs=9, weight="semibold", alpha=0.85, zorder=8, path_effects=HALO("white", 1.2, 0.6),
                  jen_kdyz_volno=True, hledat=14000, mimo=D["obrys"].buffer(600), cr=D["cz"])

    axv = osy_volne(fig)
    y = pata - 11
    axv.text(9, y, "VALAŠSKO", fontsize=27, family=FONT, weight="extra bold", color="#2b211c", va="center")
    axv.text(9, y - 9, "národopisné podoblasti moravského Valašska", fontsize=8.5, family=KURZIVA, style="italic", color="#2b211c",
             va="center")
    meritko_graficke(axv, 9, y - 21, M, km=(0, 5, 10, 15), font=FONT, fs=5.8)
    for i, r in enumerate(LEGENDA):
        xx, yy = 104 + (i // 5) * 62, y + 2 - (i % 5) * 7
        ctverec(axv, xx + 2.6, yy, 5, zesvetli(BARVY[r], 0.22), ztmav(BARVY[r], 0.5))
        axv.text(xx + 7.4, yy, r, fontsize=6.8, family=FONT, va="center", color="#111")
    xx, yy = 104 + 2 * 62, y + 2 - 3.35 * 7
    axv.add_patch(Rectangle((xx, yy - 2.5), 5.2, 5, fc="#c4bdb2", ec="white", hatch="//////", lw=0))
    axv.text(xx + 7.4, yy, "okraj, který část pramenů\nk Valašsku nepočítá", fontsize=5.8, family=FONT, va="center", color="#111", linespacing=1.05)
    y = 5 + blok(axv, 9, 5, ZDROJE, W - 18, 5.0, family=FONT, color="#333", lh=1.2) + 0.9
    v = blok(axv, 9, y, POZN, W - 80, 5.2, family=FONT, color="#222", lh=1.2)
    axv.text(W - 9, y + v / 2, "MAPA B – „atlasová“ s reliéfem", ha="right", va="center", fontsize=6.4, family=FONT, weight="bold")
    uloz(fig, MAPA.KONCEPTY / "koncept_B_atlasova_s_reliefem")


# =====================================================================================
# C – „Jednoduchá“: A5, zaoblené plochy podoblastí, jen názvy, města a hlavní řeky
# =====================================================================================
TUS_C, SEDA_C, VODA_C, FONT_C = "#2c2a28", "#8d8d8d", "#5aa0cf", "Montserrat"
NAZVY_C = {      # název podoblasti: text, posun středu od středu plochy (km), velikost písma
    "Frenštátsko a Hodslavsko": ("Frenštátsko\na Hodslavsko", -3.9, 1.1, 6.4), "Rožnovsko": ("Rožnovsko", 0, 0, 10),
    "Valašskomeziříčsko": ("Valašsko-\nmeziříčsko", 0, 0, 7), "Podhoří": ("Podhoří", 0, 0, 8), "Vsetínsko": ("Vsetínsko", 3.6, -5.5, 11),
    "Údolí Senice": ("Údolí\nSenice", 0, 0, 8), "Valašskokloboucko": ("Valašsko-\nkloboucko", 1.5, -1.3, 6),
    "Brumovsko": ("Brumovsko", -0.6, 1.5, 8), "Újezdsko": ("Újezdsko", 0, 0, 6.6), "Vizovicko": ("Vizovicko", 0, 0, 8),
    "Fryštácko": ("Fryštácko", -1.5, 0, 8), "Zlínsko": ("Zlínsko", 0, 0, 8), "Slavičínsko": ("Slavičínsko", 0.3, -0.5, 6.6)}
MESTA_C = {      # popisek, strana značky (vodorovně, svisle)
    "Zlín": ("Zlín", 0, 1), "Vsetín": ("Vsetín", 0, -1), "Valašské Meziříčí": ("Val. Meziříčí", 0, 1),
    "Rožnov pod Radhoštěm": ("Rožnov p. R.", 0, 1), "Vizovice": ("Vizovice", 0, -1), "Valašské Klobouky": ("Val. Klobouky", 0, -1),
    "Slavičín": ("Slavičín", 0, 1), "Frenštát pod Radhoštěm": ("Frenštát p. R.", 0, -1), "Karolinka": ("Karolinka", 0, -1),
    "Brumov-Bylnice": ("Brumov-Bylnice", 0, -1), "Fryšták": ("Fryšták", 0, -1)}
OKOLI_C = [("Haná", -47, 6), ("Lašsko", 34, 29), ("Kravařsko", -14, 29), ("Slovácko", -24, -20.5), ("Slovensko", 34, -26)]


def koncept_C(D):
    W, H = A5
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor("white")
    M = 470000
    ax = osy_mapy(fig, (0, 0, W, H), (STRED[0] - 9000, STRED[1]), M)
    ax.set_facecolor("white")
    reg = hladke_regiony(D, 800)
    obrys = shapely.union_all(list(reg.values()))
    hr = D["cz"].boundary.intersection(okno(ax)).simplify(300).difference(obrys.buffer(900))
    kresli([zaobli(u.coords) for u in shapely.get_parts(shapely.line_merge(hr)) if u.length > 3000], ax, color="#a8a8a8",
           lw=0.6, ls=(0, (5, 2, 1, 2)), zorder=1)
    for r, g in reg.items():
        kresli(g, ax, fc=zesvetli(BARVY[r], 0.25), ec="white", lw=1.5, zorder=2, joinstyle="round")
    kresli(obrys.boundary, ax, color=TUS_C, lw=0.8, zorder=3, joinstyle="round")
    for n, lw in (("Bečva", 1.2), ("Vsetínská Bečva", 1.0), ("Rožnovská Bečva", 0.9), ("Dřevnice", 0.6), ("Vlára", 0.6)):
        kresli(hladka_reka(D, n, obrys.boundary, 250, 0).intersection(obrys), ax, color=VODA_C, lw=lw, zorder=4, capstyle="round",
               joinstyle="round")
    P = Popisovac(ax, pad=0.5)
    for r, (text, dx, dy, fs) in NAZVY_C.items():
        x, y = reg[r].representative_point().coords[0]
        P.volny(x + dx * 1000, y + dy * 1000, text, fontsize=fs, family=FONT_C, weight="bold", color=TUS_C, linespacing=1.0, zorder=10,
                path_effects=HALO(zesvetli(BARVY[r], 0.25), 2.4, 1))
    s = D["sidla"]
    s = s[(s["region"] != "") & s["nazev"].isin(MESTA_C)].sort_values("obyv").drop_duplicates("nazev", keep="last").set_index("nazev")
    for n, (text, dx, dy) in MESTA_C.items():
        g, r = s.loc[n, "geometry"], s.loc[n, "region"]
        o = 1.9 if dx and dy else 2.6
        ax.annotate(text, (g.x, g.y), xytext=(dx * o, dy * o), textcoords="offset points", fontsize=6.0, family=FONT_C, weight="medium",
                    color=TUS_C, ha={1: "left", 0: "center", -1: "right"}[dx], va={1: "bottom", 0: "center", -1: "top"}[dy], zorder=9,
                    path_effects=HALO(zesvetli(BARVY[r], 0.25), 1.6, 1))
        ax.plot(g.x, g.y, "o", ms=2.7, mfc="white", mec=TUS_C, mew=0.8, zorder=11)
    for text, x, y in OKOLI_C:
        P.volny(x * 1000, y * 1000, text, fontsize=8, family=FONT_C, weight="medium", color=SEDA_C, zorder=5)

    axv = osy_volne(fig)
    axv.text(9, H - 14, "Valašsko", va="center", fontsize=30, family=FONT_C, weight="extra bold", color=TUS_C)
    axv.text(9.6, H - 23.5, "národopisné podoblasti", va="center", fontsize=9, family=FONT_C, weight="medium", color=TUS_C)
    y = 5 + blok(axv, 7, 5, ZDROJE_BEZ_RELIEFU + " · " + LICENCE_MAPY, 62, 5.0, family=FONT_C, color="#444", lh=1.2)
    axv.text(7, y + 1.2, f"Mapa C – „jednoduchá“ · verze {VERZE}", va="bottom", fontsize=5.2, family=FONT_C, weight="semibold", color="#333")
    meritko_graficke(axv, 7, y + 5.6, M, km=(0, 5, 10), font=FONT_C, fs=6, barva=TUS_C, vyska=1.2, popis_meritka=False)
    uloz(fig, MAPA.KONCEPTY / "koncept_C_jednoducha", dpi=400)


KONCEPTY = {"A": koncept_A, "B": koncept_B, "C": koncept_C}


def main():
    D = nacti(MAPA, 25)
    for k in [a.upper() for a in sys.argv[1:]] or KONCEPTY:
        KONCEPTY[k](D)


if __name__ == "__main__":
    main()
