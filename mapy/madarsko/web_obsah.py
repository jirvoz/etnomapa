"""Obsah webové stránky mapy Maďarska (https://etnomapy.kosarky.cz/madarsko/). Texty mapy jsou česky, jména maďarsky.

Stránku z něj sestaví skripty/web.py, kostra a společné části jsou ve skripty/web_spolecne.py. Co modul musí obsahovat,
popisuje záhlaví mapy/slovacko/web_obsah.py.
"""
from pathlib import Path
import katalog
import web_spolecne as W
import web_sporna
from web_spolecne import cislo, e

MAPA = katalog.nacti(Path(__file__).resolve().parent.name)
SP = katalog.modul(MAPA.SKRIPTY / "sporne_prehled.py")
ATLAS = "https://nemzetiatlasz.hu/MNA/MNA_1_8.pdf"
ATLAS_EN = "https://nemzetiatlasz.hu/MNA/National-Atlas-of-Hungary_Vol1_Ch8.pdf"
BORSOS_2009 = "https://nti.abtk.hu/images/evkonyv/2009/borsosbalazs.pdf"
MNL = "https://mek.oszk.hu/02100/02115/html/"
PRAVIDLA = f"{W.REPO}/blob/main/mapy/madarsko/seznamy_obci/pravidla_zarazeni.csv"

KONCEPTY = [
    ("A", "koncept_A_prehledna", "Přehledná",
     f"{len(MAPA.REGIONY)} národopisných regionů ve čtyřech velkých oblastech na stínovaném reliéfu, s městy a řekami; tenkou čarou "
     "pojmenované skupiny a malé kraje (Őrség, Göcsej, Ormánság, Jászság, Matyóföld a další). Mapa je ve formátu A3 na šířku "
     "v měřítku 1 : 1 400 000. Texty jsou česky, jména regionů, skupin a sídel maďarsky.",
     "Celé Maďarsko na jednom listu, bez prázdných míst. Barvy řadí regiony do čtyř velkých oblastí: Zadunají, Horní země, Alföld "
     "a severovýchod Alföldu.",
     "Popsaná jsou jen města. Hranice regionů jsou na pomezí přibližné a skupiny jsou vyznačené jen tam, kde existuje soupis obcí."),
]

TITUL = "Maďarsko – etnografická mapa národopisných regionů | Etnomapy"
PODTITUL = "etnografická mapa Maďarska"
POPIS = (f"Mapa {len(MAPA.REGIONY)} národopisných regionů Maďarska kolem roku 1900 a jeho známých skupin – Őrség, Göcsej, Matyóföld, "
         "Jászság, Hajdúság a další – volně ke stažení a k tisku jako plakát. Přehled regionů, prameny a postup.")
POPIS_KRATCE = f"Mapa {len(MAPA.REGIONY)} národopisných regionů Maďarska volně ke stažení a k tisku."
ROZCESTNIK = (f"{len(MAPA.REGIONY)} regionů ve čtyřech velkých oblastech, od Kisalföldu po Nyírség, a uvnitř nich pojmenované skupiny "
              "jako Őrség, Matyóföld nebo Jászság. Texty česky, jména maďarsky.")
NAHLED = "koncept_A_prehledna"
OKRAJ = "1 : 1 400 000"
UVOD = f"""<p class="lead">Mapa národopisných regionů Maďarska kolem roku 1900 – od Kisalföldu a Zadunají přes Horní zemi pod
Mátrou a Bükkem po Alföld a Nyírség – volně ke stažení pro každého, kdo si ji chce vytisknout jako plakát nebo ji použít v dalších
materiálech. Texty na mapě jsou česky, jména regionů, skupin a sídel maďarsky.</p>
<p class="uvod">Regiony vycházejí z členění maďarské lidové kultury, které sestavil B. Borsos pro Národní atlas Maďarska (2024)
na základě prací L. Kósy a dat Maďarského národopisného atlasu. Uvnitř regionů jsou vyznačené známé skupiny a malé kraje, ke kterým
existuje soupis obcí. Kdo chce Maďarsko rozdělit jinak, najde v <a href="{W.REPO}">repozitáři projektu</a> data, skripty i návod
(soubor <a href="{W.REPO}/blob/main/AGENTS.md">AGENTS.md</a>).</p>
<p class="pozn">Mapa je kreslená z otevřených dat OpenStreetMap, KSH a Copernicus. Smíte ji šířit a upravovat, i komerčně, pod
licencí CC BY 4.0 (uveďte zdroj); podrobně v oddílu <a href="#licence">Licence a podkladová data</a>.</p>"""

