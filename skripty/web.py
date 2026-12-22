#!/usr/bin/env python3
"""Vygeneruje statický web web/: pro každou zveřejněnou mapu složku web/<mapa>/ (index.html, obrázky, PDF, data z OSM)
a úvodní stránku web/index.html.

Na web jdou mapy, které mají v mapy/<mapa>/mapa.py NA_WEB = True. Texty a oddíly stránky dodává mapy/<mapa>/web_obsah.py,
kostru a společné části web_spolecne.py, styl a skript stránky web_sablony/.
Úvodní stránka se řídí počtem map: dokud je jedna, rovnou na ni přesměruje; od dvou map je to rozcestník a na stránce
každé mapy přibudou odkazy na ostatní.

Spuštění z kořene projektu:
    .venv/bin/python -I skripty/web.py                # celý web
    .venv/bin/python -I skripty/web.py slovacko       # znovu jen obrázky a data vyjmenovaných map (stránky vždy všechny)
"""
from pathlib import Path
import shutil
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import katalog
import web_spolecne as W
from web_spolecne import CC_BY, KONTAKT, REPO, WEB, e

# do 15. 12. 2026 ležely soubory mapy Slovácka přímo v kořeni webu; odkazy na staré adresy (/pdf/…) mají platit dál
STARE_ADRESY = {"img": "slovacko/img", "pdf": "slovacko/pdf", "data": "slovacko/data"}


def vyjmenuj(slova):
    if len(slova) == 1:
        return slova[0]
    spojka = " i " if " a " in slova[-2] else " a "      # „Morava a Slezsko i Česko“
    return ", ".join(slova[:-1]) + spojka + slova[-1]


# kde na stránce mapy stojí závěrečné oddíly: dva sloupce, ostatní oddíly jdou pod sebou přes celou šířku
SLOUPCE = (("postup", "prameny"), ("licence", "kontakt"))


MAIN = '<main id="obsah" tabindex="-1">'      # cíl odkazu „Přeskočit na obsah“


def menu(polozky):
    odkazy = ", ".join(f'<a href="#{i}">{e(m[0].lower() + m[1:])}</a>' for i, m in polozky)
    return f'<nav class="dal-na-strance" aria-label="Na stránce">Na stránce: {odkazy}, <a href="{REPO}">repozitář na&nbsp;GitHubu</a>.</nav>'


def oddil(i, nadpis, telo, vedle_nadpisu=""):
    h2 = f"<h2>{e(nadpis)}</h2>"
    if vedle_nadpisu:
        h2 = f'<div class="reg-hlava">{h2}\n{vedle_nadpisu}</div>'
    return f'<section id="{i}">\n{h2}\n{telo}\n</section>'


def hledani(bez_js):
    """Pole pro hledání obce v záhlaví stránky a místo pro výsledky na začátku obsahu; data jsou v obce.js."""
    return ("""<form class="hledani" id="obec" role="search">
<label for="q">Kam patří obec nebo katastr:</label>
<input id="q" type="search" autocomplete="off" spellcheck="false">
</form>""", f"""<noscript><p class="pozn">{e(bez_js)}</p></noscript>
<ul class="nalezy" id="nalezy" aria-live="polite"></ul>
""")


