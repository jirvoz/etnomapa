"""Obsah webové stránky mapy Valašska (https://etnomapy.kosarky.cz/valassko/).

Stránku z něj sestaví skripty/web.py, kostra a společné části jsou ve skripty/web_spolecne.py. Co modul musí obsahovat,
popisuje záhlaví mapy/slovacko/web_obsah.py.
"""
from pathlib import Path
import katalog
import web_spolecne as W
import web_sporna
from web_spolecne import cislo

MAPA = katalog.nacti(Path(__file__).resolve().parent.name)
SP = katalog.modul(MAPA.SKRIPTY / "sporne_prehled.py")

KONCEPTY = [
    ("A", "koncept_A_podrobna", "Podrobná",
     "Každý katastr zvlášť a všechny obce popsané. Tenkou čarou jsou menší skupiny obcí, které mají v pramenech vlastní jméno "
     "(Závrší, Rusavsko, Zádveřicko a další), šrafou přechodná pásma k sousedním regionům.",
     "Nejvíc informací: každý si najde svou dědinu, podoblast i to, jestli leží na přechodu k sousednímu regionu.",
     "Popisky dědin jsou na A3 drobné; na zeď je lepší A1 až A0. Výtvarně střízlivá, bez reliéfu."),
    ("B", "koncept_B_atlasova_s_reliefem", "Atlasová s reliéfem",
     "Klasická kartografie na výšku: stínovaný reliéf, tlumené barvy s lemem podél hranic, řeky, silnice, vrcholy a všechny obce.",
     "Je z ní vidět, jak podoblasti souvisejí s krajinou: údolí obou Bečev, Senice a Dřevnice, hřebeny Beskyd, Javorníků "
     "a Hostýnských vrchů.",
     "Stínování terénu je rastrový obrázek, při velkém zvětšení je měkčí než kresba."),
    ("C", "koncept_C_jednoducha", "Jednoduchá",
     "Mapa pro malé formáty: třináct barevných ploch s názvem přímo uvnitř, největší města a řeky. Písmo je vzhledem k mapě velké "
     "a hranice jsou zjednodušené.",
     "Čitelná i jako pohlednice, v brožuře nebo v prezentaci; z vektorového PDF ji lze vytisknout i ve velkém.",
     "Žádné dědiny ani přechodná pásma. Hranice jsou zaoblené, takže se nehodí k hledání konkrétní obce."),
]
SKUPINY = [("K hledání obcí a pro malé formáty", ["ABC"])]
UDAJE = {"A": "A3 na šířku, 1 : 232 000", "B": "A3 na výšku, 1 : 226 000", "C": "A5 na šířku"}
SLOUPCE = (("postup", "licence", "kontakt"), ("prameny",))
HLEDANI_BEZ_JS = "Hledání obce potřebuje JavaScript. Všechny obce jsou popsané na mapách A a B."

TITUL = "Valašsko – etnografická mapa národopisných podoblastí | Etnomapy"
PODTITUL = "etnografická mapa moravského Valašska"
POPIS = ("Mapa národopisných podoblastí moravského Valašska volně ke stažení a k tisku jako plakát: Rožnovsko, Vsetínsko, "
         "Valašskokloboucko, Vizovicko a další po jednotlivých obcích. Sporná území s přehledem různých názorů, prameny a postup.")
POPIS_KRATCE = "Mapa třinácti národopisných podoblastí moravského Valašska volně ke stažení a k tisku, sporná území s přehledem různých názorů."
ROZCESTNIK = ("Třináct podoblastí od Rožnovska po Brumovsko v podrobnosti jednotlivých obcí a katastrů, s přechodnými pásmy k Lašsku, Hané "
              "a Slovácku. Tři podoby mapy a sporná území s přehledem různých názorů.")