CESKY = {"Dunántúl": "Zadunají", "Felföld": "Horní země", "Alföld": "Velká uherská nížina",
         "Északkelet-Alföld": "severovýchod Alföldu, přechod k Sedmihradsku a Podkarpatí"}

POPIS_REGIONU = {
    "Kisalföld és Nyugat-Dunántúl": "Malá uherská nížina u Győru a západ Zadunají v župách Vas, Zala a na západě župy Veszprém, až po hranici se Slovinskem "
                                    "a Rakouskem.",
    "Közép- és Kelet-Dunántúl": "Bakoňský les a severní břeh Balatonu, Vértes, Gerecse a Pilis u Dunajského ohbí, Mezőföld mezi Balatonem "
                                "a Dunajem.",
    "Dél-Dunántúl": "Somogy, Baranya a západ Tolny: pahorkatiny kolem Mecseku a podél Drávy.",
    "Észak-alföldi peremvidék": "Jižní úpatí Mátry a Bükku a údolí Galgy a Zagyvy, přechod hor do nížiny; L. Kósa sem řadí i okolí Pešti.",
    "Nyugat- és Közép-Felföld": "Kotliny Nógrádu a severního Hevesu, údolí Ipoly, Cserhát a severní svahy Mátry a Bükku až k Ózdu; "
                                "kraj Palóců.",
    "Kelet-Felföld": "Miskolc a dolní Sajó, údolí Bódvy a Hernádu, Cserehát, kras u Aggteleku a Zemplínské vrchy.",
    "Jászság és Közép-Tisza mente": "Jászság kolem Jászberény a střední Potisí kolem Szolnoku, s okolím Ceglédu.",
    "Kiskunság és Duna mente": "Kiskunság mezi Dunajem a Tisou s Kecskemétem a dunajská niva od ostrova Csepel po Kalocsu a tolnai Sárköz.",
    "Nagykunság, Hajdúság és Körösök vidéke": "Nagykunság, Hajdúság s Debrecínem a Hortobágy, na jihu Sárrét a povodí Körösů.",
    "Dél-Tiszántúl": "Jih Zátiszí mezi Tisou, Marošem a Körösy a okolí Szegedu na obou březích Tisy, Hódmezővásárhely, Békés a Csanád.",
    "Nyírség és környéke": "Písčitá vyvýšenina Nyírség s Nyíregyházou a nížiny kolem ní: Rétköz, Bodrogköz a Taktaköz.",
    "Szatmár és Bereg": "Horní Potisí na obou březích řeky: maďarské části bývalých žup Szatmár a Bereg.",
}