def stranka_mapy(mapa, obsah, mapy):
    """Stránka jedné mapy: listy map, úvodní text, oddíly z web_obsah.py a na konci dva sloupce s postupem, prameny a licencemi."""
    adresa = f"{mapa.KOD}/"
    oddily = {i: (m, nadpis, telo) for i, m, nadpis, telo in obsah.oddily()}
    sloupce = getattr(obsah, "SLOUPCE", SLOUPCE)
    zaver = [i for s in sloupce for i in s]
    polozky = [(i, oddily[i][0]) for i in [i for i in oddily if i not in zaver] + zaver]      # v pořadí, v jakém jsou na stránce
    _, n_mapy, pozn = oddily.pop("mapy")
    jedna = len(obsah.KONCEPTY) == 1
    listy = W.listy(mapa, obsah.KONCEPTY, obsah.UVOD + "\n" + pozn, getattr(obsah, "SKUPINY", None), getattr(obsah, "UDAJE", None))
    if len(obsah.KONCEPTY) > 2:      # co čtenář potřebuje k výběru, je před mapami, podrobnosti (class="pozn") pod nimi
        listy = pozn.replace('<p class="pozn">', listy + '\n<p class="pozn">')
        pozn = ""
    if not jedna:
        o_mape = "O mapách" if len(obsah.KONCEPTY) == 2 else "O mapě"
        polozky.insert(1, ("o-mape", o_mape))
        lead, zbytek = obsah.UVOD.split("</p>", 1)
    casti = [f'<section class="mapy" id="mapy">\n{menu(polozky)}\n<h2>{e(n_mapy)}</h2>\n{listy}\n</section>']
    if not jedna:
        casti.append(f'<section id="o-mape" class="dva-sloupce">\n<div><h2>{o_mape}</h2>\n{lead}</p></div>\n<div>{zbytek}\n{pozn}</div>\n</section>')
    skripty, pole, vysledky = ["web.js"], "", ""
    if hasattr(obsah, "HLEDANI_BEZ_JS"):
        pole, vysledky = hledani(obsah.HLEDANI_BEZ_JS)
        W.data_hledani(mapa, *obsah.uzemi_hledani())
        skripty.insert(0, f"{mapa.KOD}/obce.js")
    for i, (_, nadpis, telo) in oddily.items():
        if i in zaver:
            continue
        casti.append(oddil(i, nadpis, telo, '<a class="k-hledani" href="#q">Hledat obec nebo katastr</a>' if pole and i == "regiony" else ""))
    casti.append('<div class="tiraz-oddily">\n' + "\n".join(
        "<div>\n" + "\n".join(oddil(i, *oddily[i][1:]) for i in s) + "\n</div>" for s in sloupce) + "\n</div>")
    koren = W.cesta_ke_koreni(adresa)
    telo = (W.zahlavi(mapy, mapa, mapa.NAZEV, obsah.PODTITUL, koren, pole) + f"\n\n{MAIN}\n{vysledky}" + "\n\n".join(casti) + "\n</main>\n\n"
            + W.pata(f"Etnomapa {mapa.NAZEV_2P}, verze z&nbsp;{mapa.DATUM}."))
    hlava = W.hlavicka(obsah.TITUL, obsah.POPIS, obsah.POPIS_KRATCE, adresa, f"{mapa.KOD}/img/{obsah.NAHLED}_nahled.jpg")
    return W.stranka(hlava, telo, koren, skripty)


def podstranka(mapa, obsah, mapy, p):
    """Podstránka mapy: slovník {adresa, titul, nadpis, podtitul, popis, telo, trida} z obsah.podstranky()."""
    adresa = f"{mapa.KOD}/{p['adresa']}/"
    koren = W.cesta_ke_koreni(adresa)
    telo = (W.zahlavi(mapy, mapa, p["nadpis"], p["podtitul"], koren) + f"\n\n{MAIN}\n{p['telo']}\n</main>\n\n"
            + W.pata(f"Etnomapa {mapa.NAZEV_2P}, verze z&nbsp;{mapa.DATUM}.", "../#licence"))
    hlava = W.hlavicka(p["titul"], p["popis"], p["popis"], adresa, f"{mapa.KOD}/img/{obsah.NAHLED}_nahled.jpg")
    return W.stranka(hlava, telo, koren, ["web.js"], p["trida"])