NAHLED = "koncept_B_atlasova_s_reliefem"
OKRAJ = f"{len(MAPA.REGIONY)} podoblastí, {len(KONCEPTY)} podoby mapy, formát A3 a A5"
UVOD = f"""<p class="lead">Mapa národopisných podoblastí moravského Valašska – Rožnovska, Vsetínska, Valašskomeziříčska, údolí Senice,
Valašskokloboucka, Brumovska, Vizovicka a dalších – volně ke stažení pro každého, kdo si ji chce vytisknout jako plakát nebo ji použít
v dalších materiálech. Najdete tu tři podoby mapy s PDF pro tisk a území, na jejichž zařazení se prameny neshodnou, s přehledem různých
názorů.</p>
<p class="uvod">Jádro Valašska je jasné, okraje ne: na západě, severu i jihu přechází do Hané, Lašska a Slovácka postupně a badatelé
vedou hranici různě. Ani vnitřní dělení není ustálené. Kdo chce oblasti vymezit jinak, najde v <a href="{W.REPO}">repozitáři projektu</a>
data, skripty i návod (soubor <a href="{W.REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="pozn">Mapy jsou kreslené z otevřených dat ČÚZK, OpenStreetMap a Copernicus. Mapy a texty smíte šířit a upravovat, i komerčně,
pod licencí CC BY 4.0 (uveďte zdroj); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>"""

POPIS_REGIONU = {
    "Frenštátsko a Hodslavsko": "Severní úpatí Beskyd od Hostašovic po Trojanovice. Valašský kroj a pastevectví se tu setkávají s lašským "
                                "nářečím, proto je celé vyšrafované jako přechod k Lašsku.",
    "Rožnovsko": "Údolí Rožnovské Bečvy a s ním Velké a Malé Karlovice na horním toku Vsetínské Bečvy, které patřily k rožnovskému panství.",
    "Valašskomeziříčsko": "Okolí soutoku obou Bečev. Lešensko na severozápadě je přechodné ke Kravařsku.",
    "Podhoří": "Severní podhůří Hostýnských vrchů od Branek po Chvalčov. Celé je přechodné k Záhoří; jméno používá "
               "J. Klvaňa pro část okrsku kolem Branek a Loučky.",
    "Vsetínsko": "Vsacko podél Vsetínské Bečvy od Karolinky po Jablůnku, na západě Hošťálková, Ratiboř a Liptál.",
    "Údolí Senice": "Od Leskovce a Valašské Polanky po Střelnou a Lačnov. Říká se mu i Senicko, jeho jižní části Hornolidečsko.",
    "Valašskokloboucko": "Valašské Klobouky a osm okolních vesnic od Tichova po Študlov.",
    "Brumovsko": "Údolí Brumovky a Vláry až ke slovenské hranici. Nedašov, Nedašova Lhota a Návojná tvoří Závrší s vlastním krojem. "
                 "Patří sem i Vlachovsko.",
    "Újezdsko": "Újezd, Vysoké Pole, Drnovice, Loučka a Haluzice; M. Václavek mu říká Záhorsko.",
    "Vizovicko": "Horní povodí Dřevnice a Lutoninky s Vizovicemi a Slušovicemi. Zádveřice, Raková a Veselá leží na okraji Valašska; Zádveřice jsou přechodné ke Slovácku.",
    "Fryštácko": "Bývalé lukovské panství na jihozápadním okraji Hostýnských vrchů a k němu Rusava. Okolí Fryštáku a Lukova je přechodné k Hané.",
    "Zlínsko": "Zlín a vesnice při dolní Dřevnici, na západě Malenovsko. Styk Valašska, Hané a Slovácka, celé šrafou.",
    "Slavičínsko": "Slavičín a okolí na jihozápadním okraji. Kroj měl valašské i slovácké prvky; celé je přechodné ke Slovácku.",
}

STREDISKA = {"Podhoří": "Chvalčov, Branky (obce)", "Údolí Senice": "Lidečko, Francova Lhota (obce)", "Újezdsko": "Újezd (obec)"}

DELENI = [
    ("M. Václavek (Adresář a popis Valašska, 1898)",
     "Třináct podoblastí s výčty obcí: Brumovsko, Klobucko, Údolí Senice, Vsacko, Vyzovsko, Záhorsko, Slušovsko, Fryštácko, Meziříčsko, "
     "Rožnovsko, Frenštátsko, Kelecko a Jicko (Starojicko s Hustopečskem a Hodslavskem). Zlín ani Slavičínsko nemá."),
    ("J. Klvaňa (Soupis krojů valašských na Moravě, 1916)",
     "Osmnáct krojových okrsků od Hranicka po Brumovsko, včetně Zlínska a Malenovska. A. Kubeša k nim roku 1947 přidal Frenštátsko, Štrambersko, "
     "Příborsko a Bystřicko."),
    ("J. Štika (Etnografický region Moravské Valašsko, 1973)",
     "Jádro, okrajové území a přechodná oblast podle toho, za koho se obyvatelé pokládali a za koho je měli sousedé."),
    ("Z. Jelínková (Lidové tance, NÚLK 1994)",
     "Severní, střední a jižní Valašsko podle tanců a hudby."),
    ("A. Jeřábková (Národopisná encyklopedie, 2007)",
     "Severní a jižní typ valašského kroje a na jihozápadě smíšený typ na Vizovicku a Zlínsku."),
    ("Valašské muzeum v přírodě (Uchováno budoucím generacím, 2015)",
     "Rožnovsko, Vsetínsko, Valašskomeziříčsko, Senicko, přilehlé Kelečsko a valašské enklávy v Chřibech."),
    ("K. Kuča (Krojové oblasti České republiky, 2021)",
     "Tři krojové oblasti: Rožnovsko-Meziříčská, Vsetínská a Jihovalašská."),
]

