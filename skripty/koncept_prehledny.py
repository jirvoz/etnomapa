"""Podoba mapy společná pro velká území (Morava, Česko, Slovensko): přehledná mapa regionů na A3 na šířku, s reliéfem,
městy a řekami. Co se u map liší, dostane `prehledna` od skriptu mapy (mapy/<kód>/skripty/koncepty.py)."""
import matplotlib.pyplot as plt
import numpy as np
import shapely
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

from koncepty_spolecne import (HALO, MIN_PISMO, Popisovac, blok, ctverec, hlas_nepopsana, kresli, meritko_graficke, mm, nazev_regionu,
                               okno, okoli_popisky, osy_mapy, osy_volne, polozky_sidel, popis_reky, sidla_vyber, stin_rgba,
                               stinovani, stred_regionu, uloz, zesvetli, ztmav)
from uzemi import NEZARAZENO

A3 = (420, 297)
FONT, KURZIVA = "Open Sans", "Noto Serif"


def prehledna(D, soubor, stred, meritko, barvy, titul, podtitul, poznamka, zdroje, legenda, vysvetlivky=(), nazvy=None,
              mesto_od=10000, reky=(), sloupcu=6, popis_meritka="při tisku na A3", km=(0, 10, 20, 40, 60), pata=44, panel=0,
              okolni_mesto_od=60000, velke=None, posuny=None):
    """Nakreslí mapu do koncepty/<soubor>. `stred` je v metrech místního TM, `legenda` seznam regionů, `vysvetlivky` dvojice
    (značka, text) se značkou „srafa“, „prechod“, „podoblast“ nebo „prazdne“, `nazvy` jiné podoby názvů do mapy (zalomení),
    `reky` dvojice (jméno, podíl délky toku), `mesto_od` a `okolni_mesto_od` nejmenší počet obyvatel popsaného sídla na mapě
    a mimo ni. Legenda je v pásu pod mapou vysokém `pata` mm, nebo v pravém panelu širokém `panel` mm. `velke` = {velký region:
    [regiony]}: hranice velkých regionů se kreslí výrazněji. `posuny` = {region: (x, y)}: ruční odsunutí názvu v metrech."""
    mapa, nazvy = D["mapa"], nazvy or {}
    W, H = A3
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor("white")
    ram = (8, 8, W - 20 - panel, H - 16) if panel else (8, pata, W - 16, H - pata - 8)
    ax = osy_mapy(fig, ram, stred, meritko, ramecek={"lw": 0.7, "barva": "#333"})
    ok = okno(ax)
    hs, dem = stinovani(D, podvzorek=2, prevyseni=7.0, vyhlazeni=1.0)
    hyps = LinearSegmentedColormap.from_list("hyps", ["#e3ebd8", "#f0f1e0", "#f4ebd2", "#e7d7b6", "#d5c1a2", "#c4ac92"])
    ax.imshow(dem, cmap=hyps, vmin=120, vmax=1500, extent=D["dem_extent"], origin="upper", interpolation="bilinear", zorder=1)
    kresli(ok.difference(D["obrys"]), ax, fc="white", ec="none", alpha=0.55, zorder=2)

    reg = D["regiony"].set_index("region").geometry
    lem = 1.6e-3 * meritko
    for r, g in reg.items():
        if r == NEZARAZENO:
            kresli(g, ax, fc=barvy[r], ec="none", alpha=0.75, zorder=3)
            continue
        kresli(g, ax, fc=barvy[r], ec="none", alpha=0.72, zorder=3)
        kresli(g.difference(g.buffer(-lem)), ax, fc=ztmav(barvy[r], 0.82), ec="none", alpha=0.55, zorder=3.2)
    pod = D["podoblasti"]
    pod = pod[pod["podoblast"] != ""]
    for r in mapa.PO_1945:
        g = reg[r] if r in reg.index else pod[pod["podoblast"] == r].geometry.union_all()
        kresli(g, ax, fc="none", ec="#8b8378", hatch="////", lw=0, alpha=0.55, zorder=3.3)
    if not D["prechod"].is_empty:
        kresli(D["prechod"], ax, fc="none", ec="white", hatch="\\\\\\\\\\\\", lw=0, alpha=0.9, zorder=3.3)
    ax.imshow(stin_rgba(hs, 0.40, 0.22), extent=D["dem_extent"], origin="upper", interpolation="bilinear", zorder=4)
    kresli(D["nadrze"], ax, fc="#a9d1ee", ec="#4b8fc7", lw=0.2, zorder=5)
    for t, lw in ((2, 0.3), (3, 0.5), (4, 0.75), (5, 1.1)):
        kresli(D["reky"][D["reky"]["trida"] == t], ax, color="#3f88c5", lw=lw, zorder=5, capstyle="round")
    if len(pod):
        kresli(pod.boundary, ax, color="#4c3b30", lw=0.45, ls=(0, (4, 2)), alpha=0.9, zorder=5.8)
    for r, g in reg.items():
        if r != NEZARAZENO:
            kresli(g.boundary, ax, color=ztmav(barvy[r], 0.42), lw=0.7, zorder=6)
    kresli(D["staty"].boundary.intersection(ok.buffer(-10)), ax, color="#5b2a68", lw=0.6, ls=(0, (7, 2, 1.2, 2)), zorder=6.1)
    for regiony in (velke or {}).values():
        kresli(reg[[r for r in regiony if r in reg.index]].union_all().boundary, ax, color="#3a2a22", lw=1.3, alpha=0.75, zorder=6.05)
    kresli(D["obrys"].boundary, ax, color="white", lw=2.4, zorder=6.2, alpha=0.9)
    kresli(D["obrys"].boundary, ax, color="#3a2a22", lw=1.0, zorder=6.3)

    P = Popisovac(ax, pad=0.5)
    s = sidla_vyber(D, ax)
    s = s[s["obyv"] >= mesto_od]
    s["rad"] = [3 if n in mapa.VELKA_MESTA else 2 for n in s["nazev"]]
    for r, g in reg.items():
        if r != NEZARAZENO:
            nazev_regionu(P, ax, g, nazvy.get(r, r).upper(), meritko, font=FONT, barva=ztmav(barvy[r], 0.34), max_fs=15,
                          min_fs=5.6, zabrat=False, weight="extra bold", alpha=0.85, zorder=7, sidla=s, posun=(posuny or {}).get(r, (0, 0)),
                          path_effects=HALO("white", 1.8, 0.6))

    def polozka_podoblasti(r):
        """Kurzivní jméno podoblasti co nejblíž středu její plochy, kde je volno."""
        cx, cy, polomer = stred_regionu(r.geometry)
        x0, y0, x1, y1 = r.geometry.bounds
        X, Y = (a.ravel() for a in np.meshgrid(np.arange(x0, x1, 1500), np.arange(y0, y1, 1500)))
        v = shapely.contains_xy(r.geometry.buffer(-polomer * 0.35), X, Y)
        stredy = [(cx, cy, 0.0)] + [(x, y, 0.15 + np.hypot(x - cx, y - cy) / 3e4) for x, y in zip(X[v], Y[v])]
        return dict(stredy=stredy, texty=[(r.podoblast, 0.0)], vaha=40,
                    kw=dict(style="italic", family=KURZIVA, fontsize=5.6, color="#3a2c22", zorder=8,
                            path_effects=HALO("white", 1.3, 0.7)))

    def styl(r):
        uvnitr = r["region"] != ""
        if not uvnitr and r["obyv"] < okolni_mesto_od:
            return None
        ms, fs, wt = {3: (3.2, 7.4, "bold"), 2: (1.9, 5.5, "normal")}[r["rad"]]
        return dict(ms=ms, fontsize=fs, weight=wt, color="#111" if uvnitr else "#666")

    sidla = polozky_sidel(D, s, styl, family=FONT, zorder=10, path_effects=HALO("white", 1.4, 0.85))
    for q in sidla:
        if q["r"]["rad"] == 3 and q["stala"]:
            q["vaha"] = 150
    texty = P.rozmisti(sidla + [polozka_podoblasti(r) for r in pod.itertuples()])
    hlas_nepopsana(sidla, texty)
    for q, t in zip(sidla, texty):
        if t is not None:
            ax.plot(*q["bod"], "o", ms=q["znacka"], mfc="white" if q["r"]["rad"] == 3 else "#222", mec="#222", mew=0.5, zorder=9)
    for jmeno, podil in reky:
        popis_reky(P, ax, D, jmeno, podil, odsun=1.5e-3 * meritko, fontsize=5.6, family=KURZIVA, style="italic", color="#1f5f9e",
                   zorder=10, path_effects=HALO("white", 1.0, 0.8))
    okoli_popisky(P, ax, D, FONT, barva="#7a7a7a", fs=9, weight="semibold", alpha=0.85, zorder=8, jen_kdyz_volno=True, hledat=60000,
                  mimo=D["obrys"].buffer(3000), cr=D["cz"])

    axv = osy_volne(fig)

    def polozka(r, x, y):
        ctverec(axv, x + 1.7, y, 3.4, zesvetli(barvy[r], 0.2), ztmav(barvy[r], 0.5))
        if r in mapa.PO_1945:
            axv.add_patch(Rectangle((x, y - 1.7), 3.4, 3.4, fc="none", ec="#8b8378", hatch="//////", lw=0, zorder=8.1))
        axv.text(x + 4.8, y, r, fontsize=5.8, family=FONT, va="center", color="#111")

    def vysvetlivka(znacka, text, x, y):
        if znacka == "podoblast":
            axv.plot([x, x + 6], [y, y], color="#4c3b30", lw=0.6, ls=(0, (4, 2)))
        else:
            fc, hatch, ec = {"srafa": ("#d8d3ca", "//////", "#8b8378"), "prechod": ("#b9a58f", "\\\\\\\\\\\\", "white"),
                             "prazdne": (barvy.get(NEZARAZENO, "white"), "", "#999")}[znacka]
            axv.add_patch(Rectangle((x, y - 1.6), 6, 3.2, fc=fc, ec=ec, hatch=hatch, lw=0))
            axv.add_patch(Rectangle((x, y - 1.6), 6, 3.2, fc="none", ec="#777", lw=0.4))
        axv.text(x + 7.6, y, text, fontsize=5.2, family=FONT, va="center", color="#111", linespacing=1.0)

    def meritko_s_popisem(x, y):
        meritko_graficke(axv, x, y, meritko, km=km, font=FONT, fs=5.4, popis_meritka=False)
        axv.text(x, y - 0.9, f"1 : {int(round(meritko, -3)):,}".replace(",", " ") + f" ({popis_meritka})", fontsize=5.2,
                 family=FONT, va="top", color="#222")

    nadpis = dict(fontsize=21, family=FONT, weight="extra bold", color="#2b211c")
    podnadpis = dict(family=KURZIVA, style="italic", color="#2b211c", lh=1.2)
    if panel:      # titul, legenda, měřítko a tiráž pod sebou vpravo od mapy
        x, y = W - 8 - panel, H - 10
        y -= blok(axv, x, y, titul, panel, va="top", lh=1.0, fs=nadpis.pop("fontsize"), **nadpis) + 3
        y -= blok(axv, x, y, podtitul, panel, 8, va="top", **podnadpis) + 8
        radku = -(-len(legenda) // sloupcu)
        for i, r in enumerate(legenda):
            polozka(r, x + (i // radku) * panel / sloupcu, y - (i % radku) * 6.4)
        y -= radku * 6.4 + 5
        for znacka, text in vysvetlivky:
            vysvetlivka(znacka, text, x, y)
            y -= 6.6
        meritko_s_popisem(x, y - 8)
        v = blok(axv, x, 8, zdroje, panel, MIN_PISMO, family=FONT, color="#333", lh=1.25)
        blok(axv, x, 8 + v + 2.5, poznamka, panel, 5.2, family=FONT, color="#222", lh=1.25)
    else:
        vrch = pata - 8
        axv.text(8, vrch, titul, va="center", **nadpis)
        blok(axv, 8, vrch - 5.5, podtitul, 78, 7.6, va="top", **podnadpis)
        x, radku = W - 8 - 58, -(-len(legenda) // sloupcu)
        for i, r in enumerate(legenda):
            polozka(r, 92 + (i // radku) * (x - 4 - 92) / sloupcu, vrch + 1.5 - (i % radku) * 4.6)
        for i, (znacka, text) in enumerate(vysvetlivky):
            vysvetlivka(znacka, text, x, vrch + 1.5 - i * 4.9)
        v = blok(axv, 8, 4, zdroje, W - 16, MIN_PISMO, family=FONT, color="#333", lh=1.2)
        axv.text(8, 4 + v + 0.8, poznamka, fontsize=5.2, family=FONT, color="#222")
        meritko_s_popisem(x, 4 + v + 5.5)
    uloz(fig, mapa.KONCEPTY / soubor)
