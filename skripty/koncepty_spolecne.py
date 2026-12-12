"""Společné funkce pro koncepty mapy Slovácka (načtení podkladu, popisky, reliéf, ornamenty)."""
from pathlib import Path
import math
import numpy as np
import geopandas as gpd
import shapely
from shapely.geometry import Polygon, MultiPolygon, box
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.colors import LightSource, to_rgb
from matplotlib.patches import Rectangle, Polygon as MplPolygon
from pyproj import Transformer

ROOT = Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "koncepty"
TM = "+proj=tmerc +lat_0=48.95 +lon_0=17.45 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
LL2TM = Transformer.from_crs(4326, TM, always_xy=True)
plt.rcParams.update({"svg.fonttype": "none", "pdf.fonttype": 42, "axes.unicode_minus": False})

REGIONY = ["Podluží", "Hanácké Slovácko", "Kyjovsko", "Strážnicko", "Uherskohradišťsko",
           "Uherskobrodsko", "Horňácko", "Moravské Kopanice", "Luhačovské Zálesí"]
LEGENDA = ["Horňácko", "Moravské Kopanice", "Hanácké Slovácko", "Kyjovsko", "Strážnicko",
           "Uherskobrodsko", "Uherskohradišťsko", "Podluží", "Luhačovské Zálesí"]
DOLNACKO = {"Kyjovsko", "Strážnicko", "Uherskobrodsko", "Uherskohradišťsko"}

# okolní oblasti (lon, lat, text, stát)
OKOLI = [
    (17.30, 49.285, "HANÁ", "CZ"), (18.02, 49.235, "VALAŠSKO", "CZ"), (16.78, 49.17, "BRNĚNSKO", "CZ"),
    (16.62, 48.90, "MIKULOVSKO", "CZ"), (17.22, 48.66, "ZÁHORIE", "SK"),
    (17.66, 48.735, "MYJAVSKÉ\nKOPANICE", "SK"), (18.02, 48.90, "POVAŽIE", "SK"),
    (16.78, 48.62, "WEINVIERTEL", "AT"),
]
STATY_POPIS = [(17.62, 48.635, "S L O V E N S K O"), (16.60, 48.66, "R A K O U S K O")]


def mm(v):
    return v / 25.4


def nacti(zjednoduseni=35):
    """Načte podklad; KÚ a obce zjednoduší jako souvislé pokrytí (sdílené hranice zůstanou shodné)."""
    g = ROOT / "gis/podklad_mapy_TM.gpkg"
    D = {v: gpd.read_file(g, layer=v) for v in
         ["ku", "obce", "okresy", "staty", "reky", "nadrze", "silnice", "zeleznice", "sidla", "vrcholy"]}
    for v in ("ku", "obce", "sidla"):
        for c in D[v].columns:
            if D[v][c].dtype == object:
                D[v][c] = D[v][c].fillna("")
    for v in ("ku", "obce"):
        try:
            D[v]["geometry"] = shapely.coverage_simplify(D[v].geometry.values, zjednoduseni)
        except Exception as e:  # pragma: no cover
            print("coverage_simplify selhalo:", e)
            D[v]["geometry"] = D[v].geometry.simplify(zjednoduseni * 0.6)
    D["reky"]["geometry"] = D["reky"].geometry.simplify(25)
    D["nadrze"]["geometry"] = D["nadrze"].geometry.simplify(20)
    ku = D["ku"]
    sl = ku[ku["region"] != ""]
    reg = sl.dissolve("region", as_index=False)[["region", "geometry"]]
    reg["geometry"] = reg.geometry.buffer(1).buffer(-1)
    D["regiony"] = reg.set_index("region").loc[REGIONY].reset_index()
    D["podoblasti"] = sl.dissolve(["region", "podoblast"], as_index=False)[["region", "podoblast", "geometry"]]
    D["obrys"] = sl.geometry.buffer(1).union_all().buffer(-1)
    pr = sl[sl["prechod"] != ""]
    D["prechod"] = pr.geometry.buffer(1).union_all().buffer(-1)              # vše, co se kreslí šrafou
    D["prechod_reg"] = {r: g.geometry.buffer(1).union_all().buffer(-1) for r, g in pr.groupby("region")}
    D["nove45"] = pr[pr["prechod"] == "po roce 1945"].geometry.buffer(1).union_all().buffer(-1)
    D["prechod_pas"] = pr[pr["prechod"] != "po roce 1945"].geometry.buffer(1).union_all().buffer(-1)
    if "okrsek" not in sl.columns:
        sl = sl.assign(okrsek="")
    D["okrsky"] = sl[sl["okrsek"] != ""].dissolve("okrsek", aggfunc="first", as_index=False)[["okrsek", "region", "geometry"]]
    D["sporne"] = sl[sl["sporne"] != ""]
    z = np.load(ROOT / "gis/relief_TM.npz")
    D["dem"], D["dem_extent"], D["dem_krok"] = z["dem"], z["extent"], float(z["krok"])
    D["cz"] = D["staty"][D["staty"]["kod"] == "CZ"].geometry.union_all()
    return D