ZAJIMAVOSTI = [
    "Roku 1815 psal K. J. Jurende o Valaších u pramenů Bečvy, u Rožnova a Meziříčí. Valachy kolem Vsetína, Klobouk a Brumova nazýval "
    "<strong>Zálesáky</strong>.",
    "<strong>Valašské muzeum v přírodě</strong> v Rožnově pod Radhoštěm bylo založeno roku 1925 a je národní kulturní památkou. Patří k němu "
    "i Libušín a Maměnka na Pustevnách.",
    "<strong>Rusava</strong> má v pramenech zvláštní postavení: J. Štika ji pokládá za nejzápadnější obec jádra, Valašské muzeum v přírodě "
    "za valašskou enklávu a J. Klvaňa jí dal samostatný krojový okrsek.",
    "Lipová, Nevšová a Rudimov byly podle F. V. Peřinky „úplně miškářské“ osady. Miškáři, tedy zvěroklestiči, měli vlastní "
    "<strong>hantýrku</strong>.",
    "Ve <strong>Valašských Kloboukách</strong> kvetlo v letech 1865–1885 huňařství; vyráběly se tu huně na slovácký i valašský kroj a papuče.",
    "<strong>Vesnickými památkovými zónami</strong> jsou Podťaté ve Velkých Karlovicích, Kychová v Huslenkách a Zděchov.",
    "Ve <strong>Velkých Karlovicích</strong> stojí dřevěný kostel Panny Marie Sněžné dokončený roku 1754, ve <strong>Velké Lhotě</strong> "
    "dřevěný toleranční kostel z roku 1783.",
    "Část pramenů uvádí <strong>valašské enklávy</strong> i v Chřibech mimo souvislé Valašsko, například Halenkovice, Žlutava, Jankovice a Košíky. "
    "Osídlení tam v 17. století vzniklo za hraběte z Rottalu.",
    "Pojem <strong>Podřevnicko</strong> pro okolí Zlína a Vizovic zavedl J. Žíla-Lipjan, podle R. Jeřábka po roce 1920, podle A. Prudké počátkem 30. let.",
]

