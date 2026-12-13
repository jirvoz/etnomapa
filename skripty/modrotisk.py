#!/usr/bin/env python3
"""Vzory modrotisku pro koncept I („modrotisková“).

Každý vzor je vektorová kresba jedné opakující se buňky (raportu) modrotisku podle fotografie skutečné
součásti kroje ze Slovácka (sukně, zástěra) ve veřejné sbírce s otevřenou licencí. Velké vzory (květy,
hrozny, vlnovky, pruhy) se převedou na křivky z jedné celé buňky v místě, kde látka leží rovně; velikost
buňky dají opakované otisky téhož vzoru nalezené na fotografii. Drobné motivy (puntíky, kolečka, hvězdičky)
se tiskly stále stejnou formou, proto se na fotografii najdou všechny jejich otisky, zprůměrují se a na
křivky se převede průměr; rozteč motivů je změřená na fotografii (na skládané látce tak, jak ji fotografie
ukazuje). Kresba se nedokresluje ani nestylizuje.

Spuštění z kořene projektu:
    .venv/bin/python -I skripty/modrotisk.py              # všechny vzory
    .venv/bin/python -I skripty/modrotisk.py radejov_kvety

Fotografie se stáhnou do literatura/modrotisk/ (mimo git), kresba se uloží do skripty/modrotisk_vzory.json
(v gitu), náhled všech vzorů do koncepty/modrotisk_vzory.png a ukázka postupu u každého vzoru (fotografie
s nalezenými otisky, buňka, převod na křivky, výsledek) do literatura/modrotisk/postup/index.html.
"""
import sys
import json
import urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
import contourpy
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely import affinity
import shapely

KOREN = Path(__file__).resolve().parent.parent
FOTKY = KOREN / "literatura" / "modrotisk"
VYSTUP = Path(__file__).resolve().parent / "modrotisk_vzory.json"
NAHLED = KOREN / "koncepty" / "modrotisk_vzory.png"
POSTUP = FOTKY / "postup"                 # ukázka postupu u každého vzoru (výřezy fotografií, mimo git)
ESB = "https://www.esbirky.cz/predmet/"
MEDIA = "https://media.esbirky.cz/predmet/"

