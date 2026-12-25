"""Obsah webové stránky mapy Česka (https://etnomapy.kosarky.cz/cesko/).

Stránku z něj sestaví skripty/web.py, kostra a společné části jsou ve skripty/web_spolecne.py. Co modul musí obsahovat,
popisuje záhlaví mapy/slovacko/web_obsah.py.
"""
from pathlib import Path
import katalog
import web_spolecne as W
import web_sporna
from uzemi import NEZARAZENO
from web_spolecne import e

MAPA = katalog.nacti(Path(__file__).resolve().parent.name)
SP = katalog.modul(MAPA.SKRIPTY / "sporne_prehled.py")
CECHY = MAPA.LEGENDA[:MAPA.LEGENDA.index("Slovácko")]      # dál následují regiony Moravy a Slezska

KONCEPTY = [
    ("A", "koncept_A_prehledna", "Přehledná",
     "Národopisné oblasti Čech, Moravy a Slezska na stínovaném reliéfu, s městy a řekami; čárkovaně užší oblasti (Chodsko, "
     "Plzeňsko, Blata a další) a podregiony Slovácka. Mapa je ve formátu A3 na šířku v měřítku 1 : 1 240 000.",
     "Celá republika na jednom listu. Je vidět i přesah Hřebečska přes zemskou hranici.",
     "V Čechách vedou hranice většinou po správních obvodech, takže se mapa nehodí k určení, kam patří konkrétní obec. "
     "Popsaná jsou jen města."),
]

TITUL = "Česko – etnografická mapa národopisných oblastí České republiky | Etnomapy"
PODTITUL = "etnografická mapa Česka"
POPIS = ("Mapa národopisných oblastí Čech, Moravy a Slezska volně ke stažení a k tisku jako plakát: deset širších oblastí Čech s Chodskem, "
         "Plzeňskem, Blaty nebo Podkrkonoším a 21 regionů Moravy a Slezska včetně přesahu Hřebečska do Čech.")
POPIS_KRATCE = "Mapa národopisných oblastí Čech, Moravy a Slezska volně ke stažení a k tisku."
ROZCESTNIK = (f"Celá republika na jednom listu: {len(CECHY)} širších oblastí Čech, v nich Chodsko, Plzeňsko, Blata a další, a 21 regionů "
              "Moravy a Slezska.")
NAHLED = "koncept_A_prehledna"
OKRAJ = "1 : 1 240 000"
UVOD = f"""<p class="lead">Mapa národopisných oblastí celé České republiky – od Chodska a Plzeňska přes Podkrkonoší a Horácko po Hanou, Valašsko
a Slovácko – volně ke stažení pro každého, kdo si ji chce vytisknout jako plakát nebo ji použít v dalších materiálech.</p>
<p class="uvod">Čechy nemají tak ustálené národopisné dělení jako Morava: prameny jmenují řadu oblastí, hranice však vyznačují
jen u několika z nich. Mapa proto ukazuje širší oblasti s přibližnou hranicí. Bez barvy zůstávají místa, jejichž zařazení je dosud otevřené.
Kdo chce oblasti vymezit jinak, najde v <a href="{W.REPO}">repozitáři projektu</a> data, skripty i návod (soubor
<a href="{W.REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="pozn">Mapa je kreslená z otevřených dat ČÚZK, OpenStreetMap a Copernicus. Smíte ji šířit a upravovat, i komerčně, pod
licencí CC BY 4.0 (uveďte zdroj); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>"""

DELENI = [
    ("J. Vařeka (Národopisná encyklopedie, 2007)",
     "Plochou osm oblastí: Chebsko, Chodsko, Plzeňsko, Podkrkonoší, Blata, Kozácko, Doudlebsko a České Horácko. Další jen jménem, například: "
     "Podkrušnohoří, Podještědí, Pojizeří, Podřipsko, Polabí, Podorlicko, Podbrdsko, Podblanicko, Prácheňsko, Pošumaví."),
    ("R. Jeřábek, J. Vařeka, J. Woitsch (Atlas krajiny ČR, 2009)",
     "Podobné pojetí pro celou republiku na jedné mapě 1 : 1 500 000; navíc jmenuje Hřebečsko a Jihlavsko."),
    ("Česko – národopisné oblasti (Kartografie Praha)",
     "Schematická mapa širších oblastí: Západní Čechy s Podkrušnohořím, Pošumaví, Povltaví, Kraj pražský, Posázaví, Horácko, Polabí, "
     "Pojizeří a Podkrkonoší s Podorlickem. Zbytek Čech je bez barvy."),
    ("Lidové tance z Čech, Moravy a Slezska (NÚLK, 1994–1997)",
     "Podle krajů z let 1749–1849 a v nich podle vžitých oblastí, například Chodsko, Plzeňsko, Klatovsko, Doudlebsko, Blata, "
     "Táborsko, Prácheňsko, Podkrkonoší, Podorlicko nebo Hlinecko."),
]