def osy_mapy(fig, rect_mm, stred, meritko, ramecek=None, zorder=1):
    """Osy mapy: rect_mm = (x, y, šířka, výška) v mm od levého dolního rohu; měřítko 1 : meritko."""
    W, H = fig.get_size_inches() * 25.4
    x, y, w, h = rect_mm
    ax = fig.add_axes([x / W, y / H, w / W, h / H], zorder=zorder)
    hw, hh = w / 1000 * meritko / 2, h / 1000 * meritko / 2
    ax.set_xlim(stred[0] - hw, stred[0] + hw)
    ax.set_ylim(stred[1] - hh, stred[1] + hh)
    ax.set_autoscale_on(False)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(ramecek is not None)
        if ramecek:
            s.set_linewidth(ramecek.get("lw", 0.6)); s.set_edgecolor(ramecek.get("barva", "k"))
    return ax


def osy_volne(fig, rect_mm=None, zorder=5):
    """Průhledné osy v milimetrech přes celou stránku (pro legendu, titul, rámy)."""
    W, H = fig.get_size_inches() * 25.4
    if rect_mm is None:
        rect_mm = (0, 0, W, H)
    x, y, w, h = rect_mm
    ax = fig.add_axes([x / W, y / H, w / W, h / H], zorder=zorder)
    ax.set_xlim(x, x + w); ax.set_ylim(y, y + h)
    ax.set_autoscale_on(False); ax.axis("off"); ax.patch.set_alpha(0)
    return ax


def kresli(gdf, ax, **kw):
    if gdf is None:
        return
    if not isinstance(gdf, (gpd.GeoDataFrame, gpd.GeoSeries)):
        gdf = gpd.GeoSeries([gdf] if not isinstance(gdf, (list, tuple)) else list(gdf))
    gdf = gdf[~gdf.geometry.is_empty] if isinstance(gdf, gpd.GeoDataFrame) else gdf[~gdf.is_empty]
    if len(gdf) == 0:
        return
    gdf.plot(ax=ax, aspect=None, **kw)


def okno(ax):
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    return box(x0, y0, x1, y1)


# ----------------------------------------------------------------- tvary

def vyhlad(geom, r):
    """Zaoblí tvar (otevření + uzavření kruhem o poloměru r)."""
    return geom.buffer(r).buffer(-2 * r).buffer(r)


def vyhlad2(geom, r):
    """Zaoblí tvar, ale neodtrhne úzké výběžky (nejdřív uzavření, pak mírné otevření)."""
    return geom.buffer(r).buffer(-r).buffer(-r * 0.3).buffer(r * 0.3)


# ----------------------------------------------------------------- reliéf

def stinovani(D, podvzorek=2, prevyseni=6.0, az=315, alt=45, vyhlazeni=1.2):
    from scipy.ndimage import gaussian_filter
    dem = D["dem"][::podvzorek, ::podvzorek]
    if vyhlazeni:
        dem = gaussian_filter(dem, vyhlazeni)
    krok = D["dem_krok"] * podvzorek
    hs = LightSource(azdeg=az, altdeg=alt).hillshade(np.flipud(dem), vert_exag=prevyseni, dx=krok, dy=krok)
    return np.flipud(hs), dem


