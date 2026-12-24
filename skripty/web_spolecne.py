"""Společné části webu: kostra stránky, listy map, legenda regionů, licence podkladových dat, obrázky, ikony a data z OpenStreetMap.

Používá je web.py (sestaví celý web) a web_obsah.py jednotlivých map (mapy/<kód>/web_obsah.py). Styl, skript stránky a písma
jsou ve web_sablony/.
"""
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
import shutil
import subprocess

import geopandas as gpd
from PIL import Image

from katalog import ROOT

WEB = ROOT / "web"
URL = "https://etnomapy.kosarky.cz"
KONTAKT = "etnomapy@kosarky.cz"
REPO = "https://github.com/jirvoz/etnomapy"
CC_BY = '<a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>'

LOGO = ROOT / "logo"
SABLONY = ROOT / "skripty/web_sablony"
POSUVNA = 'class="tab" tabindex="0" role="region" aria-label="Tabulka, dá se posouvat do stran"'


def e(s):
    return html.escape(str(s))


def cislo(v, des=0):
    return f"{v:,.{des}f}".replace(",", " ").replace(".", ",")


def pocet(n, jeden, dva, pet):
    return f"{cislo(n)} {jeden if n == 1 else dva if 2 <= n <= 4 else pet}"


def typografie(t):
    """Pevné mezery za jednopísmennými předložkami a spojkami, v číslech, datech, měřítku a před pomlčkou; jen v textu,
    ne uvnitř značek HTML."""
    def text(c):
        c = re.sub(r"(?<![\w&;.])([ksvzouaiKSVZOUAI])[ \n]+(?=\S|$)", "\\1\u00a0", c)
        c = re.sub(r"\b1 : (?=\d)", "1\u00a0:\u00a0", c)
        c = re.sub(r"(?<=\d) (?=\d{3}\b)", "\u00a0", c)
        c = re.sub(r"(?<=\d\.) (?=\d)", "\u00a0", c)
        c = re.sub(r"(?<=\d) (?=(?:m|km|km²|%)(?!\w))", "\u00a0", c)
        return re.sub(r"\s–(?=\s)", "\u00a0–", c)
    return "".join(c if c.startswith("<") else text(c) for c in re.split(r"(<[^>]+>)", t))


# ----------------------------------------------------------------- obrázky a soubory

def zmensi(src, cil, velikost, kvalita):
    cil.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["magick", str(src), "-resize", f"{velikost}x{velikost}", "-quality", str(kvalita), "-interlace", "Plane",
                    str(cil)], check=True)


def uklid(slozka, maska, platne):
    """Smaže soubory, které už nepatří k žádnému platnému jménu (přejmenovaná nebo zrušená mapa)."""
    for f in slozka.glob(maska):
        if f.name.split(".")[0].removesuffix("_nahled").removesuffix("_maly").removesuffix("_mini") not in platne:
            f.unlink()


def obrazky(mapa, koncepty, uvodni):
    """Velký obrázek, náhled a PDF každé podoby mapy; podoba `uvodni` má i malý náhled pro úvodní stránku.
    Když je podob víc než dvě, má každá i náhled do přehledu na telefonu (prehled_podob)."""
    img, pdf = WEB / mapa.KOD / "img", WEB / mapa.KOD / "pdf"
    pdf.mkdir(parents=True, exist_ok=True)
    platne = {jm for _, jm, *_ in koncepty}
    uklid(img, "koncept_*", platne)
    uklid(pdf, "koncept_*", platne)
    for _, jm, *_ in koncepty:
        zmensi(mapa.KONCEPTY / f"{jm}.png", img / f"{jm}.jpg", 3000, 86)
        zmensi(mapa.KONCEPTY / f"{jm}.png", img / f"{jm}_nahled.jpg", 1100, 82)
        if len(koncepty) > 2:
            zmensi(mapa.KONCEPTY / f"{jm}.png", img / f"{jm}_mini.jpg", 240, 80)
        shutil.copyfile(mapa.KONCEPTY / f"{jm}.pdf", pdf / f"{jm}.pdf")
    zmensi(mapa.KONCEPTY / f"{uvodni}.png", img / f"{uvodni}_maly.jpg", 560, 82)


def styl_a_pisma():
    shutil.rmtree(WEB / "pisma", ignore_errors=True)
    shutil.copytree(SABLONY / "pisma", WEB / "pisma")
    for f in ("styl.css", "web.js"):
        shutil.copyfile(SABLONY / f, WEB / f)


