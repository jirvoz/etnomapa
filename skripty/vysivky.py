#!/usr/bin/env python3
"""Ornamenty map z doložených slováckých výšivek – vektorové obtahy předloh pro matplotlib.

Ornamenty nejsou překreslené ani stylizované: jsou to obtahy konkrétních kusů v původních barvách a tvarech
(jen bez textury nití), které vytváří skripty/obtahni_vysivky.py do ornamenty_a_fotky/obtazene/*.json.
Tady se z nich kreslí znaky regionů (dýnko čepce s motivem), pásy výšivek (pas_obtah)
a lem z křížkových stehů (pas_krizky_obtah). Předlohy a jejich licence: ornamenty_a_fotky/VZORY_VYSIVEK.md.

Spuštěním vznikne vzorník (koncepty/vzornik_vysivek.*) a soupis ornamenty_a_fotky/VZORY_VYSIVEK.md:
    .venv/bin/python -I skripty/vysivky.py

Obtahy (ornamenty_a_fotky/obtazene/*.json) nejsou v gitu. Bez nich se mapy vykreslí bez ornamentů a skripty
vypíšou varování; hotové obtahy jsou ke stažení na URL_OBTAHU.
"""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Point, Polygon, LineString, box
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.collections import LineCollection
from matplotlib.transforms import Affine2D, IdentityTransform
from matplotlib.colors import to_rgb

ROOT = Path(__file__).resolve().parent.parent

# ------------------------------------------------------------------ geometrické pomůcky


def otoc(g, uhel, stred=(0, 0)):
    return affinity.rotate(g, uhel, origin=stred)


# ------------------------------------------------------------------ katalog motivů

VZORY = {}   # klíč → popis a kresba motivu; plní ho _registruj_obtazene()


# ------------------------------------------------------------------ obtažené výšivky (skripty/obtahni_vysivky.py)
# Vektorové obtahy dobových předloh v původních barvách: znaky regionů a pásy výšivek. Nejsou to překreslení,
# ale tvary a barvy přímo z předlohy (bez textury nití).

OBTAZENE = ROOT / "ornamenty_a_fotky/obtazene"
URL_OBTAHU = "https://etnomapa.kosarky.cz/data/obtahy_vysivek.zip"
_HLASENO = set()   # klíče chybějících obtahů, které už se vypsaly


def ma_obtah(klic):
    return (OBTAZENE / f"{klic}.json").exists()


def _chybi(klic):
    """Jednou za běh vypíše, že obtah chybí (a při prvním chybějícím i kde ho vzít); ornament se vynechá."""
    if klic in _HLASENO:
        return
    if not _HLASENO:
        print(f"! obtahy výšivek chybí v ornamenty_a_fotky/obtazene/ – ornamenty se vynechají; hotové obtahy: {URL_OBTAHU} "
              "(rozbalit do té složky, viz README)")
    _HLASENO.add(klic)
    print(f"! chybí obtah {klic}.json – ornament se vynechá")


@lru_cache(maxsize=None)
def obtah(klic):
    import json
    d = json.loads((OBTAZENE / f"{klic}.json").read_text(encoding="utf-8"))
    d["geom"] = [(v["barva"], shapely.from_wkt(v["wkt"])) for v in d["vrstvy"]]
    return d