DELENI = [
    ("I. Balassa, Gy. Ortutay: Magyar néprajz (1979)",
     "Čtyři velké oblasti maďarsky mluvícího území: Zadunají, Horní země (Felföld), Alföld a Sedmihradsko; uvnitř nich národopisné "
     "skupiny, kraje a jazykové ostrovy."),
    ("L. Kósa (1990, 2. vydání 1998; podle B. Borsose 2009)",
     "Velké kraje Alföld, Zadunají, Horní země a Sedmihradsko, 26 středních a 90 malých krajů na celém maďarském jazykovém území; "
     "okolí Pešti a předhůří Mátry a Bükku počítá k okraji Alföldu."),
    ("B. Borsos: Národní atlas Maďarska (2024)",
     "Pět velkých regionů: k tradičním čtyřem přidává přechodný severovýchod Alföldu podél linie Nagyvárad – Debrecín – Miškovec. "
     "Uvnitř 18 středních a 103 malých regionů; okolí Pešti a předhůří Mátry a Bükku řadí k Horní zemi. Ze středních regionů vychází mapa."),
    ("Magyar Néprajzi Lexikon (1977–1982)",
     "Popisuje jednotlivé kraje a skupiny většinou slovně (řekami, pohořími, bývalými župami) a jmenuje jen některé obce. "
     "Palócföld považuje za pojem vzniklý v literatuře a doporučuje místo něj Felföld."),
]

PRAMENY = [
    ("B. Borsos: [A hagyományos magyar népi kultúra történeti-térbeli tagolódása]. In: Magyarország Nemzeti Atlasza – Állam és nemzet "
     "(HUN-REN CSFK Földrajztudományi Intézet, Budapest 2024), s. 94–101 – vymezení středních regionů", ATLAS),
    ("Totéž anglicky: [The historical-spatial division of traditional Hungarian folk culture]. National Atlas of Hungary – State and Nation",
     ATLAS_EN),
    ("B. Borsos: [A Magyar Néprajzi Atlasz virtuális 11. kötete] (ročenka Néprajzi Kutatóintézet 2009) – členění L. Kósy na velké, "
     "střední a malé kraje", BORSOS_2009),
    ("Gy. Ortutay (főszerk.): [Magyar Néprajzi Lexikon I–V] (Akadémiai Kiadó, Budapest 1977–1982) – vymezení krajů a skupin", MNL),
    ("I. Balassa, Gy. Ortutay: [Magyar néprajz] (Corvina, Budapest 1979) – kapitola o národopisných skupinách a krajích",
     "https://mek.oszk.hu/02700/02789/html/6.html"),
    ("A. Paládi-Kovács: [Kistáj, járás, kistérség – egy etnográfus szemével] (Tér és Társadalom 25, 2011, č. 3)",
     "https://tet.rkk.hu/index.php/TeT/article/download/1865/3796"),
    ("G. Kiss: Ormányság (1937) – soupis obcí Ormánságu, citovaný podle T. Kovács: [A sellyei (–siklósi) KSH-térség rövid leírása] "
     "(MTA Kisebbségkutató Intézet 2005)", "https://kisebbsegkutato.tk.hu/uploads/files/archive/394.pdf"),
    ("F. Gönczi (1914) a Z. Lendvai Kepe (2007) o rozsahu Hetése, citovaní podle prezentace [Hetés bemutatkozik] (2015)",
     "https://termeszetvedelem.hu/_user/browser/File/Taj/Tajdij_2015/Hetes_bemutatkozik_Bedo_Andrea_Horvath_Ferenc%20(Hetes).pdf"),
    ("J. Zentai: Baranya megye magyar néprajzi csoportjai (Ethnographia 89, 1978), s. 547–549 – baranyský Hegyhát a Baranyazug", ""),
    ("A. Pozsgai, G. Baranyai: [Szigetközi települések területhasznosítása a 18–19. században], s. 115–116",
     "https://ojs.elte.hu/tft/article/download/3332/3060/6080"),
    ("I. Páll (JAMÉ 21–23, 1980, s. 43–44, a Néprajz a magyar múzeumokban, 1989, s. 205) – severní Nyírség a Rétköz", ""),
    ("Závěrečná zpráva grantu [OTKA T 042789] (2008) – shrnutí kapitoly o kulturních regionech ze svazku Magyar Néprajz I.1",
     "https://real.mtak.hu/794/"),
    ("[Magyar Wikipédia] – soupisy obcí krajů Őrség, Göcsej, Rábaköz, Szigetköz, Kemenesalja, Zselic, Völgység, Jászság, Rétköz, "
     "Bodrogköz, Hegyköz a dalších (stav prosinec 2026)", "https://hu.wikipedia.org/"),
]
LIC_REGIONY = f"""<li><strong>Vymezení regionů a zařazení obcí:</strong> střední regiony podle mapy B. Borsose
v <a href="{ATLAS}" rel="noopener">Národním atlase Maďarska</a> (2024), skupiny a malé kraje podle
<a href="{MNL}" rel="noopener">Magyar Néprajzi Lexikonu</a> a soupisů obcí uvedených v <a href="{PRAVIDLA}">tabulce zařazení</a>;
vlastní zařazení obcí.</li>"""