def logo_a_ikony():
    shutil.copyfile(LOGO / "etnomapy.svg", WEB / "logo.svg")
    # Ctvercove platno zachova pomer stran spendliku i v malych ikonach.
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    znak = ET.parse(LOGO / "znak.svg")
    svg = znak.getroot()
    svg.set("width", svg.attrib["height"])
    znak.write(WEB / "favicon.svg", encoding="utf-8")
    ikona = WEB / "icon-512.png"
    subprocess.run(["magick", "-background", "none", WEB / "favicon.svg", "-resize", "512x512", ikona], check=True)
    subprocess.run(["magick", ikona, "-define", "icon:auto-resize=48,32,16", WEB / "favicon.ico"], check=True)
    subprocess.run(["magick", ikona, "-resize", "160x160", "-background", "white", "-gravity", "center",
                    "-extent", "180x180", "-alpha", "remove", "-alpha", "off", WEB / "apple-touch-icon.png"], check=True)


OSM_DOTAZY = {"osm_silnice_zeleznice": "dotaz_overpass_silnice_zeleznice.txt",
              "osm_sidla": "dotaz_overpass_sidla_vrcholy.txt",
              "osm_hranice_statu": "dotaz_overpass_hranice_statu.txt",
              "osm_vodstvo": "dotaz_overpass_vodstvo.txt",
              "osm_historicke_zeme": "dotaz_overpass_historicke_zeme.txt"}
OSM_ZEME = ROOT / "gis/osm_historicke_zeme"      # společné mapám, které mají v mapa.py ZEMSKE_HRANICE = True


def ma_vodstvo_osm(mapa):
    return (mapa.GIS / "osm_vodstvo").is_dir()


def ma_zeme(mapa):
    return getattr(mapa, "ZEMSKE_HRANICE", False)


def hranice_osm(mapa):
    """Mapa, jejíž hranice obcí jsou z OpenStreetMap (gis/osm_hranice_obci/)."""
    return (mapa.GIS / "osm_hranice_obci").is_dir()


def vlastni_priprava(mapa):
    """Vlastní skript mapy na přípravu podkladu (mapy mimo ČR), jinak None."""
    f = mapa.SKRIPTY / "priprav_podklad.py"
    return f if f.exists() else None


