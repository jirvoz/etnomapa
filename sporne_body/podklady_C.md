# Podklady C – jih a západ Slovácka (stav 2026-12-11)

Tři sporné body: **(1)** hranice Podluží a Hanáckého Slovácka, **(2)** západ Podluží (Valticko, Lednice, někdejší charvátské obce), **(3)** západní a severozápadní okraj Slovácka (Hustopečsko, Kloboucko, Ždánicko, Mikulovsko).

- Důkazy po obcích jsou v `sporne_body/dukazy_C.csv` (634 řádků, 73 obcí, 44 pramenů; jeden řádek = jeden pramen o jedné obci).
- Nově stažené prameny jsou v `literatura/sporne_body/C/` (14 MB, seznam v `ZDROJ.txt`).
- Chráněné texty parafrázuji; doslovně cituji jen krátce. Volná díla (Klvaňa, Boháč, Folprecht, Vlastivěda moravská) cituji volněji.
- Mapy jsem četl z rastrů v `mapy_hranic/`. Jsou schematické, u obcí při hranici počítejte s chybou 2–3 km.
- „Dnešní návrh“ = `seznamy_obci/navrh_prirazeni_KU.csv`.

## Zkratky pramenů

| zkratka | pramen | kde |
|---|---|---|
| Klvaňa 1899 | J. Klvaňa: Kroj lidu slovenského na Moravě (1898–99, pokračování 1911); volné dílo | `literatura/stare_tisky_volna_dila/Klvana_kroje/…_OCR.txt` |
| Klvaňa 1918 | krojové typy v Moravském Slovensku I, převzaté přes L. Sečkovou (2007) | `seznamy_obci/zdrojove_seznamy_obci.csv` |
| Boháč 1922, Folprecht 1922 | Moravské Slovensko II, kap. XI (hranice) a VII (nářečí); volné dílo | `literatura/Moravske_Slovensko_II_1922_KFBZ_volne_dilo/` |
| Bartoš 1885, 1886 | Lid a národ II (přes Jeřábka 1998); Dialektologie moravská I | `seznamy_obci/zdrojove_seznamy_obci.csv` |
| VM Klobucký 1909, VM Hodonský 1926 | Vlastivěda moravská, okresy Klobucký a Hodonský; volná díla v České digitální knihovně | uuid:9fdae080-0e00-11e7-968f-005056827e51, uuid:3ffb22b9-dde8-4a93-b4f9-7eb3f9242f73 |
| Jelínková | Z. Jelínková: Lidové tance, Slovácko 3 (web NÚLK) | `seznamy_obci/doplnky/lidovakultura_lidove-tance_slovacko-3-cast_*.txt` |
| Jeřábek 1996 | Hanácké Slovácko a hanáčtí Slováci, Národopisná revue 1/1996, s. 3–7 | `literatura/narodopisna_revue/NR_1996-1_*.pdf` |
| Jeřábek 1998 | Podluží a Podlužáci před vznikem vědeckého národopisu, NR 1/1998, s. 5–10 | `literatura/narodopisna_revue/NR_1998-1_*.pdf` |
| NÚLK II, NÚLK III | Mužské taneční projevy II (Podluží) a III (Hanácké Slovácko), 2001, s. 7–9 + mapky | `literatura/lidovakultura_cz_regiony/podluzi.pdf`, `hanacke-slovacko.pdf`; `mapy_hranic/nulk_verbunk_2000-2003/` |
| Nezhodová 2001 | Hustopeče – národopisná charakteristika, RegioM 2000–2001 | `literatura/sporne_body/C/2001_Nezhodova_*` (sken + OCR) |
| Seifertová 2009 | Rekonstrukce slavnostního kroje na hanáckém Slovácku, RegioM 2009, s. 148–151 | `literatura/clanky_regiony/2009_Seifertova_*.pdf` |
| Krůzová 2009 | Třicet let národopisného souboru Pálava, RegioM 2009 | `literatura/sporne_body/C/2009_Kruzova_*.pdf` |
| Matuszková 2012 | Obec Hlohovec po prohlášení LVA památkou UNESCO, RegioM 2012 | `literatura/sporne_body/C/2012_Matuszkova_RegioM_Hlohovec.pdf` |
| Jaborník 2013 | DP JČU: dotazník (266 respondentů, 17 obcí) a syntéza map Podluží, s. 36–60 | `literatura/2013_Jabornik_*.pdf` |
| Matuszková 2014 | Kroje na Podluží a Hodonínsku (MAS Dolní Morava), odborná studie | `literatura/sporne_body/C/2014_Matuszkova_*.pdf` |
| Kašník 2015 | K problematice údajného vlivu Charvátů…, NR 1/2015, s. 40–47 | `literatura/narodopisna_revue/NR_2015-1_*.pdf` |
| Mračnová 2015 | BP ZČU o festivalu Podluží v písni a tanci | `literatura/2015_Mracnova_*.pdf` |
| Němeček 2018 | BP UP; převypráví Trávníčka 1926, Škubala 1995, Doležálka 2006 a Tarcalovou 2016 (vše z druhé ruky) | `literatura/2018_Nemecek_*.pdf` |
| LVA 2021 | web DSO Lednicko-valtický areál, oddíl Folklor (10 obcí) | https://www.lva.cz/folklor ; `literatura/sporne_body/C/web_lva_cz_folklor_obce_LVA.txt` |
| lednickykroj.cz | web Lednický kroj (texty PhDr. A. Káňová, nedatováno) | https://lednickykroj.cz/narodopisny-region-podluzi ; `literatura/sporne_body/C/web_lednickykroj_cz_*.txt` |
| MZM 2024 | V. Colledani, J. Šuba: Zavádka na Hanáckém Slovácku (katalog MZM, ukázka), s. 5–7 a 18 | `literatura/sporne_body/C/2024_MZM_Zavadka_*.pdf` |
| KBS 2025 | festival Kraj beze stínu, Krumvíř: program 33. ročníku a výsledky regionálního kola verbuňku | https://www.krajbezestinu.cz/dalsi/minule-rocniky/33-rocnik/program-33-rocniku ; https://www.krajbezestinu.cz/soutez-verbiru/vysledky-minulych-rocniku |
| KBS 2023 | festival Kraj beze stínu, Krumvíř: program 32. ročníku s popisy vystupujících souborů | https://www.krajbezestinu.cz/dalsi/minule-rocniky/32-rocnik/program-32-rocniku ; `literatura/sporne_body/C/web_krajbezestinu_cz_program-32-rocniku.txt` |
| NESČ 2017 | S. Kloferová: hesla Východomoravská a Středomoravská nářeční skupina | https://www.czechency.org/slovnik/ |
| mapa Jeřábek | Národopisné oblasti Moravy a Slezska (web NÚLK) | `mapy_hranic/nulk_lidovakultura_cz/mapa_regiony_morava.jpg` |
| mapa M–V 2015 | Malach, Válka: etnografická rajonizace (MU) | `mapy_hranic/malach_valka_2015/vyrez_Slovacko.png` |
| mapa JMK 2017 | Tematický atlas Jihomoravského kraje, s. 17 | `mapy_hranic/jmk_tematicky_atlas_2017/` |

---

## 1. Hranice Podluží a Hanáckého Slovácka

### Otázka a varianty