# Pro každý podregion vzor z kusu z téhož podregionu, pokud ho veřejné sbírky s otevřenou licencí mají.
# Z Podluží, Hanáckého Slovácka, Moravských Kopanic a Luhačovského Zálesí se modrotiskový kus nenašel
# (prosinec 2026); tyto podregiony mají vzor z jiné slovácké obce a tiráž mapy to uvádí.
# Souřadnice jsou v pixelech stažené fotografie: sablona = jeden otisk (x0, y0, x1, y1), hledat = rovná
# část látky, a a b = vektory mřížky otisků (bez mrizka_pevna se zpřesní z nalezených otisků), mm = velikost
# pixelu na mapě, prah = jas, od kterého je bod součástí vzoru (0–1), kanal = jak se jas počítá (bílý
# nebo žlutý vzor), motiv = drobný motiv z průměru otisků, prumer = False: buňka z jednoho otisku (šablony),
# rez = "orez" ořízne souvislé pruhy buňkou, svisle = srovná pootočenou fotografii (b do svislice).
VZORY = {
    "radejov_kvety": dict(
        region="Strážnicko", obec="Radějov", predmet="sukně", sbirka="NÚLK", inv="38046", ku=737461,
        stranka=ESB + "sukne-vrchni-sesita-63655241",
        foto=MEDIA + "63655241/subject-image/da554af09175afaa8eb83346ca83d68e.jpg",
        kanal="min", prah=0.30, prumer=False,
        sablona=(1178, 1052, 1268, 1142), hledat=(1000, 600, 1600, 1750), a=(182, -3), b=(0, 186), mm=0.040),
    "sudomerice_vlnovky": dict(
        region="Podluží", obec="Sudoměřice", predmet="sukně", sbirka="NÚLK", inv="37695", ku=758817,
        stranka=ESB + "sukne-vrchni-sesita-63655199",
        foto=MEDIA + "63655199/subject-image/2af1a579333393683cbf5f9cf8b88c9e.jpg",
        kanal="min", prah=0.50, prumer=False,
        sablona=(400, 600, 450, 660), hledat=(300, 470, 650, 900), a=(94, 0), b=(50, 59), mm=0.060),
    "radejov_hrozny": dict(
        region="Hanácké Slovácko", obec="Radějov", predmet="sukně", sbirka="NÚLK", inv="38045", ku=737461,
        stranka=ESB + "sukne-vrchni-sesita-63655220",
        foto=MEDIA + "63655220/subject-image/2edd403b371809fbc2991859c9bbc262.jpg",
        kanal="min", prah=0.33, prumer=False,
        sablona=(676, 668, 736, 723), hledat=(540, 280, 960, 1350), a=(145, 0), b=(0, 271), mm=0.035),
    "syrovin_puntiky": dict(
        region="Kyjovsko", obec="Syrovín", predmet="sukně", sbirka="NÚLK", inv="5439", ku=761842,
        stranka=ESB + "sukne-vrchni-nesesita-63728833",
        foto=MEDIA + "63728833/subject-image/90388fe593cd3b3967ed76169c2683ed.jpg",
        kanal="min", prah=0.30, motiv=True, mrizka_pevna=True, prah_shody=0.6,
        sablona=(767, 539, 779, 551), hledat=(500, 350, 1400, 1000), a=(10.5, 16.5), b=(-10.5, 16.5), mm=0.100),
    "buchlovice_puntiky": dict(
        region="Uherskohradišťsko", obec="Buchlovice", predmet="sukně", sbirka="NÚLK", inv="6157", ku=615625,
        stranka=ESB + "sukne-vrchni-nesesita-63728941",
        foto=MEDIA + "63728941/subject-image/9ea7e53e74ee61cb588281ce6f587c9d.jpg",
        kanal="cervena", prah=0.35, motiv=True, mrizka_pevna=True, prah_shody=0.6,
        sablona=(463, 413, 473, 423), hledat=(300, 250, 900, 700), a=(7.5, 0), b=(-3, 12), mm=0.100),
    "strani_hvezdicky": dict(
        region="Uherskobrodsko", obec="Strání", predmet="sukně", sbirka="NÚLK", inv="5297", ku=756113,
        stranka=ESB + "sukne-vrchni-nesesita-63728689",
        foto=MEDIA + "63728689/subject-image/a4154657887cb10497f443db37aeccc1.jpg",
        kanal="cervena", prah=0.72, prumer=False, mrizka_pevna=True,
        sablona=(1000, 640, 1045, 682), hledat=(850, 520, 1300, 950), a=(45, -8), b=(-1, 42), mm=0.085),
    "louka_kolecka": dict(
        region="Horňácko", obec="Louka", predmet="zástěra", sbirka="NÚLK", inv="4906", ku=687201,
        stranka=ESB + "zastera-zenska-63575468",
        foto=MEDIA + "63575468/subject-image/4aa7d835af38538fbf08181b629f06e2.jpg",
        kanal="min", prah=0.62, motiv=True, mrizka_pevna=True, prah_shody=0.6,
        sablona=(1107, 712, 1131, 736), hledat=(700, 450, 1500, 1100), a=(23, 12), b=(0, 24), mm=0.095),
    "louka_hvezdicky": dict(
        region="Moravské Kopanice", obec="Louka", predmet="zástěra", sbirka="NÚLK", inv="4898", ku=687201,
        stranka=ESB + "zastera-zenska-63575396",
        foto=MEDIA + "63575396/subject-image/68c029dbcbf1635bff4c606b0d2a290e.jpg",
        kanal="min", prah=0.55, motiv=True, mrizka_pevna=True, prah_shody=0.6,
        sablona=(723, 501, 737, 515), hledat=(500, 350, 1200, 900), a=(25, 0), b=(12.5, 12.5), mm=0.100),
    "lipov_pantle": dict(
        region="Luhačovské Zálesí", obec="Lipov", predmet="sukně", sbirka="NÚLK", inv="23180", ku=684368,
        stranka=ESB + "sukne-vrchni-nesesita-63729031",
        foto=MEDIA + "63729031/subject-image/ca09909b945bd0c64fce9a69debe0df9.jpg",
        kanal="min", prah=0.42, prumer=False, mrizka_pevna=True, svisle=True, rez="orez",
        sablona=(330, 500, 380, 560), hledat=(270, 420, 520, 880), a=(86, 0), b=(-37, 265), mm=0.050),
}