def data_osm(mapa, koncepty):
    """ODbL 4.6: odvozená data z OpenStreetMap (sídla, silnice, železnice, vrcholy, jak vstupují do map),
    dotazy Overpass a skript, který je zpracovává, ke stažení na webu."""
    d = WEB / mapa.KOD / "data"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    gpkg = f"{mapa.KOD}_osm_odvozena_data.gpkg"
    for vrstva in ("sidla", "silnice", "zeleznice", "vrcholy", "staty"):
        v = gpd.read_file(mapa.PODKLAD, layer=vrstva).to_crs(4326)
        if vrstva == "sidla" and vlastni_priprava(mapa):
            v = v.drop(columns="region")      # regiony nejsou z OSM a mapa jich může mít víc členění
        v.to_file(d / gpkg, layer=vrstva, driver="GPKG")
    navic = ""
    if ma_vodstvo_osm(mapa):
        for vrstva in ("reky", "nadrze"):
            gpd.read_file(mapa.PODKLAD, layer=vrstva).to_crs(4326).to_file(d / gpkg, layer=vrstva, driver="GPKG")
        navic += "  reky, nadrze – řeky (OSM waterway=*) sloučené podle jména a větší vodní plochy (OSM natural=water)\n"
    if ma_zeme(mapa):
        ku = gpd.read_file(mapa.PODKLAD, layer="ku")[["zeme", "region", "geometry"]]
        ku[ku["region"].fillna("") != ""].dissolve("zeme", as_index=False)[["zeme", "geometry"]].to_crs(4326).to_file(
            d / gpkg, layer="zeme", driver="GPKG")
        navic += ("  zeme      – Čechy, Morava a České Slezsko v rozsahu mapy: katastry z RÚIAN (ČÚZK, 2026, CC BY 4.0) přiřazené\n"
                  "              k zemi podle historických hranic z OSM (boundary=historic)\n")
    if hranice_osm(mapa):      # hranice obcí z OSM jsou odvozená data: zveřejňují se i se zařazením do regionů
        ku = gpd.read_file(mapa.PODKLAD, layer="ku")
        ku[["NAZEV", "OKRES", "OBVOD", "region", "podoblast", "geometry"]].rename(
            columns={"NAZEV": "obec", "OKRES": "zupa", "OBVOD": "okres"}).to_crs(4326).to_file(d / gpkg, layer="obce", driver="GPKG")
        navic += ("  obce      – hranice obcí (OSM boundary=administrative, admin_level=8) zjednodušené jako souvislé pokrytí, se župou\n"
                  f"              a okresem a s regionem a skupinou, do kterých obec řadí etnografická mapa {mapa.NAZEV_2P}; odkud jsou,\n"
                  "              popisuje zdroj_hranice_obci.txt, vybírá je skript stahni_hranice.py\n")
        shutil.copyfile(mapa.GIS / "osm_hranice_obci/ZDROJ.txt", d / "zdroj_hranice_obci.txt")
        shutil.copyfile(mapa.SKRIPTY / "stahni_hranice.py", d / "stahni_hranice.py")
    vlastni = vlastni_priprava(mapa)
    hranice = "ZBGIS®, GKÚ Bratislava, CC BY 4.0" if vlastni else "RÚIAN, ČÚZK, 2026, CC BY 4.0"
    status = getattr(mapa, "STATUS_ZDROJ", ("ZBGIS®,", "GKÚ Bratislava, CC BY 4.0") if vlastni else ("RÚIAN,", "ČÚZK, 2026, CC BY 4.0"))
    dotazy = [(OSM_ZEME if s == "osm_historicke_zeme" and ma_zeme(mapa) else mapa.GIS / s, jmeno) for s, jmeno in OSM_DOTAZY.items()]
    dotazy = [(slozka / "dotaz_overpass.txt", jmeno) for slozka, jmeno in dotazy]
    dotazy = [(src, jmeno) for src, jmeno in dotazy if src.exists()]
    for src, jmeno in dotazy:
        shutil.copyfile(src, d / jmeno)
    shutil.copyfile(ROOT / "skripty/priprav_podklad.py", d / "priprav_podklad.py")
    skripty = "skriptu priprav_podklad.py"
    if vlastni:
        shutil.copyfile(vlastni, d / f"priprav_podklad_{mapa.KOD}.py")
        skripty = f"skriptech priprav_podklad_{mapa.KOD}.py a priprav_podklad.py"
    shutil.copyfile(mapa.SLOZKA / "mapa.py", d / "mapa.py")
    podoby = "mapa" if len(koncepty) == 1 else f"mapy {koncepty[0][0]}–{koncepty[-1][0]}"
    domaci = getattr(mapa, "NAZEV_DOMACI", "Slovensko" if vlastni else "Česko")
    hranice_domaci = getattr(mapa, "HRANICE_DOMACI", "Slovenska ze ZBGIS® (GKÚ Bratislava, CC BY 4.0)" if vlastni else "ČR z RÚIAN (ČÚZK, 2026, CC BY 4.0)")
    sousede = ", ".join(nazev for nazev, _ in mapa.SOUSEDI.values())
    (d / "README.txt").write_text(f"""Etnografická mapa {mapa.NAZEV_2P} – data odvozená z OpenStreetMap (stav {mapa.DATUM})

{gpkg} (GeoPackage, WGS84, EPSG:4326), vrstvy tak, jak vstupují do map:
  sidla     – sídla (OSM place=*) s názvem a počtem obyvatel; přidané atributy: stat (kód státu podle vrstvy staty),
              {"" if vlastni else f"region (region, do kterého sídlo řadí etnografická mapa {mapa.NAZEV_2P}), "}status (status obce podle {status[0]}
              {status[1]})
  silnice   – hlavní silnice (OSM highway=*), sloučené podle třídy a zjednodušené
  zeleznice – železnice (OSM railway=rail), sloučené a zjednodušené
  vrcholy   – pojmenované vrcholy (OSM natural=peak) s výškou
  staty     – {domaci} a sousední státy ({sousede}) ve výřezu mapy: hranice {hranice_domaci},
              zbytek výřezu rozdělený hranicemi mezi sousedními státy z OSM
{navic}Licence: Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/
Obsahuje data © přispěvatelé OpenStreetMap, https://www.openstreetmap.org/copyright

Postup vzniku: dotazy Overpass API (instance overpass-api.de) v souborech {", ".join(j for _, j in dotazy)}
(staženo: {mapa.OSM_STAZENO}), zpracování ve {skripty} s nastavením mapa.py
(výřez kolem mapovaného území, převod do místního příčného Mercatoru, sloučení a zjednodušení linií, připojení atributů).
Data vstupují do map na {URL}/{mapa.KOD}/ ({podoby}, JPG a PDF).
Kontakt: {KONTAKT}
""", encoding="utf-8")


# ----------------------------------------------------------------- části stránky

