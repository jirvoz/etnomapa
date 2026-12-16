# Hřebečsko po obou stranách zemské hranice

> Srovnání v textu i tabulkách zachycuje mapu **před úpravou 16. 12. 2026** (revize `35d28ca`).
> Změny shrnuje [popis mapy](README.md#3-rozhodnutí), aktuální zařazení uvádí
> [tabulka katastrů](seznamy_obci/navrh_prirazeni_KU.csv).

Rešerše 16. 12. 2026 pro mapy Česka a Moravy a Slezska. Porovnání s `navrh_prirazeni_KU.csv`
v obou mapách k tomuto datu. Kód označuje dnešní katastr, ve kterém hledáme stejnojmenné sídlo.
Prameny popisují historický německý jazykový ostrov. Z příslušnosti sídla nelze odvodit přesný
průběh národopisné hranice ani dnešní identitu obyvatel.

Český [Místopis](https://www.hrebecsko.eu/p/mistopis.html) v rozcestníku vypisuje samostatné obce.
Pro srovnání slouží až jednotlivá hesla včetně osad. Německý *Der Schönhengstgau* umožňuje
kontrolu podle starších názvů a správních vazeb. Oba soupisy mohou vycházet ze stejných předloh.
Výběr zachycuje rozdíly oproti mapě. Vynechání sídla zde neznamená, že leželo mimo Hřebečsko.

R. Jeřábek v hesle [Hřebečsko, s. 288–289](https://www.eu.avcr.cz/export/sites/eu/.content/files/Narodopisna_encyklopedie/H.pdf#page=59)
výslovně zahrnuje i české území u Lanškrouna a východně od Poličky. Při popisu Bayerovy mapy z první
poloviny 19. století zmiňuje průběh hranice u Líšnice a Mohelnice. Pro jednotlivé vsi jsou podrobnější
místopisné soupisy níže. [Německý soupis](https://schoenhengstgau.eu/orte/) vysvětluje, že jeho členění
podle okresů z roku 1939 slouží k orientaci a že zařazení okrajových obcí může být sporné.

V tabulkách je 49 původně nezařazených českých katastrů (15 + 16 + 4 + 4 + 10), pět v Českém Horácku
a pět v Horní Hané. Dalších šest na Drahansku má vlastní oddíl o brodeckém jazykovém ostrově.
U osad jsme zkontrolovali vazbu na katastr podle základních sídelních jednotek RÚIAN
(`gis/cuzk_ruian_cr_shp/rozbaleno/1/ZSJ_P.shp`, sloupec `KATUZE_KOD`).

## Lanškrounsko

[Hesla Lanškrounska](https://hrebecsko.blogspot.com/p/lanskrounsko.html) zahrnují 19 sídel
s vlastními hesly. Krasíkov, Lubník, Strážná a Tatenice už na mapě k Hřebečsku patří.
Zbývajících 15 leží v Čechách a nemá barvu. Zvlášť důležité jsou Jakubovice (Jokelsdorf)
a Mezilesí (Laudon). Obě sídla uvádí i [soupis Landskron](https://schoenhengstgau.eu/orte/lkr/).
Záznamy se nevztahují automaticky na zbytek Dolní Čermné ani Cotkytle.
Květná u Lukové (689017) je zmíněna uvnitř hesla Luková, proto ji mezi samostatná hesla nepočítáme.

| Kód KÚ | Katastr | Dnešní obec | Před úpravou |
|---|---|---|---|
| 600113 | Albrechtice u Lanškrouna | Albrechtice | nezařazeno |
| 600377 | Anenská Studánka | Anenská Studánka | nezařazeno |
| 624683 | Damníkov | Damníkov | nezařazeno |
| 679020 | Dolní Třešňovec | Lanškroun | nezařazeno |
| 600385 | Helvíkov | Anenská Studánka | nezařazeno |
| 644480 | Horní Třešňovec | Horní Třešňovec | nezařazeno |
| 656577 | Jakubovice | Dolní Čermná | nezařazeno |
| 678929 | Lanškroun | Lanškroun | nezařazeno |
| 689025 | Luková | Luková | nezařazeno |
| 638404 | Mezilesí u Lanškrouna | Cotkytle | nezařazeno |
| 715999 | Ostrov u Lanškrouna | Ostrov | nezařazeno |
| 743500 | Rudoltice u Lanškrouna | Rudoltice | nezařazeno |
| 746223 | Sázava u Lanškrouna | Sázava | nezařazeno |
| 624691 | Trpík | Trpík | nezařazeno |
| 796913 | Žichlínek | Žichlínek | nezařazeno |

## Svitavsko

[Hesla Svitavska](https://hrebecsko.blogspot.com/p/svitavsko.html) popisují pod společnými názvy
Dlouhá a Kamenná Horka i české části obou sídel. U Dlouhé je rozdíl patrný přímo v mapě.
Moravská Dlouhá (614742) je v Hřebečsku, Česká Dlouhá zůstává bez barvy. U Radiměře se obě
historické části naopak potkávají v jediném dnešním KÚ. Heslo Půlpecen se týká jen části
Chrastavce, pro celý katastr 653888 by bylo potřeba další doložení.

[Abecední místopis, heslo Zářečí](https://www.hrebecsko.eu/p/odkazy.html?m=1) uvádí Hinterwasser
jako někdejší osadu Brněnce. Stejnou vazbu dokládá [J. Najbert, s. 54](https://dspace.cuni.cz/handle/20.500.11956/31957).
Dnešní ZSJ Zářečí (14761) leží ve vlastním katastru mezi Brněncem, Bělou nad Svitavou,
Českou Dlouhou a Březovou nad Svitavou.

| Kód KÚ | Katastr | Dnešní obec | Před úpravou |
|---|---|---|---|
| 600857 | Banín | Banín | nezařazeno |
| 601683 | Bělá nad Svitavou | Bělá nad Svitavou | nezařazeno |
| 609927 | Brněnec | Brněnec | nezařazeno |
| 614734 | Česká Dlouhá | Březová nad Svitavou | nezařazeno |
| 626031 | Dětřichov u Svitav | Dětřichov | nezařazeno |
| 662798 | Česká Kamenná Horka | Kamenná Horka | nezařazeno |
| 663247 | Karle | Karle | nezařazeno |
| 667595 | Koclířov | Koclířov | nezařazeno |
| 694169 | Kukle | Kukle | nezařazeno |
| 679259 | Lavičné | Lavičné | nezařazeno |
| 694177 | Mikuleč | Mikuleč | nezařazeno |
| 711454 | Opatov v Čechách | Opatov | nezařazeno |
| 711501 | Opatovec | Opatovec | nezařazeno |
| 663255 | Ostrý Kámen | Karle | nezařazeno |
| 737852 | Radiměř | Radiměř | nezařazeno |
| 614769 | Zářečí nad Svitavou | Březová nad Svitavou | nezařazeno |

## Českotřebovsko

[Místopis Českotřebovska](https://hrebecsko.blogspot.com/p/ceskotrebovsko.html) uvádí i Skuhrov,
dnešní část České Třebové. V [soupisu Landskron](https://schoenhengstgau.eu/orte/lkr/) je to Rathsdorf,
Třebovice jsou Triebitz a [Rybník](https://schoenhengstgau.eu/orte/lkr/riebnig/) má podobu Riebnig.
Semanín je v [soupisu Zwittau](https://schoenhengstgau.eu/orte/zwi/) jako Schirmdorf.

| Kód KÚ | Katastr | Dnešní obec | Před úpravou |
|---|---|---|---|
| 743984 | Rybník u České Třebové | Rybník | nezařazeno |
| 747157 | Semanín | Semanín | nezařazeno |
| 749044 | Skuhrov u České Třebové | Česká Třebová | nezařazeno |
| 770469 | Třebovice | Třebovice | nezařazeno |

## Litomyšlsko

[Sedm hesel Litomyšlska](https://hrebecsko.blogspot.com/p/litomyslsko.html) odpovídá čtyřem katastrům.
Brlenka leží v KÚ Čistá u Litomyšle, Gajer i Mendryka v KÚ Janov u Litomyšle. Také
[soupis Zwittau](https://schoenhengstgau.eu/orte/zwi/) uvádí Gayer a Mändrik u Jansdorfu.
Další tři vsi jsou v něm pod jmény Lauterbach, Hopfendorf a Strokele.

| Kód KÚ | Katastr | Dnešní obec | Před úpravou |
|---|---|---|---|
| 624004 | Čistá u Litomyšle | Čistá | nezařazeno |
| 651877 | Chmelík | Chmelík | nezařazeno |
| 656950 | Janov u Litomyšle | Janov | nezařazeno |
| 756041 | Strakov | Strakov | nezařazeno |

## Ústeckoorlicko

[Hesla Ústeckoorlicka](https://hrebecsko.blogspot.com/p/usteckoorlicko.html) zahrnují šest částí
Ústí nad Orlicí. Samotné KÚ Ústí nad Orlicí (775274) mezi nimi není. Z dnešní Dolní Dobrouče je
uvedena jen Horní Dobrouč. U Libchav jsou v jednom hesle tři vsi, které [soupis Landskron](https://schoenhengstgau.eu/orte/lkr/)
rozlišuje jako Nieder, Mittel a Ober Lichwe. České Libchavy (622630) jsou samostatná obec.

| Kód KÚ | Katastr | Dnešní obec | Před úpravou |
|---|---|---|---|
| 620611 | Černovír u Ústí nad Orlicí | Ústí nad Orlicí | nezařazeno |
| 666815 | Dolní Houžovec | Ústí nad Orlicí | nezařazeno |
| 666823 | Horní Houžovec | Ústí nad Orlicí | nezařazeno |
| 775339 | Hylváty | Ústí nad Orlicí | nezařazeno |
| 666831 | Knapovec | Ústí nad Orlicí | nezařazeno |
| 775355 | Oldřichovice u Ústí nad Orlicí | Ústí nad Orlicí | nezařazeno |
| 642771 | Horní Dobrouč | Dolní Dobrouč | nezařazeno |
| 629553 | Dolní Libchavy | Libchavy | nezařazeno |
| 643335 | Prostřední Libchavy | Libchavy | nezařazeno |
| 643327 | Horní Libchavy | Libchavy | nezařazeno |

## Poličsko

Pět katastrů má v mapě společné pravidlo pro celý obvod Polička. [Místopis Poličska](https://www.hrebecsko.eu/p/policsko.html)
a [soupis Zwittau](https://schoenhengstgau.eu/orte/zwi/) spojují s Hřebečskem Jedlovou (Schönbrunn),
Květnou (Blumenau), Modřec (Riegersdorf), Pomezí (dříve Limberk, Laubendorf) a Stašov (Dittersbach).
U Baldy (Goldbrunn) se liší údaje o příslušnosti. Německý soupis ji vede u Jedlové, český
místopis uvádí dnešní vazbu ke Stašovu. Samostatný katastr Balda v mapě není.

J. Najbert v práci [Češi a Němci na Poličsku ve 20. století](https://dspace.cuni.cz/handle/20.500.11956/31957)
(2011, s. 19–20, místní kopie v `literatura/policsko_najbert_2011/`) řadí k jihozápadní části
Hřebečska deset vsí tehdejšího okresu Polička. Čtyři jsou v tabulce níže, zbývajících šest dnes
spadá pod Svitavy. Jsou to Banín, Brněnec, Česká Dlouhá, Česká Radiměř, Německá Bělá (Bělá nad Svitavou)
a Nová Bělá (Lavičné). Ke Květné vede jazykovou hranici dál na tehdejší Litomyšlsko.
Vazbu Modřece na Hřebečsko popisuje i F. Borovský ml. v [Jitřence 5/2025, s. 10](https://www.policka.org/jitrenka/Jitrenka-2025-5.pdf#page=10),
kde čerpá z Najberta a místní kroniky.

Najbert (s. 20–22) zachycuje i rozdíly uvnitř této oblasti.

- Brněnec měl podle autora už v roce 1900 českou většinu. V Půlpecnu (ZSJ 053899, KÚ Chrastavec)
  uvádí k roku 1930 celkem 81 Čechů a 59 Němců. Místopisné zařazení tedy nemusí odpovídat
  většinovému jazyku nebo národnosti při konkrétním sčítání.
- Rohozná u Poličky (740471) měla německé osídlení v horní části vsi. Hamry nad Křetínkou
  (637092, dnes obec Bystré) se až do roku 1919 dělily mezi Rohoznou a Jedlovou. Příslušnost
  části domů k Jedlové tak nevypovídá o celých Hamrech.

[Lidové tance, III, oddíl E.III](https://www.lidovakultura.cz/lidove-tance/vychodni-cechy/vysocina-policsko/)
dokládají repertoár Poličska zejména v Nedvězí a Pusté Rybné. Žádné z pěti sídel není v názvech
tanců tohoto oddílu uvedeno. Zařazení pod širší Poličsko a historická jazyková příslušnost se mohou překrývat.

| Kód KÚ | Katastr | Dnešní obec | Před úpravou |
|---|---|---|---|
| 658081 | Jedlová u Poličky | Jedlová | České Horácko |
| 678279 | Květná | Květná | České Horácko |
| 697907 | Modřec | Polička | České Horácko |
| 725552 | Pomezí | Pomezí | České Horácko |
| 755320 | Stašov | Stašov | České Horácko |

## Mohelnicko

Na obou mapách leží těchto pět katastrů v Horní Hané. [Místopis Mohelnicka](https://www.hrebecsko.eu/p/mohelnicko.html)
je uvádí v heslech Líšnice, Vyšehorky, Svinov se Zavadilkou a Vacetín.
[Soupis Hohenstadt](https://schoenhengstgau.eu/orte/hoh/) uvádí Lexen, Allerheiligen a Schweine,
pod posledním také Dwazetin a Vierhöfen. Shoda se týká právě tří částí dnešní obce Pavlov.
Pro samotnou ves Pavlov z těchto záznamů stejný závěr neplyne.

| Kód KÚ | Katastr | Dnešní obec | Před úpravou |
|---|---|---|---|
| 685119 | Líšnice u Mohelnice | Líšnice | Horní Haná |
| 685127 | Vyšehorky | Líšnice | Horní Haná |
| 718475 | Svinov u Pavlova | Pavlov | Horní Haná |
| 780651 | Vacetín | Pavlov | Horní Haná |
| 718483 | Zavadilka | Pavlov | Horní Haná |

## Konicko

[Místopis Konicka](https://hrebecsko.blogspot.com/p/konicko.html) těchto šest vsí popisuje jako
brodecký jazykový ostrov. [Úvod místopisu](https://www.hrebecsko.eu/p/mistopis.html) upozorňuje,
že jej k Hřebečsku počítá jen část literatury. L. Novotný v článku
[Na okraji, s. 38](https://www.archives.cz/web/resources/soka_prostejov/PRO-4-%286-2024%29-elektronicka%CC%81-verze.pdf#page=38)
rozlišuje ostrov mezi Hanou a Hřebečskem a uvádí stejných šest vsí. U Labutic popisuje dřívější
přechod k češtině, proto se v užším výčtu objevuje jen pět vsí. V obou mapách se všech šest
řídí společným pravidlem pro obvod Konice.

| Kód KÚ | Katastr | Dnešní obec | Před úpravou |
|---|---|---|---|
| 612707 | Brodek u Konice | Brodek u Konice | Drahansko |
| 612715 | Dešná | Brodek u Konice | Drahansko |
| 612723 | Lhota u Konice | Brodek u Konice | Drahansko |
| 759112 | Labutice | Suchdol | Drahansko |
| 743615 | Runářov | Konice | Drahansko |
| 748927 | Skřípov | Skřípov | Drahansko |
