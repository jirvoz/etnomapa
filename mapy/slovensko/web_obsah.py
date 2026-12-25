"""Obsah webové stránky mapy Slovenska (https://etnomapy.kosarky.cz/slovensko/). Mapa je slovensky, stránka česky.

Stránku z něj sestaví skripty/web.py, kostra a společné části jsou ve skripty/web_spolecne.py. Co modul musí obsahovat,
popisuje záhlaví mapy/slovacko/web_obsah.py. Jsou na ní dvě členění téhož území: A tradiční regiony, B dnešní regiony.
"""
from pathlib import Path
import katalog
import web_spolecne as W
import web_sporna
from web_spolecne import e

MAPA = katalog.nacti(Path(__file__).resolve().parent.name)
SP = katalog.modul(MAPA.SKRIPTY / "sporne_prehled.py")
PUBLIKACE = "https://www.scitanie.sk/analyzy/kulturne-regiony-slovenska"
KNIHA = ("https://www.sav.sk/uploads/monography/40/119/fulltext/10121347Kulin%C3%A1rna%20kult%C3%BAra%20regi%C3%B3nov%20Slovenska.pdf")
LEXIKON = ("https://slovak.statistics.sk/wps/wcm/connect/dfc58c55-73de-4f75-b408-6d5cae8fba71/"
           "Historicko-demograficky_lexikon_obci_sr_1880_1910.pdf?MOD=AJPERES")
ATLAS = "https://novalubovna.sk/resources/File/atlas-rozmanitosti-zamaguria.pdf"
PRAVIDLA = f"{W.REPO}/blob/main/mapy/slovensko/seznamy_obci/pravidla_zarazeni.csv"

KONCEPTY = [
    ("A", "koncept_A_tradicne_regiony", "Tradiční regiony",
     f"{len(MAPA.TRADICNI)} tradičních etnografických regionů první poloviny 20. století na stínovaném reliéfu, s městy a řekami. "
     "Mapa je ve formátu A3 na šířku v měřítku 1 : 1 080 000. Texty jsou slovensky.",
     "Odpovídá členění, se kterým pracuje národopisná literatura. Hodí se ke krojům, zvykům a lidové kultuře vůbec.",
     "Literatura vymezuje regiony slovně, na okrajích jsou proto hranice přibližné a vedou převážně podle bývalých žup. "
     "Popsaná jsou jen města."),
    ("B", "koncept_B_kulturne_regiony_2025", "Dnešní regiony",
     f"{len(MAPA.REGIONY)} kulturních regionů Slovenska na stínovaném reliéfu, s městy a řekami. Mapa je ve formátu A3 na šířku v měřítku "
     "1 : 1 080 000. Texty jsou slovensky.",
     "Každá obec je zařazená podle soupisu z roku 2025. Mapa se hodí k výuce, k cestování i pro přehled o současném folklorním dění.",
     "Historické stolice a župy nebere v úvahu, takže se od starších národopisných prací liší. Popsaná jsou jen města."),
]

TITUL = "Slovensko – etnografická mapa tradičních a dnešních regionů | Etnomapy"
PODTITUL = "etnografická mapa Slovenska"
POPIS = (f"Mapy {len(MAPA.TRADICNI)} tradičních etnografických a {len(MAPA.REGIONY)} dnešních kulturních regionů Slovenska volně ke stažení "
         "a k tisku jako plakát: od Záhoria po Šariš a Zemplín. Přehled regionů, prameny a postup.")
POPIS_KRATCE = "Mapy tradičních a dnešních regionů Slovenska volně ke stažení a k tisku."
ROZCESTNIK = (f"Dvě členění: {len(MAPA.TRADICNI)} tradičních etnografických regionů první poloviny 20. století a {len(MAPA.REGIONY)} dnešních "
              "kulturních regionů podle soupisu obcí z roku 2025. Texty na mapách jsou slovensky.")
NAHLED = "koncept_A_tradicne_regiony"
OKRAJ = "1 : 1 080 000"
UVOD = f"""<p class="lead">Dvě mapy regionů Slovenska – od Záhoria přes Liptov a Horehronie po Šariš a Zemplín – volně
ke stažení pro každého, kdo si je chce vytisknout jako plakát nebo je použít v dalších materiálech. Texty na mapách jsou slovensky.</p>
<p class="uvod">Mapa A ukazuje tradiční etnografické regiony první poloviny 20. století, jak je popisuje národopisná literatura.
Mapa B ukazuje dnešní kulturní regiony, do kterých obce řadí soupis z roku 2025. Rozdíly mezi mapami popisuji v oddílu <a href="#srovnani">Srovnání</a>. Kdo chce
Slovensko rozdělit jinak, najde v <a href="{W.REPO}">repozitáři projektu</a> skripty i návod (soubor
<a href="{W.REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="pozn">Mapy jsou kreslené z otevřených dat ZBGIS®, OpenStreetMap a Copernicus. Smíte je šířit a upravovat, i komerčně, pod
licencí CC BY 4.0 (uveďte zdroj); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>"""