Kam patří pás obcí mezi Podivínem a Čejkovicemi: Velké Bílovice, Moravský Žižkov, Čejkovice, Nový Poddvorov, Rakvice a Podivín.

- **A – podle odborné literatury (dnešní návrh):** Velké Bílovice, Moravský Žižkov, Čejkovice, Nový Poddvorov a Rakvice k jihu Hanáckého Slovácka; Podivín a Starý Poddvorov k Podluží.
- **B – podle dnešního kroje a svazku obcí:** k Podluží i Nový Poddvorov a Moravský Žižkov (členové DSO Region Podluží), případně další.
- **C – přechod šrafou:** jádra barvou, sporné obce šrafou obou barev.

Oprava k textu na webu: ve svazku Region Podluží jsou z těchto obcí jen **Moravský Žižkov a Nový Poddvorov** (a Starý Poddvorov). Velké Bílovice, Čejkovice, Rakvice ani Podivín členy nejsou.

### Co říkají prameny

| pramen | rok | typ | co tvrdí | kde |
|---|---|---|---|---|
| Bartoš, Lid a národ II | 1885 | odborná literatura | K Podluží nově počítá Prušánky, Mikulčice, Těšice a Lužice; název oblasti není ustálen. Slováci od Hodonína mají Bílovice a Žižkov za „dědiny hanácké“. | Jeřábek 1998, s. 9; NÚLK II, s. 8–9 |
| Bartoš, Dialektologie | 1886 | nářečí | Západní mez pomoravského nářečí: farní osady Prušánky a Podivín. Bílovice, Čejkovice, Rakvice, Pavlovice, Kobylí = Doláci kroje „polohanáckého“. | `zdrojove_seznamy_obci.csv` |
| Klvaňa 1899 | 1899 | krojový typ | Typ 18 podlužácký: mj. Lanštorf (Ladná), Prušánky, Josefov, Dolní Bojanovice, Starý Poddvorov „a z části“ Žižkov. Typ 25 jižní hanácko-slovácký: Podivín, Bílovice, Žižkov (z části), Nový Poddvorov, Čejkovice, Kobylí, Vrbice, Bořetice, Němčičky, Starvičky, Pavlovice; roku 1911 přidává Rakvice. | část I, s. 6–7; stať 1911, s. 1 |
| Klvaňa 1899 | 1899 | krojový typ | „V Žižkově jest dvojí kroj, podlužácký a hanácko-slovácký“: ves osadili zčásti hanáčtí Slováci z Bílovic, zčásti Podlužáci od Břeclavi a „rody ty z většiny do dnes se krojem odlišují“. | část I, s. 4; část II, s. 1 pozn. |
| Klvaňa 1899 | 1899 | krojový typ | Pravidlo „jedna farnost, jeden kroj“ má výjimku: Starý Poddvorov je kroje podlužáckého, ale chodí do kostela v Čejkovicích, které jsou kroje hanácko-slováckého. V Čejkovicích a Kobylí se lidé sami zvou Hanáky, ač mluví slovensky. | část I, s. 3–4 |
| Klvaňa 1899 | 1899 | krojový typ | Severní obce Podluží (D. Bojanovice, Lužice, Těšice, Mikulčice, Josefov, St. Poddvorov) nosily dřív kroj podobný mutěnskému; břeclavský kroj ho zatlačuje. | část II, s. 1 a 9 |
| Boháč 1922 | 1922 | odborná literatura | Krajní slovenské obce na jazykové hranici: Lanštorf, Podivín, Rakvice. Podoblasti nerozlišuje. | s. 800 |
| Folprecht 1922 | 1922 | nářečí | Bílovice leží „na hranicích nářečí slovenského“, mluva je přechodná a blíží se podlužské; jižněji jim říkají Hanáci. Přechodný dialekt i v Kobylí, Pavlovicích a Bořeticích. | s. 537 |
| VM Hodonský 1926 | 1926 | odborná literatura | „V Čejkovicích, kde jsou Hanáci“, zavádí stárek stárku s „fedrem“ kolem máje; na Podluží je odznakem stárka „předek“. | s. 20 |
| Jelínková | 90. léta | tanec a hudba | Horní Podluží: Lužice, D. Bojanovice, Mikulčice, St. Poddvorov, Josefov, Prušánky. Území „slováckých Hanáků“ sahá od Čejkovic a V. Bílovic „až k Podivínu“. | web NÚLK |
| Jeřábek 1996 | 1996 | odborná literatura | Hranici Hanáckého Slovácka (bere ji „s rezervou“) tvoří obce ležící ještě na jeho území: Podivín – Žižkov – Velké Bílovice – Nový Poddvorov – **Starý Poddvorov** – Čejkovice – Vrbice – Kobylí… Jižní okrsek doplňují Rakvice, Šakvice, Starovičky, V. Pavlovice, Bořetice, Němčičky. | s. 5 |
| Jeřábek 1998 | 1998 | odborná literatura | Od Bartošových dob se hranice Podluží v obecném vědomí posunula dál na sever vlivem „atraktivní i poněkud agresivní“ lidové kultury. | s. 9 |
| NÚLK II | 2001 | odborná literatura | Podluží: jižní 11 obcí (mj. Ladná), severní D. Bojanovice, Josefov, Lužice, Mikulčice, Prušánky, **Starý Poddvorov**. Slavnostní podlužácký kroj se dnes nosí i v Mutěnicích, Novém Poddvorově a Podivíně; oděv vdaných žen se ujal v „hanácko-slováckých obcích“ Mor. Žižkově, Rakvicích a V. Bílovicích. | s. 7–9; mapka |
| NÚLK III | 2001 | odborná literatura | Jih Hanáckého Slovácka (podle Jeřábka): Kobylí, Vrbice, Bořetice, Němčičky, V. Pavlovice, **V. Bílovice, Mor. Žižkov, Čejkovice, Nový Poddvorov**, Šakvice, Starovičky, **Rakvice**. Podivín sem patřil dřív, přejal kroj a další znaky z Podluží; „oba tyto procesy pokračují“. | s. 8–9; mapka |
| Seifertová 2009 | 2009 | krojový typ | Kroj pomezních obcí nejvíc poškodil vliv Podluží (výšivky, malované stuhy, podkované boty). Fotografie současného kroje z V. Bílovic jako hanácko-slováckého. | s. 150–151 |
| Jaborník 2013 | 2013 | sebeidentifikace | Viz tabulka po obcích. Syntéza etnografických map dává k Podluží i Podivín, Žižkov, V. Bílovice, oba Poddvorovy a Čejkovice; respondenti ale V. Bílovice, Čejkovice, Podivín a Rakvice řadí jen do přechodného pásma. | s. 36–60 |
| Matuszková 2014 | 2014 | krojový typ | Okrsek podlužácký: mj. Ladná, Prušánky, Josefov, D. Bojanovice, Starý Poddvorov. Jižní část okrsku hanácko-slováckého: Čejkovice, Moravský Žižkov, Nový Poddvorov, „i když tam převzali kroj podlužácký“. | úvod Krojové okrsky |
| Matuszková 2014 | 2014 | krojový typ | Žižkov: jižní forma hanácko-slováckého typu, žlutice od roku 1973 podle V. Bílovic (farnost), z Podluží jen jednotlivé prvky. Starý Poddvorov: podlužácký kroj tu nejspíš vytlačil původnější hanácko-slovácký; červenice až před 2. světovou válkou. | hesla obcí |
| mapa M–V 2015 | 2015 | mapa | Šrafa Hanáckého Slovácka končí severně od linie Rakvice – V. Bílovice – Čejkovice; tyto obce i Podivín leží v nešrafovaném pruhu. Šrafa Podluží sahá na severu k D. Bojanovicím, Žižkov je na jejím okraji. | čtení z mapy |
| mapa JMK 2017 | 2017 | mapa | Hanácké Slovácko: V. Bílovice, Čejkovice, Rakvice. Podluží: Podivín (na okraji), Prušánky. | čtení z mapy |
| mapa Jeřábek | 2000 | mapa | Hranici mezi Podlužím a Hanáckým Slováckem nekreslí; tmavé jádro Podluží je jen Břeclav–Lanžhot. | čtení z mapy |
| LVA 2021 | 2021 | svazky obcí | V. Bílovice a Rakvice (i Přítluky) = jih Hanáckého Slovácka. Podivín = západní část Podluží: starší etnografie ho kladla „na rozhraní“, od 20. let 20. stol. příklon k Podluží, hody pravidelně od 1976, kroj podle Ladné. | lva.cz |
| lednickykroj.cz | b. r. | odborná literatura | Podivín: renesance podlužáckého kroje, přesto ho „většina badatelů“ do Podluží nezařazuje. Nový Poddvorov: autorka ho řadí k severnímu Podluží, kroj se zaváděl od poloviny 20. stol. Žižkov: chasa nosí kroj Hanáckého Slovácka, vdané ženy podlužácký. | web |
| MZM 2024 | 2024 | folklorní praxe | Zavádka (od 2023 na Seznamu nemateriálních statků ČR) se tančí v 19 obcích, mj. v **Mor. Žižkově a V. Bílovicích**. Mezi obcemi Hanáckého Slovácka, kde se netančí, jsou **Čejkovice, Podivín a Rakvice**. | s. 5, 18 |
| KBS 2025 | 2025 | folklorní praxe | Na zahájení festivalu Hanáckého Slovácka tančí zavádku páry mj. z Mor. Žižkova a V. Bílovic. V regionálním kole verbuňku za Hanácké Slovácko postoupili tanečníci mj. z V. Bílovic a Rakvic. | web festivalu |
| KBS 2023 | 2023 | folklorní praxe | Dětský soubor Žižkovjánek z Mor. Žižkova (od 2005) se učí místní zvyky a tance „z velké části z Hanáckého Slovácka, ale i z jiných oblastí“; vystupuje na přehlídce Hanáckého Slovácka. Podluží popis nejmenuje. | program 32. ročníku |
| DSO Region Podluží | 1999 | svazky obcí | Členy: Hrušky, Kostice, Ladná, Lanžhot, Mor. Žižkov, Tvrdonice, Týnec, D. Bojanovice, Josefov, Lužice, Mikulčice, Nový Poddvorov, Prušánky, Starý Poddvorov. | cs.wikipedia.org/wiki/Region_Podluží |
| Wikipedie | 2026 | – | Heslo Hanácké Slovácko (nezdrojovaně): oba Poddvorovy a Podivín jsou „pevnou součástí Podluží“. Heslo Mor. Žižkov: „hanáckoslovácká obec“. Heslo Čejkovice: oblast Hanáckého Slovácka. | cs.wikipedia.org |