def _lab(barva):
    c = np.array(to_rgb(barva))
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]) @ c / np.array([0.95047, 1, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def _registruj_obtazene():
    """Obtažené motivy (typ „motiv“) přidá do VZORY: role a, b, c… = barevné vrstvy, „a“ je podklad (největší plocha)."""
    for f in sorted(OBTAZENE.glob("*.json")):
        import json
        d = json.loads(f.read_text(encoding="utf-8"))
        if d["typ"] != "motiv":
            continue
        role = [chr(ord("a") + i) for i in range(len(d["vrstvy"]))]
        barvy = {r: v["barva"] for r, v in zip(role, d["vrstvy"])}
        pod = _lab(d["vrstvy"][0]["barva"])
        mono_ = {}
        for r, v in zip(role, d["vrstvy"]):
            dist = float(np.linalg.norm(_lab(v["barva"]) - pod))
            mono_[r] = 0 if r == "a" or dist < 18 else (1 if dist > 45 else 2)

        def kresba(k=d["klic"], role=tuple(role)):
            o = obtah(k)
            w, h = o["sirka"], o["vyska"]
            sc = 2 / max(w, h)
            return [(r, affinity.affine_transform(g, [sc, 0, 0, -sc, -w * sc / 2, h * sc / 2])) for r, (_, g) in zip(role, o["geom"])]
        VZORY[d["klic"]] = dict(nazev=d["predmet"], obec=d["obec"], region=d["region"], predmet=d["predmet"], zdroj=d["pramen"],
                                popis="vektorový obtah předlohy v původních barvách", barvy=dict(barvy, podklad=barvy["a"]),
                                hlavni="".join(r for r, i in mono_.items() if i == 1), mono=mono_, kresba=kresba, obtah=True)


_registruj_obtazene()

# znaky regionů: obtažené motivy (dýnka čepců, květy, kytice) z doložených kusů
EMBLEMY = {"Podluží": "lanzhot_obojek_vir", "Hanácké Slovácko": "kobyli_plachta_kytice", "Kyjovsko": "kyjov_zasterka_kvet",
           "Strážnicko": "hrozna_lhota_dynko", "Uherskohradišťsko": "uh_uvodnice_kvet", "Uherskobrodsko": "vlcnov_dynko",
           "Horňácko": "velka_chamy_motiv", "Moravské Kopanice": "vapenice_tulipan", "Luhačovské Zálesí": "kanovice_kvitky"}

# pásy výšivek: obtažené náramky, obojky a obruby, po regionech
PASY_OBTAH = {
    "Podluží": ["lanzhot_obojek_ram", "lanzhot_satka"],
    "Kyjovsko": ["kyjov_zasterka_pas", "dubnany_obojek"],
    "Uherskohradišťsko": ["uh_uvodnice_pas", "nedakonice_obojek"],
    "Uherskobrodsko": ["vlcnov_naramek", "sumice_hvezdicka", "nivnice_ostrozka", "uhbrod_naramek", "hradcovice_placht"],
    "Strážnicko": ["veseli_obojek", "hrozna_lhota_obojek"],
    "Horňácko": ["velka_chamy"],
    "Moravské Kopanice": ["hrozenkov_vysivka"],
    "Luhačovské Zálesí": ["luhacovice_koutnice"],
    "Hanácké Slovácko": ["kobyli_vlnovka"],
}


@lru_cache(maxsize=None)
def _cesty_obtahu(klic):
    """Matplotlib cesty vrstev obtahu v pixelech předlohy (y dolů), bez podkladu."""
    o = obtah(klic)
    return [(b, _cesta(g)) for b, g in o["geom"]]


@lru_cache(maxsize=None)
def kresba_obtahu(klic):
    """Pro jednobarevný tisk: rozdělí vrstvy obtahu podle jasu na dvě třídy (Otsuovo dělení vážené plochou)
    a u každé vrstvy vrátí, zda patří do jiné třídy než podklad, tedy zda je to kresba (True), nebo podklad (False)."""
    o = obtah(klic)
    j = np.array([0.299 * r + 0.587 * g + 0.114 * b for r, g, b in (to_rgb(c) for c, _ in o["geom"])])
    a = np.array([g.area for _, g in o["geom"]])
    nej, prah = -1.0, j.min()
    for t in sorted(set(j.tolist()))[:-1]:
        m = j <= t
        w0, w1 = a[m].sum(), a[~m].sum()
        v = w0 * w1 * ((j[m] * a[m]).sum() / w0 - (j[~m] * a[~m]).sum() / w1) ** 2
        if v > nej:
            nej, prah = v, t
    tmava = j <= prah
    return tuple(bool(x) for x in (tmava != tmava[0]))


def pas_obtah(ax, x0, y0, w, h, klic, vnejsi="nahore", z=6, posun=0.0, jedna_barva=None, podklad=None):
    """Obtažený pás v obdélníku (x0, y0, w, h) mm: výška předlohy = tloušťka pásu, podél se opakuje.
    Horní okraj předlohy je vnější okraj pásu. posun (0–1) posune začátek o část délky předlohy.
    S `jedna_barva` se pás kreslí jen dvěma barvami (jednobarevný tisk): vrstvy, které se jasem liší od podkladu,
    barvou `jedna_barva`, ostatní barvou `podklad`; tvary a pořadí vrstev zůstávají."""
    if not ma_obtah(klic):
        _chybi(klic)
        if podklad:
            T, L, t = transformace_pasu(x0, y0, w, h, vnejsi)
            _kresli_geom(ax, box(0, 0, L, t), T, podklad, z)
        return
    o = obtah(klic)
    T, L, t = transformace_pasu(x0, y0, w, h, vnejsi)
    TT = T + ax.transData
    sc = t / o["vyska"]
    delka = o["sirka"] * sc
    klip = Rectangle((0, 0), L, t, transform=TT, fc="none", ec="none")
    ax.add_patch(klip)
    _kresli_geom(ax, box(0, 0, L, t), T, podklad or o["geom"][0][0], z)
    u = -(posun % 1.0) * delka
    while u < L:
        A = Affine2D().scale(sc, -sc).translate(u, t)
        for (b, cesta), kresba in zip(_cesty_obtahu(klic)[1:], kresba_obtahu(klic)[1:]):
            if cesta is None:
                continue
            if jedna_barva:
                b = jedna_barva if kresba else podklad
            p = PathPatch(cesta, fc=b, ec="none", lw=0, transform=A + TT, zorder=z + 0.01)
            ax.add_patch(p)
            p.set_clip_path(klip)
        u += delka


@lru_cache(maxsize=None)
def krizky_obtahu(klic, radku):
    """Obtažený pás převedený na počítanou mřížku pro křížkový steh: (pole barev nebo None, sloupců).
    Buňka dostane barvu vrstvy, do které padne její střed; podklad (největší vrstva) se nevyšívá."""
    o = obtah(klic)
    c = o["vyska"] / radku
    sl = max(1, int(round(o["sirka"] / c)))
    xs = (np.arange(sl) + 0.5) * c
    ys = (np.arange(radku) + 0.5) * c
    XX, YY = np.meshgrid(xs, ys)
    pole = np.full(XX.shape, None, dtype=object)
    for b, g in o["geom"][1:]:
        pole[shapely.contains_xy(g, XX, YY)] = b
    return pole, sl


def pas_krizky_obtah(ax, x0, y0, w, h, klice, vnejsi="nahore", z=6, lw=1.0, radku=24):
    """Lem z obtažených pásů vyšitý křížkovým stehem v jejich původních barvách; pásy se střídají za sebou."""
    chybejici = [k for k in klice if not ma_obtah(k)]
    for k in chybejici:
        _chybi(k)
    klice = [k for k in klice if k not in chybejici]
    if not klice:
        return
    T, L, t = transformace_pasu(x0, y0, w, h, vnejsi)
    c = t / radku
    segs, cols = [], []
    hh = c * 0.40
    j0, i_k = 0, 0
    sl_celk = int(L // c)
    while j0 < sl_celk:
        pole, sl = krizky_obtahu(klice[i_k % len(klice)], radku)
        for (i, j), b in np.ndenumerate(pole):
            if b is None or j0 + j >= sl_celk:
                continue
            cx, cy = (j0 + j + 0.5) * c, t - (i + 0.5) * c
            segs += [[(cx - hh, cy - hh), (cx + hh, cy + hh)], [(cx - hh, cy + hh), (cx + hh, cy - hh)]]
            cols += [b, b]
        j0 += sl + 2
        i_k += 1
    ax.add_collection(LineCollection(segs, colors=cols, linewidths=lw, capstyle="round", transform=T + ax.transData, zorder=z))

@lru_cache(maxsize=None)
def geometrie(klic):
    return VZORY[klic]["kresba"]()


# ------------------------------------------------------------------ kreslení

def _cesta(geom):
    verts, codes = [], []
    for g in shapely.get_parts(geom):
        if g.geom_type != "Polygon" or g.is_empty:
            continue
        for ring in [g.exterior, *g.interiors]:
            c = np.asarray(ring.coords)[:, :2]
            verts.extend(c.tolist())
            codes.extend([MPath.MOVETO] + [MPath.LINETO] * (len(c) - 2) + [MPath.CLOSEPOLY])
    return MPath(verts, codes) if verts else None


def _kresli_geom(ax, g, T, barva, z, alpha=None):
    p = _cesta(g)
    if p is None:
        return
    ax.add_patch(PathPatch(p, fc=barva, ec="none", lw=0, transform=T + ax.transData, zorder=z, alpha=alpha))


def mono(klic, c1, c2=None):
    """Barvy motivu převedené do jedné (dvou) barev: hlavní role → c1, ostatní → c2 (None = vynechat)."""
    if klic not in VZORY:
        return {}
    v = VZORY[klic]
    if "mono" in v:   # role → 1 (hlavní barva), 2 (druhá), 0 (vynechat – prosvítá podklad)
        return {r: (None, c1, c2)[i] for r, i in v["mono"].items()}
    return {r: (c1 if r in v["hlavni"] else c2) for r in v["barvy"] if r != "podklad"}


def motiv(ax, klic, x, y, s, rot=0, barvy=None, z=6, zaklad=None, podklad=False):
    """Motiv se středem (x, y) a velikostí s (mm); zaklad = Affine2D místních souřadnic (např. otočený pás)."""
    if klic not in VZORY:
        _chybi(klic)
        return
    pal = dict(VZORY[klic]["barvy"])
    if barvy:
        pal.update(barvy)
    T = Affine2D().scale(s / 2).rotate_deg(rot).translate(x, y)
    if zaklad is not None:
        T = T + zaklad
    if podklad:
        _kresli_geom(ax, box(-1, -1, 1, 1), T, pal["podklad"], z)
    for role, g in geometrie(klic):
        b = pal.get(role)
        if b is not None:
            _kresli_geom(ax, g, T, b, z + 0.01)


def zuby_geom(x0, x1, y, vyska, pocet, smer=1):
    """Řada trojúhelníčků („vlčí zoubky“, „špidlatý cáček“) se základnou na y, hroty směrem smer (+1 nahoru)."""
    sirka = (x1 - x0) / pocet
    return [Polygon([(x0 + i * sirka, y), (x0 + (i + 0.5) * sirka, y + smer * vyska), (x0 + (i + 1) * sirka, y)]) for i in range(pocet)]


def dynko(ax, klic, x, y, s, z=6, podklad=None, lem="#1e1a17", barvy=None, zuby=True, rot=0):
    """Znak ve tvaru dýnka čepce: čtverec se zubatým černým lemem (podle dýnek z Kunovic, Vlčnova,
    Hroznové Lhoty – Wanklová 1890, tab. V) a motivem uvnitř. (x, y) střed, s strana v mm.
    Bez obtahu motivu se kreslí jen lem a podklad (podklad je pak povinný, jinak se nekreslí nic)."""
    bez_motivu = klic not in VZORY
    if bez_motivu:
        _chybi(klic)
        if podklad is None:
            return
        pal = {}
    else:
        pal = dict(VZORY[klic]["barvy"])
    if barvy:
        pal.update(barvy)
    T = Affine2D().scale(s / 2).rotate_deg(rot).translate(x, y)
    pocet = 6
    vnit = 0.78
    zub = []
    if zuby:
        for k in range(4):
            zub += [otoc(p, 90 * k) for p in zuby_geom(-vnit - 0.02, vnit + 0.02, vnit, 0.98 - vnit, pocet)]
    okraj = shapely.union_all([box(-vnit - 0.06, -vnit - 0.06, vnit + 0.06, vnit + 0.06)] + zub)
    _kresli_geom(ax, okraj, T, lem, z)
    _kresli_geom(ax, box(-vnit + 0.04, -vnit + 0.04, vnit - 0.04, vnit - 0.04), T, podklad or pal["podklad"], z + 0.01)
    if bez_motivu:
        return
    motiv(ax, klic, x, y, s * ((vnit - 0.06) if VZORY[klic].get("obtah") else 0.60), rot=rot, barvy=barvy, z=z + 0.02)


def transformace_pasu(x0, y0, w, h, vnejsi="nahore"):
    """Affine2D z místních souřadnic pásu (u podél, v napříč, v = tloušťka je vnější okraj) do stránky (mm).
    Vrací (T, delka, tloustka)."""
    if vnejsi == "nahore":
        return Affine2D().translate(x0, y0), w, h
    if vnejsi == "dole":
        return Affine2D().rotate_deg(180).translate(x0 + w, y0 + h), w, h
    if vnejsi == "vlevo":
        return Affine2D().rotate_deg(90).translate(x0 + w, y0), h, w
    if vnejsi == "vpravo":
        return Affine2D().rotate_deg(-90).translate(x0, y0 + h), h, w
    raise ValueError(vnejsi)


def znak(ax, region, x, y, s, z=6, barva=None, tmava=None):
    """Znak regionu (dýnko s motivem). Bez barev v původních barvách výšivky; s barvou jako barevný klíč:
    podklad = barva regionu, lem a motiv = tmavý odstín."""
    k = EMBLEMY[region]
    if barva is None:
        dynko(ax, k, x, y, s, z=z)
    else:
        dynko(ax, k, x, y, s, z=z, podklad=barva, lem=tmava, barvy=mono(k, tmava, tmava))


def obce_ornamentu():
    obce = []
    for k in list(EMBLEMY.values()) + [b for pp in PASY_OBTAH.values() for b in pp]:
        if not ma_obtah(k):
            continue
        o = obtah(k)["obec"].split(" (")[0]
        if o not in obce:
            obce.append(o)
    return obce


def popis_ornamentu():
    if not obce_ornamentu():
        return "Bez ornamentů (obtahy výšivek nejsou k dispozici)"
    return ("Ornamenty: vektorové obtahy doložených výšivek z obcí " + ", ".join(obce_ornamentu()) +
            " (M. Wanklová 1890; J. Klvaňa a F. Kretz 1922; fotografie předmětů Národního muzea a NÚLK v eSbírkách, "
            "CC BY 4.0, upraveno: vektorový obtah)")


# ------------------------------------------------------------------ vzorník a soupis

def vzornik():
    import matplotlib.pyplot as plt
    from koncepty_spolecne import osy_volne, mm, uloz
    W, H = 297, 420
    fig = plt.figure(figsize=(mm(W), mm(H)))
    fig.patch.set_facecolor("#f7f3ea")
    ax = osy_volne(fig)
    F = "Open Sans"
    ax.text(15, H - 18, "Vzorník ornamentů podle slováckých výšivek", fontsize=17, family=F, weight="bold", color="#222")
    ax.text(15, H - 25, _zalom("Vektorové obtahy doložených kusů v původních barvách, bez vlastní stylizace (skripty/obtahni_vysivky.py). "
                              "Předlohy: M. Wanklová, Moravské ornamenty II (1890); J. Klvaňa – F. Kretz in L. Niederle, Moravské "
                              "Slovensko II (1922); fotografie předmětů Národního muzea a NÚLK v eSbírkách (CC BY 4.0).", 175),
            fontsize=5.6, family=F, color="#444", va="top", linespacing=1.3)
    ax.text(15, H - 38, "Znaky regionů (tvar dýnka čepce podle Wanklová 1890, tab. V)", fontsize=7.5, family=F, weight="bold", color="#222")
    kw, kh = 89, 40
    for i, (r, k) in enumerate(EMBLEMY.items()):
        v, o = VZORY[k], obtah(k)
        cx, cy = 15 + (i % 3) * (kw + 3), H - 42 - (i // 3 + 1) * (kh + 3)
        ax.add_patch(plt.Rectangle((cx, cy), kw, kh, fc="white", ec="#ddd", lw=0.4))
        dynko(ax, k, cx + 15, cy + kh / 2, 26)
        tx = cx + 31
        ax.text(tx, cy + kh - 4.5, r, fontsize=7, family=F, weight="bold", color="#222", va="top")
        ax.text(tx, cy + kh - 9.5, o["obec"], fontsize=5.6, family=F, color="#333", va="top")
        ax.text(tx, cy + kh - 14, _zalom(o["predmet"], 50), fontsize=4.6, family=F, style="italic", color="#444", va="top", linespacing=1.25)
        ax.text(tx, cy + 2.5, _zalom("předloha: " + o["pramen"], 56), fontsize=4.1, family=F, color="#7a3b2e", va="bottom", linespacing=1.2)
    y = H - 42 - 3 * (kh + 3) - 10
    ax.text(15, y, "Pásy výšivek (náramky, obojky, obruby) po regionech", fontsize=7.5, family=F, weight="bold", color="#222")
    pasy = [(r, k) for r, pp in PASY_OBTAH.items() for k in pp]
    sl_w, ph = 132, 11.5
    for i, (r, k) in enumerate(pasy):
        o = obtah(k)
        xx, yy = 15 + (i % 2) * (sl_w + 3), y - 6 - (i // 2 + 1) * (ph + 6.2)
        pas_obtah(ax, xx, yy, sl_w, ph, k)
        ax.text(xx, yy - 1.0, f"{r} · {o['obec']} · {o['predmet']}", fontsize=4.3, family=F, color="#333", va="top")
        ax.text(xx, yy - 3.4, o["pramen"], fontsize=3.8, family=F, color="#7a3b2e", va="top")
    uloz(fig, "vzornik_vysivek")


def _zalom(t, n):
    import textwrap
    return "\n".join(textwrap.wrap(t, n))


def soupis_md():
    radky = ["# Vzory slováckých výšivek použité v ornamentech mapy", "",
             "Ornamenty jsou vektorové obtahy konkrétních doložených kusů v původních barvách (bez vlastní stylizace). "
             "Obtahy vytváří `skripty/obtahni_vysivky.py` do `ornamenty_a_fotky/obtazene/*.json`, kreslí je `skripty/vysivky.py`, "
             "vzorník je v `koncepty/vzornik_vysivek.pdf`.", "",
             "Předlohy:", "",
             "- **Wanklová 1890** – Madlenka Wanklová: *Moravské ornamenty II. Vyšívání* (text Vlasta Havelková), Vlastenecký muzejní "
             "spolek v Olomouci 1890, volné dílo – `ornamenty_a_fotky/vzorniky_PD/1890_Wanklova_Moravske_ornamenty_II_vysivky.pdf` "
             "(archive.org/details/moravske_ornamenty-II)",
             "- **Niederle 1922** – J. Klvaňa, F. Kretz: *Výtvarné umění lidu slovenského*, in L. Niederle (ed.): *Moravské Slovensko II*, "
             "Praha 1922, barevné tab. XLIII a XLV, obr. 397 a 413, volné dílo – `ornamenty_a_fotky/Moravske_Slovensko_II_1922_barevne_tabulky_PD/`, "
             "`literatura/Moravske_Slovensko_II_1922_KFBZ_volne_dilo/kap_VIII_*`",
             "- **eSbírky** – fotografie předmětů Národního muzea a NÚLK (CC BY 4.0); předměty samy jsou volná díla. Popis v "
             "`ornamenty_a_fotky/vysivky_internet/ZDROJE.md`. Fotografie se nezveřejňují, jen obtah.", "",
             "## Znaky regionů", "", "| region | obec | předmět | předloha | soubor |", "|---|---|---|---|---|"]
    for r, k in EMBLEMY.items():
        o = obtah(k)
        radky.append(f"| {r} | {o['obec']} | {o['predmet']} | {o['pramen']} | `{k}.json` |")
    radky += ["", "## Pásy výšivek", "", "| region | obec | předmět | předloha | soubor |", "|---|---|---|---|---|"]
    for r, pp in PASY_OBTAH.items():
        for k in pp:
            o = obtah(k)
            radky.append(f"| {r} | {o['obec']} | {o['predmet']} | {o['pramen']} | `{k}.json` |")
    radky.append("")
    p = ROOT / "ornamenty_a_fotky/VZORY_VYSIVEK.md"
    p.write_text("\n".join(radky), encoding="utf-8")
    print("zapsáno", p)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    chybi = sorted({k for k in list(EMBLEMY.values()) + [b for pp in PASY_OBTAH.values() for b in pp] if not ma_obtah(k)})
    if chybi:
        print("! chybí obtahy výšivek: " + ", ".join(chybi))
        print(f"  Hotové obtahy: {URL_OBTAHU} (rozbalit do ornamenty_a_fotky/obtazene/, viz README). Nic se nezapsalo.")
        sys.exit(1)
    vzornik()
    soupis_md()
