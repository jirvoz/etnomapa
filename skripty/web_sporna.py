"""Sporná území na webu: přehledová tabulka na stránce mapy, podstránka /<mapa>/sporna/ a náhledy detailů.

Používají ho moduly web_obsah.py map, které mají texty ve skripty/sporne_prehled.py; `body` je jejich seznam BODY
(popis v záhlaví sporna_uzemi.py).
"""
import re

import web_spolecne as W
from sporna_uzemi import md2html, nazory_kratce
from web_spolecne import e

NADPIS = "Sporná území"
PODTITUL = "různé názory na rozdělení"


def pripravit(mapa, body):
    """Detaily zařazení ve sporných územích (vlastní kresba z otevřených dat; překryvy cizích map na web nepatří)."""
    img = W.WEB / mapa.KOD / "img"
    W.uklid(img, "sporne_*", {f"sporne_{b['kod']}" for b in body if b["kod"]})
    for b in body:
        if not b["kod"]:
            continue
        src = mapa.SPORNE / "mapy" / f"{b['kod']}_0_navrh.png"
        if not src.exists():
            print(f"! chybí {src.relative_to(mapa.SLOZKA)} – detail se vynechá (kreslí ho skripty mapy pro sporná území)")
            continue
        W.zmensi(src, img / f"sporne_{b['kod']}.jpg", 1800, 86)
        W.zmensi(src, img / f"sporne_{b['kod']}_nahled.jpg", 900, 82)


def web_text(t):
    """Text ze sporne_prehled.py -> HTML pro veřejnou stránku."""
    t = re.sub(r"\s*\(`[^`]*`\)", "", t)
    t = t.replace("`", "")
    return re.sub(r"(?<!\*)\*([^*<>]+)\*(?!\*)", r"<em>\1</em>", md2html(t))


def tabulka(hl, radky):
    return (f'<div {W.POSUVNA}><table class="ku"><thead><tr>' + "".join(f"<th>{e(h)}</th>" for h in hl) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in radky) + "</tbody></table></div>")


def prehled(body, cil, kotvy=False):
    """Přehledová tabulka sporných území; `cil` = začátek odkazu na území. S `kotvy` má řádek kotvu #uzemi-N, na kterou vedou
    starší odkazy, a skript stránky z ní přejde na podstránku."""
    radky = []
    for b in body:
        c = b["cislo"]
        kr = "<br>".join((f"<strong>{e(cast)}:</strong> " if cast else "") + e(nazor) for cast, nazor in nazory_kratce(b))
        kotva = f' id="uzemi-{c}" data-presun="{cil}#uzemi-{c}"' if kotvy else ""
        radky.append(f'<tr{kotva}><td class="c"><a href="{cil}#uzemi-{c}">{c}</a></td><td>{e(b["nazev"])}</td><td>{kr}</td></tr>')
    return (f'<div {W.POSUVNA.replace("tab", "tab prehled", 1)}><table class="prehled-uzemi"><thead><tr><th>Č.</th><th>Území</th>'
            f"<th>Názory v pramenech</th></tr></thead><tbody>{''.join(radky)}</tbody></table></div>")