### Po obcích

| obec | Klvaňa 1899 | Jeřábek 1996 / NÚLK 2001 | Matuszková 2014 | mapy JMK / M–V | Region Podluží | živá praxe | sami o sobě (Jaborník 2013) | dnešní návrh |
|---|---|---|---|---|---|---|---|---|
| Velké Bílovice | HS jih | HS / HS (ženy vdané oděv Podluží) | – (mimo MAS) | HS / nešrafováno | ne | zavádka, verbuňk za HS, žlutice | polovina „ne“, třetina „ano“ | HS |
| Čejkovice | HS jih; „Hanáci“ | HS / HS | HS jih (černé nohavice, obršlák) | HS / nešrafováno | ne | zavádka nezaznamenána; mašle po vzoru Podluží | většina „ne“ | HS |
| Rakvice | HS jih (1911) | HS / HS (ženy vdané oděv Podluží) | – | HS / nešrafováno | ne | verbuňk za HS, žluté kalhoty | tři čtvrtiny „ne“ | HS |
| Moravský Žižkov | dvojí kroj | HS / HS | HS jih | – / okraj Podluží | **ano** | zavádka, chasa v kroji HS, vdané ženy v podlužáckém | nikdo „ne“, třetina „nevím“ | HS |
| Nový Poddvorov | HS jih | HS / HS + přejatý kroj Podluží | HS jih, kroj Podluží | – | **ano** | kroj Podluží od 50. let | netázáni; sousedé: 2. pásmo Podluží | HS |
| Starý Poddvorov | Podluží (farnost Čejkovice) | **HS** / Podluží sever | Podluží (dřív asi HS) | – | ano | kroj Podluží | netázáni; sousedé: 2. pásmo Podluží | Podluží |
| Podivín | HS jih; krajní osada | HS / dřív HS, dnes kroj Podluží | – | Podluží okraj / nešrafováno | ne (je v DSO LVA) | hody od 1976 v kroji Podluží; zavádka ne | nejvíc „ne“, třetina „ano“ | Podluží |
| Ladná | Podluží | – / Podluží jih | Podluží | – | ano | kroj starobřeclavského typu | – | Podluží |
| Prušánky, Josefov, D. Bojanovice | Podluží (D. Bojanovice dřív po mutěnsku) | – / Podluží sever | Podluží | Podluží | ano | – | drtivá většina „ano“ | Podluží |

HS = Hanácké Slovácko.

### Co svědčí pro kterou variantu

**A – držet se odborné literatury (dnešní návrh)**
- Velké Bílovice, Čejkovice a Rakvice řadí k Hanáckému Slovácku všechny odborné prameny od Klvani 1899 po MZM 2024 a také mapa JMK 2017. Nenašel jsem odborný text, který by je kladl do Podluží.
- Živá praxe to potvrzuje: v Bílovicích se tančí zavádka, tanečníci z Bílovic a Rakvic soutěží ve verbuňku za Hanácké Slovácko, kroj je hanácko-slovácký (žlutice, obršlák, kotúč).
- Obyvatelé těchto tří obcí se v Jaborníkově dotazníku většinou za obyvatele Podluží neoznačili. Vzorek je ale malý.
- Žádná z nich není členem svazku Region Podluží.

