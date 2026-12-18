"""Společné části webu: kostra stránky, styl, karty map, licence podkladových dat, obrázky, ikony a data z OpenStreetMap.

Používá je web.py (sestaví celý web) a web_obsah.py jednotlivých map (mapy/<kód>/web_obsah.py).
"""
from pathlib import Path
import html
import re
import shutil
import subprocess

import geopandas as gpd

from katalog import ROOT

WEB = ROOT / "web"
URL = "https://etnomapa.kosarky.cz"
KONTAKT = "etnomapa@kosarky.cz"
REPO = "https://github.com/jirvoz/etnomapa"
CC_BY = '<a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>'

# ikona webu: vyšitý tulipán z Vápenice (vektorový obtah, původ v souboru a v oddílu Licence)
IKONA = (ROOT / "skripty/web_ikona.svg").read_text(encoding="utf-8")
FAVICON_SVG = IKONA.replace('viewBox="0 0 64 64">', 'viewBox="0 0 64 64"><title>Etnografická mapa</title>', 1)

CSS = """
:root{--bg:#faf6ee;--ink:#23201c;--mut:#6a635a;--line:#e3dccd;--acc:#b5121b;--card:#fff}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif}
a{color:#8f0e15}
header{background:#fff;border-bottom:6px solid var(--acc)}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}
header .wrap{padding-top:38px;padding-bottom:28px}
h1{font-size:clamp(2.1rem,5vw,3.6rem);line-height:1.05;margin:0 0 .35em;letter-spacing:-.02em}
h2{font-size:1.75rem;margin:2.6em 0 .6em;padding-top:.4em;border-top:1px solid var(--line)}
h3{font-size:1.15rem;margin:0 0 .3em}
.lead{font-size:1.15rem;max-width:60em;margin:.2em 0 .8em}
.uvod{max-width:60em;margin:.2em 0 .8em}
.dalsi{margin:0 0 1em;color:var(--mut)}
.dalsi a,.dalsi strong{margin-right:.9em}
nav{margin-top:1.1em;display:flex;flex-wrap:wrap;gap:.5em 1.2em;font-size:.97rem}
.grid{display:grid;gap:22px;grid-template-columns:repeat(auto-fill,minmax(330px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
.card img{display:block;width:100%;height:250px;object-fit:cover;object-position:center;border-bottom:1px solid var(--line);background:#eee}
.card .in{padding:14px 16px 16px;display:flex;flex-direction:column;gap:.55em;flex:1}
.siroke{grid-template-columns:repeat(auto-fit,minmax(min(100%,480px),1fr))}
.siroke .card img{height:auto}
.card p{margin:0;font-size:.95rem}
.kod{display:inline-block;background:var(--acc);color:#fff;border-radius:5px;padding:0 .45em;margin-right:.4em;font-weight:700}
.plus::before{content:"+ ";font-weight:700;color:#2c7a3f}
.minus::before{content:"− ";font-weight:700;color:#a33}
.odkazy{margin-top:auto;font-size:.93rem;display:flex;gap:1.1em;padding-top:.3em}
.tiles{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));margin:1em 0 1.4em}
.tile{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.tile b{display:block;font-size:1.7rem;line-height:1.15}
.tile span{color:var(--mut);font-size:.9rem}
ul.fakta{padding-left:1.2em;max-width:62em}
ul.fakta li{margin:.45em 0}
.tab{overflow-x:auto;background:#fff;border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:.93rem}
th,td{text-align:left;padding:.55em .8em;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#f4efe3;font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:0}
td.c{white-space:nowrap;text-align:right}
.chip{display:inline-block;width:.95em;height:.95em;border-radius:3px;margin-right:.45em;vertical-align:-.1em;border:1px solid rgba(0,0,0,.25)}
.uzemi{background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin:22px 0}
.uzemi>h3{font-size:1.25rem;margin-bottom:.45em}
.uzemi>p{max-width:64em}
.cast{margin:1.2em 0 0;font-size:1rem}
.nazory{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));margin:.7em 0 1.1em}
.nazor{border:1px solid var(--line);border-radius:8px;padding:10px 13px;background:#fdfbf6}
.nazor h5{margin:0 0 .35em;font-size:.98rem;line-height:1.35}
.nazor ul{margin:.3em 0 0;padding-left:1.3em;font-size:.92rem}
.nazor li{margin:.28em 0}
.dva{display:grid;gap:18px;grid-template-columns:minmax(0,1.55fr) minmax(220px,1fr);align-items:start}
.dva h4{margin:.1em 0 .3em;font-size:1rem}
.dva ul{margin:0;padding-left:1.2em;font-size:.94rem}
.dva li{margin:.35em 0}
.mapka{display:block;border:1px solid var(--line);border-radius:8px;overflow:hidden;text-decoration:none;color:var(--mut);font-size:.86rem;background:#fff}
.mapka img{display:block;width:100%;height:auto}
.mapka span{display:block;padding:.35em .7em}
table.ku{font-size:.8rem}
table.ku th{white-space:normal}
@media (max-width:760px){.dva{grid-template-columns:1fr}.uzemi{padding:14px 14px}}
details{margin:1.2em 0}
summary{cursor:pointer;font-weight:600}
.pozn{color:var(--mut);font-size:.92rem;max-width:62em}
footer{margin-top:3.5em;background:#fff;border-top:1px solid var(--line);font-size:.9rem;color:var(--mut)}
footer .wrap{padding-top:22px;padding-bottom:30px}
@media (max-width:560px){body{font-size:16px}.card img{height:200px}}
"""