def obrazek(soubor, alt, koren="", lazy=False, maly="", sizes=""):
    """<img> s rozměry, aby se stránka při načítání neposouvala; `soubor` je cesta od kořene webu, `koren` cesta ke kořeni.
    `maly` = menší verze obrázku, ze které si prohlížeč vybere podle šířky na stránce (`sizes`)."""
    def sirka(s):
        with Image.open(WEB / s) as im:
            return im.size
    w, h = sirka(soubor)
    vyber = f' srcset="{koren}{maly} {sirka(maly)[0]}w, {koren}{soubor} {w}w" sizes="{sizes}"' if maly else ""
    return f'<img src="{koren}{soubor}"{vyber} width="{w}" height="{h}" alt="{e(alt)}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}>'


def velikost_souboru(cesta):
    mb = cesta.stat().st_size / 1e6
    return f"{cislo(mb, 0 if mb >= 10 else 1)}\u00a0MB"


def prehled_podob(mapa, koncepty):
    """Přehled podob na telefonu: malé náhledy s písmeny, které skočí na mapu; na širší obrazovce ho styl.css schová."""
    return ('<nav class="prehled-podob" aria-label="Přehled podob mapy">' + "".join(
        f'<a href="#mapa-{p}" aria-label="{p} {e(nazev)}">{obrazek(f"{mapa.KOD}/img/{jm}_mini.jpg", "", "../", lazy=True)}<span>{p}</span></a>'
        for p, jm, nazev, *_ in koncepty) + "</nav>")


def listy(mapa, koncepty, vedle="", skupiny=None, udaje=None):
    """Podoby mapy jako listy v rámech, všechny najednou: (písmeno, soubor, název, popis, co je na ní dobré, co je její nevýhoda).
    Jediný list je velký a má vedle sebe text `vedle`, dva jsou vedle sebe. Víc listů se řadí podle `skupiny` = [(nadpis,
    [písmena jedné řady, …])]; v řadě mají stejnou výšku. `udaje` = formát a měřítko podle písmene."""
    podoby = {k[0]: k for k in koncepty}

    def ram(p, lazy=False):
        _, jm, nazev, *_ = podoby[p]
        alt = f"Mapa {p} – {nazev}: náhled mapy {mapa.NAZEV_2P}"
        return f'<a class="nahled ram" href="img/{jm}.jpg">{obrazek(f"{mapa.KOD}/img/{jm}_nahled.jpg", alt, "../", lazy)}</a>'

    def pdf(p, pismeno=False):
        jm = podoby[p][1]
        mb = velikost_souboru(WEB / mapa.KOD / "pdf" / f"{jm}.pdf")
        popis = f' aria-label="PDF pro tisk {mb}, podoba {p}"' if pismeno else ""
        return f'<a class="pdf" href="pdf/{jm}.pdf"{popis}>PDF pro tisk <span>{mb}</span></a>'

    def soubory(p):
        return f'<p class="stahnout">{pdf(p)} <a href="img/{podoby[p][1]}.jpg">velký náhled</a></p>'

    if len(koncepty) == 1:
        p, _, nazev, popis, plus, minus = koncepty[0]
        return f"""<div class="velky-list">
<article id="mapa-{p}">{ram(p)}
<div class="pod-mapou"><div><h3>{e(nazev)}</h3>{soubory(p)}<p>{e(popis)}</p></div>
<div><p class="plus">{e(plus)}</p><p class="minus">{e(minus)}</p></div></div></article>
<div class="vedle" id="o-mape">{vedle}</div>
</div>"""
    if skupiny is None:
        return '<div class="dvojice">' + "\n".join(
            f'<article id="mapa-{p}">{ram(p)}<h3>{p} {e(nazev)}</h3>{soubory(p)}<p>{e(popis)}</p>'
            f'<p class="plus">{e(plus)}</p><p class="minus">{e(minus)}</p></article>' for p, _, nazev, popis, plus, minus in koncepty) + "</div>"
    if (pismena := "".join("".join(rady) for _, rady in skupiny)) != "".join(podoby):
        raise SystemExit(f"{mapa.KOD}: skupiny podob {pismena} neodpovídají KONCEPTY {''.join(podoby)}")
    h = [prehled_podob(mapa, koncepty)]
    for nadpis, rady in skupiny:
        h.append(f"<h3>{e(nadpis)}</h3>")
        for rada in rady:
            h.append('<div class="rada">')
            for p in rada:
                _, jm, nazev, popis, plus, minus = podoby[p]
                with Image.open(WEB / mapa.KOD / "img" / f"{jm}_nahled.jpg") as im:
                    pomer = im.size[0] / im.size[1]
                h.append(f"""<article id="mapa-{p}" style="--pomer:{pomer:.3f}">{ram(p, p != rada[0] or len(h) > 3)}<h4>{p} {e(nazev)}</h4>
<p class="udaje">{e(udaje[p])}</p>
<p class="stahnout">{pdf(p, True)}</p>
<p>{e(popis)}</p><p class="plus">{e(plus)}</p><p class="minus">{e(minus)}</p></article>""")
            h.append("</div>")
    return "\n".join(h)