# stručné vymezení tradičních regionů podle knihy z roku 2012
VYMEZENI = {
    "Abov": "Severní část bývalé Abovské župy v Košické kotlině; jižní část je v Maďarsku.",
    "Dolný Zemplín": "Jih bývalé Zemplínské župy, Východoslovenská nížina a okolí Sobranců z bývalé Užské župy.",
    "Gemer": "Bývalá Gemersko-malohontská župa bez horehronských obcí, s Malohontem a západním okrajem Turnianska.",
    "Hont": "Bývalá Hontianská župa od Štiavnických vrchů po Ipeľ a dolní Hron.",
    "Horehronie": "Horní tok Hronu mezi Nízkými Tatrami a Slovenským rudohořím; části bývalé Zvolenské a Gemersko-malohontské župy.",
    "Horný Zemplín": "Sever bývalé Zemplínské župy, povodí Laborce a Cirochy.",
    "Liptov": "Bývalá Liptovská župa v Liptovské kotlině.",
    "Malokarpatsko": "Vinařské obce pod Malými Karpaty od Devínské Nové Vsi po Horné Orešany, s Bratislavou.",
    "Myjavsko": "Myjavská pahorkatina a podhůří Bílých Karpat, kraj kopanic.",
    "Nitriansko": "Obě strany řeky Nitry; na severu a východě po hranici bývalé Nitrianské župy, na západě po Váh.",
    "Novohrad": "Severní část bývalé Novohradské župy; jižní část je v Maďarsku.",
    "Orava": "Bývalá Oravská župa v povodí řeky Oravy.",
    "Spiš": "Bývalá Spišská župa mezi Vysokými Tatrami, Levočskými vrchy a Braniskem.",
    "Tekov": "Území kolem bývalé Tekovské župy od Kremnických vrchů po dolní Hron.",
    "Trenčiansko": "Střední Váh mezi Bílými Karpaty a Javorníky na jedné straně a Považským Inovcem a Strážovskými vrchy na druhé.",
    "Trnavsko": "Trnavská pahorkatina a Podunajská nížina; zasahuje na Žitný ostrov.",
    "Turiec": "Turčianská kotlina mezi Malou a Velkou Fatrou, bývalá Turčianská župa.",
    "Zamagurie": "Obce na sever od Spišské Magury k Dunajci, část bývalé Spišské župy.",
    "Zvolensko": "Bývalá Zvolenská župa bez horehronských obcí.",
    "Záhorie": "Mezi Malými Karpaty a řekou Moravou.",
    "Šariš": "Území kolem bývalé Šarišské župy mezi Spišem a Horným Zemplínem.",
    "Žilinsko a Kysuce": "Žilinská kotlina a povodí Kysuce, sever bývalé Trenčianské župy.",
}

# kde se obě členění liší nejvíc: (tradiční region, dnešní regiony)
SROVNANI = [
    ("Zvolensko", "Stredné Pohronie a Podpoľanie"),
    ("Tekov", "jih je Tekov, sever Stredné Pohronie; západní okraj patří k Dolné a Horné Nitře a Strednému Ponitrí"),
    ("Trenčiansko", "Stredné a Horné Považie, okolí Bánovců Stredné Ponitrie"),
    ("Žilinsko a Kysuce", "Kysuce a část Horného Považí"),
    ("Nitriansko", "Horná Nitra, Stredné Ponitrie, Dolná Nitra, Podunajsko a část Dolného Považí"),
    ("Trnavsko", "Žitný ostrov, Dolné Považie, část Malokarpatska a Stredného Považí"),
    ("Gemer, Abov, Malokarpatsko", "navíc samostatně Malohont, Košice a Bratislava"),
    ("Myjavsko", "stejné území pod jménem Kopanice"),
]