def stahni(url, cil):
    if cil.exists():
        return
    cil.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "etnomapa"})
    cil.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    print("staženo", cil.relative_to(KOREN))


def kanal(soubor, druh):
    a = np.asarray(Image.open(soubor).convert("RGB"), dtype=float) / 255
    if druh == "min":                     # bílý vzor na modré: nejslabší ze složek barvy
        return a.min(axis=2)
    if druh == "cervena":                 # žlutý vzor na modré: žlutá má silnou červenou složku, modrá ne
        return a[..., 0]
    raise ValueError(druh)


def ncc(obl, sab):
    """Normalizovaná vzájemná korelace šablony s oblastí (jen plné překryvy)."""
    t = sab - sab.mean()
    t /= np.sqrt((t ** 2).sum())
    j = np.ones_like(sab)
    s1 = fftconvolve(obl, j[::-1, ::-1], "valid")
    s2 = fftconvolve(obl ** 2, j[::-1, ::-1], "valid")
    var = np.maximum(s2 - s1 ** 2 / sab.size, 1e-9)
    return fftconvolve(obl, t[::-1, ::-1], "valid") / np.sqrt(var)


def otisky(K, sablona, hledat, prah):
    x0, y0, x1, y1 = sablona
    sab = K[y0:y1, x0:x1]
    hx0, hy0, hx1, hy1 = hledat
    c = ncc(K[hy0:hy1, hx0:hx1], sab)
    mx = ndi.maximum_filter(c, size=int(min(sab.shape) * 0.6))
    yy, xx = np.nonzero((c == mx) & (c > prah))
    return np.array([(hx0 + x, hy0 + y) for y, x in zip(yy, xx)], float)


def mrizka(P, o, a, b):
    """Zpřesní mřížku P ≈ o + i·a + j·b metodou nejmenších čtverců."""
    M = np.column_stack([a, b])
    ij = np.round(np.linalg.solve(M, (P - o).T).T)
    A = np.column_stack([np.ones(len(P)), ij])
    kx = np.linalg.lstsq(A, P[:, 0], rcond=None)[0]
    ky = np.linalg.lstsq(A, P[:, 1], rcond=None)[0]
    o, a, b = np.array([kx[0], ky[0]]), np.array([kx[1], ky[1]]), np.array([kx[2], ky[2]])
    odch = np.abs(P - (o + ij[:, :1] * a + ij[:, 1:] * b)).max()
    return o, a, b, odch


def krivky(Z, prah, zvetseni=4, sigma=0.0):
    """Plochy nad prahem jako polygony (v pixelech Z)."""
    Z = ndi.zoom(Z, zvetseni, order=3)
    if sigma:
        Z = ndi.gaussian_filter(Z, sigma * zvetseni)
    pts, offs = contourpy.contour_generator(z=Z, fill_type="OuterOffset").filled(prah, 10.0)
    out = []
    for p, off in zip(pts, offs):
        kruhy = [p[off[i]:off[i + 1]] / zvetseni for i in range(len(off) - 1)]
        if len(kruhy[0]) < 4:
            continue
        g = Polygon(kruhy[0], [k for k in kruhy[1:] if len(k) >= 4]).buffer(0)
        out += [x for x in getattr(g, "geoms", [g]) if not x.is_empty]
    return out