**B – řídit se dnešním krojem a svazkem obcí**
- **Nový Poddvorov** má nejsilnější důvody pro přesun k Podluží: podlužácký kroj od poloviny 20. století (NÚLK II, Matuszková 2014, lednickykroj.cz), členství v Regionu Podluží, sousedé ho řadí do Podluží. K Hanáckému Slovácku ho pojí už jen historické zařazení.
- **Moravský Žižkov** je doloženě dvojí od Klvani 1899: člen Regionu Podluží, vdané ženy v podlužáckém oděvu, obyvatelé se k Podluží hlásí. Chasa ale nosí kroj Hanáckého Slovácka a tančí zavádku; i dětský soubor Žižkovjánek se učí hlavně tance Hanáckého Slovácka (KBS 2023).
- **Podivín** (dnes v návrhu k Podluží) má důvody i pro opak: Klvaňa, Jeřábek 1996 a Jelínková ho mají v Hanáckém Slovácku, MZM 2024 ho vede mezi jeho obcemi a podle lednickykroj.cz ho většina badatelů do Podluží neřadí. Pro Podluží mluví dnešní kroj, hody od 1976, LVA 2021 a mapa JMK.
- Jaborníkova syntéza map dává k Podluží i V. Bílovice a Čejkovice; v téže práci ale autor píše, že zdrojové mapy V. Bílovice do Podluží neřadí.

**C – přechod šrafou**
- Skutečně rozporné důkazy mají tři obce: Moravský Žižkov, Nový Poddvorov a Podivín. Šrafa by tu odpovídala tomu, co píší NÚLK III („oba tyto procesy pokračují“) i Jeřábek 1998.
- V. Bílovice, Čejkovice a Rakvice šrafu nepotřebují; vliv Podluží se tam týká jen jednotlivých prvků kroje.
- **Starý Poddvorov** může zůstat v Podluží: proti stojí jen Jeřábkova hraniční řada z roku 1996 a Matuszkové domněnka o původním kroji.

