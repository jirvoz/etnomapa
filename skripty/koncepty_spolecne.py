"""Společné funkce pro vykreslení map (načtení podkladu, popisky, reliéf, tiráž).

Všechno, čím se mapy liší, je v mapy/<kód>/mapa.py; funkce to berou z `D["mapa"]` (viz `nacti`).
"""
import math
import numpy as np
import geopandas as gpd
import shapely
from shapely import affinity
from shapely.geometry import box, Point
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.colors import LightSource, to_rgb
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon as MplPolygon
from matplotlib.text import Text

# bez hintingu má text v PNG stejnou šířku jako v PDF a SVG (jinak se u drobného písma liší až o 5 %)
plt.rcParams.update({"svg.fonttype": "none", "pdf.fonttype": 42, "axes.unicode_minus": False, "text.hinting": "no_hinting"})

# Nejmenší písmo na listu (body), aby se dalo přečíst i vytištěné na A3 běžnou kancelářskou tiskárnou; platí pro popisky,
# legendu i tiráž. `uloz` na menší písmo upozorní.
MIN_PISMO = 5.0


def mm(v):
    return v / 25.4


def nacti(mapa, zjednoduseni=35, sloupec="region", regiony=None):
    """Načte podklad mapy (nastavení `mapa` z katalog.py je pak v `D["mapa"]`); KÚ a obce zjednoduší jako souvislé
    pokrytí (sdílené hranice zůstanou shodné). Mapa s více členěními téhož území řekne, které se má kreslit: `sloupec`
    vrstvy ku a k němu seznam `regiony` (jinak REGIONY z mapa.py)."""
    D = {v: gpd.read_file(mapa.PODKLAD, layer=v) for v in
         ["ku", "obce", "okresy", "staty", "reky", "nadrze", "silnice", "zeleznice", "sidla", "vrcholy"]}
    D["mapa"] = mapa
    for v in ("ku", "obce", "sidla"):
        for c in D[v].columns:
            if D[v][c].dtype == object:
                D[v][c] = D[v][c].fillna("")
    regiony = regiony or mapa.REGIONY
    if sloupec != "region":
        D["ku"]["region"] = D["ku"][sloupec]
        D["ku"]["podoblast"] = D["ku"]["okrsek"] = D["ku"]["prechod"] = ""
        j = gpd.sjoin(D["sidla"][["geometry"]], D["ku"][["region", "geometry"]], how="left", predicate="within")
        D["sidla"]["region"] = j["region"][~j.index.duplicated()].fillna("")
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
    D["regiony"] = reg.set_index("region").loc[regiony].reset_index()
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
    z = np.load(mapa.RELIEF)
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
        self.nazvy = []                                      # plochy velkých názvů, kterým se popisky raději vyhnou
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

    def zaber_nazev(self, t, uhel, pevne=True):
        """Zabere plochu velkého názvu `t`, který se teprve natočí o `uhel`: pevně (po kouscích podél textu, aby šikmý
        název nezabral celý opsaný obdélník), nebo jen jako místo, kterému se `rozmisti` raději vyhne."""
        bb = t.get_window_extent(self.r)
        stred = ((bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2)
        dole = bb.y0 + 0.2 * t.get_fontsize() * self.ax.figure.dpi / 72      # názvy jsou verzálkami, pod účaří nic není
        if not pevne:
            self.nazvy.append(affinity.rotate(box(bb.x0, dole, bb.x1, bb.y1), uhel, origin=stred))
            return
        x = np.linspace(bb.x0, bb.x1, max(1, round(bb.width / bb.height * 4)) + 1 if abs(uhel) > 1 else 2)
        for a, b in zip(x, x[1:]):
            self.zaber(affinity.rotate(box(a, dole, b, bb.y1), uhel, origin=stred).bounds)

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


    def _rozmer(self, text, kw):
        """Šířka a výška textu v obrazovkových bodech; měří se písmem 10× větším, u drobného by zaokrouhlení
        na pixely výsledek zkreslilo."""
        pismo = {k: v for k, v in kw.items() if k in ("family", "weight", "style", "linespacing")}
        t = self.ax.text(0, 0, text, fontsize=kw["fontsize"] * 10, transform=None, **pismo)
        bb = t.get_window_extent(self.r)
        t.remove()
        return bb.width / 10, bb.height / 10

    # polohy popisku u značky pro `rozmisti`: (vodorovně, svisle, posun podél značky v násobcích šířky, cena)
    POLOHY = [(1, 0, 0, 0.0), (1, 1, 0, 0.15), (1, -1, 0, 0.2), (-1, 0, 0, 0.3), (0, 1, 0, 0.35), (0, -1, 0, 0.4),
              (-1, 1, 0, 0.4), (-1, -1, 0, 0.45), (0, 1, 0.25, 0.4), (0, 1, -0.25, 0.45), (0, -1, 0.25, 0.45),
              (0, -1, -0.25, 0.5)]

    def rozmisti(self, polozky, cas=60):
        """Rozmístí všechny popisky najednou tak, aby se nepřekrývaly a nezakrývaly cizí značky, co nejvíc jich bylo
        popsaných a stály v co nejlepších polohách (celočíselná úloha, řeší HiGHS ze scipy).

        Položka je slovník: `texty` [(text, cena)] jsou podoby popisku od nejlepší, `kw` parametry písma, `vaha` cena
        za vynechání. Popisek u značky má `bod` (x, y v m), `znacka` (průměr v bodech), `odstup` (body) a může mít
        `oblast`, ze které nemá přesahovat (`cena_presahu` za celý popisek mimo ni). Se `stala=True` se značka kreslí,
        i když se popisek nevejde, a jiný popisek ji proto nikdy nezakryje. Popisek plochy má místo bodu `stredy`
        [(x, y, cena)].
        Vrací seznam vykreslených textů (None = nevešel se) ve stejném pořadí."""
        from scipy.optimize import milp, LinearConstraint, Bounds
        from scipy.sparse import coo_matrix
        ax, px = self.ax, self.ax.figure.dpi / 72
        pad = self.pad * px / 2                              # mezi dvěma popisky se okraje sečtou
        kand, obdelniky, ceny, cisla = [], [], [], []        # (položka, text, argumenty kresby), obdélník, cena
        znacky, znacky_cisla = [], []
        for n, q in enumerate(polozky):
            bod = "bod" in q
            if bod:
                sx, sy = ax.transData.transform(q["bod"])
                rz = q["znacka"] / 2 * px
                if q.get("stala"):
                    znacky.append((sx - rz, sy - rz, sx + rz, sy + rz)); znacky_cisla.append(n)
            for text, cena in q["texty"]:
                w, h = self._rozmer(text, q["kw"])
                if not bod:
                    for x, y, c in q["stredy"]:
                        cx, cy = ax.transData.transform((x, y))
                        obdelniky.append((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
                        kand.append((n, text, dict(xy=(x, y), xytext=(0, 0), ha="center", va="center")))
                        ceny.append(cena + c); cisla.append(n)
                    continue
                for dal, cena_dal in ((0.0, 0.0), (1.5, 0.7)):
                    o = q["odstup"] + dal
                    for dx, dy, posun, c in self.POLOHY:
                        ox, oy = dx * o * px + posun * w, dy * o * px
                        x0 = sx + ox - {1: 0, 0: w / 2, -1: w}[dx]
                        y0 = sy + oy - {1: 0, 0: h / 2, -1: h}[dy]
                        b = (x0, y0, x0 + w, y0 + h)
                        if not q.get("stala"):               # značka se kreslí jen s popiskem: patří k jeho ploše
                            b = (min(b[0], sx - rz), min(b[1], sy - rz), max(b[2], sx + rz), max(b[3], sy + rz))
                        obdelniky.append(b)
                        kand.append((n, text, dict(xy=q["bod"], xytext=(ox / px, oy / px),
                                                   ha={1: "left", 0: "center", -1: "right"}[dx],
                                                   va={1: "bottom", 0: "center", -1: "top"}[dy])))
                        ceny.append(cena + cena_dal + c); cisla.append(n)
        B, ceny, cisla = np.array(obdelniky), np.array(ceny), np.array(cisla)
        B = B + np.array([-pad, -pad, pad, pad])

        def prekryvy(C):
            """Dvojice (kandidát, obdélník z C), které se překrývají."""
            i, j = shapely.STRtree(shapely.box(*np.asarray(C).T)).query(shapely.box(*B.T), predicate="intersects")
            return i, j

        ok = (B[:, 0] > self.axbb[0]) & (B[:, 1] > self.axbb[1]) & (B[:, 2] < self.axbb[2]) & (B[:, 3] < self.axbb[3])
        if len(self.boxes):
            ok[prekryvy(self.boxes)[0]] = False
        if znacky:
            zc = np.array(znacky_cisla)
            i, j = prekryvy(znacky)
            ok[i[cisla[i] != zc[j]]] = False
            # těsně vedle cizí značky by nebylo jasné, ke které popisek patří
            i, j = prekryvy(np.array(znacky) + 1.1 * px * np.array([-1, -1, 1, 1]))
            blizko = np.unique(i[cisla[i] != zc[j]])
            ceny[blizko] += 0.4
        r = shapely.box(*B.T)
        for g in self.nazvy:                                 # přes velký název podregionu jen z nouze
            ceny += 0.9 * np.sqrt(shapely.area(shapely.intersection(r, g)) / shapely.area(r))
        for n, q in enumerate(polozky):                      # přesah přes hranici vlastní oblasti
            if q.get("oblast") is not None:
                k = np.flatnonzero((cisla == n) & ok)
                inv = ax.transData.inverted()
                a, b = inv.transform(B[k, :2]), inv.transform(B[k, 2:])
                r = shapely.box(a[:, 0], a[:, 1], b[:, 0], b[:, 1])
                ceny[k] += q["cena_presahu"] * (1 - shapely.area(shapely.intersection(r, q["oblast"])) / shapely.area(r))
        ok = np.flatnonzero(ok)
        B, ceny, cisla, kand = B[ok], ceny[ok], cisla[ok], [kand[i] for i in ok]
        vahy = np.array([q["vaha"] for q in polozky], float)
        # nejvýš jedna poloha pro každou položku; poloha vylučuje všechny překrývající se polohy jiné položky
        i, j = prekryvy(B)
        m = cisla[i] < cisla[j]
        i, j = i[m], j[m]
        _, radek = np.unique(np.column_stack([i, cisla[j]]), axis=0, return_inverse=True)
        radek = radek.ravel()
        nr, nk, npol = (radek.max() + 1 if len(radek) else 0), len(kand), len(polozky)
        prvni = np.zeros(nr, int)
        prvni[radek] = i
        A = coo_matrix((np.ones(nk + nr + len(j)),
                        (np.r_[cisla, npol + np.arange(nr), npol + radek], np.r_[np.arange(nk), prvni, j])),
                       shape=(npol + nr, nk)).tocsr()
        res = milp(ceny - vahy[cisla], constraints=LinearConstraint(A, -np.inf, 1), integrality=np.ones(nk),
                   bounds=Bounds(0, 1), options={"time_limit": cas, "mip_rel_gap": 1e-4})
        out = [None] * npol
        if res.x is None:
            raise RuntimeError("rozmístění popisků se nepodařilo: " + res.message)
        for k in np.flatnonzero(res.x > 0.5):
            n, text, kde = kand[k]
            out[n] = ax.annotate(text, textcoords="offset points", annotation_clip=True, **kde, **polozky[n]["kw"])
            self.zaber(tuple(B[k]))
        for z in znacky:
            self.zaber(z)
        return out


def dva_radky(nazev):
    """Rozdělení víceslovného názvu na dva řádky; předložka zůstává u slova za ní (Veselí / nad Moravou)."""
    sl = nazev.split(" ")
    return [" ".join(sl[:i]) + "\n" + " ".join(sl[i:]) for i in range(1, len(sl)) if sl[i - 1] not in ("nad", "pod", "u", "na")]


def podoby_nazvu(nazev, uprava=str):
    """Podoby názvu pro `Popisovac.rozmisti`: celý, na dva řádky, zkrácený; `uprava` mění písmo (např. str.upper)."""
    podoby = [(nazev, 0.0)] + [(t, 0.5) for t in dva_radky(nazev)]
    if zkrat(nazev) != nazev:
        podoby += [(zkrat(nazev), 0.9)] + [(t, 1.2) for t in dva_radky(zkrat(nazev))]
    return [(uprava(t), c) for t, c in podoby]


def polozky_sidel(D, s, styl, cena_presahu=0.6, **spolecne):
    """Popisky sídel pro `Popisovac.rozmisti`. `styl(r)` vrací pro řádek tabulky sídel slovník s průměrem značky `ms`,
    případně s `uprava` názvu, a s parametry písma (`fontsize`, `color` …), nebo None, když se sídlo nepopisuje;
    `spolecne` jsou parametry písma společné všem. Sídla v regionech mapy mají přednost, jejich značku nic nezakryje a jejich
    popisek má zůstat ve svém podregionu (`cena_presahu`)."""
    plochy = D["regiony"].set_index("region").geometry.simplify(60)
    out = []
    for _, r in s.iterrows():
        kw = styl(r)
        if kw is None:
            continue
        ms, uprava, uvnitr = kw.pop("ms"), kw.pop("uprava", str), r["region"] != ""
        out.append(dict(r=r, bod=(r.geometry.x, r.geometry.y), znacka=ms, odstup=ms * 0.75 + 0.35, stala=uvnitr,
                        texty=podoby_nazvu(r["nazev"], uprava), oblast=plochy[r["region"]] if uvnitr else None,
                        cena_presahu=cena_presahu,
                        vaha=(30 if r["rad"] >= 2 else 10) if uvnitr else (6 if r["rad"] == 3 else 2),
                        kw=dict(linespacing=0.95, **spolecne, **kw)))
    return out


def polozky_okrsku(D, barva, **kw):
    """Kurzivní popisky krojových okrsků pro `Popisovac.rozmisti`: co nejblíž středu plochy okrsku, kde je volno."""
    out = []
    for r in D["okrsky"].itertuples():
        if r.okrsek in D["mapa"].OKRSKY_BEZ_POPISKU:
            continue
        cx, cy, polomer = stred_regionu(r.geometry)
        x0, y0, x1, y1 = r.geometry.bounds
        X, Y = (a.ravel() for a in np.meshgrid(np.arange(x0, x1, 700), np.arange(y0, y1, 700)))
        v = shapely.contains_xy(r.geometry.buffer(-min(1200, polomer * 0.6)), X, Y)
        stredy = [(cx, cy, 0.0)] + [(x, y, 0.15 + math.hypot(x - cx, y - cy) / 12000) for x, y in zip(X[v], Y[v])]
        out.append(dict(stredy=stredy, texty=[(r.okrsek, 0.0)], vaha=30 if r.okrsek in D["mapa"].POPISY_NUTNE else 5,
                        kw=dict(style="italic", color=barva(r.region), **kw)))
    return out


def popisy_nutnych_okrsku(P, D, font, barva, fs, posun=(0, 0), **kw):
    """Kurzivní popisky okrsků z POPISY_NUTNE (mapa.py), na dva řádky a odsunuté o `posun` (m) od středu plochy; pro mapy,
    které ostatní okrsky nepopisují."""
    for r in D["okrsky"].itertuples():
        if r.okrsek in D["mapa"].POPISY_NUTNE:
            cx, cy, _ = stred_regionu(r.geometry)
            P.volny(cx + posun[0], cy + posun[1], r.okrsek.replace(" ", "\n", 1), fontsize=fs, family=font, style="italic",
                    color=barva(r.region), linespacing=0.95, **kw)


def sirka_mm(axv, t):
    """Šířka vykresleného textu v jednotkách os (u volných os milimetry)."""
    bb = t.get_window_extent(axv.figure.canvas.get_renderer())
    (x0, _), (x1, _) = axv.transData.inverted().transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
    return x1 - x0


# ----------------------------------------------------------------- barvy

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


# ----------------------------------------------------------------- sídla, řeky, vrcholy a okolí

def sidla_vyber(D, ax, jen_cz=False):
    """Sídla ve výřezu os od nejdůležitějšího; `rad` 3 = velká města, 2 = města, 1 = ostatní."""
    s = D["sidla"]
    s = s[s.within(okno(ax))].copy()
    if jen_cz:
        s = s[s["stat"] == "CZ"]
    rad = {"city": 3, "town": 2, "village": 1}
    s["rad"] = s["place"].map(rad).fillna(1)
    s.loc[s["nazev"].isin(D["mapa"].VELKA_MESTA), "rad"] = 3
    s["vaha"] = s["rad"] * 1e6 + s["obyv"] + (s["region"] != "") * 3e5
    return s.sort_values("vaha", ascending=False)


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
    """Vypíše sídla v regionech mapy, na jejichž popisek nezbylo místo."""
    bez = [q["r"]["nazev"] for q, t in zip(polozky, texty) if t is None and q.get("stala")]
    print(f"   sídla v regionech mapy: {sum(bool(q.get('stala')) for q in polozky)}, bez popisku {len(bez)}", ", ".join(bez))


def okoli_popisky(P, ax, D, font, barva="#777", fs=8, staty=True, hledat=0, hledat_jen=None, jen=None, mimo=None, cr=None, **kw):
    """Popisky okolních oblastí. S `hledat` (m) se popisek, který na svém místě překáží nebo leží mimo výřez, posouvá
    po kružnicích kolem výchozího bodu, dokud nenajde volné místo uvnitř mapy, mimo plochu `mimo` (obrys mapovaného území),
    u českých oblastí celé uvnitř `cr` a se středem v OKOLI_OBLAST. `hledat_jen` omezí hledání na vyjmenované
    popisky (ostatní se kreslí jen na svém místě), `jen` omezí, které popisky se kreslí vůbec. Texty a polohy jsou
    v mapa.py (OKOLI, OKOLI_OBLAST, STATY_POPIS)."""
    mapa, lon_lat = D["mapa"], D["mapa"].lon_lat
    for lon, lat, t, st in mapa.OKOLI:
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
        if t in mapa.OKOLI_OBLAST:
            a0, b0, a1, b1 = mapa.OKOLI_OBLAST[t]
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
        for lon, lat, t in mapa.STATY_POPIS:
            x, y = lon_lat(lon, lat)
            if okno(ax).contains(Point(x, y)):
                P.volny(x, y, t, fontsize=fs * 1.25, family=font, color=barva, **kw)


# ------------------------------------------------------------------ tiráž: zdroje dat a licence
# Povinná uvedení zdrojů podle licencí, pro mapy z českých dat (mapa z jiných dat potřebuje vlastní text):
# ČÚZK „ČÚZK, rok“ + CC BY 4.0 + popis úprav; Copernicus čl. 6(b) doslova + věta o vyloučení odpovědnosti (6c);
# OSM „OpenStreetMap“ + ODbL + vypsaná adresa openstreetmap.org/copyright. Vodstvo je od 12. 12. 2026 ze ZABAGED
# (ČÚZK) místo DIBAVOD a okolní státy z RÚIAN + OSM místo Eurostat GISCO.
# Odkazy na licence a podmínky a odvozená data z OSM (ODbL 4.6) jsou na webu
# v oddílu #licence (CC BY 4.0, čl. 3(a)(2) dovoluje splnit uvedení odkazem na stránku s těmito údaji).
WEB = "etnomapy.kosarky.cz"
ZDROJE_BEZ_RELIEFU = ("Podkladová data: ČÚZK, 2026 (RÚIAN a ZABAGED®, licence CC BY 4.0; upraveno: výběr území, generalizace, "
                      "převod zobrazení) · "
                      "mapová data z OpenStreetMap, licence ODbL, openstreetmap.org/copyright")
ZDROJE_DAT = (ZDROJE_BEZ_RELIEFU + " · reliéf: produced using Copernicus "
              "WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by "
              "the European Union and ESA; all rights reserved. Organizace odpovědné za program Copernicus nenesou "
              "odpovědnost za jakékoli užití Copernicus WorldDEM-30.")
LICENCE_MAPY = (f"Mapa © 2026 Etnomapy Kosárky.cz, licence CC BY 4.0. Odkazy na licence a podmínky ČÚZK, odvozená data "
                f"z OpenStreetMap a postup jejich vzniku: {WEB}/#licence")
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
        axv.text(x, y - 1.2, f"1 : {int(round(meritko, -3)):,}".replace(",", " ") + " (při tisku na A3; na A0 2,83× větší)",
                 ha="left", va="top", fontsize=max(MIN_PISMO, fs * 0.9), family=font, color=barva, zorder=zorder)


def odsun_nazev(P, t, geom, uhel, sidla, meritko, zmensit=False):
    """Posune a pootočí název podregionu `t` uvnitř plochy `geom` tak, aby zakryl co nejméně sídel (města váží víc)
    a zůstal co nejblíž svému místu; vrací nový úhel. Se `zmensit` název zmenší až na 70 %, pokud jinak nějaké
    sídlo zakrývá. Když se název do plochy nevejde, nechá ho, jak je."""
    ax = P.ax
    x, y = t.get_position()
    bb = t.get_window_extent(P.r)
    px = abs(ax.transData.transform((1, 0))[0] - ax.transData.transform((0, 0))[0])      # obrazovkových bodů na metr
    b = geom.bounds
    X, Y, U = (q.ravel() for q in np.meshgrid(np.append(np.arange(b[0], b[2], 600), x),
                                              np.append(np.arange(b[1], b[3], 600), y),
                                              np.unique(np.clip(uhel + np.arange(-16, 17, 8), -48, 48))))
    c, q = np.cos(np.radians(U)), np.sin(np.radians(U))
    cena_odsunu = np.hypot(X - x, Y - y) / 5000 + np.abs(U - uhel) / 25
    strom, vaha = shapely.STRtree(sidla.geometry.values), sidla["rad"].to_numpy() ** 1.5

    def obdelnik(w, h):
        """Obdélník w × h kolem každého středu (X, Y) natočený o U."""
        return shapely.polygons(np.stack([np.stack([X + (i * w * c - j * h * q) / 2, Y + (i * w * q + j * h * c) / 2], axis=-1)
                                          for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], axis=1))

    nej = None
    for k in (1.0, 0.9, 0.8, 0.7) if zmensit else (1.0,):
        w, h = k * bb.width / px, k * bb.height / px
        uvnitr = shapely.contains(geom, obdelnik(w, h * (0.9 if zmensit else 0.75)))
        if not uvnitr.any():
            continue
        # kolem názvu zbude proužek na značku a popisek
        i, j = strom.query(obdelnik(w + 1.2e-3 * meritko, h + 1.6e-3 * meritko), predicate="contains")
        zakryto = np.bincount(i, weights=vaha[j], minlength=len(X))
        cena = np.where(uvnitr, (3 if zmensit else 1) * zakryto + cena_odsunu, np.inf)
        n = int(np.argmin(cena))
        if nej is None or cena[n] + 10 * (1 - k) < nej[0]:
            nej = (cena[n] + 10 * (1 - k), k, n)
        if zakryto[n] == 0:
            break
    if nej is None:
        return uhel
    _, k, n = nej
    t.set(position=(X[n], Y[n]), fontsize=max(MIN_PISMO, t.get_fontsize() * k))
    return float(U[n])


def nazev_regionu(P, ax, geom, text, meritko, font="Open Sans", barva="#222", max_fs=15, min_fs=5.2, natocit=True,
                  sirka_znaku=0.66, proklad=True, zabrat=True, sidla=None, posun=(0, 0), **kw):
    """Název regionu uvnitř plochy; velikost písma podle místa. Přes název se `zabrat=False` smí ostatní popisky,
    když se jim nevyhnou. Se `sidla` (tabulka sídel) se název posune tam, kde zakryje co nejméně sídel, nejradši
    měst; `posun` (m) k tomu přidá ruční odsunutí. Vrací text."""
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
    t = P.volny(x, y, txt, zabrat=False, fontsize=fs, family=font, color=barva, linespacing=1.05, **kw)
    if sidla is not None:
        a = odsun_nazev(P, t, geom, a, sidla, meritko, zmensit=zabrat)
    if any(posun):
        x, y = t.get_position()
        t.set_position((x + posun[0], y + posun[1]))
    P.zaber_nazev(t, a, pevne=zabrat)
    t.set(rotation=a, rotation_mode="anchor")
    return t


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


def uloz(fig, cesta, dpi=220):
    """Uloží mapu jako PNG, PDF a SVG; `cesta` je bez přípony."""
    cesta.parent.mkdir(exist_ok=True)
    for a in fig.axes:
        a.set_xlabel(""); a.set_ylabel("")
    male = sorted({(round(t.get_fontsize(), 2), t.get_text()[:30]) for t in fig.findobj(Text)
                   if t.get_text().strip() and t.get_fontsize() < MIN_PISMO - 0.01})
    if male:
        print(f"   písmo menší než {MIN_PISMO} b.:", ", ".join(f"{t!r} {f}" for f, t in male[:8]))
    fig.savefig(f"{cesta}.png", dpi=dpi)
    fig.savefig(f"{cesta}.pdf", dpi=300)
    fig.savefig(f"{cesta}.svg", dpi=300)
    plt.close(fig)
    print("uloženo", cesta.name)