def vektorizuj(klic, v, mezi=None):
    """Dva postupy. Buňka (výchozí): vektorizuje celou opakující se buňku mřížky otisků; tvar patří buňce,
    ve které má těžiště, nebo se u souvislých pruhů buňkou ořízne. Motiv (motiv=True): zprůměruje všechny
    nalezené otisky jednoho drobného motivu (puntík, čárka, kolečko) a rozmístí ho v mřížce změřené na
    fotografii (a, b v pixelech, mrizka_pevna=True je bez zpřesnění). Do slovníku mezi uloží mezivýsledky
    pro ukázku postupu."""
    soubor = FOTKY / f"{v['sbirka'].replace('Ú', 'U')}_{v['inv'].replace(' ', '')}_{v['foto'][-36:-28]}.jpg"
    stahni(v["foto"], soubor)
    K = kanal(soubor, v["kanal"])
    P = otisky(K, v["sablona"], v["hledat"], v.get("prah_shody", 0.45))
    o0 = np.array(v["sablona"][:2], float)
    a, b, odch = np.array(v["a"], float), np.array(v["b"], float), 0.0
    if not v.get("mrizka_pevna"):
        _, a, b, odch = mrizka(P, o0, a, b)
    x0, y0, x1, y1 = v["sablona"]
    if v.get("motiv"):
        okraj = max(x1 - x0, y1 - y0) // 2
        lx, ly, hx, hy = -okraj, -okraj, x1 - x0 + okraj, y1 - y0 + okraj
        stred = np.array([(x1 - x0) / 2, (y1 - y0) / 2])
    else:
        okraj = int(0.6 * max(np.hypot(*a), np.hypot(*b)))
        rohy = np.array([(0, 0), a, b, a + b])
        lx, ly = np.floor(rohy.min(0)).astype(int) - okraj
        hx, hy = np.ceil(rohy.max(0)).astype(int) + okraj
    vyrezy = []
    for x, y in P if v.get("prumer", True) else P[:0]:
        x, y = int(x), int(y)
        if y + ly >= 0 and x + lx >= 0 and y + hy <= K.shape[0] and x + hx <= K.shape[1]:
            vyrezy.append(K[y + ly:y + hy, x + lx:x + hx])
    if not vyrezy:
        vyrezy = [K[y0 + ly:y0 + hy, x0 + lx:x0 + hx]]
    Z = np.mean(vyrezy, axis=0)
    M = np.column_stack([a, b])
    bunka = Polygon([(0, 0), tuple(a), tuple(a + b), tuple(b)])
    tvary = []
    for g in krivky(Z, v["prah"], sigma=v.get("sigma", 0.0)):
        g = affinity.translate(g, lx, ly)                     # počátek = levý horní roh šablony
        if g.area < v.get("min_plocha", 1.5):
            continue
        if v.get("motiv"):                                    # jen tvary otisku uprostřed šablony
            c = np.array(g.centroid.coords[0])
            if 0 <= c[0] < x1 - x0 and 0 <= c[1] < y1 - y0:
                tvary.append(affinity.translate(g, -stred[0], -stred[1]))
            continue
        if v.get("rez", "teziste") == "orez":                 # souvislé pruhy: oříznout buňkou
            g = g.intersection(bunka)
            tvary += [x for x in getattr(g, "geoms", [g]) if x.geom_type == "Polygon" and x.area > 0.5]
            continue
        u, w = np.linalg.solve(M, np.array(g.centroid.coords[0]))
        if 0 <= u < 1 and 0 <= w < 1:                         # tvar patří buňce, ve které má těžiště
            tvary.append(g)
    if mezi is not None:
        mezi.update(soubor=soubor, P=P, a=a.copy(), b=b.copy(), Z=Z, lx=lx, ly=ly, n=len(vyrezy),
                    tvary=list(tvary), stred=stred if v.get("motiv") else np.zeros(2))
    if v.get("svisle"):                                       # fotografie je pootočená: b srovnat do svislice
        uhel = np.degrees(np.arctan2(b[0], b[1]))
        rot = lambda x: affinity.rotate(x, uhel, origin=(0, 0))
        tvary = [rot(g) for g in tvary]
        a, b = (np.array(rot(Polygon([(0, 0), tuple(t), tuple(t * 1.001)])).exterior.coords[1]) for t in (a, b))
    s = v["mm"]
    cesty = []
    for g in tvary:
        g = orient(affinity.scale(g.simplify(0.3), s, -s, origin=(0, 0)), 1.0)
        cesty.append([np.round(np.array(g.exterior.coords), 3).tolist()]
                     + [np.round(np.array(h.coords), 3).tolist() for h in g.interiors])
    print(f"{klic}: {len(P)} otisků, {len(vyrezy)} v průměru, odchylka mřížky {odch:.1f} px, {len(cesty)} tvarů, "
          f"buňka {np.hypot(*a) * s:.1f} × {np.hypot(*b) * s:.1f} mm")
    meta = {k: v[k] for k in ("region", "obec", "ku", "predmet", "sbirka", "inv", "stranka")}
    meta["region_obce"] = region_ku(v["ku"])
    return dict(meta, licence=LICENCE[v["sbirka"]], a=[round(a[0] * s, 4), round(-a[1] * s, 4)],
                b=[round(b[0] * s, 4), round(-b[1] * s, 4)], tvary=cesty)