PRAMENY = [
    ("J. Vařeka: mapa [Národopisné oblasti Čech] (NÚLK)",
     "https://www.lidovakultura.cz/wp-content/uploads/2016/11/mapa_regiony_cechy_2.jpg"),
    ("[Česko – národopisné oblasti] (Kartografie Praha; na webu NÚLK)",
     "https://www.lidovakultura.cz/wp-content/uploads/2016/11/Cesko_EtnoOblasti.cz_.jpg"),
    ("R. Jeřábek, J. Vařeka, J. Woitsch: Národopisné regiony 1 : 1 500 000, in Atlas krajiny České republiky "
     "(MŽP a VÚKOZ 2009), mapa 122", ""),
    ("NÚLK: [Lidové tance z Čech, Moravy a Slezska] – svazky Západní, Jižní, Východní a Střední Čechy (1994–1997)",
     "https://www.lidovakultura.cz/lidove-tance/"),
    ("R. Jeřábek, [Hřebečsko, Národopisná encyklopedie], s. 288–289",
     "https://www.eu.avcr.cz/export/sites/eu/.content/files/Narodopisna_encyklopedie/H.pdf#page=59"),
    ("[Místopis Hřebečska]", "https://www.hrebecsko.eu/p/mistopis.html"),
    ("[Abecední místopis Hřebečska], heslo Zářečí", "https://www.hrebecsko.eu/p/odkazy.html?m=1"),
    ("[Der Schönhengstgau], soupis sídel", "https://schoenhengstgau.eu/orte/"),
    ("J. Najbert, [Češi a Němci na Poličsku ve 20. století], s. 19–22 a 54", "https://dspace.cuni.cz/handle/20.500.11956/31957"),
    ("[Národopisná encyklopedie], hesla jihočeská Blata, Kozácko a Doudlebsko",
     "https://www.eu.avcr.cz/cs/vyzkum/strategie21/narodopisna-encyklopedie/"),
    ("L. Lišmanová: Lidová architektura středního Povltaví v muzejním kontextu (bakalářská práce, Univerzita Karlova, 2017), s. 11–13", ""),
    ("F. Lego, V. Petrů a E. Fryšová o krojích na Táborsku, Český lid IX, s. 45, 211 a 292", ""),
    ("F. Krejča a P. Luniaczek, [Lidová architektura Zbudovských blat], kap. 2–3",
     "https://www.masrozkvet.cz/e_download.php?file=data%2Feditor%2F111cs_6.pdf&original=lidova-architektura-zbudovskych-blat.pdf#page=9"),
    ("[Národopisná encyklopedie], hesla Chebsko, Chodové a Chodsko, Horácko a Podhorácko, Plzeňsko, Podkrkonoší a Podkrušnohoří",
     "https://www.eu.avcr.cz/cs/vyzkum/strategie21/narodopisna-encyklopedie/"),
    ("NPÚ: [Plošný průzkum lidové architektury a venkovských sídel] (2014)",
     "https://www.npu.cz/publikace/plosny-pruzkum-lidove-architektury-a-venkovskych-sidel.pdf"),
    ("[Chrudimsko a Nasavrcko III], s. 427–644", "https://www.knihovna-cr.cz/chrudimsko-nasavrcko-dil-3-str-427-644"),
    ("Podrobné doklady k jednotlivým sporným územím: [přehled v repozitáři projektu]",
     f"{W.REPO}/blob/main/mapy/cesko/sporne_body/PREHLED.md"),
    ("Morava a Slezsko podle pramenů uvedených na stránce [mapy Moravy a Slezska]", "../morava/#prameny"),
]

SPORNE_UVOD = f"""<p>Národopisné oblasti Čech nemají ustálené hranice. Jedny prameny je vymezují krojem nebo tancem, jiné starými výsadami, panstvími
či kraji a některé oblasti jen jmenují. Tady je {len(SP.BODY)} území, na jejichž zařazení nebo rozsahu se prameny neshodnou, a u každého
jednotlivé názory: kdo je zastává a o co se opírají. Moravu a Slezsko popisují stejným způsobem mapy <a href="/morava/sporna/">Moravy
a Slezska</a> a <a href="/slovacko/sporna/">Slovácka</a>.</p>
<p>Pořadí názorů nevyjadřuje jejich váhu. Kam mapa katastr řadí, ukazuje u každého území detail a sloupec „v mapě“. O správnosti ostatních
názorů to nic neříká.</p>"""


def pripravit():
    web_sporna.pripravit(MAPA, SP.BODY)


def podstranky():
    """Podstránka /cesko/sporna/: všechna sporná území podrobně."""
    return web_sporna.podstranky(SP.SU, SPORNE_UVOD)