def stin_rgba(hs, sila_stinu=0.55, sila_svetla=0.35, barva_stinu=(0.15, 0.12, 0.10)):
    """Poloprůhledná vrstva stínů a světel, která se pokládá přes barevné plochy."""
    rgba = np.zeros(hs.shape + (4,), dtype="float32")
    stin = np.clip(0.72 - hs, 0, 1)
    svetlo = np.clip(hs - 0.72, 0, 1)
    rgba[..., :3] = np.where(stin[..., None] > 0, np.array(barva_stinu), 1.0)
    rgba[..., 3] = np.clip(stin * sila_stinu * 2.2 + svetlo * sila_svetla * 3.0, 0, 0.85)
    return rgba


# ----------------------------------------------------------------- popisky

HALO = lambda barva="white", lw=1.2, alpha=0.9: [pe.withStroke(linewidth=lw, foreground=barva, alpha=alpha)]

ZKRATKY = [(" nad ", " n. "), (" pod ", " p. "), ("Uherské ", "Uh. "), ("Uherský ", "Uh. "),
           ("Moravská ", "Mor. "), ("Moravský ", "Mor. "), ("Moravské ", "Mor. "),
           ("Ostrožská ", "Ostr. "), ("Veličkou", "Vel."), ("Moravou", "Mor."), ("Lopeníkem", "Lop."),
           ("Olšavou", "Olš."), ("Vláří", "Vl.")]


def zkrat(n):
    for a, b in ZKRATKY:
        n = n.replace(a, b)
    return n


class Popisovac:
    """Hladové umísťování popisků bez překryvů (v obrazovkových souřadnicích)."""
    POZICE = [(1, 0, "left", "center"), (1, 1, "left", "bottom"), (1, -1, "left", "top"),
              (-1, 0, "right", "center"), (0, 1, "center", "bottom"), (0, -1, "center", "top"),
              (-1, 1, "right", "bottom"), (-1, -1, "right", "top")]

    def __init__(self, ax, pad=0.8):
        self.ax = ax
        self.r = ax.figure.canvas.get_renderer()
        self.boxes = np.empty((0, 4))
        self.zakaz = []
        self.pad = pad
        bb = ax.get_window_extent(self.r)
        self.axbb = (bb.x0, bb.y0, bb.x1, bb.y1)

    def volno(self, b, uvnitr=True):
        if uvnitr and (b[0] < self.axbb[0] or b[1] < self.axbb[1] or b[2] > self.axbb[2] or b[3] > self.axbb[3]):
            return False
        B = self.boxes
        if len(B) == 0:
            return True
        return not np.any((B[:, 0] < b[2]) & (B[:, 2] > b[0]) & (B[:, 1] < b[3]) & (B[:, 3] > b[1]))

    def zaber(self, b):
        self.boxes = np.vstack([self.boxes, b])

    def zaber_bod(self, x, y, r_pt):
        px, py = self.ax.transData.transform((x, y))
        r = r_pt * self.ax.figure.dpi / 72
        self.zaber((px - r, py - r, px + r, py + r))

    def zaber_mm(self, axv, x, y, w, h):
        (x0, y0), (x1, y1) = axv.transData.transform([(x, y), (x + w, y + h)])
        self.zaber((x0, y0, x1, y1))
        self.zakaz.append((x0, y0, x1, y1))

    def _bb(self, t):
        bb = t.get_window_extent(self.r)
        p = self.pad * self.ax.figure.dpi / 72
        return (bb.x0 - p, bb.y0 - p, bb.x1 + p, bb.y1 + p)

    def u_bodu(self, x, y, text, odstup=2.2, nutny=False, **kw):
        for dx, dy, ha, va in self.POZICE:
            t = self.ax.annotate(text, (x, y), xytext=(dx * odstup, dy * odstup), textcoords="offset points",
                                 ha=ha, va=va, annotation_clip=True, **kw)
            b = self._bb(t)
            if self.volno(b):
                self.zaber(b)
                return t
            t.remove()
        if nutny:
            dx, dy, ha, va = self.POZICE[0]
            t = self.ax.annotate(text, (x, y), xytext=(dx * odstup, dy * odstup), textcoords="offset points",
                                 ha=ha, va=va, annotation_clip=True, **kw)
            b = self._bb(t)
            if any(z[0] < b[2] and z[2] > b[0] and z[1] < b[3] and z[3] > b[1] for z in self.zakaz):
                t.remove()
                return None
            self.zaber(b)
            return t
        return None

    def volny(self, x, y, text, zabrat=True, jen_kdyz_volno=False, **kw):
        t = self.ax.text(x, y, text, ha=kw.pop("ha", "center"), va=kw.pop("va", "center"), clip_on=True, **kw)
        b = self._bb(t)
        if jen_kdyz_volno and not self.volno(b, uvnitr=True):
            t.remove()
            return None
        if zabrat:
            self.zaber(b)
        return t