LICENCE = {"NÚLK": "CC BY-NC 4.0"}
SBIRKY = {"NÚLK": "Národní ústav lidové kultury"}


def region_ku(kod):
    """Podregion katastru podle návrhu (seznamy_obci/navrh_prirazeni_KU.csv)."""
    import csv
    with open(KOREN / "seznamy_obci" / "navrh_prirazeni_KU.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["KOD"]) == kod:
                return r["region"]
    return ""


# ------------------------------------------------------------------------------------------------
# kreslení (používá koncepty.py)
def nacti():
    return json.loads(VYSTUP.read_text(encoding="utf-8"))


def z_regionu(vzor):
    """Pochází kus, podle kterého je vzor nakreslen, z podregionu, který vzor v mapě vyplňuje?"""
    return vzor["region_obce"] == vzor["region"]


def _cesta(vzor, mm_na_jednotku=72 / 25.4):
    from matplotlib.path import Path as MPath
    V, C = [], []
    for tvar in vzor["tvary"]:
        for kruh in tvar:
            k = np.array(kruh) * mm_na_jednotku
            V += k.tolist()
            C += [MPath.MOVETO] + [MPath.LINETO] * (len(k) - 2) + [MPath.CLOSEPOLY]
    return MPath(np.array(V), C)


def _cesta_geometrie(geom):
    from matplotlib.path import Path as MPath
    V, C = [], []
    for p in getattr(geom, "geoms", [geom]):
        for kruh in [p.exterior] + list(p.interiors):
            k = np.asarray(kruh.coords)
            V += k.tolist()
            C += [MPath.MOVETO] + [MPath.LINETO] * (len(k) - 2) + [MPath.CLOSEPOLY]
    return MPath(np.array(V), C)


def vypln(ax, geom, vzor, mm_v_datech, barva, z=3, posun=(0.0, 0.0)):
    """Vyplní plochu geom (souřadnice os ax) vzorem. mm_v_datech = kolik jednotek os je 1 mm papíru
    (v mapě 1 : M je to M / 1000, v ose v milimetrech 1). Buňka se kreslí jako značka, takže PDF a SVG
    obsahují tvar buňky jen jednou."""
    from matplotlib.markers import MarkerStyle
    if geom.is_empty:
        return
    cesta = _cesta(vzor)
    r = np.abs(cesta.vertices).max()
    a = np.array(vzor["a"]) * mm_v_datech
    b = np.array(vzor["b"]) * mm_v_datech
    x0, y0, x1, y1 = geom.bounds
    M = np.column_stack([a, b])
    rohy = np.array([(x0, y0), (x1, y0), (x0, y1), (x1, y1)]) - posun
    ij = np.linalg.solve(M, rohy.T).T
    (i0, j0), (i1, j1) = np.floor(ij.min(0)) - 1, np.ceil(ij.max(0)) + 1
    I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1))
    X = posun[0] + I.ravel() * a[0] + J.ravel() * b[0]
    Y = posun[1] + I.ravel() * a[1] + J.ravel() * b[1]
    dosah = r / (72 / 25.4) * mm_v_datech                     # buňky, které do plochy nezasáhnou, vynechat
    m = shapely.intersects_xy(geom.buffer(dosah), X, Y) if len(X) < 200000 else np.ones(len(X), bool)
    ln, = ax.plot(X[m], Y[m], ls="none", marker=MarkerStyle(cesta), ms=2 * r, mfc=barva, mec="none", mew=0,
                  zorder=z)
    ln.set_clip_path(_cesta_geometrie(geom), ax.transData)
    return ln