_KFBZ = "https://www.digitalniknihovna.cz/kfbz/uuid/uuid:"
_MZK = "https://www.digitalniknihovna.cz/mzk/uuid/uuid:"
_CDK = "https://ceskadigitalniknihovna.cz/uuid/uuid:"
PRAMENY = [
    ("M. Václavek: [Adresář a popis Valašska] (1898), s. 17–22 – výčty obcí podle podoblastí, volné dílo",
     _MZK + "520752e0-aca1-11e2-b6da-005056827e52"),
    ("J. Klvaňa: [Soupis krojů valašských na Moravě] (Národopisný věstník českoslovanský 11, 1916) – výčty obcí podle krojových okrsků",
     _CDK + "1a662448-e645-46a4-84c7-2bb97c0d8bd5"),
    ("J. Klvaňa: [Lidové kroje na moravském Slovensku] (Moravské Slovensko I, 1918)", _CDK + "4701e7b9-807b-4f5d-be20-68de8e786fd8"),
    ("A. Kubeša: [Valašské kroje] (Naše Valašsko 10, 1947)", _KFBZ + "7b8c7a49-a392-11ed-a7d6-001b63bd97ba"),
    ("J. Štika: [Etnografický region Moravské Valašsko] (1973)", _KFBZ + "bd27b770-c71d-474c-9c98-166da4f5baa3"),
    ("J. Válek: [Poznámky k mapě moravského Valašska] (Časopis Moravského musea zemského 1908–1911)", _MZK + "8e56a4e0-fb83-11e7-9854-5ef3fc9ae867"),
    ("J. Válek: [Hranice Moravského Valašska] (Naše Valašsko 1, 1930)", _KFBZ + "c1d3f458-3c58-4c91-a935-bc7975cd731d"),
    ("F. Bartoš: [Dialektologie moravská I] (1886)", "https://archive.org/details/dialektologiemor01bartuoft"),
    ("F. Bartoš: [Dialektologie moravská II] (1895)", "https://archive.org/details/dialektologiemor02bartuoft"),
    ("B. Dudík: [Catalog der nationalen Hausindustrie und der Volkstrachten in Mähren] (1873)", _MZK + "7b6ac760-711a-11e2-b9fa-005056827e52"),
    ("G. Wolny: Die Markgrafschaft Mähren – [Prerauer Kreis] (1835)", "https://archive.org/details/diemarkgrafscha00schegoog"),
    ("G. Wolny: Die Markgrafschaft Mähren – [Hradischer Kreis] (1838)", "https://archive.org/details/10011830bsb"),
    ("E. Peck: [Okresní hejtmanství Holešovské] (1892) s mapou L. Klabusaye", "https://kramerius5.nkp.cz/view/uuid:774ef2d0-6302-11dd-bae0-000d606f5dc6"),
    ("E. Domluvil: Vlastivěda moravská – [Val.-Meziříčský okres] (1914)", "https://archive.org/details/valmezirickyokre34doml"),
    ("J. Felix: Vlastivěda moravská – [Frenštátský okres] (1908)", "https://archive.org/details/vlastivdamoravs14brngoog"),
    ("F. V. Peřinka: Vlastivěda moravská – [Vizovský okres] (1907)", "https://archive.org/details/vlastivdamoravs16brngoog"),
    ("F. V. Peřinka: Vlastivěda moravská – [Val.-Klobucký okres] (1905)", "https://archive.org/details/vlastivdamoravs06brngoog"),
    ("K. Kadlec: [Valaši a valašské právo v zemích slovanských a uherských] (1916)", "https://archive.org/details/valasi_a_valasske_pravo"),
    ("A. Václavík: [Luhačovské Zálesí] (1930)", _KFBZ + "c0875d21-3107-4a82-830e-d757dec24e36"),
    ("L. Rutte: [Starý zlínský kroj] (Naše Valašsko 7, 1941)", _CDK + "63a10cc8-27f6-41c3-afd3-0d4068929c75"),
    ("A. Jeřábková: [Delimitace regionálních typů lidového oděvu na rozhraní Valašska a Moravského Slovenska] (Slovácko 9–10, 1968–69)",
     _CDK + "1fe7f531-d979-469a-8a5b-13971c20b30f"),
    ("V. Nekuda (ed.): [Zlínsko] (1995) – K. Pavlištík o lidové kultuře, V. Kovářů o kroji, J. Kolařík o nářečí",
     _KFBZ + "b053f2ef-e7d8-47d3-aaf8-0761fbac4c8d"),
    ("Lidová kultura na Moravě (Vlastivěda moravská 10, 2000) – R. Jeřábek o oblastech, A. Jeřábková o oděvu", ""),
    ("Lidová kultura. Národopisná encyklopedie Čech, Moravy a Slezska (2007), hesla Valašsko a Valaši, valašský kroj", ""),
    ("Z. Jelínková: Lidové tance z Čech, Moravy a Slezska – [Valašsko] (NÚLK 1994)", "https://www.lidovakultura.cz/lidove-tance/valassko/"),
    ("Z. Jelínková: Lidové tance z Čech, Moravy a Slezska – [Lašsko] (NÚLK 1996)",
     "https://www.lidovakultura.cz/wp-content/uploads/2019/08/Lassko.pdf"),
    ("O. Floriánová a kol.: [Lidové stavby známé neznámé – Zlínsko] (Slovácké muzeum 2009)",
     "https://www.slovackemuzeum.cz/cardfiles/card-slovackemuzeum/card-4265/files/lidove-stavby-zname-nezname-zlinsko.pdf"),
    ("M. Šerý, P. Šimáček: [Vnímání hranic obyvatelstvem regionů s rozdílnou kontinuitou socio-historického vývoje jako dílčí aspekt jejich regionální identity] (Geografie 118, 2013)",
     "https://geografie.cz/media/pdf/geo_2013118040392.pdf"),
    ("E. Románková (ed.): Uchováno budoucím generacím (Valašské muzeum v přírodě 2015)", ""),
    ("Š. Hýblová: [Regionální identita přechodné oblasti na příkladu Slavičínska] (diplomová práce, UP Olomouc 2020)", "https://theses.cz/id/6oe928/"),
    ("M. Hnilicová: [Regionální identita obyvatel moravského Záhoří na příkladu Bystřice pod Hostýnem] (sborník Muzeum a identita, Valašské muzeum "
     "v přírodě)", "https://www.nmvp.cz/file/d591d4ae5880bee666ae4d73aa22912e/6285/muzeum_a_identita_web.pdf"),
    ("L. Uhlíková, P. Číhal, J. Káčer: Zlínský kraj v lidové písni – [Okres Vsetín] (2021)", "https://zlinskykraj.cz/file/641b0d7c00f4fe6cfe0085a4"),
    ("V. Davídek: [Geografie a toponymie valašských dědin v československých Karpatech] (1968)",
     "https://geografie.cz/media/pdf/geo_1968073010055.pdf"),
    ("M. Šimša: [Geneze ženského sukňového a košilového oděvu na moravsko-slovenském pomezí] (Slovenský národopis 69, 2021)",
     "https://www.sav.sk/journals/uploads/04061516etno1-2021-simsa.pdf"),
    ("R. Malach, M. Válka: [Etnografická a kulturně-geografická diferenciace a rajonizace Moravy a Slezska] (MU Brno 2015)",
     "https://gistralik.muni.cz/data/02_diferenciace_a_rajonizace.pdf"),
    ("R. Jeřábek: mapa [Národopisné oblasti Moravy a Slezska] (NÚLK)",
     "https://www.lidovakultura.cz/wp-content/uploads/2016/11/mapa_regiony_morava.jpg"),
    ("Průvodce po Valašsku (Destinační společnost Valašsko 2021)", ""),
    ("Všechna sporná území s doklady a tabulkami: [přehled v repozitáři projektu]", f"{W.REPO}/blob/main/mapy/valassko/sporne_body/PREHLED.md"),
]