def e(s):
    return html.escape(str(s))


def cislo(v, des=0):
    return f"{v:,.{des}f}".replace(",", " ").replace(".", ",")


# ----------------------------------------------------------------- obrázky a soubory

def zmensi(src, cil, velikost, kvalita):
    cil.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["magick", str(src), "-resize", f"{velikost}x{velikost}", "-quality", str(kvalita), "-interlace", "Plane",
                    str(cil)], check=True)


def uklid(slozka, maska, platne):
    """Smaže soubory, které už nepatří k žádnému platnému jménu (přejmenovaná nebo zrušená mapa)."""
    for f in slozka.glob(maska):
        if f.name.split(".")[0].removesuffix("_nahled") not in platne:
            f.unlink()


def obrazky(mapa, koncepty):
    """Velký obrázek, náhled a PDF každé podoby mapy."""
    img, pdf = WEB / mapa.KOD / "img", WEB / mapa.KOD / "pdf"
    pdf.mkdir(parents=True, exist_ok=True)
    platne = {jm for _, jm, *_ in koncepty}
    uklid(img, "koncept_*", platne)
    uklid(pdf, "koncept_*", platne)
    for _, jm, *_ in koncepty:
        zmensi(mapa.KONCEPTY / f"{jm}.png", img / f"{jm}.jpg", 3000, 86)
        zmensi(mapa.KONCEPTY / f"{jm}.png", img / f"{jm}_nahled.jpg", 1100, 82)
        shutil.copyfile(mapa.KONCEPTY / f"{jm}.pdf", pdf / f"{jm}.pdf")


