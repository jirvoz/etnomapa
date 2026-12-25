# Maďarsko – sever (Felföld) a Velká uherská nížina (Alföld): národopisné skupiny a obce

Podklad k souboru `seznamy_obci/soupisy_skupin.csv`. Názvy obcí a žup jsou sjednocené podle helységnévtáru KSH (stav k 1. 1. 2026).
Obce, které dnes nejsou samostatné, jsou přiřazené k obci, jejíž jsou částí (Kiskundorozsma, Tápé a Újszeged → Szeged,
Józsa → Debrecen, Szentsimon → Ózd), nebo jsou vynechané a uvedené u skupiny. Obce mimo dnešní Maďarsko jsou vynechané.

Sloupec `jadro`:
- `j`: obec jmenuje Magyar Néprajzi Lexikon (MNL), nebo ji uvádějí aspoň dva prameny, nebo ji pramen řadí do historického jádra
  (např. 11 obcí historického Jászságu);
- `o`: pramen ji uvádí jako okraj, hraniční bod, trhové středisko na okraji nebo jen v širším smyslu, případně ji jiný pramen řadí
  k jiné skupině (v poznámce je „také ve skupině …“);
- `n`: obec uvádí jen jeden pramen, většinou výčet obcí přírodně-geografického celku (kistáj) z maďarské Wikipédie.

Obecně: MNL (1977–1982) skupiny vymezuje převážně slovně (řeky, bývalé župy) a jmenuje jen několik „nevezetes községei“.
Úplné výčty obcí jsou skoro vždy z Wikipédie a často popisují přírodně-geografický kistáj, ne národopisnou skupinu. Skupiny se
v pramenech překrývají (Nyírség × Rétköz × Szatmár × Bereg, Taktaköz × Tokaj-Hegyalja, Tiszazug × Nagykunság, Hajdúság ×
Hortobágy × Borsodi Mezőség); překryvy jsou v poznámce CSV.

## Felföld (sever)

**Palócföld (obecně).** MNL heslo Palócföld označuje pojem za „fiktivní tájfogalom“ vzniklý v národopisné literatuře pro
historické župy Hont, Nógrád, Heves, Borsod a Gömör a doporučuje místo něj nadřazený pojem Felföld; heslo palócok klade
palóce do pánví severně od Mátry a Bükku a do údolí Ipoly (po Ipolyság). Úplný výčet obcí žádný z čtených pramenů nemá.
V CSV jsou jen obce, které Wikipédie (heslo Palócok) nebo MNL jmenují v souvislosti s palóckým krojem a tradicí; velká města
(Balassagyarmat, Eger, Miskolc, Gyöngyös, Salgótarján, Szécsény) jsou jako spádová střediska označena `o`.

**Galga mente.** Údolí Galgy (přítok Zagyvy) mezi Cserhátem a nížinou. OSZK (2020) jmenuje Kartal, Bag, Tura, Galgamácsa
a Hévízgyörk a oblast označuje za nejjižnější část západních palóců; turistický popis přidává Aszód, Domony, Galgahévíz
a Vácegres a výslovně uvádí jen „některé“ obce. MNL heslo nemá. Chybí úplný národopisný výčet (např. Galgaguta, Galgagyörk,
Iklad, Verseg, Zsámbok prameny nedokládají).

**Ipoly mente.** MNL ani Wikipédie samostatné heslo nemají; MNL (palócok) uvádí jen údolí Ipoly po Ipolyság jako palócké území.
Do CSV nejsou zapsány žádné obce; vymezení je jen slovní (maďarský břeh Ipoly v župách Nógrád a Pest).

**Cserhát.** MNL: pahorkatina mezi Börzsönyem, Naszálem a Mátrou a údolími Ipoly a Zagyvy, většinou v župě Nógrád; národopisná
literatura ji obvykle řadí k palócům, ač se od Mátravidéku v mnohém liší. MNL jmenuje Hollókő, Rimóc, Buják (kroj) a Romhány;
střediska Balassagyarmat, Vác, Hatvan, Pásztó a Salgótarján leží na okraji (`o`). Výčet 82 obcí z Wikipédie je
geomorfologický (hřbet Cserhátu), proto `n`; Karancs a Gödöllői-dombság, které Wikipédie připojuje, nejsou zapsány.