def presmerovani(mapa, obsah):
    """Úvodní stránka, dokud je na webu jediná mapa: přesměruje na ni i s kotvou (na mapách je vytištěné …/#licence)."""
    hlava = W.hlavicka(obsah.TITUL, obsah.POPIS, obsah.POPIS_KRATCE, f"{mapa.KOD}/", f"{mapa.KOD}/img/{obsah.NAHLED}_nahled.jpg")
    return f"""<!DOCTYPE html>
<html lang="cs">
<head>
{hlava}
<script>location.replace("{mapa.KOD}/" + location.hash)</script>
<noscript><meta http-equiv="refresh" content="0; url={mapa.KOD}/"></noscript>
</head>
<body><p><a href="{mapa.KOD}/">{e(obsah.TITUL)}</a></p></body>
</html>
"""


def rozcestnik(mapy, obsahy):
    """Úvodní stránka pro víc map: list každé mapy (první je velký), jak mapy číst, společné licence a kontakt."""
    nazvy = vyjmenuj([m.NAZEV for m in mapy])
    popis = f"Mapy národopisných regionů volně ke stažení a k tisku jako plakát: {nazvy}."
    listy = []
    for poradi, (m, o) in enumerate(zip(mapy, obsahy)):
        podoby = ""
        if len(o.KONCEPTY) > 2:
            podoby = '\n<p class="podoby-odkazy">Podoby mapy: ' + ", ".join(
                f'<a href="{m.KOD}/#mapa-{p}">{p}&nbsp;{e(nazev[0].lower() + nazev[1:])}</a>' for p, _, nazev, *_ in o.KONCEPTY) + ".</p>"
        # první mapa je velká, ostatní mají na telefonu půlku a na počítači necelou čtvrtinu šířky
        nahled = W.obrazek(f"{m.KOD}/img/{o.NAHLED}_nahled.jpg", f"Náhled mapy {m.NAZEV_2P}",
                           **({"lazy": True, "maly": f"{m.KOD}/img/{o.NAHLED}_maly.jpg", "sizes": "(max-width:900px) 47vw, 270px"} if poradi else {}))
        listy.append(f"""<article class="list{'' if poradi else ' hlavni'}" id="{m.KOD}">
<a class="ram" href="{m.KOD}/">{nahled}</a>
<div class="okraj"><h2><a href="{m.KOD}/">{e(m.NAZEV)}</a></h2><span>{e(o.OKRAJ)}</span></div>
<p>{e(o.ROZCESTNIK)}</p>{podoby}
</article>""")
    uprava = f"""<p>Kdo chce změnit členění regionů nebo vzhled mapy, najde v <a href="{REPO}">repozitáři projektu</a>
data, skripty i návod a může si ji upravit sám, třeba s pomocí AI agenta (návod pro lidi i agenty je v souboru
<a href="{REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>"""
    cteni = (W.SABLONY / "cteni.html").read_text(encoding="utf-8").replace("{{uprava}}", uprava)
    licence = vyjmenuj([f'<a href="{m.KOD}/#licence">{e(m.NAZEV)}</a>' for m in mapy])
    hlava = W.hlavicka("Etnomapa – etnografické mapy národopisných regionů ke stažení", popis, popis, "", f"{mapy[0].KOD}/img/{obsahy[0].NAHLED}_nahled.jpg")
    # než byla na webu druhá mapa, vedla úvodní adresa na tu první; odkazy na její oddíly (/#sporne) mají platit dál
    presun = ('<script>addEventListener("DOMContentLoaded",()=>{if(location.hash&&!document.getElementById(location.hash.slice(1)))'
              f'location.replace("{mapy[0].KOD}/"+location.hash)}})</script>')
    return W.stranka(hlava, f"""<header class="hlava">
<div class="titul"><h1>{W.logo("./", "Etnomapa")}</h1><p>etnografické mapy volně ke stažení a k tisku</p></div>
<nav aria-label="Na stránce"><a href="#mapy">Mapy</a><a href="#cteni">Jak mapy číst</a><a href="#licence">Licence</a><a href="#kontakt">Kontakt</a><a href="{REPO}">Repozitář na&nbsp;GitHubu</a></nav>
</header>

{MAIN}
<div class="listy" id="mapy">
{chr(10).join(listy)}
</div>

{cteni}
<div class="mimoram">
<div>
<section id="o-mapach">
<h2>O mapách</h2>
<p class="lead">Mapy národopisných regionů volně ke stažení pro každého, kdo si je chce vytisknout jako plakát nebo je
použít v dalších materiálech: {e(nazvy)}. U každé mapy najdete PDF pro tisk, prameny a postup, jak vznikla.</p>
</section>
<section id="kontakt">
<h2>Tisk a kontakt</h2>
<p>Podněty ke zlepšení map nebo celého projektu, opravy a dotazy posílejte na
<a href="mailto:{KONTAKT}">{KONTAKT}</a>.</p>
{W.tisk()}
</section>
</div>

<section id="tiraz">
<h2>Licence a podkladová data</h2>
<dl class="tiraz">
<dt id="licence">Vlastní mapy, texty a tabulky</dt>
<dd>© 2026 Etnomapa Kosárky.cz, licence {CC_BY} (uveďte zdroj; užít je smíte i komerčně).</dd>
<dt>Podkladová data</dt>
<dd>Podkladová data mají vlastní licence a jejich podmínky platí dál. Každá mapa má jejich seznam, povinná uvedení zdrojů
a data odvozená z OpenStreetMap na své stránce: {licence}.</dd>
<dt>Logo a ikona webu</dt>
<dd>{W.LOGO_PUVOD[0].upper() + W.LOGO_PUVOD[1:]}</dd>
</dl>
</section>
</div>
</main>

{W.pata("Etnomapa.")}""", "./", [presun], "uvodni")