def chip(barva):
    return f'<span class="chip" style="background:{barva}"></span>'


def cisla(radky):
    """Přehled čísel: [(údaj, popis)]."""
    return ('<table class="cisla"><tbody>' + "".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td></tr>" for a, b in radky) + "</tbody></table>")


def legenda(polozky, trida, uroven=3, jazyk=None):
    """Regiony jako legenda mapy. `polozky` = [{barva, nazev, mesta, strucne, obce, ku, plocha, navic}]; `ku` None = bez počtu
    katastrů, `strucne` je HTML, `navic` = další údaj („Užší oblasti: …“). `trida`: siroka (popis vedle názvu), dvojita nebo trojita (sloupce).
    `uroven` = úroveň nadpisu s názvem regionu, `jazyk` = jazyk názvů a měst, když nejsou česky."""
    h, lang = [], f' lang="{jazyk}"' if jazyk else ""
    for p in polozky:
        pocty = [pocet(p["obce"], "obec", "obce", "obcí")]
        if p["ku"] is not None:
            pocty.append(pocet(p["ku"], "katastr", "katastry", "katastrů"))
        udaje = ", ".join(pocty + [f"{cislo(p['plocha'])} km²"]).replace(" ", "\u00a0").replace(",\u00a0", ", ") + "."
        h.append(f"""<li><span class="vzorek" style="background:{p['barva']}"></span><div><h{uroven}{lang}>{e(p['nazev'])}</h{uroven}><p class="mesta"{lang}>{e(p['mesta'] or '–')}</p></div>
<div>{f"<p>{p['strucne']}</p>" if p['strucne'] else ""}<p class="udaje">{udaje}{f" {e(p['navic'])}." if p['navic'] else ""}</p></div></li>""")
    return f'<ul class="legenda {trida}">' + "\n".join(h) + "</ul>"


def legenda_regionu(mapa, regiony, barvy, popisy, sloupec="region", uzsi=None, zeme=None, katastry=True, jmena=None, uroven=3, jazyk=None,
                    abecedne=False, strediska=None):
    """Legenda regionů: města, stručný popis, počet obcí a katastrů a rozloha. `sloupec` vrstvy ku určuje členění;
    `uzsi` = název užších oblastí (sloupec podoblast), None = bez nich; `popisy` (HTML) můžou být prázdné ({}); `katastry=False` vynechá
    počet katastrů (mapy, kde je nejmenší jednotkou obec); `jmena` = jiné jméno regionu na webu; `uroven` a `jazyk` viz legenda();
    `abecedne` = regiony jsou podle abecedy, proto se sloupce čtou shora dolů. `strediska` = největší obce regionů, ve kterých
    není město. Vrací (html, statistika po regionech)."""
    ku = gpd.read_file(mapa.PODKLAD, layer="ku").fillna("")
    if zeme is not None:  # region muze presahovat zemskou hranici (Hrebecsko)
        ku = ku[ku["zeme"] == zeme]
    ku = ku[ku[sloupec] != ""]
    sid = gpd.read_file(mapa.PODKLAD, layer="sidla")
    sid = sid[sid["place"].isin(["town", "city"])].drop(columns="region")
    sid = gpd.sjoin(sid, ku[[sloupec, "geometry"]], predicate="within").sort_values("obyv", ascending=False)
    ku["plocha"] = ku.area / 1e6
    # obec patří k regionu, ve kterém leží největší část jejích katastrů
    dily = ku.groupby(["OBEC", "OKRES", sloupec], as_index=False)["plocha"].sum().sort_values("plocha", ascending=False)
    obce = dily.drop_duplicates(["OBEC", "OKRES"])[sloupec].value_counts()
    polozky, stat = [], {}
    for r in regiony:
        k = ku[ku[sloupec] == r]
        stat[r] = {"obce": int(obce.get(r, 0)), "ku": len(k), "plocha": k["plocha"].sum()}
        uz = ", ".join(sorted({p for p in k["podoblast"] if p})) if uzsi else ""
        polozky.append({"barva": barvy[r], "nazev": (jmena or {}).get(r, r), "mesta": ", ".join(list(dict.fromkeys(sid.loc[sid[sloupec] == r, "nazev"]))[:5]) or (strediska or {}).get(r, ""),
                        "strucne": popisy.get(r, ""), "navic": f"{uzsi}: {uz}" if uz else "",
                        **stat[r], "ku": len(k) if katastry else None})
    return legenda(polozky, ("dvojita" if popisy or uzsi else "trojita") + (" abecedne" if abecedne else ""), uroven, jazyk), stat


def tabulka(hlava, radky):
    """Srovnávací tabulka z textů v HTML; na telefonu se čte po řádcích pod sebou."""
    return (f'<div {POSUVNA}><table class="srovnani"><thead><tr>' + "".join(f"<th>{h}</th>" for h in hlava) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{b}</td>" for b in r) + "</tr>" for r in radky) + "</tbody></table></div>")


def prameny(polozky):
    """Seznam pramenů [(text, adresa)]; odkazem je část textu v hranatých závorkách (název díla), bez adresy zůstane jen text."""
    def polozka(t, u):
        if bool(u) != (len(re.findall(r"\[[^][]+\]", t)) == 1):
            raise SystemExit(f"pramen s adresou musí mít v hranatých závorkách právě jeden název: {t}")
        return re.sub(r"\[(.+)\]", lambda m: f'<a href="{e(u)}" rel="noopener">{m[1]}</a>', e(t))
    return '<ul class="fakta">' + "".join(f"<li>{polozka(t, u)}</li>" for t, u in polozky) + "</ul>"


# podkladová data pro oddíl „Licence“ (povinná uvedení zdrojů, viz ZDROJE v koncepty_spolecne.py)
LIC_CUZK = """<li><strong>ČÚZK, 2026</strong> – RÚIAN (hranice obcí, katastrů a České republiky) a ZABAGED® (vodní toky a plochy), licence
<a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>, podmínky:
<a href="https://cuzk.gov.cz/Predpisy/Podminky-poskytovani-prostor-dat-a-sitovych-sluzeb/Podminky-poskytovani-prostorovych-dat-CUZK.aspx">Podmínky
poskytování prostorových dat ČÚZK</a>. Upraveno: výběr území, generalizace, převod do lokálního příčného Mercatoru,
spojení katastrů do regionů.</li>"""
LIC_RELIEF = """<li><strong>Reliéf:</strong> produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space
GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Organizace odpovědné za
program Copernicus nenesou odpovědnost za jakékoli užití Copernicus WorldDEM-30.</li>"""
LIC_GKU = """<li><strong>GKÚ Bratislava, ZBGIS®</strong> – hranice katastrů, obcí a Slovenska, počty obyvatel obcí, licence
<a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>. Upraveno: výběr území, generalizace, převod do
lokálního příčného Mercatoru, spojení katastrů do regionů.</li>"""
LIC_KSH = """<li><strong>Názvy obcí, župy, okresy a počty obyvatel Maďarska:</strong> Forrás: <a href="https://www.ksh.hu/">KSH</a>
(Központi Statisztikai Hivatal), <a href="https://www.ksh.hu/apps/hntr.egyeb?p_lang=HU&amp;p_sablon=LETOLTES">Magyarország
helységnévtára</a>, stav k 1. 1. 2026, licence <a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>, podmínky:
<a href="https://www.ksh.hu/copyright">ksh.hu/copyright</a>. Upraveno: spárováno s hranicemi obcí z OpenStreetMap.</li>"""
LOGO_PUVOD = 'kohout z loga projektu <a href="https://kosarky.cz/">Kosárky.cz</a> v cihlovém mapovém špendlíku.'
LIC_IKONA = f"<li><strong>Logo a ikona webu:</strong> {LOGO_PUVOD}</li>"


def lic_osm(mapa, hranice="hranice sousedních států", hranice_dotaz="hranice států"):
    """Data z OpenStreetMap; `hranice` a `hranice_dotaz` říkají, které státní hranice z OSM mapa používá (jen když má
    ve výřezu víc sousedních států)."""
    veci = ["silnice", "železnice", "sídla", "vrcholy"]
    odkaz_hranice = ""
    if ma_vodstvo_osm(mapa):
        veci.insert(0, "vodstvo")
        odkaz_hranice += f',\n<a href="data/{OSM_DOTAZY["osm_vodstvo"]}">vodstvo</a>'
    if len(mapa.SOUSEDI) > 1:
        veci.append(hranice)
        odkaz_hranice += f',\n<a href="data/{OSM_DOTAZY["osm_hranice_statu"]}">{hranice_dotaz}</a>'
    if ma_zeme(mapa):
        veci.append("hranice historických zemí")
        odkaz_hranice += f',\n<a href="data/{OSM_DOTAZY["osm_historicke_zeme"]}">hranice zemí</a>'
    veci[0] = veci[0].capitalize()
    co = ", ".join(veci[:-1]) + " a " + veci[-1]
    skript = (f'<a href="data/priprav_podklad_{mapa.KOD}.py">skripty</a> <a href="data/priprav_podklad.py">zpracování</a>'
              if vlastni_priprava(mapa) else '<a href="data/priprav_podklad.py">skript zpracování</a>')
    return f"""<li><strong>{co}:</strong> mapová data z
<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>, licence
<a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>. Data odvozená z OSM, jak vstupují do map,
a postup jejich vzniku jsou ke stažení pod ODbL: <a href="data/{mapa.KOD}_osm_odvozena_data.gpkg">GeoPackage</a>,
<a href="data/README.txt">popis</a>, dotazy Overpass (<a href="data/{OSM_DOTAZY['osm_silnice_zeleznice']}">silnice
a železnice</a>, <a href="data/{OSM_DOTAZY['osm_sidla']}">sídla a vrcholy</a>{odkaz_hranice}) a
{skript} s <a href="data/mapa.py">nastavením mapy</a>.</li>"""


def lic_csu(ktere):
    """Počty obyvatel ze sčítání; `ktere` = které mapy je používají („mapa K“)."""
    return f"""<li><strong>Počty obyvatel</strong> ({ktere}): Český statistický úřad, Výsledky Sčítání lidu, domů a bytů 2021 –
<a href="https://csu.gov.cz/produkty/vysledky-scitani-2021-otevrena-data">otevřená data</a> (počet obyvatel základních
sídelních jednotek), licence <a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>, podmínky:
<a href="https://csu.gov.cz/podminky_pro_vyuzivani_a_dalsi_zverejnovani_statistickych_udaju_csu">Podmínky pro využívání
a další zveřejňování statistických údajů ČSÚ</a>. Upraveno: sečteno po katastrálních územích podle RÚIAN; jde o odvozený
údaj, ne o oficiální statistiku ČSÚ.</li>"""


def citace(mapa, radky, poznamka=""):
    """Hotové řádky, jak mapu citovat: [(které mapy, zdroje)], „které mapy“ je prázdné, když řádek platí pro všechny.
    Klepnutí označí celý řádek (styl.css)."""
    h = "".join(f'<p class="citace">{f"<b>{e(ktera)}:</b> " if ktera else ""}<span>Mapa: Etnomapy Kosárky.cz, '
                f'{URL.removeprefix("https://")}/{mapa.KOD}/, CC BY 4.0; {e(zdroje)}</span></p>' for ktera, zdroje in radky)
    return f"""<h3>Jak mapu citovat</h3>
{h}
<p class="pozn">{f"{e(poznamka)} " if poznamka else ""}Pokud jste mapu upravili, připište to. Úplné údaje o zdrojích jsou v tiráži mapy; u výřezu
bez tiráže uveďte i povinná znění ze seznamu podkladových dat.</p>
"""


def licence(polozky, citovat):
    """Text oddílu „Licence a podkladová data“: jak mapu citovat (citace()) a seznam podkladových dat (LIC_CUZK, lic_osm …)."""
    return f"""<p><strong>Vlastní mapy, texty a tabulky:</strong> © 2026 Etnomapy Kosárky.cz, licence
{CC_BY} (uveďte zdroj; užít je smíte i komerčně).</p>
{citovat}<h3>Podkladová data</h3>
<p>Podkladová data mají vlastní licence a jejich podmínky platí dál:</p>
<ul class="fakta">
""" + "\n".join(polozky) + "\n</ul>"


def tisk(upravy=True):
    """Odstavec ke kontaktu: tištěný plakát a vlastní úpravy (`upravy=False` je vynechá, úvodní stránka má o nich celý oddíl)."""
    sam = f"""
Kdo si chce mapu upravit sám, najde data, skripty a návod v <a href="{REPO}">repozitáři projektu</a>."""
    return f"""<p>Na stejnou adresu pište, pokud chcete hotový tištěný plakát: tisk za úplatu zprostředkuji.{sam if upravy else ""}</p>"""


def cesta_ke_koreni(adresa):
    return "../" * adresa.count("/") or "./"


def hlavicka(titul, popis, popis_kratce, adresa, obrazek):
    """Obsah <head>: `adresa` a `obrazek` jsou cesty od kořene webu."""
    koren = cesta_ke_koreni(adresa)
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titul)}</title>
<meta name="description" content="{e(popis)}">
<link rel="canonical" href="{URL}/{adresa}">
<link rel="icon" href="{koren}favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="{koren}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{koren}apple-touch-icon.png">
<meta name="theme-color" content="#ba402d">
<meta property="og:title" content="{e(titul)}">
<meta property="og:description" content="{e(popis_kratce)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}/{adresa}">
<meta property="og:image" content="{URL}/{obrazek}">"""


def pripojit(soubor, koren):
    """Odkaz na styl nebo skript s otiskem obsahu, aby prohlížeč po změně nepoužil starý soubor z mezipaměti."""
    otisk = hashlib.sha256((WEB / soubor).read_bytes()).hexdigest()[:8]
    adresa = f"{koren}{soubor}?v={otisk}"
    return f'<link rel="stylesheet" href="{adresa}">' if soubor.endswith(".css") else f'<script src="{adresa}" defer></script>'


def logo(koren, alt):
    return f'<img src="{koren}logo.svg" width="1047" height="252" alt="{alt}">'


def zahlavi(mapy, zde, titul, podtitul, koren, vedle=""):
    """Záhlaví stránky mapy: logo vede na úvodní stránku, odkazy na všechny mapy, titul a podtitul; `vedle` = hledání obce."""
    nav, nadpis = "", f"<h1>{e(titul)}</h1><p>{e(podtitul)}</p>"
    if len(mapy) > 1:
        nav = '<nav aria-label="Mapy">' + "".join(
            f'<a href="{koren}{m.KOD}/"{" aria-current=" + chr(34) + "page" + chr(34) if m is zde else ""}>{e(m.NAZEV)}</a>' for m in mapy) + "</nav>\n"
    return f"""<header class="hlava">