**Mátraalja.** MNL rozlišuje dvě pojetí: užší, místní (severní předpolí Mátry mezi Zagyvou a Tarnou, středisko Parád) a širší
(celé předpolí včetně Gyöngyöse). Wikipédie užívá širší, vinařské pojetí jižního předpolí (Abasár, Gyöngyössolymos,
Gyöngyöstarján, Nagyréde, Rózsaszentmárton). Prameny se tu rozcházejí v samotném smyslu názvu; obce severního předpolí kromě
Parádu chybějí.

**Barkóság.** MNL: asi padesát vesnic na pomezí žup Borsod, Nógrád, Gömör a Heves podél potoků Rima, Hangony a Hodos,
od Sajó na jihozápad k pramenům Zagyvy; středisko Ózd, „nevezetes falvai“ Romaháza, Hangony, Szentsimon. Szentsimon je dnes
část Ózdu; „Romaháza“ v textu MNL nemá dnešní obdobu, nejspíš jde o tiskovou chybu (k ověření). Úplný výčet je v monografii
Paládi-Kovács A.: A Barkóság és népe (Miskolc 1982, 2006, mapy 1–2), která online volně čitelná není; chybí.

**Hevesi / Egri vidék.** Samostatné heslo chybí. MNL (palócok) považuje okolí Bélapátfalvy za původní sídelní oblast palóců,
Wikipédie jmenuje Egerszalók; jinak jen slovní vymezení (župa Heves severně od Egeru, Bükk–Mátra).

**Matyóföld.** Shoda všech pramenů: Mezőkövesd, Tard, Szentistván (MNL matyók a Mezőség, Wikipédie Matyóföld). Úplný seznam.

**Bükkalja (Borsodi Hegyköz).** MNL: dombvidék jižního předpolí Bükku, místně také Hegyköz; jmenuje Cserépfalu, Emőd a Sály.
Úplný výčet chybí (Wikipédie heslo nemá); hranice vůči Borsodi Mezőség (Emőd je v obou) a Matyóföldu je otevřená.

**Borsodi Mezőség.** MNL: alföldní předpolí Bükku mezi Tisou, Sajó a potokem Eger; jmenuje Mezőcsát, Mezőkeresztes, Gelej
a matyóské obce. Wikipédie vyjmenovává 17 obcí kistáje (Tiszacsege je zároveň v Hajdú vármegye). Erdélyi a Bihari Mezőség
leží v Rumunsku a do CSV nepatří.

**Cserehát.** MNL: pahorkatina mezi Hernádem a Bódvou, historicky Torna, Abaúj a Borsod; trhová střediska Edelény, Szikszó
a Encs leží na okraji. Wikipédie vyjmenovává 39 obcí; Szanticska v ní uvedená není podle KSH samostatná obec a vypadla.

**Hegyköz (Zemplén).** MNL: povodí Bózsvy severně od Sátoraljaújhely, osídlení ovlivněné panstvím Füzér a Füzérradvány.
Wikipédie vyjmenovává 20 obcí; Rudabányácska a Széphalom nejsou podle KSH samostatné obce (Széphalom je část
Sátoraljaújhely, zapsán jako `o`).

**Tokaj-Hegyalja.** MNL jmenuje 11 mezoměst (Szerencs až Sátoraljaújhely) a německé osady Hercegkút a Károlyfalva
(Károlyfalva dnes není samostatná obec) a k historické krajině připojuje obce Szerencsi-hegység. Wikipédie uvádí 27 obcí
tokajské vinařské oblasti vymezené zákonem; jde o právní, ne národopisné vymezení, obě se ale v jádru kryjí.

**Bodrogköz.** MNL: rovina mezi Bodrogem a Tisou, na severu Latorica; jihozápadní cíp (Zalkod, Kenézlő, Viss) je Bodrogzug,
historicky Szabolcs. Wikipédie vyjmenovává 22 obcí Alsó-Bodrogköz (maďarská část); Sárospatak a Sátoraljaújhely jsou trhová
střediska na okraji.