SPORNE_UVOD = f"""<p>Hranice národopisných oblastí nejsou čáry, ale přechodná pásma, a badatelé je vedou různě podle toho, zda vycházejí
z kroje, nářečí, vědomí obyvatel, tance nebo ze starých panství. Tady je {len(SP.BODY)} území na okrajích Valašska i uvnitř něj, na jejichž
zařazení se prameny neshodnou, a u každého jednotlivé názory: kdo je zastává a o co se opírají.</p>
<p>Pořadí názorů nevyjadřuje jejich váhu. Mapa musí každý katastr zařadit jen k jedné podoblasti; kam ho řadí, ukazuje u každého
území detail a sloupec „v mapě“. O správnosti ostatních názorů to nic neříká. Pohled ze strany sousedů popisují sporná území
<a href="/slovacko/sporna/">mapy Slovácka</a> a <a href="/morava/sporna/">mapy Moravy a Slezska</a>.</p>"""


def pripravit():
    web_sporna.pripravit(MAPA, SP.BODY)


def uzemi_hledani():
    """Sporná území pro hledání obce: názvy podle čísla a funkce, která katastru najde číslo území."""
    cisla = {}
    for b in SP.BODY:
        for kod in SP.SU.kody_ku(b):
            cisla.setdefault(kod, b["cislo"])
    return {b["cislo"]: b["nazev"] for b in SP.BODY}, lambda kod, sporne: cisla.get(kod, "")


def podstranky():
    """Podstránka /valassko/sporna/: všechna sporná území podrobně."""
    return web_sporna.podstranky(SP.SU, SPORNE_UVOD)