def oddily():
    tab, stat = W.legenda_regionu(MAPA, CECHY + ["Hřebečsko", NEZARAZENO], MAPA.BARVY, {},
                                  uzsi="Užší oblasti", zeme="Čechy", jmena={NEZARAZENO: "bez zařazení"}, uroven=4)
    bez = stat[NEZARAZENO]["plocha"]
    cechy = sum(s["plocha"] for s in stat.values())
    morava = MAPA.LEGENDA[len(CECHY):]
    return [
        ("mapy", "Mapa", "Mapa ke stažení", f"""<p class="pozn">Vektorové PDF je připravené pro tisk na A3. Pro větší plakát můžete zvolit formát A1 až B0.
Pouze stínování terénu je vložené jako rastrový obrázek. Kliknutím na náhled mapu zvětšíte.</p>"""),

        ("regiony", "Oblasti", "Oblasti na mapě", f"""{W.cisla([(len(CECHY), "širších oblastí Čech a navíc česká část Hřebečska"),
          (len(morava), "regionů na Moravě a ve Slezsku"),
          (f"{round(100 * bez / cechy)} %", "rozlohy Čech dosud bez zařazení")])}
<h3>Čechy</h3>
{tab}
<p class="pozn">Přehled zahrnuje pouze českou část Hřebečska. Obec se počítá k oblasti, ve které leží největší část jejího území
v Čechách. České Horácko je samo jednou z Vařekových oblastí. Šikmá tmavá šrafa odlišuje Podkrušnohoří, Chebsko a Hřebečsko,
kde před rokem 1945 převažovalo německé obyvatelstvo.</p>
<h3>Morava a Slezsko</h3>
<p>{", ".join(f'<span style="white-space:nowrap">{W.chip(MAPA.BARVY[r])}{e(r)}</span>' for r in morava)}. Vymezení, rozlohy i prameny jsou na stránce
<a href="../morava/#regiony">mapy Moravy a Slezska</a>. České a Moravské Horácko mají na mapě příbuzné barvy, protože na sebe přes
zemskou hranici navazují.</p>"""),

        ("deleni", "Různá dělení", "Jak Čechy dělí prameny", f"""<p>Prameny se liší v tom, které oblasti uvádějí i kam sahají. Pořadí nevyjadřuje jejich váhu.</p>
{W.tabulka(["Pramen", "Dělení"], [(f"<strong>{e(p)}</strong>", e(t)) for p, t in DELENI])}
<p class="pozn">Víte o některé obci víc – kam se podle kroje, nářečí nebo zvyků hlásí?
Napište mi na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>"""),

        web_sporna.oddil(SP.SU, SPORNE_UVOD, "Všech čtrnáct území podrobně: názory, doklady a detailní mapy"),

        ("postup", "Jak mapa vznikla", "Jak mapa vznikla", f"""<ul class="fakta">
<li>Širší oblasti Čech vycházejí z přehledné mapy Kartografie Praha, užší oblasti uvnitř nich z mapy J. Vařeky.</li>
<li>Obě mapy jsou v malém měřítku a přehledná je schematická. Hranice proto vedou <strong>po správních obvodech</strong> obcí s pověřeným
úřadem, místy po obcích nebo katastrech, a proti předlohám se můžou lišit o několik kilometrů.</li>
<li>Hranice širších oblastí jsou <strong>přibližné</strong>. Literatura málokdy říká, kam patří určitá obec, a tyto oblasti často dělí jinak:
popisuje například Prácheňsko, Rakovnicko, Podbrdsko nebo střední Povltaví, které na mapě vlastní plochu nemají.</li>
<li>Aby každá oblast tvořila souvislé území, doplnil jsem na okrajích Kraje pražského, Polabí a Podorlicka několik obvodů.
Tyto úpravy uvádím v
<a href="{W.REPO}/blob/main/mapy/cesko/seznamy_obci/pravidla_zarazeni.csv">tabulce zařazení</a>.</li>
<li>Hřebečsko zasahuje podle Jeřábka také na Lanškrounsko a východně od Poličky. Jednotlivé vsi uvádějí
český a německý místopis historického jazykového ostrova.</li>
<li>Blata, Kozácko a Doudlebsko leží v mapě uvnitř Povltaví. U Skalice popsala E. Fryšová blatský kroj ve vsi
a kozácký na samotách. Bílá šrafa označuje přechod mezi oběma oblastmi.</li>
<li>H. Laudová řadí Kopidlno a Nechanice k hradeckému Polabí. Katastr Nechanic tvoří na mapě samostatnou plošku,
protože pro okolní vsi zatím chybí vymezení.</li>
<li>Morava a Slezsko jsou převzaté z <a href="../morava/">vlastní mapy</a>.</li>
</ul>"""),

        ("prameny", "Prameny", "Prameny", W.prameny(PRAMENY)),

        ("licence", "Licence", "Licence a podkladová data", W.licence([W.LIC_CUZK, W.LIC_RELIEF, W.lic_osm(MAPA), W.LIC_IKONA],
                                                                    W.citace(MAPA, [("", "podkladová data ČÚZK, OpenStreetMap, Copernicus")])) + f"""
<p class="pozn">Na sloupec „J. Vařeka“ v tabulkách po katastrech u sporných území (orientační strojové čtení jeho mapy) se licence CC BY 4.0
nevztahuje.</p>"""),

        ("kontakt", "Kontakt", "Kontakt", f"""<p>Podněty, opravy a dotazy posílejte na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.
Zvlášť mě zajímají soupisy obcí jednotlivých oblastí Čech a doklady k místům bez zařazení.</p>
{W.tisk()}"""),
    ]