def clanek(mapa, body, b, tab=None, souhrn="", pozn="", jednotka="po katastrech"):
    """Jedno sporné území na podstránce: názory s doklady, co ukazují mapy, detail mapy a tabulka `tab` (nadpisy, řádky)."""
    h = [f'<article class="uzemi" id="uzemi-{b["cislo"]}"><h2><span class="kod">{b["cislo"]}</span>{e(b["nazev"])}</h2>'
         f"""<div class="u-mrizka"><div class="u-nazory"><p>{web_text(b['uvod'])}</p>"""]
    for cast, nazory in b["nazory"]:
        if cast:
            h.append(f'<h3 class="cast">{e(cast)}</h3>')
        nh = "h4" if cast else "h3"
        h.append('<div class="nazory">' + "".join(
            f"<div class=\"nazor\"><{nh}>{e(nazor)}</{nh}><ul>" + "".join(f"<li>{web_text(x)}</li>" for x in doklady) + "</ul></div>"
            for nazor, doklady in nazory) + "</div>")
    mapka = ""
    if b["kod"] and (mapa.SPORNE / "mapy" / f"{b['kod']}_0_navrh.png").exists():
        nahled = W.obrazek(f"{mapa.KOD}/img/sporne_{b['kod']}_nahled.jpg", f"Zařazení v mapě {jednotka}: {b['nazev']}", "../../", lazy=True)
        mapka = (f'<a class="mapka" href="../img/sporne_{b["kod"]}.jpg">{nahled}'
                 f"<span>Zařazení v mapě {jednotka} (kliknutím zvětšit)</span></a>")
    mapy = "<h3>Co ukazují mapy</h3><ul>" + "".join(f"<li>{web_text(x)}</li>" for x in b["mapy"]) + "</ul>"
    h.append(f'</div><div class="dva"><div>{mapy}</div>{mapka}</div></div>')
    if tab:
        h.append(f"<details><summary>{souhrn}</summary>" + tabulka(*tab) + (f'<p class="pozn">{pozn}</p>' if pozn else "") + "</details>")
    i = body.index(b)
    pred, po = body[i - 1], body[(i + 1) % len(body)]
    h.append(f"""<nav class="prechod" aria-label="Další sporná území">
<a rel="prev" href="#uzemi-{pred['cislo']}">← {pred['cislo']} {e(pred['nazev'])}</a><a href="#prehled">přehled území</a>
<a rel="next" href="#uzemi-{po['cislo']}">{po['cislo']} {e(po['nazev'])} →</a></nav></article>""")
    return "".join(h)


def podstranka(mapa, body, uvod, clanky, konec=""):
    """Podstránka /<mapa>/sporna/ pro podstranky() v web_obsah.py: přehled, jednotlivá území a závěr s výzvou."""
    lista = "".join(f'<li><a href="#uzemi-{b["cislo"]}" title="{e(b["nazev"])}">{b["cislo"]}</a></li>' for b in body)
    clanky = "\n".join(clanky)
    telo = f"""<section id="prehled">
<p class="zpet"><a href="../">Zpět na mapu {e(mapa.NAZEV_2P)}</a></p>
{uvod}
{prehled(body, "")}
</section>

<nav class="cisla-uzemi" id="cisla-uzemi" aria-label="Sporná území">
<span>Území</span>
<ol>{lista}</ol>
<span class="ktere" id="ktere"></span>
</nav>

{clanky}

<section id="vsechny-katastry">
{konec}<p class="pozn">Víte o některé obci víc – kam se podle kroje, nářečí nebo zvyků hlásí?
Napište mi na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>
</section>"""
    return {"adresa": "sporna", "titul": f"{NADPIS} {mapa.NAZEV_2P} – {PODTITUL} | Etnomapy", "nadpis": NADPIS,
            "podtitul": f"{PODTITUL} {mapa.NAZEV_2P} na regiony", "trida": "sporna", "telo": telo,
            "popis": f"{len(body)} území {mapa.NAZEV_2P}, na jejichž zařazení se prameny neshodnou: jednotlivé názory, doklady a detailní mapy."}


# --- mapy, které mají jen společné tabulky (všechny kromě Slovácka); `su` = objekt sporna_uzemi.Sporna -----------------

def oddil(su, uvod, dal):
    """Oddíl „Sporná území“ na stránce mapy pro oddily() v web_obsah.py; `dal` = text odkazu na podstránku."""
    return ("sporne", NADPIS, f"{NADPIS}: {PODTITUL}",
            f'{uvod}\n{prehled(su.body, "sporna/")}\n<p class="dal"><a href="sporna/">{dal}</a></p>')


def podstranky(su, uvod):
    jeden = len(su.cteni) == 1
    pozn = (("Sloupec " if jeden else "Sloupce ") + " a ".join(f"„{n}“" for _, n in su.cteni) +
            (" je strojově přečtený z georeferencované mapy a je orientační;" if jeden else
             " jsou strojově přečtené z georeferencovaných map a jsou orientační;") +
            " číslo v závorce je podíl převažující barvy, pokud je pod 0,6" + su.cteni_pozn + ".") if su.cteni else ""
    pozn = " ".join(t for t in (su.matice_pozn, pozn) if t)
    souhrn = f"{su.jednotka[2][0].upper()}{su.jednotka[2][1:]}: zařazení v mapě a co uvádějí prameny"
    return [podstranka(su.mapa, su.body, uvod,
                       [clanek(su.mapa, su.body, b, su.tabulka(b), souhrn, pozn, su.jednotka[2]) for b in su.body])]