def oddily():
    regiony, stat = W.legenda_regionu(MAPA, MAPA.LEGENDA, MAPA.BARVY, POPIS_REGIONU, strediska=STREDISKA)
    plocha, obce, ku = (sum(s[k] for s in stat.values()) for k in ("plocha", "obce", "ku"))
    fakta = "".join(f"<li>{z}</li>" for z in ZAJIMAVOSTI)
    return [
        ("mapy", "Mapy", "Tři podoby mapy", """<p>Všechny mapy vycházejí ze stejných dat a zachycují stejné hranice. Kliknutím na náhled mapu zvětšíte.</p>
<p class="pozn">Mapy A a B mají formát A3, jednoduchá mapa C formát A5. Z vektorového PDF můžete vytisknout i plakát formátu A1 až B0.
Šrafa značí přechodné pásmo k sousednímu regionu.</p>"""),

        ("zajimavosti", "Zajímavosti", "Valašsko v číslech a zajímavosti", f"""<div class="cisla-a-fakta">
{W.cisla([(f"{cislo(plocha)} km²", "rozloha Valašska na mapě"),
          (len(stat), "podoblastí na mapě"),
          (obce, f"obcí ({ku} katastrálních území)"),
          (18, "krojových okrsků popsal J. Klvaňa (1916)"),
          ("190–1 200 m", "nadmořská výška: od Dřevnice pod Zlínem po hřeben Čertova mlýna"),
          (len(SP.BODY), "území, na jejichž zařazení se prameny neshodnou")])}
<div>
<ul class="fakta">{fakta}</ul>
<p class="pozn">Rozloha a počty obcí jsou spočítané z hranic na mapě; při jiném vymezení by vyšly jinak.</p>
</div>
</div>"""),

        ("regiony", "Podoblasti", "Podoblasti na mapě", f"""{regiony}
<p class="pozn">Počty platí pro hranice na mapě. Obec se počítá k podoblasti, ve které leží největší část jejích katastrů.</p>"""),

        ("deleni", "Různá dělení", "Jak Valašsko dělí prameny", f"""<p>Ustálené dělení neexistuje. Počet podoblastí závisí na tom, jestli pramen
sleduje kroj, tanec, vědomí obyvatel nebo stará panství. Pořadí nevyjadřuje váhu pramenů.</p>
{W.tabulka(["Pramen", "Dělení"], [(f"<strong>{W.e(p)}</strong>", W.e(t)) for p, t in DELENI])}"""),

        web_sporna.oddil(SP.SU, SPORNE_UVOD, "Všech čtrnáct území podrobně: názory, doklady a detailní mapy"),

        ("postup", "Jak mapa vznikla", "Jak mapa vznikla", f"""<ul class="fakta">
<li>Vnější hranice je stejná jako na <a href="../morava/">mapě Moravy a Slezska</a>. Podoblasti se skládají
z <strong>katastrálních území</strong>, ne z dnešních obcí; tabulka je
<a href="{W.REPO}/blob/main/mapy/valassko/seznamy_obci/zarazeni_KU.csv">v repozitáři</a>.</li>
<li>Podoblasti vycházejí z výčtů obcí M. Václavka (1898), J. Klvani (1916), A. Kubeši (1947) a Valašského muzea v přírodě (2015). Kde se neshodnou, je rozdíl uvedený
v tabulce v poznámce. Podhoří, Zlínsko, Slavičínsko a spojené Frenštátsko s Hodslavskem u Václavka
v této podobě nejsou.</li>
<li><strong>Šrafa</strong> vyznačuje okraje, které prameny řadí i k sousedům nebo je popisují jako přechodné: k Lašsku, Kravařsku, Záhoří, Hané
a Slovácku.</li>
<li>Menší skupiny obcí na mapě A (například Závrší nebo Rusavsko) mají jméno podle pramenů, které je popsaly.</li>
<li>Slovenská strana Javorníků a Bílých Karpat na mapě jako Valašsko není; důvody a souvislosti popisuje sporné území 14.</li>
</ul>"""),

        ("prameny", "Prameny", "Prameny", W.prameny(PRAMENY)),

        ("licence", "Licence", "Licence a podkladová data", W.licence(
            [W.LIC_CUZK, W.LIC_RELIEF, W.lic_osm(MAPA, "hranice Slovenska s Polskem", "hranice Slovensko–Polsko"), W.LIC_IKONA],
            W.citace(MAPA, [("A a C", "podkladová data ČÚZK, OpenStreetMap"), ("B", "podkladová data ČÚZK, OpenStreetMap, Copernicus")])) + """
<p class="pozn">Na sloupec „Malach–Válka“ v tabulkách po katastrech u sporných území (orientační strojové čtení této mapy) se licence CC BY 4.0
nevztahuje.</p>"""),

        ("kontakt", "Kontakt", "Kontakt", f"""<p>Podněty, opravy a dotazy posílejte na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.
Zvlášť mě zajímá, kam se hlásí obce ve sporných územích a jestli znáte další doklady.</p>
{W.tisk()}"""),
    ]
