#!/usr/bin/env python3
"""Vygeneruje statický web web/: pro každou zveřejněnou mapu složku web/<mapa>/ (index.html, obrázky, PDF, data z OSM)
a úvodní stránku web/index.html.

Na web jdou mapy, které mají v mapy/<mapa>/mapa.py NA_WEB = True. Texty a oddíly stránky dodává mapy/<mapa>/web_obsah.py.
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


def stranka_mapy(mapa, obsah, mapy):
    """Stránka jedné mapy; když je map víc, má nad nadpisem odkazy na ostatní."""
    dalsi = ""
    if len(mapy) > 1:
        dalsi = '<p class="dalsi"><a href="../">Všechny mapy</a>' + "".join(
            f"<strong>{e(m.NAZEV)}</strong>" if m is mapa else f'<a href="../{m.KOD}/">{e(m.NAZEV)}</a>' for m in mapy) + "</p>\n"
    hlava = W.hlavicka(obsah.TITUL, obsah.POPIS, obsah.POPIS_KRATCE, f"{mapa.KOD}/", f"{mapa.KOD}/img/{obsah.NAHLED}_nahled.jpg")
    return W.stranka(hlava, obsah.NADPIS, obsah.UVOD, obsah.oddily(), f"Etnomapa {mapa.NAZEV_2P} · verze z {mapa.DATUM}", dalsi)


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
    """Úvodní stránka pro víc map: karta každé mapy, společné licence a kontakt."""
    nazvy = vyjmenuj([m.NAZEV for m in mapy])
    popis = f"Mapy národopisných regionů volně ke stažení a k tisku jako plakát: {nazvy}."
    uvod = f"""<p class="lead">Mapy národopisných regionů volně ke stažení pro každého, kdo si je chce vytisknout jako plakát nebo je
použít v dalších materiálech: {e(nazvy)}. U každé mapy najdete PDF pro tisk, prameny a postup, jak vznikla.</p>
<p class="uvod">Kdo potřebuje mapu s regiony rozdělenými jinak nebo v jiném vzhledu, najde v <a href="{REPO}">repozitáři projektu</a>
data, skripty i návod a může si ji upravit sám, třeba s pomocí AI agenta (návod pro lidi i agenty je v souboru
<a href="{REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>"""
    karty = '<div class="grid">\n' + "\n".join(f"""<article class="card" id="{m.KOD}">
<a href="{m.KOD}/"><img src="{m.KOD}/img/{o.NAHLED}_nahled.jpg" alt="Náhled mapy {m.NAZEV_2P}"></a>
<div class="in"><h3>{e(m.NAZEV)}</h3>
<p>{e(o.ROZCESTNIK)}</p>
<div class="odkazy"><a href="{m.KOD}/">Otevřít mapu</a></div></div>
</article>""" for m, o in zip(mapy, obsahy)) + "\n</div>"
    licence = f"""<p><strong>Vlastní mapy, texty a tabulky:</strong> © 2026 Etnomapa Kosárky.cz, licence {CC_BY}
(uveďte zdroj; užít je smíte i komerčně).</p>
<p>Podkladová data mají vlastní licence a jejich podmínky platí dál. Každá mapa má jejich seznam, povinná uvedení zdrojů
a data odvozená z OpenStreetMap na své stránce: """ + vyjmenuj([f'<a href="{m.KOD}/#licence">{e(m.NAZEV)}</a>' for m in mapy]) + f""".</p>
<ul class="fakta">
{W.LIC_IKONA}
</ul>"""
    kontakt = f"""<p>Podněty ke zlepšení map nebo celého projektu, opravy a dotazy posílejte na
<a href="mailto:{KONTAKT}">{KONTAKT}</a>.</p>
{W.tisk()}"""
    # než byla na webu druhá mapa, vedla úvodní adresa na tu první; odkazy na její oddíly (/#sporne) mají platit dál
    uvod += (f'\n<script>addEventListener("DOMContentLoaded",()=>{{if(location.hash&&!document.getElementById(location.hash.slice(1)))'
             f'location.replace("{mapy[0].KOD}/"+location.hash)}})</script>')
    return W.stranka(W.hlavicka("Etnografické mapy – národopisné regiony", popis, popis, "", f"{mapy[0].KOD}/img/{obsahy[0].NAHLED}_nahled.jpg"),
                     "Etnografické mapy", uvod,
                     [("mapy", "Mapy", "Mapy", karty), ("licence", "Licence", "Licence a podkladová data", licence),
                      ("kontakt", "Kontakt", "Kontakt", kontakt)], "Etnomapa")


def main():
    mapy = katalog.na_web()
    if not mapy:
        raise SystemExit("žádná mapa nemá v mapa.py NA_WEB = True")
    if nezname := set(sys.argv[1:]) - {m.KOD for m in mapy}:
        raise SystemExit(f"na webu není mapa: {', '.join(sorted(nezname))} (jsou: {', '.join(m.KOD for m in mapy)})")
    WEB.mkdir(exist_ok=True)
    for d in WEB.iterdir():      # složky map, které na webu už nejsou
        if d.is_dir() and not d.is_symlink() and d.name not in {m.KOD for m in mapy}:
            shutil.rmtree(d)
    obsahy = [katalog.modul(m.SLOZKA / "web_obsah.py") for m in mapy]
    for m, o in zip(mapy, obsahy):
        if not sys.argv[1:] or m.KOD in sys.argv[1:]:
            print(f"{m.KOD}: obrázky, PDF a data")
            W.obrazky(m, o.KONCEPTY)
            if hasattr(o, "pripravit"):
                o.pripravit()
            W.data_osm(m, o.KONCEPTY)
        (WEB / m.KOD / "index.html").write_text(stranka_mapy(m, o, mapy), encoding="utf-8")
    W.favicon()
    for stara, nova in STARE_ADRESY.items():
        if (WEB / nova).is_dir() and not (WEB / stara).is_symlink():
            (WEB / stara).symlink_to(nova)
    (WEB / "index.html").write_text(presmerovani(mapy[0], obsahy[0]) if len(mapy) == 1 else rozcestnik(mapy, obsahy), encoding="utf-8")
    (WEB / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    velikost = sum(f.stat().st_size for f in WEB.rglob("*") if f.is_file() and not f.is_symlink())
    print(f"web/: {', '.join(m.NAZEV for m in mapy)}; {velikost / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
