"""Obsah webové stránky mapy Slovenska (https://etnomapa.kosarky.cz/slovensko/). Mapa je slovensky, stránka česky.

Stránku z něj sestaví skripty/web.py, kostra a společné části jsou ve skripty/web_spolecne.py. Co modul musí obsahovat,
popisuje záhlaví mapy/slovacko/web_obsah.py. Je na ní jen mapa dnešních regionů.
"""
from pathlib import Path
import katalog
import web_spolecne as W

MAPA = katalog.nacti(Path(__file__).resolve().parent.name)
PUBLIKACE = "https://www.scitanie.sk/analyzy/kulturne-regiony-slovenska"

KONCEPTY = [
    ("B", "koncept_B_kulturne_regiony_2025", "Dnešní kulturní regiony",
     f"{len(MAPA.REGIONY)} kulturních regionů Slovenska na stínovaném reliéfu, s městy a řekami. List je A3 na šířku, v měřítku "
     "1 : 1 080 000, texty jsou slovensky.",
     "Každá obec je zařazená podle soupisu z roku 2025. Hodí se k dnešnímu folklornímu dění, výuce a cestování.",
     "Historické stolice a župy nebere v úvahu, takže se od starších národopisných prací liší. Popsaná jsou jen města."),
]

TITUL = "Etnografická mapa – kulturní regiony Slovenska"
NADPIS = "Etnografická mapa Slovenska"
POPIS = (f"Mapa {len(MAPA.REGIONY)} dnešních kulturních regionů Slovenska volně ke stažení a k tisku jako plakát: od Záhorie a Kysuc po Šariš "
         "a Zemplín. Přehled regionů, prameny a postup.")
POPIS_KRATCE = "Mapa dnešních kulturních regionů Slovenska volně ke stažení a k tisku."
ROZCESTNIK = f"{len(MAPA.REGIONY)} dnešních kulturních regionů podle soupisu obcí z roku 2025. Texty na mapě jsou slovensky."
NAHLED = "koncept_B_kulturne_regiony_2025"
UVOD = f"""<p class="lead">Mapa dnešních kulturních regionů Slovenska – od Záhorie a Kysuc přes Liptov a Horehronie po Šariš a Zemplín – volně
ke stažení pro každého, kdo si ji chce vytisknout jako plakát nebo ji použít v dalších materiálech. Texty na mapě jsou slovensky.</p>
<p class="uvod">Regiony vymezil Ústav etnológie a sociálnej antropológie SAV se Štatistickým úřadem SR v publikaci
<a href="{PUBLIKACE}" rel="noopener">Kultúrne regióny Slovenska</a> (2025). Kdo chce mapu rozdělit jinak, najde
v <a href="{W.REPO}">repozitáři projektu</a> skripty i návod (soubor <a href="{W.REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="pozn">Mapa je kreslená z otevřených dat ZBGIS®, OpenStreetMap a Copernicus. Smíte ji šířit a upravovat, i komerčně, pod
licencí CC BY 4.0 (uveďte zdroj); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>"""

PRAMENY = [
    ("Z. Podmanická (ed.): Kultúrne regióny Slovenska (Štatistický úrad SR, Bratislava 2025) – vymezení regionů a soupis obcí", PUBLIKACE),
    ("M. Benža: Regionalizácia Slovenska (Kontexty 2/2011) – přehled starších členění", "https://kmkt.sk/kontexty/regionalizacia-slovenska/"),
]
LIC_REGIONY = f"""<li><strong>Vymezení regionů a zařazení obcí:</strong> <a href="{PUBLIKACE}" rel="noopener">Kultúrne regióny Slovenska</a>,
Štatistický úrad SR ve spolupráci s Ústavem etnológie a sociálnej antropológie SAV, 2025. Při dalším užití mapy uveďte i tento zdroj.</li>"""


def oddily():
    regiony, _ = W.tabulka_regionu(MAPA, MAPA.LEGENDA, MAPA.BARVY, {}, sloupec="region_2025")
    return [
        ("mapy", "Mapa", "Mapa ke stažení", f"""<p class="pozn">Z vektorového PDF se dá vytisknout na A3 i zvětšit na A1 až B0; jen stínování
terénu je vložený obrázek. Kliknutím na mapu se otevře velký obrázek.</p>
{W.karty(MAPA, KONCEPTY)}"""),

        ("regiony", "Regiony", "Regiony na mapě", f"""{regiony}
<p class="pozn">Počty platí pro hranice na mapě; za obce se počítají i městské části Bratislavy a Košic. Vojenský obvod Valaškovce
žádný region nemá, na mapě je proto bez barvy.</p>"""),

        ("postup", "Jak mapa vznikla", "Jak mapa vznikla", """<ul class="fakta">
<li><strong>Regiony:</strong> publikace je vymezuje podle toho, k jakému regionu se lidé hlásí, a podle terénu, povodí a cest. Bratislava
a Košice jsou samostatné regiony.</li>
<li><strong>Zařazení obcí:</strong> každá obec má na mapě region podle soupisu v publikaci.</li>
<li><strong>Hranice:</strong> spojil jsem katastry obcí z otevřených dat ZBGIS®. Kresba, barvy a rozvržení mapy jsou vlastní.</li>
</ul>"""),

        ("prameny", "Prameny", "Prameny", W.prameny(PRAMENY)),

        ("licence", "Licence", "Licence a podkladová data",
         W.licence([LIC_REGIONY, W.LIC_GKU, W.LIC_RELIEF, W.lic_osm(MAPA), W.LIC_IKONA])),

        ("kontakt", "Kontakt", "Kontakt", f"""<p>Podněty, opravy a dotazy posílejte na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>
{W.tisk()}"""),
    ]
