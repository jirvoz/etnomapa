"""Obsah webové stránky mapy Moravy a Slezska (https://etnomapy.kosarky.cz/morava/).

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
    ("A", "koncept_A_prehledna", "Přehledná",
     "21 regionů na stínovaném reliéfu, s městy a řekami; tenkou čarou podregiony Slovácka. Mapa je ve formátu A3 na šířku "
     "v měřítku 1 : 880 000.",
     "Celá Morava i České Slezsko na jednom listu, bez prázdných míst. Oblasti, které se po roce 1945 nově osídlily, mají "
     "tlumenou barvu a šrafu, takže se od ostatních na první pohled liší.",
     "Popsaná jsou jen města; hranice jsou na okrajích regionů přibližné, takže se mapa nehodí k určení, kam patří konkrétní "
     "obec na pomezí."),
]

TITUL = "Morava a Slezsko – etnografická mapa národopisných regionů | Etnomapy"
PODTITUL = "etnografická mapa Moravy a Slezska"
POPIS = ("Mapa 21 národopisných a kulturních regionů Moravy a Českého Slezska kolem roku 1900, volně ke stažení a k tisku jako plakát: "
         "Haná, Valašsko, Slovácko, Lašsko, Horácko a další. Přehled regionů, prameny a postup.")
POPIS_KRATCE = "Mapa 21 národopisných regionů Moravy a Českého Slezska volně ke stažení a k tisku."
ROZCESTNIK = ("21 regionů od Horácka po Těšínské Slezsko, včetně oblastí nově osídlených po roce 1945. Přehledná mapa na A3 "
              "s reliéfem, městy a řekami.")
NAHLED = "koncept_A_prehledna"
OKRAJ = "1 : 880 000"
UVOD = f"""<p class="lead">Mapa národopisných a kulturních regionů Moravy a Českého Slezska kolem roku 1900 – Hané, Valašska, Slovácka,
Lašska, Horácka, Brněnska, Těšínska a dalších – volně ke stažení pro každého, kdo si ji chce vytisknout jako plakát nebo ji použít
v dalších materiálech.</p>
<p class="uvod">Prameny dělí Moravu různě a jen málokterý uvádí jednotlivé obce. Hranice na mapě proto vycházejí
z několika pramenů a na pomezí regionů jsou přibližné. Kdo chce oblasti vymezit jinak, najde v <a href="{W.REPO}">repozitáři projektu</a> data, skripty
i návod (soubor <a href="{W.REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="pozn">Mapa je kreslená z otevřených dat ČÚZK, OpenStreetMap a Copernicus. Smíte ji šířit a upravovat, i komerčně, pod
licencí CC BY 4.0 (uveďte zdroj); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>"""

# vymezení podle Lidových tanců z Čech, Moravy a Slezska (NÚLK) a přehledných map; viz README.md, oddíl 2
POPIS_REGIONU = {
    "Slovácko": 'Devět podregionů od Podluží po Luhačovské Zálesí; podrobně je ukazuje <a href="../slovacko/">mapa Slovácka</a>.',
    "Haná": "Nížina kolem Olomouce, Prostějova, Přerova a Kroměříže. Za Hanou se podle pramenů od 16. století považovalo stále "
            "větší území, od povodí řeky Hané až k Olomouci, Litovli a Zábřehu.",
    "Horní Haná": "Severní část Hané kolem Zábřehu, Loštic a Úsova.",
    "Malá Haná": "Rovina pod západními svahy Drahanské vrchoviny od Boskovic a Letovic k Jevíčku.",
    "Záhoří": "Po obou stranách Bečvy mezi Hranicemi, Lipníkem a Bystřicí pod Hostýnem; okraj je přechodný k Hané.",
    "Valašsko": 'Kolem Vsetína, Valašského Meziříčí, Rožnova, Frenštátu, Zlína a Valašských Klobouk; třináct podoblastí ukazuje '
                '<a href="../valassko/">mapa Valašska</a>.',
    "Lašsko": "Mezi Ostravou a Frenštátem, na východě přes řeku Ostravici k Frýdku a Morávce.",
    "Těšínské Slezsko": "Od Bohumína a Karviné přes Těšín a Třinec k Jablunkovu.",
    "Opavské Slezsko": "Okolí Opavy a výběžky Nízkého Jeseníku ke Klimkovicím a Bílovci.",
    "Hlučínsko": "Levý břeh řeky Opavy kolem Hlučína a Kravař.",
    "Brněnsko": "Území mezi Hanou, Horáckem a Slováckem s vlastním krojem, písněmi a tanci.",
    "Drahansko": "Drahanská vrchovina mezi Blanskem a Konicí.",
    "Horácko": "Podél česko-moravské hranice kolem Jihlavy, Žďáru nad Sázavou a Dačic.",
    "Podhorácko": "Třebíčsko, Moravskobudějovicko, Hrotovicko a Náměšťsko, na severu až k Tišnovu; část pramenů je počítá "
                  "k Horácku.",
    "Jesenicko": "Jeseníky a Nízký Jeseník kolem Jeseníku, Bruntálu a Šternberka.",
    "Podyjí": "Podél rakouské hranice od Slavonic přes Znojmo k Mikulovu.",
    "Šumpersko": "Kolem Šumperku, Hanušovic a Starého Města.",
    "Hřebečsko": "Kolem Moravské Třebové a Svitav; na mapě je jen jeho moravská část.",
    "Kravařsko": "Kolem Nového Jičína, Fulneku a Studénky. V širším vymezení zasahuje na západě až k Odrám a Heřmánkům.",
    "Krnovsko – Osoblažsko": "Krnov, Město Albrechtice a Osoblažský výběžek.",
    "Javornicko": "Javorník, Vidnava a Žulová na severním okraji Slezska.",
}

DELENI = [
    ("R. Malach, M. Válka (2015)",
     "22 regionů, které pokrývají celé území včetně dřívějších německých oblastí; navíc mají Posvitaví kolem Letovic a Záhoří spojují "
     "s Kelečskem a Pobečvím."),
    ("R. Jeřábek (Národopisná encyklopedie, 2007)",
     "Plochou Horácko, Haná s Horní Hanou, Valašsko, Lašsko, Slovácko, Hřebečsko, Kravařsko a Goralé na Jablunkovsku; jen jménem "
     "Podhorácko, Malá Haná, Záhoří, luhačovické Zálesí, Brněnsko a opavské a těšínské Slezsko. Zbytek zůstává bez barvy."),
    ("Lidové tance z Čech, Moravy a Slezska (NÚLK, 1994–1997)",
     "Horácko a Podhorácko společně, Malá Haná, Záhoří, Haná, Brněnsko, Valašsko, Lašsko a Slezsko, vymezené slovně a obcemi, "
     "kde se tance zapsaly. Drahanská vrchovina patří k Malé Hané, Frenštátsko leží na pomezí Valašska a Lašska."),
    ("F. Bartoš (Dialektologie moravská, 1886)",
     "Podle nářečí: slovenské, dolské, valašské a lašské, s výčty obcí."),
]

PRAMENY = [
    ("R. Malach, M. Válka: [Etnografická a kulturně-geografická diferenciace a rajonizace Moravy a Slezska] (MU Brno 2015)",
     "https://gistralik.muni.cz/data/02_diferenciace_a_rajonizace.pdf"),
    ("R. Jeřábek: mapa [Národopisné oblasti Moravy a Slezska] (NÚLK)",
     "https://www.lidovakultura.cz/wp-content/uploads/2016/11/mapa_regiony_morava.jpg"),
    ("NÚLK: [Lidové tance z Čech, Moravy a Slezska] – svazky Horácko a Podhorácko, Malá Haná a Záhoří, Haná, Brno a Brněnsko, "
     "Valašsko, Lašsko a Slezsko (1994–1997)", "https://www.lidovakultura.cz/lidove-tance/"),
    ("F. Bartoš: [Dialektologie moravská I] (1886)", "https://archive.org/details/dialektologiemor01bartuoft"),
    ("[Místopis Hřebečska, Mohelnicko]", "https://www.hrebecsko.eu/p/mohelnicko.html"),
    ("[Der Schönhengstgau, okres Hohenstadt]", "https://schoenhengstgau.eu/orte/hoh/"),
    ("R. Jeřábek o Kravařsku, [Národopisná revue 1/2002], s. 8–11",
     "https://revue.nulk.cz/wp-content/uploads/2021/04/r1-2002.pdf#page=10"),
    ("[Národopisný profil Novojičínska], vymezení podle J. Mňuka",
     "https://www.osoblazsko.cz/encyklopedie/objekty1.phtml?id=135331"),
    ("M. Gehre: [Die deutschen Sprachinseln in Oesterreich] (1886, přetisk 1915), s. 35–38 – rozsah hřebečského jazykového ostrova",
     "https://www.digitalniknihovna.cz/mzk/uuid/uuid:dfda82e3-f4bd-11df-8172-0050569d679d"),
    ("F. Held: [Das deutsche Sprachgebiet von Mähren und Schlesien] (1888) – obce podle sčítání roku 1880",
     "https://www.digitalniknihovna.cz/mzk/uuid/uuid:14158853-dbb8-77e3-b187-6ad8015b8c86"),
    ("B. Dudík: [Catalog der nationalen Hausindustrie und der Volkstrachten in Mähren] (1873)",
     "https://www.digitalniknihovna.cz/mzk/uuid/uuid:7b6ac760-711a-11e2-b9fa-005056827e52"),
    ("K. J. Jurende (1809) a H. Schulig (1908) o rozsahu Kravařska", ""),
    ("Verein heimattreuer Kuhländler, [místopis Oderska]",
     "https://kuhlaendchen.de/pages/kuhlaendchen/heimatkreis-odrau/die-orte.php"),
    ("L. Kučerová, [Odersko po 2. světové válce v životních příbězích jeho obyvatel], s. 26–27",
     "https://dspace.cuni.cz/bitstream/handle/20.500.11956/81031/120236698.pdf?isAllowed=y&sequence=1#page=27"),
    ("R. Jeřábek: Etnografické a etnické skupiny a národopisné oblasti Moravy a Slezska, in Vlastivěda moravská, "
     "Lidová kultura na Moravě (Brno 2000), s. 9–29", ""),
    ("[Národopisná encyklopedie Čech, Moravy a Slezska] (2007), hesla Haná, Horácko a Podhorácko, Hřebečsko, Kravařsko, Lašsko, Záhoří a další",
     "https://www.eu.avcr.cz/cs/vyzkum/strategie21/narodopisna-encyklopedie/"),
    ("J. Pešta: [Plošný průzkum lidové architektury a venkovských sídel] (NPÚ, 2014)",
     "https://www.npu.cz/publikace/plosny-pruzkum-lidove-architektury-a-venkovskych-sidel.pdf"),
    ("D. Drápala, M. Pavlicová: Etnografická rajonizace: úvahy nad jejím historickým vývojem a smyslem současné existence, "
     "Národopisná revue 3/2014", ""),
    ("Databáze [Cimiterium, Kravařsko], popis jazykové hranice", "https://sitemaps.cimiterium.cz/kravarsko"),
    ("K. Wiltsch, [Poodří 1/2011]", "https://casopispoodri.cz/starsicisla/pdf/POODRI%201-2011.pdf#page=60"),
    ("Podrobné doklady k jednotlivým sporným územím: [přehled v repozitáři projektu]",
     f"{W.REPO}/blob/main/mapy/morava/sporne_body/PREHLED.md"),
    ("Slovácko podle pramenů uvedených na stránce [mapy Slovácka]", "../slovacko/#prameny"),
]

SPORNE_UVOD = f"""<p>Hranice národopisných oblastí nejsou čáry, ale přechodná pásma, a badatelé je vedou různě podle toho, zda vycházejí
z kroje, nářečí, tance, hospodaření nebo ze správy. Tady je {len(SP.BODY)} území Moravy a Slezska, na jejichž zařazení nebo rozsahu se prameny
neshodnou, a u každého jednotlivé názory: kdo je zastává a o co se opírají. Území uvnitř Slovácka a na jeho okraji popisuje
<a href="/slovacko/sporna/">mapa Slovácka</a>, okraje Valašska podrobněji <a href="/valassko/sporna/">mapa Valašska</a>.</p>
<p>Pořadí názorů nevyjadřuje jejich váhu. Mapa musí každý katastr zařadit jen k jednomu regionu; kam ho řadí, ukazuje u každého území
detail a sloupec „v mapě“. O správnosti ostatních názorů to nic neříká.</p>"""


def pripravit():
    web_sporna.pripravit(MAPA, SP.BODY)


def podstranky():
    """Podstránka /morava/sporna/: všechna sporná území podrobně."""
    return web_sporna.podstranky(SP.SU, SPORNE_UVOD)


def oddily():
    regiony, stat = W.legenda_regionu(MAPA, MAPA.LEGENDA, MAPA.BARVY, POPIS_REGIONU)
    plocha, obce, ku = (sum(s[k] for s in stat.values()) for k in ("plocha", "obce", "ku"))
    po_1945 = sum(stat[r]["plocha"] for r in MAPA.PO_1945)
    return [
        ("mapy", "Mapa", "Mapa ke stažení", f"""<p class="pozn">Vektorové PDF je připravené pro tisk na A3. Pro větší plakát můžete zvolit formát A1 až B0.
Pouze stínování terénu je vložené jako rastrový obrázek. Kliknutím na náhled mapu zvětšíte.</p>"""),

        ("regiony", "Regiony", "Regiony na mapě", f"""{W.cisla([(len(stat), "regionů"),
          (f"{cislo(plocha)} km²", "Morava a České Slezsko v hranicích do roku 1928"),
          (cislo(obce), f"obcí ({cislo(ku)} katastrálních území)"),
          (f"{round(100 * po_1945 / plocha)} %", "území se po roce 1945 nově osídlilo (na mapě šrafou)")])}
{regiony}
<p class="pozn">Šrafa označuje tyto regiony: {W.e(", ".join(MAPA.PO_1945))}. Žilo zde převážně německé obyvatelstvo.
Jeho odsun po roce 1945 přerušil místní tradici. Počty platí pro hranice na mapě; obec se počítá k regionu, ve kterém leží největší část jejích katastrů.</p>"""),

        ("deleni", "Různá dělení", "Jak Moravu dělí prameny", f"""<p>Národopisné oblasti nemají ostré hranice a prameny se liší v tom, kolik jich je
i kam sahají. Pořadí nevyjadřuje jejich váhu.</p>
{W.tabulka(["Pramen", "Dělení"], [(f"<strong>{W.e(p)}</strong>", W.e(t)) for p, t in DELENI])}
<p class="pozn">Víte o některé obci víc – kam se podle kroje, nářečí nebo zvyků hlásí?
Napište mi na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>"""),

        web_sporna.oddil(SP.SU, SPORNE_UVOD, "Všech třináct území podrobně: názory, doklady a detailní mapy"),

        ("postup", "Jak mapa vznikla", "Jak mapa vznikla", f"""<ul class="fakta">
<li>Regiony se skládají z <strong>katastrálních území</strong>. Zařazené jsou po správních obvodech obcí s pověřeným úřadem a tam, kde hranice
vede jinudy, po jednotlivých obcích nebo katastrech. Tabulka s pramenem u každého řádku je
<a href="{W.REPO}/blob/main/mapy/morava/seznamy_obci/pravidla_zarazeni.csv">v repozitáři</a>.</li>
<li>Přednost mají slovní vymezení regionů v Lidových tancích (NÚLK) a místa, kde byly tance zapsané. Kde chybí, vede hranice podle přehledných map v měřítku
1 : 900 000 a menším a je proto jen orientační: hlavně u Podyjí, Jesenicka, Šumperska, Kravařska, Drahanska a mezi Horáckem a Podhoráckem.</li>
<li>Na Mohelnicku uvádějí oba místopisy Hřebečska Líšnici, Vyšehorky, Svinov, Vacetín a Zavadilku. Chornice, Březina, Pacov, Přední
a Zadní Arnoštov jsou v Hřebečsku podle M. Gehreho (1886) a F. Helda (1888), kteří je popisují jako německé obce jazykového ostrova.</li>
<li><strong>Bílá šrafa</strong> vyznačuje přechodná pásma mezi Záhořím a Hanou, mezi Valašskem a Lašskem,
u Uničova a Šternberka, u Vyšních Lhot, ve Studénce a Pustějově a na obou okrajích Kravařska. Odry k němu řadí K. J. Jurende (1809)
i R. Jeřábek, Příbor kniha Moravské Kravařsko (1898). Z. Jelínková zahrnuje Příbor
a Štramberk do Lašska. Na Odersku se bílá šrafa kříží s tmavou šrafou nového osídlení.</li>
<li>Slovácko je převzaté z <a href="../slovacko/">podrobné mapy</a>, kde jsou prameny zpracované po jednotlivých obcích.</li>
<li>Rozsah Moravy a Českého Slezska odpovídá zemským hranicím do roku 1928.</li>
</ul>"""),

        ("prameny", "Prameny", "Prameny", W.prameny(PRAMENY)),

        ("licence", "Licence", "Licence a podkladová data", W.licence([W.LIC_CUZK, W.LIC_RELIEF, W.lic_osm(MAPA), W.LIC_IKONA],
                                                                    W.citace(MAPA, [("", "podkladová data ČÚZK, OpenStreetMap, Copernicus")])) + f"""
<p class="pozn">Na sloupec „Malach–Válka“ v tabulkách po katastrech u sporných území (orientační strojové čtení této mapy) se licence CC BY 4.0
nevztahuje.</p>"""),

        ("kontakt", "Kontakt", "Kontakt", f"""<p>Podněty, opravy a dotazy posílejte na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.
Zvlášť mě zajímají soupisy obcí jednotlivých regionů a doklady k jejich okrajům.</p>
{W.tisk()}"""),
    ]