**Taktaköz.** MNL: mezi Taktou a Tisou, historicky Szabolcs; jmenuje Prügy, Taktaharkány a Tiszalúc. Wikipédie přidává
Taktakenéz a k „důležitým obcím“ řadí i Tarcal a Tokaj, které MNL řadí k Tokaj-Hegyalja (spor, `o`). Úplný výčet chybí.

## Felső-Tisza vidék

**Rétköz.** MNL: severní Szabolcs mezi Tisou a písky Nyírségu, močál v katastrech 28–30 obcí; jmenuje Dombrád, Nagyhalász,
Paszab. Wikipédie vyjmenovává 35 obcí; pět z nich (Dombrád, Kemecse, Kótaj, Nyírbogdány, Rétközberencs) stojí i v seznamu
Nyírség. I. Páll (1980, s. 43–44) má Anarcs, Győröcske, Tiszabezdéd a Záhony v severním Nyírségu. Tiszadob řadí Páll (1989, s. 205)
a K. Kurucz (1989, s. 7) ke kraji nyíri Mezőség, na mapě je proto mimo skupinu.

**Szatmár.** Samostatné národopisné heslo chybí (MNL má Szamosköz, Szamoshát, Tiszahát, Erdőhát, Túrhát; Wikipédie odkazuje
na neexistující heslo Szatmár (tájegység)). Pro celek je v CSV jen přírodně-geografický výčet 21 obcí Szatmári-síkság,
zbytek pokrývají podskupiny.

**Szatmár – Erdőhát.** MNL: mezi Szamosháttem a Tiszahátem, splývá se západní částí Túrhátu, trhové středisko Fehérgyarmat.
Wikipédie vyjmenovává 28 obcí a Túrhát a Palágyság k Erdőhátu připojuje. Pro Túrhát MNL jmenuje Paládky (Botpalád, Kispalád;
Nagypalád leží na Ukrajině).

**Szatmár – Tiszahát.** MNL: levý břeh Tisy od Tiszabecse po Záhony (Záhony stojí v CSV u Rétközu). Wikipédie jmenuje
7 obcí. Szamoshát (MNL: mezi Szinyérváraljou a Mátészalkou) je zapsán jen Mátészalkou; ostatní obce chybějí.

**Bereg.** MNL má jen Beregi Tiszahát (pravý břeh Tisy proti szatmárskému Tiszahátu, převážně dnes na Ukrajině).
Wikipédie uvádí Tarpu (sídlo zbytkové župy) a okres Vásárosnamény, utvořený 1923 ze zbytku Beregu; jeho 28 obcí je v CSV
jako `n`, protože pramen neuvádí, které obce byly historicky beregské. Nyírmada a Pusztadobos stojí i v seznamu Nyírség.

**Nyírség.** MNL: vyvýšená písčina severní Tiszántúlu mezi Tisou, Hortobágy, Hajdúság, Sárrét, Érmellék, Ecsedi-láp
a Krasznou; výčet obcí nemá. Wikipédie vyjmenovává asi 90 položek, část jsou místní části (vynechány) a Csanálos leží
v Rumunsku; několik obcí se kryje s Rétközem, Szatmárem (Mérk, Vállaj, Nagyecsed), Beregem (Csaroda) a Hajdú vármegye.

## Alföld – Tiszántúl

**Hajdúság.** MNL: šest starých hajdúckých měst (Hajdúszoboszló, Hajdúböszörmény, Hajdúnánás, Hajdúhadház, Hajdúdorog,
Vámospércs), v širším smyslu Hajdú vármegye 1876–1950 a okolí Debrecína. Wikipédie řadí mezi staré hajdúcké obce i Polgár
(spor, `o`). Obce Hajdú vármegye jsou podle Wikipédie (seznam není úplný, tři obce připojené 1945 se kryjí s Nyírségem).

**Hortobágy.** MNL: rovina po obou březích řeky Hortobágy, od 18. stol. pastviny Debrecína; podíl na nich měly Hajdúböszörmény,
Balmazújváros, Nádudvar, Püspökladány, Karcag a Kunmadaras. Pro mapu po obcích jde hlavně o katastry Debrecína a obce
Hortobágy (vznikla až ve 20. stol.); ostatní obce jsou `o`.