### Co se nepodařilo získat
- M. Rybecká: Lidový oděv ve Velkých Bílovicích v minulosti a současnosti (BP) – https://theses.cz/id/mpmwo3 – theses.cz, nestaženo.
- Německy psaná práce o krojích a hodech ve V. Bílovicích – https://utheses-gateway.univie.ac.at/api/document/get/file/22044 – nestaženo.
- Současný vývoj kroje a lidového oděvu na Podluží – https://dspace.cuni.cz/handle/20.500.11956/202478 – nestaženo.
- Seznam členů svazku Region Podluží (https://www.podluzi.cz/) je převzatý z Wikipedie, s webem svazku neověřený.
- Celý katalog Zavádka na Hanáckém Slovácku (MZM 2024, 150 s., hesla V. Bílovice s. 112 a Mor. Žižkov s. 92) – jen tištěně; online je ukázka.
- Z. Jelínková: Zavádka a skočná II (písně; OKS Břeclav 1984); Kovařík, Hudeček: Krajem zavádky (1987); Jeřábek, Frolec, Holý: Podluží (1962); J. Kružík: Kroje na Podluží (1977) – knihovna. První díl Zavádky a skočné je přečten (bod 3, tabulka pramenů).
- Členství ve svazcích Čistý jihovýchod a Modré Hory jsem neověřil.

### Staženo dodatečně
- E. Rusňáková: Hodové slavnosti ve vybraných obcích hanáckého Slovácka (bakalářská práce MU) – https://is.muni.cz/th/yb2fx/ – `literatura/sporne_body/dalsi/`, shrnutí v `dalsi_prameny.md`.
- K. Zigáčková: Lidový oděv a kroj v životě obyvatel Podluží na příkladu obce Dolní Bojanovice (diplomová práce MU) – https://is.muni.cz/th/t0t9n/ – `literatura/sporne_body/dalsi/`, shrnutí v `dalsi_prameny.md`.

---

## 2. Západ Podluží: Valtice, Lednice, Hlohovec, Poštorná, Charvátská Nová Ves

### Otázka a varianty

- **A – celé k Podluží** včetně Valtic a Lednice (dnešní návrh).
- **B – jen někdejší charvátské obce** (Hlohovec, Poštorná, Charvátská Nová Ves) se Starou Břeclaví; Valtice a Lednice mimo.
- **C – Lednice ano, Valtice ne** (Lednice má starou slováckou tradici, Valtice žádnou).
- **D – vlastní značka „moravští Charváti“** pro tři obce.

Oprava k textu na webu: NÚLK k jižnímu Podluží počítá jen Hlohovec, Poštornou, Charvátskou Novou Ves a Starou Břeclav. **Valtice a Lednice ve výčtu NÚLK ani na jeho mapce nejsou.** Úvaly (část Valtic), Nejdek (část Lednice), Bulhary a Přítluky v dnešním návrhu nejsou vůbec.

### Co říkají prameny

| pramen | rok | typ | co tvrdí | kde |
|---|---|---|---|---|
| J. A. Zeman | 1811 | odborná literatura | Podlužáci = obyvatelé Břeclavi, Lanžhota, Kostic, Tvrdonic, Týnce, Mor. Nové Vsi, Hrušek, Ladné, Staré Břeclavi „a slovanská populace Lednice“; stejnou kulturu mají Hlohovec, Ch. Nová Ves a Poštorná (tehdy Dolní Rakousy). | NÚLK II, s. 8; Jeřábek 1998, s. 5 |
| Bayerova mapa | kol. 1820 | mapa | Podluží má sedm obcí; Poštorná a Ch. Nová Ves leží mimo tehdejší Moravu. | Jeřábek 1998, s. 6 |
| B. Dudík | 1873 | odborná literatura | Obyvatelé okolo Valtic, Lednice a Břeclavi jsou Slováci, ne Charváti; jižní hranice Slováků jde k Lednici a Ladné. | Jeřábek 1998, s. 7 |
| Klvaňa 1899 | 1899 | krojový typ | Podlužácký kroj se nosí mj. v Lednici („skorém úplně poněmčilé“) a ve Staré Břeclavi. „Týž kroj“ nosí dolnorakouské (české) osady Hlohovec, Charvátská Nová Ves a Poštorná. Lednice je první krajní osadou hranice Moravského Slovenska. Skuteční Charváti jsou jen ve třech osadách u Mikulova. | část I, s. 3, 6; část II, s. 1 |
| Boháč 1922 | 1922 | odborná literatura | Za Břeclaví se k slovenské oblasti připojují „3 čistě slovenské a některé národnostně smíšené obce dolnorakouské“ (nejmenuje je; tři čisté jsou nejspíš Hlohovec, Poštorná a Ch. Nová Ves – můj výklad). | s. 800 |
| Trávníček 1926 | 1926 | nářečí | Hranice slovenského nářečí začíná obcemi Valtice, Hlohovec, Ch. Nová Ves, Podivín. Z druhé ruky; Valtice jako německé město tu překvapují. | Němeček 2018 |
| Mračnová 2015 | k roku 1956 | folklorní praxe | Krajskou slavnost chtěli pořádat v Lednici; zamítnuto, protože Lednice „nemá folklorní zázemí“ a „není součástí Podluží“. Slavnost získaly Tvrdonice. | kap. 4.5 |
| Jelínková | 90. léta | tanec a hudba | Podluží sahá od Hodonína po Břeclav „a odtud dále až k Lednici a Valticím“. Poštorná, Ch. Nová Ves a Hlohovec se od připojení k Moravě řadí k „širšímu Podluží“. | web NÚLK |
| Jeřábek 1996 | 1996 | odborná literatura | Na Valticku, Mikulovsku a jihu Hustopečska neměl do poloviny 20. stol. „nepočetný český živel“ podmínky pro vlastní kulturu. Charvátská kolonizace sahala od Hlohovce přes Lednici po Hovorany. | s. 5 |
| mapa Jeřábek | 2000 | mapa | Lednice i Valtice leží mimo vybarvené Slovácko, za čárou jazykové hranice; u nich popisek CHARVÁTI a světlá skvrna západně od Břeclavi. | čtení z mapy |
| NÚLK II | 2001 | odborná literatura | Jižní Podluží: Hlohovec, Ch. Nová Ves, Poštorná, Stará Břeclav a další. Charváti tu v 18. stol. splynuli s domácími. Lidé z těchto obcí se ale nepovažují za Podlužáky, nýbrž za „Krobóty“; starší Starobřeclavané jméno Podlužák odmítají. | s. 7–9; mapka (Hlohovec jako výběžek) |
| Matuszková 2012 | 2012 | odborná literatura | Hlohovec přijal podlužáckou kulturu asi už v 18. stol.; zbytky charvátštiny do počátku 20. stol.; dodnes výjimečné postavení pro izolovanost, nářečí i mentalitu. | RegioM 2012 |
| Jaborník 2013 | 2013 | sebeidentifikace | Lednice: třetina „ano“, třetina „ne“, třetina „nevím“; ostatní obce Lednici do Podluží většinou neřadí. Valtice, Hlohovec, Lednice a Břeclav jsou v přechodném pásmu. Syntéza map je do Podluží zahrnuje. | s. 36–60 |
| Kašník 2015 | 2015 | odborná literatura | Poštorná, Ch. Nová Ves a Hlohovec se koncem 19. stol. staly nedílnou součástí Podluží („charvátské Podluží“). Červenice podle něj spíš převzali Charváti od Podlužáků. | s. 45 |
| mapa M–V 2015 | 2015 | mapa | Lednice a Valtice leží v ploše německého osídlení do roku 1945. Západně od Břeclavi je šrafa Charvátů (Poštorná, Ch. Nová Ves, směrem k Hlohovci). | čtení z mapy |
| mapa JMK 2017 | 2017 | mapa | Šrafa Podluží sahá k Lednici a Valticím (obě na jejím okraji). | čtení z mapy |
| LVA 2021 | 2021 | svazky obcí | Stará Břeclav, Poštorná a Ch. Nová Ves = původní centrum Podluží. Ladná, Podivín, Lednice a Hlohovec = západní (charvátská) část. Bulhary a Valtice se k Podluží „hlásí“; folklor tam vzniká až po roce 1989 (Valtická krojovaná společnost 1999, soubor Hrozének 2000). Přítluky = Hanácké Slovácko po dosídlení. | lva.cz |
| LVA 2021 | 2021 | svazky obcí | Lednice: v polovině 19. stol. převaha slováckého obyvatelstva, pak germanizace; do 1938 dvojí hody, slovácké a německé; mezi válkami tradici drželo jen několik selských rodin; oživení po 1945 příchodem lidí z okolí. | lva.cz |
| lednickykroj.cz | b. r. | odborná literatura | Podluží má část jižní, severní a západní (charvátskou): Hlohovec, Poštorná, Ch. Nová Ves, Lednice, Stará Břeclav, Ladná. Lednice 1910: 99 Čechů a 2 246 Němců; za první republiky se v mapách Podluží neobjevovala. Podlužácký kroj přejaly po roce 1989 Valtice, Bulhary a Dolní Dunajovice. Starousedlíci charvátské části se zvou Slováky nebo Krobóty. | web |
| lednickykroj.cz, úvod | b. r. | odborná literatura | A. Káňová: v Lednici se vedle břeclavského panství vyvíjel podlužácký kroj, ústup od něj byl ale tak velký, že ji badatelé přestali k Podluží počítat; projekt ji chce na etnografickou mapu „vrátit“. Po roce 1945 se změnilo obyvatelstvo a kroj „bez pravidel“ přebírá součásti z ostatních částí Podluží i ze sousedních regionů; původní kroj se teprve obnovuje. | https://lednickykroj.cz/ ; `literatura/sporne_body/C/web_lednickykroj_cz_uvod.txt` |
| Wikipedie | 2026 | – | Valtice, Hlohovec, Poštorná a Ch. Nová Ves do roku 1920 Dolní Rakousy. Valtice do 1945 německé město. V Lednici po 1945 výměna obyvatelstva. | hesla obcí |

### Po obcích

| obec | před 1945 | Klvaňa 1899 | NÚLK II 2001 | mapy Jeřábek / M–V / JMK | dnešní folklor | dnešní návrh |
|---|---|---|---|---|---|---|
| Stará Břeclav | slovácká | Podluží | Podluží jih | jádro / Podluží / Podluží | hody, slovácký krúžek | Podluží |
| Poštorná | česká (pův. charvátská), Dolní Rakousy | týž kroj | Podluží jih | Charváti / Charváti / Podluží | hody, „Krobóti“ | Podluží |
| Charvátská Nová Ves | česká (pův. charvátská), Dolní Rakousy | týž kroj | Podluží jih | Charváti / Charváti / Podluží | hody | Podluží |
| Hlohovec | česká (pův. charvátská), Dolní Rakousy | týž kroj | Podluží jih | Charváti / okraj šrafy / – | dvojí hody, živý kroj | Podluží |
| Lednice | z 96 % německá (1910), „slovácká Lednice“ jako menšina | Podluží, „poněmčilá“ | chybí | mimo / mimo / okraj Podluží | hody obnoveny nedávno | Podluží |
| Valtice | německé město, Dolní Rakousy | – | chybí | mimo / mimo / okraj Podluží | krojovaná společnost od 1999 | Podluží |
| Bulhary | německá obec | – | – | mimo | soubor od 2000, podlužácký kroj | mimo návrh |
| Přítluky | německá obec | – | – | mimo | hody v kroji HS; verbuňk za HS | mimo návrh |

### Co svědčí pro kterou variantu

**B – jen někdejší charvátské obce (a Stará Břeclav)**
- NÚLK II je uvádí výslovně a Valtice s Lednicí vynechává; stejně Mračnová (západní hranice „Hlohovec, Ladná“).
- Tradice je tu nepřetržitá od Zemana (1811) a Klvani (1899) dodnes; obyvatelstvo se roku 1945 neměnilo.
- Kašník 2015 a Matuszková 2012 je mají za plnou součást Podluží.

**C – Lednice ano, Valtice ne**
- Lednice má doloženou starou slováckou vrstvu: Zeman 1811, Dudík 1873, Klvaňa 1899 (kroj podlužácký), dvojí hody do roku 1938.
- Valtice žádnou takovou vrstvu nemají: město v Dolních Rakousích, do 1945 německé, folklor až od roku 1999. Stejně Bulhary (od 2000).
- Proti Lednici: roku 1910 jen 99 Čechů, roku 1956 úředně „není součástí Podluží“, mapy Jeřábka i M–V ji nechávají mimo, obyvatelé jsou nerozhodní.
- Dnešní lednický kroj na starou vrstvu nenavazuje: po roce 1945 se skládá z prvků celého Podluží i sousedních regionů a původní podoba se teprve obnovuje (Káňová, lednickykroj.cz). Odpovídá tomu šrafa, ne plná barva.

**A – celé k Podluží (dnešní návrh)**
- Mapa JMK 2017 a Jaborníkova syntéza map; Jelínková („až k Lednici a Valticím“); LVA 2021 (Valtice se „hlásí“).
- Odpovídá dnešní praxi: ve Valticích i Bulharech se hoduje v podlužáckém kroji.
- Slabina: u Valtic a Bulhar jde o tradici přenesenou po roce 1989, ne o národopisné vymezení.

**D – značka „moravští Charváti“**
- Jeřábkova mapa i mapa M–V tu Charváty vyznačují.
- Texty ale shodně říkají, že Charváti u Břeclavi splynuli s Podlužím už v 18.–19. století; skutečné charvátské obce (Jevišovka, Dobré Pole, Nový Přerov) leží u Mikulova, mimo mapu.
- Hodí se spíš jako malý popisek nebo poznámka u Hlohovce, Poštorné a Ch. Nové Vsi než jako vlastní barva.

### Co se nepodařilo získat
- BP o hodech na Podluží – https://dk.upce.cz/bitstreams/6ce7c0c9-113b-4006-8bbc-30b37810c119/download – nestaženo.
- R. Jeřábek (ed.): Moravští Charváti – dějiny a lidová kultura (antologie, 1991); I. Dorovský a kol.: Charváti ještě žijí mezi námi (1996) – knihovna.
- M. Geršic: Charvátská kolonizace na Valticku, Jižní Morava 40 (2004) – knihovna.
- J. Školl: Nové osídlení okresu Břeclav po roce 1945 (1983); A. Navrátilová a kol.: Etnické procesy v nově osídlených oblastech na Moravě (1986) – knihovna; daly by čísla o původu dosídlenců Lednice, Valtic a Bulhar.
- Trávníček 1926 v originále (ověřit, zda mezi krajními obcemi opravdu jmenuje Valtice).
- Weby obcí Lednice a Valtice jsem nečetl; o obnovených hodech v Lednici vím jen z výsledků vyhledávání a z LVA 2021.

---

## 3. Západní a severozápadní okraj Slovácka

### Otázka a varianty

- **Úzká hranice (Klvaňa 1899, Boháč 1922):** jen obce se slováckým nářečím – Rakvice, Němčičky, Brumovice, Morkůvky, Krumvíř, Stavěšice, Strážovice. Klobouky, Ždánice, Hustopeče i Starovičky s Bořeticemi (u Boháče) mimo.
- **Široká hranice (Jeřábek, NÚLK, dnešní návrh):** celé Kloboucko a Ždánicko, tedy i obce s hanáckým nářečím, ale hanácko-slováckým krojem.
- **Nejširší (dnešní praxe):** navíc obce dosídlené po roce 1945, které se k Hanáckému Slovácku přihlásily: Hustopeče, Popice, Přítluky, Zaječí, Starovice, Kurdějov.
- **Mikulovsko a Pálava:** mimo, nebo jako „nově osídlené území“ zvláštní značkou.

### Co říkají prameny

| pramen | rok | typ | co tvrdí | kde |
|---|---|---|---|---|
| Bartoš 1886 | 1886 | nářečí | Doláci kroje „polohanáckého“: Želetice, Násedlovice, Krumvíř, Brumovice, Němčičky, Starovičky, Bořetice a další. | `zdrojove_seznamy_obci.csv` |
| Klvaňa 1899 | 1899 | krojový typ | Krajní osady slovácké: Lednice – Podivín – Rakvice – (nečitelné, asi Starvičky) – Němčičky – Brumovice – Morkůvky – Krumvíř – Stavěšice – Stražovice – Sobůlky… | část I, s. 3 |
| Klvaňa 1899 | 1899/1911 | krojový typ | Severní kroj hanácko-slovácký zabírá „většinou osady hanácké, nebo lépe řečeno brněnské“: od Klobouk po Ždánice se mluví hanácky. Slovácky jen v Brumovicích, Morkůvkách, Krumvíři, v želetické farnosti (Želetice, Nenkovice, Stavěšice, Strážovice) mimo Dražůvky, ve Věteřově a Ostrovánkách. Kroj by se měl jmenovat spíš „slovácko-hanácký“. | stať 1911, s. 11 |
| VM Klobucký 1909 | 1909 | odborná literatura | Obyvatelstvo okresu se nářečím čítá „ku kmenům horáckému, hanáckému a slováckému (Brumovice, Krumvíř, Morkůvky)“. Národní kroj zčásti zachován v Boleradicích, Morkůvkách, Brumovicích, Divákách a Šitbořicích. | s. 18–19 |
| Boháč 1922 | 1922 | odborná literatura | Krajní slovenské osady: Šakvice, V. Pavlovice, Vrbice, Němčičky, Kobylí; Morkůvky, Brumovice, Krumvíř. Starovičky a Bořetice „nepatříce podle tohoto nejnovějšího určení do slovenské oblasti“ jsou vklíněny mezi slovenské obce a německé Hustopeče. Z okresu klobouckého jen 3 obce, ze ždánického 5. | s. 800 |
| Trávníček 1926 | 1926 | nářečí | Krajní obce slovenského nářečí: Rakvice, Šakvice, Starovičky, Němčičky, Morkůvky, Krumvíř, Násedlovice, Želetice, Věteřov, Ostrovánky. Z druhé ruky. | Němeček 2018 |
| Jelínková, Zavádka a skočná I | 1984 | tanec a hudba | Hranice hanáckoslovácké oblasti (s. 7): na západě trať Brno–Břeclav a silnice Velké Němčice – Šakvice – Starovičky – Rakvice – Podivín; na jihu Velké Bílovice, Moravský Žižkov, Nový Poddvorov, Čejkovice, odtud na Krumvíř a ke Kloboukům; na východě Nenkovice, Stavěšice, Strážovice, Věteřov, Nechvalín, Ostrovánky, Lovčice a Ždánice; na severozápadě Žarošice, Uhřice, Dambořice, Borkovany, Těšany, Šitbořice a Křepice. **Bošovice, Lovčičky ani Otnice ve výčtu nejsou.** Výčet na Wikipedii se od knihy liší: tyto tři obce přidává a na západě jmenuje Hustopeče a Popice. V Lovčičkách zná Jelínková jen „skládku“, zbytek zavádky (s. 27). | s. 7 a 27, výpisky `literatura/sporne_body/C/Jelinkova_1984_…_vypisky.md` |
| Jeřábek 1996 | 1996 | odborná literatura | Severozápadní hranice proti Brněnsku je „značně nezřetelná“; příbuzné jsou Boleradice, Diváky a Borkovany. „Nezbytné počítat“ s Dambořicemi, Uhřicemi, Žarošicemi, Archlebovem a Ždánicemi. Jižní hranice byla ostrá: za ní německé osídlení. Oblast je nářečně předělená diagonálou jižně od Hustopečí, Klobouk a Ždánic. | s. 3–5 |
| Nezhodová 2001 | 2001 | odborná literatura | Hustopeče byly do 1945 německé město (1930: 1 802 Němců, 1 715 Čechů). Po 1945 přišlo 1 395 osob, z toho 58 % z obcí bývalého okresu Hustopeče. První české hody 1919 v kroji jihokyjovském a vlčnovském; ženský jihokyjovský kroj se drží dodnes, mužský přechází k hanácko-slováckému. Hustopeče sdílejí „problém ostatních novoosídleneckých obcí“. | RegioM 2000–2001 (OCR) |
| NÚLK III | 2001 | odborná literatura | Kloboucko: 9 obcí (Borkovany, Kašnice, Klobouky, Krumvíř, Diváky, Boleradice, H. Bojanovice, Morkůvky, Brumovice). Ždánicko: 16 obcí (po Dambořice, V. Hostěrádky, Násedlovice). Nově se hlásí Hustopeče, některé sousední obce a přesídlenecké obce na Mikulovsku; verbuňk se šíří až do V. Němčic a Židlochovic. Na mapce jsou Hustopeče mimo obrys. | s. 7–9 |
| Seifertová 2009 | 2009 | krojový typ | Do Hanáckého Slovácka „dnes spadá Hustopečsko, Kloboucko a Ždánicko“. Kroj je příbuzný jižnímu Brněnsku. Bošovice zaměnily kroj za kyjovský. Pro Popice vznikl roku 2006 návrh hanácko-slováckého kroje. | s. 148–151 |
| Krůzová 2009 | 2009 | folklorní praxe | V Mikulově si dosídlenci přinesli podobu slavností z původních domovů. Soubor Pálava (1979) hraje Podluží, Dolňácko, Kopanice, později Hanácké Slovácko; od 1993 obnovuje kulturu moravských Charvátů. | RegioM 2009 |
| mapa Jeřábek | 2000 | mapa | Hanácké Slovácko: Klobouky, Ždánice, V. Pavlovice; Hustopeče na samém západním okraji. Mikulov, Židlochovice a Bučovice mimo. | čtení z mapy |
| mapa M–V 2015 | 2015 | mapa | Šrafa Hanáckého Slovácka sahá na severozápadě k Těšanům a na severu k linii Bučovice–Střílky. Hustopeče a Mikulov jsou v ploše německého osídlení do 1945. U Židlochovic přechodný pruh. | čtení z mapy |
| mapa JMK 2017 | 2017 | mapa | Hanácké Slovácko včetně Hustopečí (na okraji), Klobouk a Ždánic; na severozápadě se šrafa překrývá s Brněnskem až k Židlochovicím a Újezdu u Brna. Mikulov mimo. | čtení z mapy |
| NESČ 2017 | 2017 | nářečí | Dolský typ je přechod mezi východomoravskými a středomoravskými nářečími: pruh od Kroměřížska po bývalou hranici s německými nářečími jižně od Hustopečí a severozápadně od Břeclavi. Středomoravská nářečí sahají „až po Hustopečsko“; Bučovicko má typ slavkovsko-bučovický. | czechency.org |
| Němeček 2018 | 2018 | odborná literatura | Škubal 1995: krajinu od Břeclavi k Drnholci dosídlili hlavně lidé z Podluží, okolí Hustopečí lidé z jižního Kloboucka a Kyjovska; Slovácko proto „protahuje“ přes Valtice a Mikulov. Tarcalová 2016: nově osídlená území až k Pálavě stojí vedle Slovácka. Doležálek 2006: z ORP Břeclav patří ke Slovácku jen Podluží. Z druhé ruky. | kap. 5 |
| MZM 2024 | 2024 | folklorní praxe | Pro výzkum obesláno 46 obcí Hanáckého Slovácka. Zavádka žije mj. v Archlebově, Boleradicích, Bořeticích, Brumovicích, Dražůvkách, Kloboukách, Krumvíři, Lovčicích, Morkůvkách, Šakvicích a Želeticích. Hustopeče a Popice jsou „novoosídlenecké lokality“ s příklonem k Hanáckému Slovácku po roce 2000 (Popice: zavádka od 2012). Bez zavádky mj. Bohumilice, Borkovany, Bošovice, Diváky, Křepice, Násedlovice, Nikolčice, Starovice, Šitbořice, Uhřice, Zaječí, Žarošice, Ždánice. | s. 5–7, 18 |
| KBS 2025 | 2025 | folklorní praxe | V zavádce na zahájení festivalu tančí i páry z Hustopečí a Popic. V regionálním kole verbuňku za Hanácké Slovácko uspěli tanečníci z Přítluk, Hustopečí a Ždánic. | web festivalu |
| KBS 2023 | 2023 | folklorní praxe | Chasa ze Ždánic (od 2009, ze zakládajících členů souboru Ždáničan) je „soubor zpracovávající písně a tance z Hanáckého Slovácka“. Mikulovské soubory Pálava a Palavánek zpracovávají tradice krajů, odkud po roce 1945 přišli dosídlenci (Kyjovsko, Kopanice, Strání, Podluží, Hanácké Slovácko, Dolňácko, Uherskobrodsko), a zvyky moravských Chorvatů. | program 32. ročníku |
| Obec Klentnice (web) | 2026 | krojový typ | Obec po výměně obyvatel nemá vlastní tradiční kroj; dosídlenci, hlavně ze Slovácka, „zvolili kyjovský kroj“ a chasa v něm chodí na hody (od 2009). | https://www.klentnice.cz/organizace-a-spolky/krojova-chasa-klentnice/ ; `literatura/sporne_body/C/web_klentnice_cz_krojova-chasa.txt` |
| Mikroregiony | 2002 | svazky obcí | Hustopečsko (29 obcí): mj. Hustopeče, Kurdějov, Nikolčice, Starovice, Starovičky, Šakvice, Zaječí, Popice, Boleradice, Diváky, Křepice, Šitbořice. Ždánicko (9): Archlebov, Dambořice, Dražůvky, Lovčice, Násedlovice, Uhřice, Žarošice, Ždánice, Želetice. Jsou to správní svazky. | Wikipedie |
| Wikipedie | 2026 | – | Hustopeče leží „v národopisné oblasti Hanáckého Slovácka“, hlásí se od konce 20. stol. Kurdějov 1930 z 95 % německý, Pavlov z 98,7 %, Starovice a Zaječí převážně německé; po 1945 výměna obyvatel. Heslo Hanácké Slovácko (nezdrojovaně): lze sem řadit Hustopeče, Zaječí, Přítluky a od 2008 Popice. | hesla obcí |
| Břeclavský deník | 2008 | folklorní praxe | Mikulov měl první krojové hody až roku 2008, podle podlužáckých zvyklostí. Znám jen z výsledku vyhledávání. | breclavsky.denik.cz |

### Po obcích

| obec | do 1945 | Klvaňa 1899/1911 | Boháč 1922 | Jeřábek 1996 / NÚLK III | mapy | dnešní praxe | dnešní návrh |
|---|---|---|---|---|---|---|---|
| Hustopeče | německé město | – | mimo | mimo / „nově se hlásí“ | okraj (Jeřábek, JMK); mimo (M–V) | zavádka, verbuňk za HS; ženský kroj jihokyjovský | HS |
| Popice | německá | – | – | – / – | – | zavádka od 2012 | HS |
| Kurdějov | německá (95 %) | – | – | – | – | nezjištěno; v seznamu MZM není | HS (automaticky) |
| Starovice | německá | – | – | – | – | MZM: obec HS bez zavádky | HS (automaticky) |
| Zaječí, Přítluky | německé | – | – | – | – | Přítluky: kroj HS, verbuňk za HS; Zaječí: MZM bez zavádky | mimo návrh |
| Nikolčice | česká | – | – | – | – | MZM: obec HS bez zavádky | HS (automaticky) |
| Bohumilice | česká | – | – (VM 1909: nářečí hanácké/horácké) | – | – | MZM: obec HS bez zavádky | HS (automaticky) |
| Starovičky | česká | HS jih | **mimo** | HS jih / HS jih | – | – | HS |
| Bořetice | česká | HS jih | **mimo** | HS jih / HS jih | – | zavádka | HS |
| Šakvice | česká | – | krajní obec | HS jih / HS jih | – | zavádka | HS |
| Boleradice, Diváky | české | – (nářečí hanácké) | mimo (nepřímo) | „příbuzné“ / Kloboucko | – | Boleradice zavádka; Diváky ne | HS |
| Klobouky u Brna | česká | kroj HS sever, nářečí hanácké | mimo (nepřímo) | HS / Kloboucko | HS na všech třech | zavádka | HS |
| Brumovice, Morkůvky, Krumvíř | české | HS sever, nářečí slovácké | krajní obce | HS / Kloboucko | HS | zavádka | HS |
| Želetice, Nenkovice, Stavěšice, Strážovice, Věteřov, Ostrovánky | české | HS sever, nářečí slovácké | krajní obce (část) | HS / Ždánicko | HS | Želetice zavádka | HS |
| Ždánice, Archlebov, Žarošice, Dambořice, Uhřice | české | kroj HS sever, nářečí hanácké | mimo (nepřímo) | „nutno počítat“ / Ždánicko | HS | Archlebov zavádka; verbuňk za HS (Ždánice) | HS |
| Násedlovice | česká | – | – | – / Ždánicko | – | MZM bez zavádky | HS |
| Těšany, Bošovice, Otnice, Lovčičky, Šitbořice, Křepice, Borkovany | české | – (VM 1909: nářečí hanácké/horácké) | mimo | Borkovany „příbuzné“ / jen Borkovany | Těšany na okraji M–V | Bošovice kroj kyjovský; MZM bez zavádky | HS |
| Mikulov, Pavlov | německé | – | – | mimo | mimo na všech třech | hody od 2008 po podlužácku; soubor Pálava | mimo návrh |
| Bučovicko | české | – | – | – | mimo | nářečí středomoravské | mimo návrh |

### Co svědčí pro kterou variantu

**Úzká hranice (jen obce slováckého nářečí)**
- Klvaňa 1899/1911, Vlastivěda moravská 1909 a Boháč 1922 se shodnou: v okrese klobouckém jsou slovácké jen Brumovice, Krumvíř a Morkůvky; od Klobouk po Ždánice se mluví hanácky.
- Boháč výslovně vylučuje Starovičky a Bořetice, které Klvaňa krojem počítá k jižnímu typu.
- Sám Klvaňa nazývá osady severního typu „hanácké, lépe řečeno brněnské“.

**Široká hranice (celé Kloboucko a Ždánicko, dnešní návrh)**
- Jeřábek 1996, NÚLK III, Seifertová 2009 a všechny tři novější mapy.
- Jednotícím znakem je kroj a zvyk, ne nářečí: zavádka žije v Kloboukách, Boleradicích, Archlebově, Dražůvkách i Lovčicích, tedy i v obcích hanáckého nářečí.
- Ždánice se k Hanáckému Slovácku hlásí i praxí souborů: Chasa ze Ždánic zpracovává jeho písně a tance a vystupuje na jeho přehlídce (KBS 2023).
- Severozápadní pás za Klobouky: Těšany, Šitbořice a Křepice jsou u Jelínkové (1984, s. 7) hraničními obcemi oblasti. Bošovice, Otnice a Lovčičky v jejím výčtu nejsou a oporu mají jen v mapě M–V a v seznamu MZM 2024. Jeřábek a NÚLK pás neuvádějí. Je to nejslabší část dnešního návrhu.

**Nejširší (i obce dosídlené po 1945)**
- Hustopeče a Popice dnes patří mezi 19 obcí se zavádkou; NÚLK III i MZM 2024 mluví o příklonu k Hanáckému Slovácku. Přítluky řadí k Hanáckému Slovácku LVA 2021.
- Proti: do roku 1945 německé obce, tradice je přejatá. Hustopeče si kroj vybíraly (1919 kyjovský a vlčnovský), Popice ho dostaly návrhem z muzea (2006).
- Pro Kurdějov a Starovice jsem doklad o dnešním folkloru nenašel; Starovice jsou jen v seznamu MZM.

**Mikulovsko a Pálava**
- Žádná z map je ke Slovácku nepočítá; Jeřábek 1996 i Doležálek 2006 je vylučují.
- Dnešní folklor je přenesený a smíšený (Podluží, Hanácké Slovácko, Charváti). Pokud má být na plakátu, tak jen jako „nově osídlené území“ mimo barvy podregionů.
- Říkají to o sobě i mikulovské soubory (KBS 2023). V Klentnici si dosídlenci zvolili kroj kyjovský: dnešní kroj v dosídlené obci tedy o národopisné příslušnosti nevypovídá.

### Co se nepodařilo získat
- J. Bělič: Dolská nářečí na Moravě (1954) a Český jazykový atlas 5 (svazky izoglos) – přesný průběh nářeční hranice u Hustopečí, Klobouk a Ždánic; knihovna, ČJA online jsem nezkoušel.
- Doklad, že se slovácká nářečí po roce 1945 rozšířila k Pavlovským vrchům (věta v zajímavostech na webu): v Šimečkové 2025 jsem ho nenašel. Nepřímo to říká jen Škubal 1995 přes Němečka (šíření nářečí i kroje při dosídlování).
- Národopisná encyklopedie (2007), hesla hanácké Slovácko, Podluží a Charváti – knihovna.
- R. Jeřábek: Národopisné oblasti a skupiny (Vlastivěda moravská, Lidová kultura na Moravě, 2000) – knihovna.
- M. Ludvíková o „brněnském Kloboucku“ a hranici s Brněnskem – nedohledáno.
- Š. Prokešová: 4. odborný seminář v Hustopečích (RegioM 2014) – staženo, nečteno.
- Weby obcí Kurdějov, Starovice, Nikolčice, Zaječí (hody, kroj) – nehledáno.

---

## Nesrovnalosti v dnešním návrhu a textu webu

1. Ve svazku Region Podluží jsou z pomezních obcí jen Moravský Žižkov, Nový Poddvorov a Starý Poddvorov; text webu to naznačuje i pro Velké Bílovice, Čejkovice a Rakvice.
2. NÚLK neřadí Valtice ani Lednici k jižnímu Podluží; uvádí jen Hlohovec, Poštornou, Charvátskou Novou Ves a Starou Břeclav.
3. Moravský Žižkov má v návrhu region Hanácké Slovácko, ale podoblast „podlužácký“.
4. Podivín má region Podluží, ale podoblast „hanáckoslovácký jižní“.
5. Přítluky, Zaječí, Bulhary, Úvaly a Nejdek v návrhu chybějí, ačkoli Popice, Starovice a Kurdějov (stejný typ dosídlených obcí) v něm jsou.
6. Pro větu o rozšíření slováckých nářečí po roce 1945 k Pavlovským vrchům jsem nenašel přímý pramen.