# popisky, které se kreslí vždy (i v konceptech bez popisků okrsků)
POPISY_NUTNE = ("moravští Charváti",)
# regiony, které jsou celé přechodnou oblastí (do legend)
PRECHODNE_REGIONY = {"Luhačovské Zálesí": ("přechodná oblast", "přechodná oblast mezi Slováckem, Valašskem a Hanou")}


def popisy_okrsku(P, ax, D, font="Open Sans", barva=lambda r: "#333", fs=5.2, vynech=("Strání a Březová",), jen=None,
                  posun=(0, 0), zalomit=False, **kw):
    """Malé kurzivní popisky okrsků (Veselsko, Ostrožsko, Bzenecko…) uprostřed jejich plochy; jen kde je volno.
    Popisky z POPISY_NUTNE se kreslí vždy a jako první; `jen` omezí výběr na vyjmenované.
    `posun` (m) odsune popisek od středu plochy, `zalomit` rozdělí víceslovný popisek na dva řádky."""
    if zalomit:
        kw.setdefault("linespacing", 0.95)
    out = []
    radky = sorted(D["okrsky"].itertuples(), key=lambda r: r.okrsek not in POPISY_NUTNE)
    for r in radky:
        if r.okrsek in vynech or (jen is not None and r.okrsek not in jen):
            continue
        cx, cy, _ = stred_regionu(r.geometry)
        t = P.volny(cx + posun[0], cy + posun[1], r.okrsek.replace(" ", "\n", 1) if zalomit else r.okrsek, fontsize=fs,
                    family=font, style="italic", color=barva(r.region), jen_kdyz_volno=r.okrsek not in POPISY_NUTNE, **kw)
        if t is not None:
            out.append(t)
    return out


def sirka_mm(axv, t):
    """Šířka vykresleného textu v jednotkách os (u volných os milimetry)."""
    bb = t.get_window_extent(axv.figure.canvas.get_renderer())
    (x0, _), (x1, _) = axv.transData.inverted().transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
    return x1 - x0


# ------------------------------------------------------------------ tiráž: zdroje dat a licence
# Povinná uvedení zdrojů podle licencí:
# ČÚZK „ČÚZK, rok“ + CC BY 4.0 + popis úprav; Copernicus čl. 6(b) doslova + věta o vyloučení odpovědnosti (6c);
# OSM „OpenStreetMap“ + ODbL + vypsaná adresa openstreetmap.org/copyright. Vodstvo je od 12. 12. 2026 ze ZABAGED
# (ČÚZK) místo DIBAVOD a okolní státy z RÚIAN + OSM místo Eurostat GISCO.
# Odkazy na licence a podmínky, odvozená data z OSM (ODbL 4.6) a autoři fotografií předloh ornamentů jsou na webu
# v oddílu #licence (CC BY 4.0, čl. 3(a)(2) dovoluje splnit uvedení odkazem na stránku s těmito údaji).
WEB = "etnomapa.kosarky.cz"
ZDROJE_DAT = ("Podkladová data: ČÚZK, 2026 (RÚIAN a ZABAGED®, licence CC BY 4.0; upraveno: výběr území, generalizace, "
              "převod zobrazení) · "
              "mapová data z OpenStreetMap, licence ODbL, openstreetmap.org/copyright · reliéf: produced using Copernicus "
              "WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by "
              "the European Union and ESA; all rights reserved. Organizace odpovědné za program Copernicus nenesou "
              "odpovědnost za jakékoli užití Copernicus WorldDEM-30.")