PRAMENY = [
    ("R. Stoličná-Mikolajová, K. Nováková: [Kulinárna kultúra regiónov Slovenska] (Ústav etnológie SAV, VEDA, Bratislava 2012) – "
     "vymezení tradičních regionů", KNIHA),
    ("J. Majo: [Historicko-demografický lexikón obcí Slovenska 1880–1910] (Štatistický úrad SR, Bratislava 2012) – obce podle bývalých žup",
     LEXIKON),
    ("Á. Ravasz, Ľ. Kovács, A. Zamišková: [Atlas rozmanitosti Zamaguria] (2022) – obce regionu Zamagurie", ATLAS),
    ("Z. Podmanická (ed.): [Kultúrne regióny Slovenska] (Štatistický úrad SR, Bratislava 2025) – vymezení dnešních regionů a soupis obcí",
     PUBLIKACE),
    ("V. Nosáľová o variantách hontského kroje, [Slovenský národopis 2/1974]",
     "https://www.sav.sk/journals/uploads/10061726SN_2_1974%20B%20%5B13%20Pages%5D.pdf"),
    ("J. Dudášová-Kriššáková: [Goralské nárečia z pohľadu súčasnej slovenskej jazykovedy]",
     "https://www.unipo.sk/sites/default/files/content/83253/Goralske-narecia_web-_s-obalkou.pdf"),
    ("[Kroj ako inšpirácia] – piešťanský kroj", "https://www.cestakroja.sk/wp-content/uploads/2026/03/Kniha-KROJ-AKO-INSPIRACIA.pdf#page=26"),
    ("J. Liszka: maďarský národopisný lexikon, heslo [Csilizköz]", "https://adatbank.sk/lexikon/csilizkoz/"),
    ("Studie o stravě [Podpoľania]", "https://regionalnyproduktpodpolanie.sk/wp-content/uploads/2018/12/studia-final.pdf#page=10"),
    ("E. Jóna: Novohradské nárečia (2009), s. 18, 64 a 73 – Podkriváň, Opatovská Nová Ves", ""),
    ("V. Nosáľová: Ľudový odev v Gemeri (Slovenský národopis 15, 1967), s. 217; S. Kovačevičová o vztazích na Spiši (tamtéž 24, 1976), s. 253; "
     "Pátková o oděvu trnavského okolí (tamtéž 2, 1954), s. 94", ""),
    ("Obecní kroniky, rozvojové programy a další doklady ke sporným územím: [prameny v repozitáři projektu]",
     f"{W.REPO}/blob/main/mapy/slovensko/pomezi.md"),
    ("M. Benža: [Regionalizácia Slovenska] (Kontexty 2/2011) – přehled starších členění", "https://kmkt.sk/kontexty/regionalizacia-slovenska/"),
]
LIC_REGIONY = f"""<li><strong>Vymezení regionů a zařazení obcí, mapa A:</strong>
<a href="{e(KNIHA)}" rel="noopener">Kulinárna kultúra regiónov Slovenska</a> (2012) a
<a href="{e(LEXIKON)}" rel="noopener">Historicko-demografický lexikón obcí Slovenska 1880–1910</a> (2012),
Zamagurie podle <a href="{ATLAS}" rel="noopener">Atlasu rozmanitosti Zamaguria</a> (2022), vlastní zařazení obcí.</li>
<li><strong>Vymezení regionů a zařazení obcí, mapa B:</strong> <a href="{PUBLIKACE}" rel="noopener">Kultúrne regióny Slovenska</a>,
Štatistický úrad SR ve spolupráci s Ústavem etnológie a sociálnej antropológie SAV, 2025. Při dalším užití mapy B uveďte i tento zdroj.</li>"""

SPORNE_UVOD = f"""<p>Slovenské regiony se tradičně odvozují od bývalých žup, ale kroj, nářečí ani farnosti se s jejich hranicemi vždy nekryjí. Tady je
{len(SP.BODY)} území, na jejichž zařazení se prameny neshodnou, a u každého jednotlivé názory: kdo je zastává a o co se opírají.</p>
<p>Pořadí názorů nevyjadřuje jejich váhu. Detail ukazuje barvou regiony mapy A (tradiční) a růžovou čárkovanou čarou hranice mapy B (dnešní),
v tabulkách jsou obě zařazení vedle sebe. O správnosti ostatních názorů to nic neříká.</p>"""


def pripravit():
    web_sporna.pripravit(MAPA, SP.BODY)


def podstranky():
    """Podstránka /slovensko/sporna/: všechna sporná území podrobně."""
    return web_sporna.podstranky(SP.SU, SPORNE_UVOD)