SPORNE_UVOD = f"""<p>Maďarský národopis se u velkých krajů většinou shodne na jménech, méně už na tom, kudy mezi nimi vede hranice. Malé kraje
a skupiny vymezují prameny jednou výsadami nebo vyznáním, jindy řekami či výčtem obcí. Tady je {len(SP.BODY)} území, na jejichž zařazení
nebo rozsahu se neshodnou, a u každého jednotlivé názory: kdo je zastává a o co se opírají.</p>
<p>Pořadí názorů nevyjadřuje jejich váhu. Kam mapa obec řadí, ukazuje u každého území detail a sloupec „v mapě“. O správnosti ostatních
názorů to nic neříká.</p>"""


def pripravit():
    web_sporna.pripravit(MAPA, SP.BODY)


def podstranky():
    """Podstránka /madarsko/sporna/: všechna sporná území podrobně."""
    return web_sporna.podstranky(SP.SU, SPORNE_UVOD)


def oddily():
    regiony, stat = W.legenda_regionu(MAPA, MAPA.LEGENDA, MAPA.BARVY, POPIS_REGIONU, uzsi="Skupiny a malé kraje", katastry=False,
                                      jazyk="hu")
    plocha, obce = (sum(s[k] for s in stat.values()) for k in ("plocha", "obce"))
    velke = "".join(f'<li><strong lang="hu">{e(v)}</strong> ({e(CESKY[v])}): <span lang="hu">{e(", ".join(r))}</span></li>' for v, r in MAPA.VELKE.items())
    return [
        ("mapy", "Mapa", "Mapa ke stažení", f"""<p class="pozn">Vektorové PDF je připravené pro tisk na A3. Pro větší plakát můžete zvolit formát A1 až B0.
Pouze stínování terénu je vložené jako rastrový obrázek. Kliknutím na náhled mapu zvětšíte.</p>"""),

        ("regiony", "Regiony", "Regiony na mapě", f"""{W.cisla([(len(MAPA.VELKE), "velké oblasti"),
          (len(stat), "regionů"),
          (f"{cislo(plocha)} km²", "celé Maďarsko"),
          (cislo(obce), "obcí")])}
<ul class="fakta">{velke}</ul>
{regiony}
<p class="pozn">Počty platí pro hranice na mapě; Budapešť se počítá jako jedna obec.</p>"""),

        ("deleni", "Různá dělení", "Jak Maďarsko dělí prameny", f"""<p>Maďarská etnografie dělí území na velké, střední a malé kraje
a vedle nich rozlišuje skupiny, které se od okolí liší krojem, výsadami, vyznáním nebo nářečím. Na velkých a malých krajích se prameny
většinou shodnou, střední úroveň a průběh hranic se liší. Pořadí nevyjadřuje jejich váhu.</p>
{W.tabulka(["Pramen", "Dělení"], [(f"<strong>{e(p)}</strong>", e(t)) for p, t in DELENI])}
<p class="pozn">Víte o některé obci víc – kam se podle kroje, nářečí nebo zvyků hlásí?
Napište mi na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.</p>"""),

        web_sporna.oddil(SP.SU, SPORNE_UVOD, "Všech sedmnáct území podrobně: názory, doklady a detailní mapy"),

        ("postup", "Jak mapa vznikla", "Jak mapa vznikla", f"""<ul class="fakta">
<li>Regiony se skládají z <strong>obcí</strong> (Maďarsko katastry v českém smyslu nemá). Hranice obcí jsou z OpenStreetMap, názvy,
župy, okresy a počty obyvatel z helységnévtáru KSH; Budapešť je jedna obec.</li>
<li><strong>Střední regiony</strong> vycházejí z mapy B. Borsose v Národním atlase Maďarska (2024). Na ní každý
region k okraji bledne a hranice vede po obcích; podle ní jsou obce zařazené po okresech (járás) a tam, kde hranice vede jinudy, po
jednotlivých obcích. Skupiny a malé kraje zůstávají vcelku, i když jimi hranice na Borsosově mapě prochází.
Tabulka s pramenem u každého řádku je <a href="{PRAVIDLA}">v repozitáři</a>. Hranice čtené z malé mapy jsou přibližné.</li>
<li>Borsosova mapa zahrnuje jen obce, kde v letech 1880–1910 mluvilo maďarsky aspoň 20 % obyvatel. Obce s převahou Němců, Slováků,
Chorvatů, Srbů nebo Slovinců patří k regionu, ve kterém leží; národopisné regiony jsou podle maďarské literatury společné
více národům.</li>
<li><strong>Budapešť</strong> leží na styku tří velkých oblastí. Na mapě patří k okraji Alföldu pod Mátrou, kam L. Kósa řadí okolí Pešti.</li>
<li>Region Érmellék a Szilágyság, kterým přechodná oblast pokračuje k Sedmihradsku, leží téměř celý v Rumunsku; jedna obec
u hranice (Ömböly) patří na mapě k sousednímu regionu.</li>
<li><strong>Skupiny a malé kraje</strong> (tenká čárkovaná čára) jsou vyznačené jen tam, kde prameny vyjmenovávají obce. Kde je obec ve dvou
soupisech, patří na mapě k jednomu z nich. Výčty pro Göcsej, Sokoróalju, Zselic
a Völgység jsou zeměpisné, nevycházejí z kroje ani zvyků. Jiné známé skupiny, například Palóci nebo Barkó,
na mapě nejsou, protože úplný soupis jejich obcí v použitých pramenech chybí.</li>
</ul>"""),

        ("prameny", "Prameny", "Prameny", W.prameny(PRAMENY)),

        ("licence", "Licence", "Licence a podkladová data",
         W.licence([LIC_REGIONY, W.LIC_KSH, W.LIC_RELIEF,
                    W.lic_osm(MAPA, "hranice obcí, Maďarska a sousedních států", "hranice sousedních států"), W.LIC_IKONA],
                   W.citace(MAPA, [("", "regiony podle B. Borsose (Magyarország Nemzeti Atlasza, 2024); podkladová data OpenStreetMap, KSH, "
                                        "Copernicus")])) + f"""
<p class="pozn">Licence CC BY 4.0 se nevztahuje na zařazení obcí do středních regionů podle mapy B. Borsose ani na výčty obcí převzaté
z maďarské Wikipedie. Výčty jsou pod licencí <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.cs">CC BY-SA 4.0</a>
a odkaz na heslo má každý řádek <a href="{W.REPO}/blob/main/mapy/madarsko/seznamy_obci/soupisy_skupin.csv">soupisu skupin</a>.</p>"""),

        ("kontakt", "Kontakt", "Kontakt", f"""<p>Podněty, opravy a dotazy posílejte na <a href="mailto:{W.KONTAKT}">{W.KONTAKT}</a>.
Zvlášť mě zajímají soupisy obcí národopisných skupin a doklady k okrajům regionů.</p>
{W.tisk()}"""),
    ]