LICENCE_MAPY = (f"Mapa © 2026 Etnomapa Slovácka, licence CC BY-NC 4.0. Odkazy na licence a podmínky ČÚZK, odvozená data "
                f"z OpenStreetMap a postup jejich vzniku, autoři předloh ornamentů: {WEB}/#licence")
ZDROJE = ZDROJE_DAT + " · " + LICENCE_MAPY


def zalom(ax, text, sirka, fs, **kw):
    """Rozdělí text na řádky, které se vejdou do šířky `sirka` (jednotky os, u volných os mm); měří skutečné písmo."""
    slova = text.split(" ")
    radky, akt = [], ""
    # měří se písmem 10× větším: u drobného písma by zaokrouhlení na pixely šířku podhodnotilo
    t = ax.text(0, 0, "", fontsize=fs * 10, **kw)
    for sl in slova:
        zk = (akt + " " + sl).strip()
        t.set_text(zk)
        if akt and sirka_mm(ax, t) / 10 > sirka:
            radky.append(akt)
            akt = sl
        else:
            akt = zk
    if akt:
        radky.append(akt)
    t.remove()
    return radky


def blok(ax, x, y, text, sirka, fs, ha="left", va="bottom", lh=1.3, **kw):
    """Zalomený blok textu; vrátí jeho výšku v jednotkách os."""
    t = ax.text(x, y, "\n".join(zalom(ax, text, sirka, fs, **{k: v for k, v in kw.items() if k in ("family", "weight", "style")})),
                fontsize=fs, ha=ha, va=va, multialignment=ha, linespacing=lh, **kw)
    bb = t.get_window_extent(ax.figure.canvas.get_renderer())
    (_, y0), (_, y1) = ax.transData.inverted().transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
    return abs(y1 - y0)


def stred_regionu(geom):
    """Střed největší vepsané kružnice a její poloměr."""
    if geom.geom_type == "MultiPolygon":
        geom = max(geom.geoms, key=lambda g: g.area)
    l = shapely.maximum_inscribed_circle(geom, tolerance=200)
    (cx, cy), (bx, by) = l.coords[0], l.coords[1]
    return cx, cy, math.hypot(bx - cx, by - cy)


def uhel_regionu(geom):
    """Úhel delší osy opsaného obdélníku (pro natočení názvu), v rozsahu -40..40°."""
    r = geom.minimum_rotated_rectangle
    c = list(r.exterior.coords)
    e = max(((c[i], c[i + 1]) for i in range(4)), key=lambda p: math.dist(p[0], p[1]))
    a = math.degrees(math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]))
    while a > 90: a -= 180
    while a < -90: a += 180
    return max(-40, min(40, a)) if abs(a) < 65 else 0.0


# ----------------------------------------------------------------- měřítko, růžice

def meritko_graficke(axv, x, y, meritko, km=(0, 10, 20, 30), vyska=1.6, barva="k", font="Open Sans", fs=6,
                     svetla="white", zorder=9, popis_meritka=True):
    """Grafické měřítko v osách v milimetrech."""
    for i in range(len(km) - 1):
        x0 = x + km[i] * 1e6 / meritko
        w = (km[i + 1] - km[i]) * 1e6 / meritko
        axv.add_patch(Rectangle((x0, y), w, vyska, fc=barva if i % 2 == 0 else svetla, ec=barva, lw=0.5,
                                zorder=zorder))
    for k in km:
        axv.text(x + k * 1e6 / meritko, y + vyska + 0.9, f"{k}", ha="center", va="bottom", fontsize=fs,
                 family=font, color=barva, zorder=zorder)
    axv.text(x + km[-1] * 1e6 / meritko + 2.4, y + vyska + 0.9, "km", ha="left", va="bottom", fontsize=fs,
             family=font, color=barva, zorder=zorder)
    if popis_meritka:
        axv.text(x, y - 1.2, f"1 : {int(round(meritko, -3)):,}".replace(",", " ") + " (při tisku A3; na A0 2,83× větší)",
                 ha="left", va="top", fontsize=fs * 0.8, family=font, color=barva, zorder=zorder)


