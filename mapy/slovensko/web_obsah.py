"""Obsah webové stránky mapy Slovenska (https://etnomapa.kosarky.cz/slovensko/). Mapy jsou slovensky, stránka česky.

Stránku z něj sestaví skripty/web.py, kostra a společné části jsou ve skripty/web_spolecne.py. Co modul musí obsahovat,
popisuje záhlaví mapy/slovacko/web_obsah.py. Co je potřeba před zveřejněním, je v README.md, oddíl 3.
"""
from pathlib import Path
import katalog
import web_spolecne as W
from web_spolecne import e

MAPA = katalog.nacti(Path(__file__).resolve().parent.name)

KONCEPTY = [
    ("A", "koncept_A_tradicne_regiony", "Tradiční regiony",
     f"{len(MAPA.REGIONY)} etnografických regionů první poloviny 20. století podle R. Stoličné-Mikolajové a K. Novákové. Vycházejí z bývalých žup, "
     "pohoří a řek.",
     "Hodí se ke krojům, zvykům a staré lidové kultuře.",
     "Pramen vymezuje regiony slovně, bez soupisu obcí; na okrajích jsou proto hranice přibližné, nejvíc u Žitného ostrova."),
    ("B", "koncept_B_kulturne_regiony_2025", "Dnešní regiony",
     f"{len(MAPA.REGIONY_2025)} kulturních regionů podle soupisu Štatistického úradu SR a Ústavu etnológie a sociálnej antropológie SAV z roku 2025. "
     "Vycházejí z toho, kam se lidé hlásí dnes.",
     "Každá obec je zařazená podle soupisu. Hodí se k dnešnímu folklornímu dění, výuce a cestování.",
     "Historické stolice a župy nebere v úvahu, takže se od starších národopisných prací liší."),
]

TITUL = "Etnografická mapa – regiony Slovenska"
NADPIS = "Etnografická mapa Slovenska"
POPIS = ("Dvě mapy regionů Slovenska volně ke stažení a k tisku jako plakát: tradiční etnografické regiony první poloviny 20. století "
         "a dnešní kulturní regiony z roku 2025.")
POPIS_KRATCE = "Dvě mapy regionů Slovenska volně ke stažení: tradiční etnografické regiony a dnešní kulturní regiony."
ROZCESTNIK = (f"Dvě mapy na výběr: {len(MAPA.REGIONY)} tradičních etnografických regionů první poloviny 20. století a {len(MAPA.REGIONY_2025)} dnešních "
              "kulturních regionů. Texty na mapách jsou slovensky.")
NAHLED = "koncept_A_tradicne_regiony"
UVOD = f"""<p class="lead">Mapa Slovenska ve dvou podobách, ze kterých si můžete vybrat: tradiční etnografické regiony první poloviny
20. století a dnešní kulturní regiony. Obě jsou slovensky a volně ke stažení pro každého, kdo si je chce vytisknout jako plakát nebo
použít v dalších materiálech.</p>
<p class="uvod">Kdo chce mapu rozdělit jinak, najde v <a href="{W.REPO}">repozitáři projektu</a> data, skripty i návod (soubor
<a href="{W.REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="pozn">Mapy jsou kreslené z otevřených dat ZBGIS®, OpenStreetMap a Copernicus. Smíte je šířit a upravovat, i komerčně, pod
licencí CC BY 4.0 (uveďte zdroj); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>"""

ROZDILY = [
    ("Zvolensko a severní Tekov (Kremnica, Nová Baňa)", "Stredné Pohronie, Podpoľanie; Tekov zůstává jen na jihu"),
    ("Trenčiansko, Žilinsko a Kysuce", "Stredné Považie, Horné Považie, Kysuce"),
    ("Nitriansko", "Horná Nitra, Stredné Ponitrie, Dolná Nitra, část Podunajska"),
    ("Trnavsko", "Dolné Považie, část Malokarpatska, Žitný ostrov"),
    ("Gemer, Abov, Malokarpatsko", "navíc samostatně Malohont, Košice, Bratislava"),
]

PRAMENY = [
    ("R. Stoličná-Mikolajová, K. Nováková: Kulinárna kultúra regiónov Slovenska (Ústav etnológie SAV, VEDA, Bratislava 2012)",
     "https://www.sav.sk/uploads/monography/40/119/fulltext/10121347Kulin%C3%A1rna%20kult%C3%BAra%20regi%C3%B3nov%20Slovenska.pdf"),
    ("Kultúrne regióny Slovenska (Štatistický úrad SR, Bratislava 2025)", "https://www.scitanie.sk/analyzy/kulturne-regiony-slovenska"),
    ("M. Benža: Regionalizácia Slovenska (Kontexty 2/2011)", "https://kmkt.sk/kontexty/regionalizacia-slovenska/"),
]


def oddily():
    tradicni, _ = W.tabulka_regionu(MAPA, MAPA.LEGENDA, MAPA.BARVY, {})
    dnesni, _ = W.tabulka_regionu(MAPA, MAPA.REGIONY_2025, MAPA.BARVY_2025, {}, sloupec="region_2025")
    return [
        ("mapy", "Mapy", "Dvě mapy ke stažení", f"""<p class="pozn">Z vektorového PDF se dá vytisknout na A3 i zvětšit na A1 až B0; jen stínování
terénu je vložený obrázek. Kliknutím na mapu se otevře velký obrázek.</p>
{W.karty(MAPA, KONCEPTY)}"""),

        ("rozdily", "V čem se liší", "V čem se obě mapy liší", f"""<p>Zhruba na třetině Slovenska vedou hranice jinudy, hlavně na západě a ve středu. Jinde se
obě členění v hlavních rysech kryjí.</p>
{W.tabulka(["Tradiční region (A)", "Dnešní regiony (B)"], [(e(a), e(b)) for a, b in ROZDILY])}"""),

        ("regiony", "Regiony", "Regiony na mapách", f"""<h3>A – tradiční regiony</h3>
{tradicni}
<h3 style="margin-top:1.6em">B – dnešní regiony</h3>
{dnesni}
<p class="pozn">Počty platí pro hranice na mapě; za obce se počítají i městské části Bratislavy a Košic. Vojenský obvod Valaškovce na mapě B
žádný region nemá.</p>"""),

        ("postup", "Jak mapy vznikly", "Jak mapy vznikly", f"""<ul class="fakta">
<li><strong>Mapa A:</strong> regiony jsou v prameni vymezené slovně podle bývalých žup, pohoří a řek. Po okresech a obcích jsou rozepsané
v <a href="{W.REPO}/blob/main/mapy/slovensko/seznamy_obci/pravidla_zarazeni.csv">tabulce zařazení</a>; u části obcí na okrajích se zařazení opírá
o soupis z roku 2025.</li>
<li><strong>Mapa B:</strong> každá obec má region podle soupisu z roku 2025.</li>
</ul>"""),

        ("prameny", "Prameny", "Prameny", W.prameny(PRAMENY)),

        ("licence", "Licence", "Licence a podkladová data", W.licence([W.LIC_GKU, W.LIC_RELIEF, W.lic_osm(MAPA), W.LIC_IKONA])),

        ("kontakt", "Kontakt", "Kontakt", f"""<p>Podněty, opravy a dotazy posílejte na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>
{W.tisk()}"""),
    ]