def favicon():
    (WEB / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    png = []
    for v in (16, 32, 48):
        f = WEB / f"_fav{v}.png"
        subprocess.run(["magick", "-background", "none", "-density", "1200", str(WEB / "favicon.svg"), "-resize", f"{v}x{v}",
                        str(f)], check=True)
        png.append(str(f))
    subprocess.run(["magick", *png, str(WEB / "favicon.ico")], check=True)
    pozadi = re.search(r'<rect width="64" height="64" rx="13" fill="(#[0-9a-f]{6})"', IKONA).group(1)
    # iOS si rohy zaoblí samo: průhledné rohy se vyplní barvou pozadí ikony
    subprocess.run(["magick", "-background", pozadi, "-density", "1200", str(WEB / "favicon.svg"), "-resize", "180x180",
                    "-flatten", str(WEB / "apple-touch-icon.png")], check=True)
    subprocess.run(["magick", "-background", "none", "-density", "1200", str(WEB / "favicon.svg"), "-resize", "512x512",
                    str(WEB / "icon-512.png")], check=True)
    for f in png:
        Path(f).unlink()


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
                  f"              a okresem a s regionem a skupinou, do kterých obec řadí Etnomapa {mapa.NAZEV_2P}; odkud jsou,\n"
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
    (d / "README.txt").write_text(f"""Etnomapa {mapa.NAZEV_2P} – data odvozená z OpenStreetMap (stav {mapa.DATUM})

{gpkg} (GeoPackage, WGS84, EPSG:4326), vrstvy tak, jak vstupují do map:
  sidla     – sídla (OSM place=*) s názvem a počtem obyvatel; přidané atributy: stat (kód státu podle vrstvy staty),
              {"" if vlastni else f"region (region, do kterého sídlo řadí Etnomapa {mapa.NAZEV_2P}), "}status (status obce podle {status[0]}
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

def karty(mapa, koncepty):
    """Karty podob mapy: (písmeno, soubor, název, popis, co je na ní dobré, co je její nevýhoda). Jedna nebo dvě podoby
    mají velké karty s celou mapou; jediná podoba je bez písmene."""
    pismeno = (lambda kod: f'<span class="kod">{kod}</span>') if len(koncepty) > 1 else (lambda kod: "")
    return f'<div class="grid{" siroke" if len(koncepty) < 3 else ""}">\n' + "".join(f"""<article class="card" id="mapa-{kod}">
<a href="img/{jm}.jpg"><img src="img/{jm}_nahled.jpg" alt="Mapa {kod} – {e(nazev)}: náhled mapy {mapa.NAZEV_2P}" loading="lazy"></a>
<div class="in"><h3>{pismeno(kod)}{e(nazev)}</h3>
<p>{e(popis)}</p><p class="plus">{e(plus)}</p><p class="minus">{e(minus)}</p>
<div class="odkazy"><a href="img/{jm}.jpg">Velký náhled</a><a href="pdf/{jm}.pdf">PDF pro tisk (vektor)</a></div></div>
</article>""" for kod, jm, nazev, popis, plus, minus in koncepty) + "\n</div>"


def chip(barva):
    return f'<span class="chip" style="background:{barva}"></span>'


def tabulka_regionu(mapa, regiony, barvy, popisy, sloupec="region", nadpis="Region", uzsi=None, zeme=None, katastry=True):
    """Tabulka regionů: města, počet obcí a katastrů, rozloha a stručný popis (HTML). `sloupec` vrstvy ku určuje členění;
    `uzsi` = nadpis sloupce s užšími oblastmi (sloupec podoblast), None = bez něj; bez `popisy` ({}) chybí poslední sloupec; `katastry=False`
    vynechá sloupec katastrů (mapy, kde je nejmenší jednotkou obec). Vrací (html, statistika po regionech)."""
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
    radky, stat = [], {}
    for r in regiony:
        k = ku[ku[sloupec] == r]
        stat[r] = {"obce": int(obce.get(r, 0)), "ku": len(k), "plocha": k["plocha"].sum()}
        mesta = list(dict.fromkeys(sid.loc[sid[sloupec] == r, "nazev"]))[:5]
        uz = ", ".join(sorted({p for p in k["podoblast"] if p})) or "–"
        radky.append(f"""<tr><td>{chip(barvy[r])}<strong>{e(r)}</strong></td><td>{e(', '.join(mesta) or '–')}</td>
<td class="c">{cislo(stat[r]['obce'])}</td>""" + (f'<td class="c">{cislo(len(k))}</td>' if katastry else "") + f"""<td class="c">{cislo(stat[r]['plocha'])}</td>"""
                     + (f"<td>{e(uz)}</td>" if uzsi else "") + (f"<td>{popisy.get(r, '')}</td>" if popisy else "") + "</tr>")
    hlava = [nadpis, "Města", "Obcí"] + (["Katastrů"] if katastry else []) + ["km²"] + ([uzsi] if uzsi else []) + (["Stručně"] if popisy else [])
    return ('<div class="tab"><table><thead><tr>' + "".join(f"<th>{e(h)}</th>" for h in hlava) + "</tr></thead><tbody>"
            + "\n".join(radky) + "</tbody></table></div>"), stat


def tabulka(hlava, radky):
    """Tabulka z textů v HTML."""
    return ('<div class="tab"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in hlava) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{b}</td>" for b in r) + "</tr>" for r in radky) + "</tbody></table></div>")


def prameny(polozky):
    return '<ul class="fakta">' + "".join(
        f'<li><a href="{e(u)}" rel="noopener">{e(t)}</a></li>' if u else f"<li>{e(t)}</li>" for t, u in polozky) + "</ul>"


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
LIC_IKONA = """<li><strong>Ikona stránky:</strong> vyšitý tulipán z mužské vesty z Vápenice (Moravské Kopanice), vektorový obtah podle
fotografie Národního ústavu lidové kultury, inv. č. 1518,
<a href="https://www.esbirky.cz/predmet/muzska-vesta-3699711">eSbírky</a>, licence
<a href="https://creativecommons.org/licenses/by/4.0/deed.cs">CC BY 4.0</a>; upraveno: vektorový obtah, zjednodušení, výřez.</li>"""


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


def licence(polozky):
    """Text oddílu „Licence a podkladová data“ se seznamem podkladových dat (LIC_CUZK, lic_osm …)."""
    return f"""<p><strong>Vlastní mapy, texty a tabulky:</strong> © 2026 Etnomapa Kosárky.cz, licence
{CC_BY} (uveďte zdroj; užít je smíte i komerčně).
Podkladová data mají vlastní licence a jejich podmínky platí dál:</p>
<ul class="fakta">
""" + "\n".join(polozky) + "\n</ul>"


def tisk():
    """Odstavec ke kontaktu: tištěný plakát a vlastní úpravy."""
    return f"""<p>Na stejnou adresu pište, pokud chcete hotový tištěný plakát: tisk za úplatu zprostředkuji.
Kdo si chce mapu upravit sám, najde data, skripty a návod v <a href="{REPO}">repozitáři projektu</a>.</p>"""


def hlavicka(titul, popis, popis_kratce, adresa, obrazek):
    """Obsah <head>: `adresa` a `obrazek` jsou cesty od kořene webu."""
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titul)}</title>
<meta name="description" content="{e(popis)}">
<link rel="canonical" href="{URL}/{adresa}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#b5121b">
<meta property="og:title" content="{e(titul)}">
<meta property="og:description" content="{e(popis_kratce)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}/{adresa}">
<meta property="og:image" content="{URL}/{obrazek}">"""


def stranka(hlava, nadpis, uvod, oddily, pata, nad_nadpisem=""):
    """Celá stránka. `oddily` = [(id, položka v menu, nadpis, html)]; `pata` = začátek patičky (co je to za stránku)."""
    menu = "".join(f'<a href="#{i}">{e(m)}</a>' for i, m, *_ in oddily)
    telo = "\n\n".join(f'<h2 id="{i}">{e(n)}</h2>\n{h}' for i, _, n, h in oddily)
    return f"""<!DOCTYPE html>
<html lang="cs">
<head>
{hlava}
<style>{CSS}</style>
</head>
<body>
<header><div class="wrap">
{nad_nadpisem}<h1>{e(nadpis)}</h1>
{uvod}
<nav>{menu}<a href="{REPO}">Repozitář na GitHubu</a></nav>
</div></header>
<main class="wrap">

{telo}
</main>
<footer><div class="wrap">{pata} · © 2026 Etnomapa Kosárky.cz, vlastní mapy
a texty pod licencí {CC_BY};
podkladová data mají vlastní licence (<a href="#licence">Licence a podkladová data</a>) ·
podněty, dotazy a tisk: <a href="mailto:{KONTAKT}">{KONTAKT}</a> ·
<a href="{REPO}">repozitář</a></div></footer>
</body>
</html>
"""