**Nagy-Sárrét (Bihari Sárrét).** MNL vymezuje okrajovými obcemi: jižně od Biharnagybajom, Szerep, Sárrétudvari a Nagyrábé
po Füzesgyarmat–Szeghalom–Dévaványa, na západ po katastry Karcag–Kisújszállás–Túrkeve, na východ po Vértes a Nagykereki
(Vértes dnes není samostatná obec). Vnitřní obce pramen nejmenuje, proto jsou všechny zapsané obce `o`; Wikipédie jmenuje jen
Sárrétudvari.

**Kis-Sárrét.** MNL: od katastru Csökmő–Vésztő–Komádi na jih a západ po Békés, na východ po Biharugra a Körösnagyharsány.
Wikipédie vyjmenovává 14 obcí kistáje. Obce, které MNL uvádí jako hraniční, jsou `o`.

**Nagykunság.** MNL: šest obcí na počátku 19. stol. (Karcag, Kisújszállás, Kunhegyes, Kunmadaras, Túrkeve, Kunszentmárton);
po 1876 se název rozšířil i na Abádszalók, Törökszentmiklós, Mezőtúr, Dévaványa aj. (`o`). Wikipédie přidává obce vzniklé
na kumánských pustách (Berekfürdő, Kuncsorba, Mesterszállás); Kunszentmárton a Mesterszállás řadí Wikipédie zároveň
k Tiszazugu.

**Tiszazug.** MNL: trojúhelník mezi Hármas-Körös a Tisou, šest obcí (Tiszainoka, Tiszakürt, Tiszaug, Tiszasas, Csépa,
Szelevény). Wikipédie uvádí 12 obcí včetně Kunszentmárton a Mesterszállás (spor s Nagykunságem) a Tiszaföldvár jen
z národopisného hlediska.

**Körösvidék / Békés (Viharsarok).** MNL má jen slovní vymezení: Körösköz (mezi třemi Kőrösy a Berettyó, zahrnuje Sárrét)
a Viharsarok (jižní Tiszántúl, župy Békés, Csanád, Csongrád; název z 1937). Jmenuje jen Békéscsaba, Békés, Orosháza
a Battonya. Úplný výčet chybí; Erdőhát a Bihari Mezőség (MNL) leží v Rumunsku.

**Bánság (maďarská část).** Wikipédie: 217 km² na jihu župy Csongrád-Csanád, obce nevyjmenovává; sídlem zbytku Torontálské
župy byl Kiszombor. MNL řadí Újszeged (dnes Szeged) na torontálskou stranu. Úplný výčet chybí (lze odvodit z obcí zbytku
Torontálu, pramen ale zatím chybí).

## Alföld – Duna–Tisza köze

**Jászság.** Úplný a v pramenech shodný seznam: 11 obcí historického Jászságu, 4 obce vzniklé na jeho pustách
a Alattyán, Jánoshida, Pusztamonostor, které historicky nepatřily, ale zeměpisně a národopisně se k němu řadí (`o`).
Odpovídá dnešnímu okresu Jászberény.

**Kiskunság.** MNL: pět větších obcí počátkem 18. stol. (Kiskunlacháza, Kunszentmiklós, Szabadszállás, Fülöpszállás,
Kiskunhalas), dále Kiskunfélegyháza a Kiskundorozsma; varuje, že se název dnes nesprávně rozšiřuje na celé meziříčí.
Wikipédie vyjmenovává 39 míst včetně Kecskemétu, Kiskőröse a Kiskundorozsmy; výčet tedy odpovídá širšímu pojetí. Seznam obcí historického
Kiskunského distriktu (redemptus obce a pusty) zatím chybí.

**Tápió mente.** MNL: sprašová pahorkatina podél Tápió ve východní části župy Pest, přechod mezi Alföldem a Felföldem;
jmenuje Nagykáta, Tápiószele, Tápiógyörgye a Újszász. Úplný výčet chybí; okres Nagykáta (15 obcí) se nabízí jako náhrada,
pramen ho ale s Tápió vidék nespojuje.