def nazev_regionu(P, ax, geom, text, meritko, font="Open Sans", barva="#222", max_fs=15, min_fs=5.2, natocit=True,
                  sirka_znaku=0.66, proklad=True, **kw):
    """Název regionu uvnitř plochy; velikost písma podle místa. Vrací text."""
    cx, cy, r = stred_regionu(geom)
    a = uhel_regionu(geom) if natocit else 0.0
    ar = math.radians(a)
    from shapely.geometry import LineString
    cara = LineString([(cx - 1e5 * math.cos(ar), cy - 1e5 * math.sin(ar)), (cx + 1e5 * math.cos(ar), cy + 1e5 * math.sin(ar))])
    pr = cara.intersection(geom.buffer(0))
    if pr.geom_type == "MultiLineString":
        pr = min(pr.geoms, key=lambda g: g.distance(shapely.Point(cx, cy)))
    L_mm = pr.length / meritko * 1000 * 0.82
    radky = text.split("\n")
    n = max(len(t) for t in radky)
    txt = "\n".join("\u2009".join(t) for t in radky) if proklad else text
    fs = L_mm / (n * sirka_znaku * (1.28 if proklad else 1.0) * 0.3528)
    fs_h = (2 * r / meritko * 1000 * 0.80) / (len(radky) * 1.15 * 0.3528)
    fs = max(min_fs, min(max_fs, fs, fs_h))
    mid = pr.interpolate(0.5, normalized=True)
    x, y = (cx + mid.x) / 2, (cy + mid.y) / 2
    return P.volny(x, y, txt, fontsize=fs, family=font, color=barva, rotation=a, rotation_mode="anchor",
                   linespacing=1.05, **kw)


def ruzice(axv, x, y, r, barva="#3b2a1a", svetla="#f1e6c8", font="P052", fs=8):
    for k in range(8):
        a = math.radians(90 - k * 45)
        rr = r if k % 2 == 0 else r * 0.58
        for strana, fc in ((-1, barva), (1, svetla)):
            a2 = a + strana * math.radians(22.5)
            axv.add_patch(MplPolygon([(x, y), (x + rr * math.cos(a), y + rr * math.sin(a)),
                                      (x + r * 0.2 * math.cos(a2), y + r * 0.2 * math.sin(a2))],
                                     closed=True, fc=fc, ec=barva, lw=0.4))
    axv.text(x, y + r + 1.2, "S", ha="center", va="bottom", fontsize=fs, family=font, color=barva, style="italic")


def papir(shape=(400, 560), seed=3, svetla="#f4ead0", tmava="#e2cfa2", vineta=0.35):
    """Textura starého papíru (RGB pole)."""
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    n = gaussian_filter(rng.normal(size=shape), 18) * 9 + gaussian_filter(rng.normal(size=shape), 3) * 1.2
    n = (n - n.min()) / (n.max() - n.min())
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    d = np.hypot((xx / shape[1] - 0.5) * 2, (yy / shape[0] - 0.5) * 2) / 1.414
    t = np.clip(n * 0.75 + d ** 2.2 * vineta * 2, 0, 1)[..., None]
    return np.array(to_rgb(svetla)) * (1 - t) + np.array(to_rgb(tmava)) * t


def uloz(fig, jmeno, dpi=220):
    OUTDIR.mkdir(exist_ok=True)
    for a in fig.axes:
        a.set_xlabel(""); a.set_ylabel("")
    fig.savefig(OUTDIR / f"{jmeno}.png", dpi=dpi)
    fig.savefig(OUTDIR / f"{jmeno}.pdf", dpi=300)
    fig.savefig(OUTDIR / f"{jmeno}.svg", dpi=300)
    plt.close(fig)
    print("uloženo", jmeno)