def nahled(vzory):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(vzory)
    W, H = 60 * min(n, 4) + 10, 70 * ((n + 3) // 4) + 10
    fig = plt.figure(figsize=(W / 25.4, H / 25.4))
    fig.patch.set_facecolor("#1b2f6e")
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    for k, (klic, v) in enumerate(vzory.items()):
        x, y = 10 + (k % 4) * 60, H - 70 - (k // 4) * 70
        vypln(ax, box(x, y + 10, x + 50, y + 60), v, 1.0, "#fbf8f0")
        ax.text(x, y + 6, f"{v['region']}\n{klic} · {v['obec']}, {v['predmet']}, {v['sbirka']} {v['inv']}",
                color="#fbf8f0", fontsize=5, va="center")
    NAHLED.parent.mkdir(exist_ok=True)
    fig.savefig(NAHLED, dpi=300)
    print("náhled", NAHLED.relative_to(KOREN))


def kresli_postup(klic, v, vzor, m):
    """Jeden obrázek na vzor: 1 fotografie s nalezenými otisky, 2 buňka nebo otisk na fotografii,
    3 průměr otisků (nebo jeden otisk) s křivkami, 4 výsledná kresba zvětšená."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Polygon as MPoly
    foto = np.asarray(Image.open(m["soubor"]).convert("RGB"))
    x0, y0, x1, y1 = v["sablona"]
    o0 = np.array([x0, y0], float)
    fig, ax = plt.subplots(1, 4, figsize=(16, 4.6), gridspec_kw=dict(wspace=0.08))
    fig.patch.set_facecolor("white")
    # 1 fotografie, hledaná rovná část, šablona a nalezené otisky
    ax[0].imshow(foto)
    hx0, hy0, hx1, hy1 = v["hledat"]
    ax[0].add_patch(Rectangle((hx0, hy0), hx1 - hx0, hy1 - hy0, fc="none", ec="#ffd000", lw=1.2, ls="--"))
    ax[0].plot(m["P"][:, 0] + (x1 - x0) / 2, m["P"][:, 1] + (y1 - y0) / 2, "o", ms=2.2, mfc="none", mec="#00e5ff",
               mew=0.6)
    ax[0].add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec="red", lw=1.2))
    ax[0].set_title(f"1  fotografie: hledá se v rovné části (žlutě),\nnalezeno {len(m['P'])} otisků (modře)", fontsize=8)
    # 2 detail: buňka mřížky nebo jeden otisk na fotografii
    lx, ly, Z = m["lx"], m["ly"], m["Z"]
    h, w = Z.shape
    vx, vy = int(x0 + lx), int(y0 + ly)
    ax[1].imshow(foto[max(vy, 0):vy + h, max(vx, 0):vx + w], extent=(lx, lx + w, ly + h, ly))
    if v.get("motiv"):
        ax[1].add_patch(Rectangle((0, 0), x1 - x0, y1 - y0, fc="none", ec="red", lw=1.2))
        ax[1].set_title("2  jeden otisk drobného motivu (červeně)", fontsize=8)
    else:
        a, b = m["a"], m["b"]
        ax[1].add_patch(MPoly([(0, 0), tuple(a), tuple(a + b), tuple(b)], closed=True, fc="none", ec="red", lw=1.2))
        ax[1].set_title(f"2  opakující se buňka vzoru (červeně):\n{np.hypot(*a):.0f} × {np.hypot(*b):.0f} px", fontsize=8)
    # 3 průměr (nebo jeden otisk) a převod na křivky
    ax[2].imshow(Z, cmap="gray", extent=(lx, lx + w, ly + h, ly), vmin=0, vmax=1)
    st = m["stred"]
    for g in m["tvary"]:
        for k in [g.exterior] + list(g.interiors):
            c = np.asarray(k.coords) + st
            ax[2].plot(c[:, 0], c[:, 1], color="red", lw=0.6)
    co = f"průměr {m['n']} otisků" if m["n"] > 1 else "jeden otisk"
    ax[2].set_title(f"3  {co}, jas nad {v['prah']:.2f} → křivky\n({len(m['tvary'])} tvarů, červeně)", fontsize=8)
    # 4 výsledek: buňky vedle sebe, bílá na modré
    zv = 3.0
    ax[3].set_facecolor("#1b2f6e")
    ax[3].set_xlim(0, 40); ax[3].set_ylim(0, 40); ax[3].set_aspect("equal")
    vetsi = dict(vzor, a=[q * zv for q in vzor["a"]], b=[q * zv for q in vzor["b"]],
                 tvary=[[[[x * zv, y * zv] for x, y in kruh] for kruh in t] for t in vzor["tvary"]])
    fig.canvas.draw()                                         # rozměr os po rozvržení: kolik jednotek je 1 mm
    sirka_mm = ax[3].get_window_extent().width / fig.dpi * 25.4
    vypln(ax[3], box(0, 0, 40, 40), vetsi, 40 / sirka_mm, "#fbf8f0")
    ax[3].set_title(f"4  výsledek ({zv:.0f}× zvětšeno; buňka v mapě\n"
                    f"{np.hypot(*vzor['a']):.1f} × {np.hypot(*vzor['b']):.1f} mm)", fontsize=8)
    for q in ax:
        q.set_xticks([]); q.set_yticks([])
    fig.suptitle(f"{klic}: {v['region']} – vzor podle předmětu {v['predmet']}, {v['obec']}, {SBIRKY[v['sbirka']]}, "
                 f"inv. č. {v['inv']} ({LICENCE[v['sbirka']]})", fontsize=10, y=1.0)
    POSTUP.mkdir(parents=True, exist_ok=True)
    fig.savefig(POSTUP / f"{klic}.png", dpi=110, bbox_inches="tight")
    plt.close(fig)


def postup_html(vzory):
    radky = []
    for klic, v in vzory.items():
        z = VZORY[klic]
        pozn = "" if z_regionu(v) else f" Kus je z podregionu {v['region_obce']}; vlastní kus se nenašel."
        druh = ("drobný motiv: zprůměrované otisky, rozmístění v mřížce změřené na fotografii" if z.get("motiv")
                else "celá buňka vzoru z jednoho místa, kde látka leží rovně")
        radky.append(f"""<h2>{v['region']}: {v['predmet']}, {v['obec']}</h2>
<p>{SBIRKY[v['sbirka']]}, inv. č. {v['inv']}, licence {v['licence']},
<a href="{v['stranka']}">stránka předmětu v eSbírkách</a>. Postup: {druh}.{pozn}</p>
<p><img src="{klic}.png" alt="{klic}"></p>""")
    (POSTUP / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="cs"><head><meta charset="utf-8"><title>Jak vznikly vzory modrotisku</title>
<style>body{{font-family:sans-serif;max-width:1800px;margin:2em auto;padding:0 1em;color:#222}}
img{{max-width:100%;border:1px solid #ccc}} h2{{margin-top:2em}}</style></head><body>
<h1>Jak vznikly vzory modrotisku v konceptu I</h1>
<p>Každý vzor je kresba podle fotografie modrotiskové sukně nebo zástěry ze sbírky NÚLK (eSbírky).
Na fotografii se v rovné části látky vyhledají všechny otisky téhož vzoru (modrotisk se tiskl stále
stejnou formou). Z jejich polohy vyjde velikost opakující se buňky. U velkých vzorů se na křivky převede jedna celá
buňka, u drobných motivů průměr všech otisků; za vzor se považuje všechno, co je světlejší než zvolený práh.
Výsledná buňka se v mapě opakuje jako dlaždice. Fotografie a výřezy z nich zůstávají jen místně.</p>
<p>Celá mapa: <a href="../../../koncepty/koncept_I_modrotiskova.png">koncept_I_modrotiskova.png</a>,
všechny vzory vedle sebe: <a href="../../../koncepty/modrotisk_vzory.png">modrotisk_vzory.png</a>,
seznam fotografií: <a href="../ZDROJE.md">ZDROJE.md</a>, postup v kódu: skripty/modrotisk.py.</p>
{''.join(radky)}
</body></html>
""", encoding="utf-8")
    print("postup", (POSTUP / "index.html").relative_to(KOREN))


def main():
    vzory = json.loads(VYSTUP.read_text(encoding="utf-8")) if VYSTUP.exists() else {}
    for klic in sys.argv[1:] or list(VZORY):
        mezi = {}
        vzory[klic] = vektorizuj(klic, VZORY[klic], mezi)
        kresli_postup(klic, VZORY[klic], vzory[klic], mezi)
    vzory = {k: vzory[k] for k in VZORY if k in vzory}
    VYSTUP.write_text(json.dumps(vzory, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    nahled(vzory)
    postup_html(vzory)


if __name__ == "__main__":
    main()