**Kalocsai Sárköz.** MNL: jižní úsek Dunamelléku od Géderlaku po Szeremle, středisko Kalocsa; obce potů Homokmégy, Szakmár,
Öregcsertő, Drágszél (heslo poták přidává Kalocsu). Wikipédie (kistáj, 24 obcí) jmenuje navíc Hartu, Dunapataj, Érsekcsanád
a Miske; Harta a Dunapataj leží severně od Géderlaku a MNL řadí Dunapataj a Uszód k reformovaným podunajským obcím odlišným
od potů (`o`). Úplný výčet 24 obcí chybí.

**Szeged vidéke (Szögedi nagytáj).** MNL (Szeged népe): obyvatelé Szegedu, z něj vzniklé tanyové obce a přes padesát
dceřiných obcí v Temesközu, Tiszántúlu a meziříčí; žádnou kromě Tápé nejmenuje. V CSV je jen Szeged. Výčet je v díle Bálint S.:
A szögedi nemzet (Móra Ferenc Múzeum Évkönyve 1976/77–1980), dosud nevypsaný.

**Bácska (maďarská část).** Wikipédie: severní Bácska v župě Bács-Kiskun, severní hranice pod Csanádem, Nemesnádudvarem,
Hajósem a Kiskunhalasem (Nemesnádudvar, Hajós a Sükösd výslovně nepatří); jmenuje Baja, Bácsalmás, Jánoshalma, Mélykút, Tompa
a Kelebia. MNL: Bácska je část meziříčí jižně od linie Baja–Szeged; maďarské osídlení Jankovácu (Jánoshalma) od 1733.
Úplný výčet chybí.

**Hevesi Tiszamente.** Národopisné heslo chybí. Zapsán je výčet 18 obcí přírodně-geografického kistáje Hevesi-sík
z Wikipédie (`n`); obce přímo při Tise (Hevesi-ártér) chybějí.

## Prameny

- Ortutay Gyula (főszerk.): Magyar Néprajzi Lexikon I–V. Budapest: Akadémiai Kiadó, 1977–1982. Hesla Alföld, Bácska,
  barkók, Bodrogköz, Bodrogzug, Bükkalja, Cserehát, Cserhát, Duna–Tisza-köze, Dunamellék, Erdőhát, Felföld, Hajdúság,
  Hegyalja, Hegyköz, Hortobágy, Jászság, Kalocsai Sárköz, kerület, Kiskunság, Körösköz, Mátraalja, matyók, Mezőség,
  Nagykunság, Nyírség, Palócföld, palócok, poták, Rétköz, Sárrét, Szamosköz, Szamoshát, Szeged népe, Taktaköz, Tápió vidék,
  Tiszahát, Tiszántúl, Tiszazug, Túrhát, Viharsarok. https://mek.oszk.hu/02100/02115/html/index.html
- Magyar Wikipédia (stav 12/2026), hesla Bácska, Bánság, Bereg vármegye, Bodrogköz, Borsodi-Mezőség, Cserehát, Cserhát,
  Erdőhát (tájegység), Hajdú vármegye, Hajdúság, Hegyköz, Hevesi-sík, Hortobágy (tájegység), Jászság, Kalocsai-Sárköz,
  Kis-Sárrét, Kiskunság, Mátraalja, Matyóföld, Nagy-Sárrét, Nagykunság, Nyírség, Palócok, Rétköz, Szatmári-síkság,
  Szatmári-Tiszahát, Taktaköz, Tiszazug, Tokaji borvidék, Torontál vármegye, Vásárosnaményi járás.
  https://hu.wikipedia.org/wiki/<heslo>
- Országos Széchényi Könyvtár: Táncold körbe Magyarországot online! – Galgamente, 2020. https://oszk.hu/printpdf/4793
- programturizmus.hu: Galgamente. https://www.programturizmus.hu/taj-galgamente.html
- KSH: Magyarország helységnévtára, stav k 1. 1. 2026 (názvy obcí a žup).
  https://www.ksh.hu/docs/helysegnevtar/hnt_letoltes_2026.xlsx
- Úplné výčty obcí obsahují: Paládi-Kovács A.: A Barkóság és népe (Miskolc 1982; 2006); Bálint S.: A szögedi nemzet
  (MFMÉ 1976/77–1980); Bárth J.: A pota néprajzi csoport (Ethnographia 1973); Kósa L. – Filep A.: A magyar nép
  táji-történeti tagolódása (Budapest 1975).