<a class="domu" href="{koren}">{logo(koren, "Etnomapy – všechny mapy")}</a>
{nav}<div class="titul">{f"<div>{nadpis}</div>{chr(10)}{vedle}" if vedle else nadpis}</div>
</header>"""


def pata(co, licence="#licence"):
    """Patička; `co` = co je to za stránku (a její verze)."""
    return f"""<footer class="pata"><p>{co} © 2026 Etnomapy Kosárky.cz, vlastní mapy a texty pod licencí {CC_BY};
podkladová data mají vlastní licence (<a href="{licence}">Licence a podkladová data</a>).
Podněty, dotazy a tisk: <a href="mailto:{KONTAKT}">{KONTAKT}</a>, <a href="{REPO}">repozitář</a>.</p></footer>"""


def stranka(hlava, telo, koren, skripty=(), trida=""):
    """Celá stránka: obsah <head>, tělo a skripty (cesty od kořene webu nebo hotové značky <script>)."""
    skripty = "\n".join(s if s.startswith("<") else pripojit(s, koren) for s in skripty)
    return f"""<!DOCTYPE html>
<html lang="cs">
<head>
{hlava}
{pripojit("styl.css", koren)}
{skripty}
</head>
<body{f' class="{trida}"' if trida else ""}>
<a class="preskocit" href="#obsah">Přeskočit na obsah</a>
{typografie(telo)}
</body>
</html>
"""


def data_hledani(mapa, uzemi, cislo_uzemi):
    """Obce a katastry mapy pro hledání na stránce: [katastr, obec, region, krojový okrsek, přechodné pásmo, sporné].
    `uzemi` = názvy sporných území podle čísla, `cislo_uzemi`(kód katastru, v čem se prameny liší) = číslo území, nebo "";
    „sporné“ je číslo území, 0 = zařazení není sporné, -1 = sporné zařazení mimo popsaná území."""
    ku = gpd.read_file(mapa.PODKLAD, layer="ku", ignore_geometry=True).fillna("")
    ku = ku[ku["region"] != ""].sort_values(["region", "OBEC", "NAZEV"])
    obce = [[r.NAZEV, r.OBEC, r.region, r.okrsek, int(bool(r.prechod)), int(cislo_uzemi(r.KOD, r.sporne) or (-1 if r.sporne else 0))] for r in ku.itertuples()]
    data = {"nenalezeno": f"Na mapě {mapa.NAZEV_2P} taková obec není.", "barvy": mapa.BARVY, "uzemi": uzemi, "obce": obce}
    (WEB / mapa.KOD / "obce.js").write_text(f"const HLEDANI={json.dumps(data, ensure_ascii=False, separators=(',', ':'))};\n", encoding="utf-8")