def oddily():
    tradicni, _ = W.legenda_regionu(MAPA, MAPA.TRADICNI, MAPA.BARVY_TRADICNI, VYMEZENI, uroven=4, jazyk="sk", abecedne=True)
    dnesni, _ = W.legenda_regionu(MAPA, MAPA.LEGENDA, MAPA.BARVY, {}, sloupec="region_2025", uroven=4, jazyk="sk",
                                  abecedne=True)
    return [
        ("mapy", "Mapy", "Mapy ke stažení", f"""<p class="pozn">Vektorové PDF je připravené pro tisk na A3. Pro větší plakát můžete zvolit formát A1 až B0.
Pouze stínování terénu je vložené jako rastrový obrázek. Kliknutím na náhled mapu zvětšíte.</p>"""),

        ("srovnani", "Srovnání", "V čem se obě členění liší", f"""<p>Tradiční regiony vycházejí většinou z bývalých žup. Dnešní členění
zohledňuje terén, povodí, cesty i to, ke kterému regionu se lidé hlásí. Z hranic žup nevychází. Hranice se liší hlavně na západě
a ve středu Slovenska, jinde se obě členění v hlavních rysech kryjí.</p>
{W.tabulka(["Mapa A – tradiční regiony", "Mapa B – dnešní regiony"], [(f"<strong>{e(a)}</strong>", e(b)) for a, b in SROVNANI])}"""),

        ("regiony", "Regiony", "Regiony na mapách", f"""<h3>A – tradiční regiony</h3>
{tradicni}
<h3>B – dnešní regiony</h3>
{dnesni}
<p class="pozn">Počty platí pro hranice na mapách; za obce se počítají i městské části Bratislavy a Košic a vojenské obvody. Vojenský
obvod Valaškovce nemá v soupisu z roku 2025 žádný region, na mapě B je proto bez barvy.</p>"""),

        web_sporna.oddil(SP.SU, SPORNE_UVOD, "Všech sedmnáct území podrobně: názory, doklady a detailní mapy"),

        ("postup", "Jak mapy vznikly", "Jak mapy vznikly", f"""<ul class="fakta">
<li><strong>Mapa A, regiony:</strong> vymezuje je kniha Kulinárna kultúra regiónov Slovenska, a to slovně: bývalou župou, pohořími,
řekami a u některých i jmenovanými obcemi. Hranice proto stojí hlavně na této knize a na župách při sčítání 1910. Pro většinu
jednotlivých obcí jiný doklad nemám.</li>
<li><strong>Mapa A, zařazení obcí:</strong> vychází z okresů. Na okrajích jsem obce zařadil podle župy při sčítání 1910. Kde kniha vymezuje
region jinak než župou, platí kniha (například Horehronie nebo okolí Nového Mesta nad Váhom). Zamagurie je podle Atlasu rozmanitosti Zamaguria.
U několika obcí se prameny rozcházejí, jejich přehled je v <a href="{W.REPO}/blob/main/mapy/slovensko/README.md">podkladech mapy</a>.
O co se opírá zařazení okrajových obcí, je v <a href="{PRAVIDLA}">tabulce zařazení</a>.</li>
<li><strong>Oddělené části:</strong> Večelkov, Studená a Slovenské Ďarmoty leží na mapě A mimo souvislý Novohrad. Se zbytkem bývalé župy
souvisely přes území dnešního Maďarska.</li>
<li><strong>Mapa B:</strong> každá obec má region podle soupisu v publikaci Kultúrne regióny Slovenska. Bratislava a Košice jsou samostatné
regiony.</li>
<li><strong>Hranice:</strong> spojil jsem katastry obcí z otevřených dat ZBGIS®. Kresba, barvy a rozvržení map jsou vlastní.</li>
</ul>
<p class="pozn">Víte o některé obci víc – kam se podle kroje, nářečí nebo zvyků hlásí?
Napište mi na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>"""),

        ("prameny", "Prameny", "Prameny", W.prameny(PRAMENY)),

        ("licence", "Licence", "Licence a podkladová data",
         W.licence([LIC_REGIONY, W.LIC_GKU, W.LIC_RELIEF, W.lic_osm(MAPA), W.LIC_IKONA],
                   W.citace(MAPA, [("Mapa A", "podkladová data ZBGIS® (GKÚ Bratislava), OpenStreetMap, Copernicus"),
                                   ("Mapa B", "regiony podle Kultúrne regióny Slovenska (Štatistický úrad SR, 2025); "
                                              "podkladová data ZBGIS® (GKÚ Bratislava), OpenStreetMap, Copernicus")]))),

        ("kontakt", "Kontakt", "Kontakt", f"""<p>Podněty, opravy a dotazy posílejte na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>
{W.tisk()}"""),
    ]