def main():
    mapy = katalog.na_web()
    if not mapy:
        raise SystemExit("žádná mapa nemá v mapa.py NA_WEB = True")
    if nezname := set(sys.argv[1:]) - {m.KOD for m in mapy}:
        raise SystemExit(f"na webu není mapa: {', '.join(sorted(nezname))} (jsou: {', '.join(m.KOD for m in mapy)})")
    WEB.mkdir(exist_ok=True)
    for d in WEB.iterdir():      # složky map, které na webu už nejsou
        if d.is_dir() and not d.is_symlink() and d.name not in {"pisma"} | {m.KOD for m in mapy}:
            shutil.rmtree(d)
    W.styl_a_pisma()
    W.logo_a_ikony()
    obsahy = [katalog.modul(m.SLOZKA / "web_obsah.py") for m in mapy]
    for m, o in zip(mapy, obsahy):
        if not sys.argv[1:] or m.KOD in sys.argv[1:]:
            print(f"{m.KOD}: obrázky, PDF a data")
            W.obrazky(m, o.KONCEPTY, o.NAHLED)
            if hasattr(o, "pripravit"):
                o.pripravit()
            W.data_osm(m, o.KONCEPTY)
        (WEB / m.KOD / "index.html").write_text(stranka_mapy(m, o, mapy), encoding="utf-8")
        for p in o.podstranky() if hasattr(o, "podstranky") else []:
            (WEB / m.KOD / p["adresa"]).mkdir(exist_ok=True)
            (WEB / m.KOD / p["adresa"] / "index.html").write_text(podstranka(m, o, mapy, p), encoding="utf-8")
    for stara, nova in STARE_ADRESY.items():
        if (WEB / nova).is_dir() and not (WEB / stara).is_symlink():
            (WEB / stara).symlink_to(nova)
    (WEB / "index.html").write_text(presmerovani(mapy[0], obsahy[0]) if len(mapy) == 1 else rozcestnik(mapy, obsahy), encoding="utf-8")
    (WEB / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    velikost = sum(f.stat().st_size for f in WEB.rglob("*") if f.is_file() and not f.is_symlink())
    print(f"web/: {', '.join(m.NAZEV for m in mapy)}; {velikost / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
