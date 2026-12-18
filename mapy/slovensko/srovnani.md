# Kde se potkávají tradiční a dnešní regiony Slovenska

Stav k 17. 12. 2026. Všech 3 559 KÚ z místního souboru `navrh_prirazeni_KU.csv` tvoří
57 kombinací regionů. Každý katastr se počítá právě jednou. V 19 kombinacích s méně než
deseti KÚ je dohromady 64 katastrů. Jejich [podrobné rozbory](pomezi.md) zahrnují
i případy, kdy se v roce 2025 změnil jen rozsah nebo název celku. Počet KÚ není míra nejistoty.

- **A** je rekonstrukce tradičního členění. Sloupec SAV odkazuje na začátek příslušné kapitoly
  [Kulinárna kultúra regiónov Slovenska](https://www.sav.sk/uploads/monography/40/119/fulltext/10121347Kulin%C3%A1rna%20kult%C3%BAra%20regi%C3%B3nov%20Slovenska.pdf)
  (2012). Kniha nemá seznam obcí.
- **B** vychází ze soupisu obcí [Kultúrne regióny Slovenska](https://www.scitanie.sk/analyzy/kulturne-regiony-slovenska)
  (Štatistický úrad SR a ÚESA SAV, 2025, tabulka T 1). „nezařazeno“ označuje vojenský obvod mimo soupis.
- **Majo** odkazuje na tištěnou stranu [Historicko-demografického lexikonu](https://slovak.statistics.sk/wps/wcm/connect/dfc58c55-73de-4f75-b408-6d5cae8fba71/Historicko-demograficky_lexikon_obci_sr_1880_1910.pdf?MOD=AJPERES)
  se sčítáním 1910 podle žup. U každé dvojice je ověřena konkrétní lokalita. Její správní
  příslušnost nelze zobecnit na celý řádek. U Driečné je na s. 858 Malá Driečna, na s. 859
  Veľká Driečna. Valaškovce v lexikonu jsou zaniklá ves.

| A | SAV s. | B | počet KÚ | příklad (kód dnešního KÚ) | Majo s. |
|---|---:|---|---:|---|---:|
| Abov | 11 | Abov | 104 | Jasov (822434) | 758 |
| Abov | 11 | Košice | 28 | Košická Nová Ves (827347) | 760 |
| Dolný Zemplín | 30 | Dolný Zemplín | 224 | Michalovce (836915) | 860 |
| Gemer | 46 | Abov | 3 | Hrhov (819255) | 761 |
| Gemer | 46 | Gemer | 200 | Revúca (852104) | 778 |
| Gemer | 46 | Malohont | 45 | Rimavská Sobota (852422) | 778 |
| Gemer | 46 | Novohrad | 6 | Belina (802450) | 773 |
| Gemer | 46 | Spiš | 2 | Úhorná (866342) | 777 |
| Hont | 64 | Hont | 149 | Šahy (860158) | 781 |
| Hont | 64 | Novohrad | 1 | Záhorce (871770) | 780 |
| Hont | 64 | Podunajsko | 9 | Salka (854352) | 783 |
| Horehronie | 88 | Horehronie | 31 | Polomka (848051) | 771 |
| Horný Zemplín | 105 | Horný Zemplín | 220 | Humenné (820121) | 857 |
| Horný Zemplín | 105 | nezařazeno | 3 | původní obec Valaškovce | 863 |
| Horný Zemplín | 105 | Šariš | 2 | Driečna (869775) | 858 |
| Liptov | 127 | Liptov | 106 | Štrba (861375) | 787 |
| Malokarpatsko | 149 | Bratislava | 20 | Rača (805866) | 767 |
| Malokarpatsko | 149 | Malokarpatsko | 24 | Pezinok (846163) | 770 |
| Myjavsko | 175 | Kopanice | 26 | Myjava (838926) | 793 |
| Nitriansko | 192 | Dolná Nitra | 73 | Nitra (839914) | 803 |
| Nitriansko | 192 | Dolné Považie | 25 | Hlohovec (816248) | 792 |
| Nitriansko | 192 | Horná Nitra | 63 | Prievidza (850063) | 799 |
| Nitriansko | 192 | Podunajsko | 48 | Štúrovo (861553) | 811 |
| Nitriansko | 192 | Stredné Ponitrie | 125 | Topoľčany (863548) | 794 |
| Nitriansko | 192 | Tekov | 1 | Kostoľany pod Tribečom (826596) | 795 |
| Novohrad | 214 | Novohrad | 133 | Lučenec (833673) | 807 |
| Novohrad | 214 | Podpoľanie | 2 | Podkriváň (847500) | 805 |
| Orava | 236 | Liptov | 1 | Valaská Dubová (867233) | 808 |
| Orava | 236 | Orava | 88 | Tvrdošín (866181) | 810 |
| Spiš | 251 | Liptov | 2 | Nižná Šuňava (840963) | 817 |
| Spiš | 251 | Spiš | 180 | Poprad (848174) | 819 |
| Spiš | 251 | Zamagurie | 2 | Ždiar (874132) | 815 |
| Tekov | 293 | Dolná Nitra | 18 | Vráble (870218) | 837 |
| Tekov | 293 | Hont | 2 | Teplá (847330) | 833 |
| Tekov | 293 | Horná Nitra | 9 | Oslany (844489) | 835 |
| Tekov | 293 | Stredné Pohronie | 63 | Kremnica (828882) | 837 |
| Tekov | 293 | Stredné Ponitrie | 7 | Brodzany (806978) | 835 |
| Tekov | 293 | Tekov | 124 | Levice (831646) | 837 |
| Trenčiansko | 316 | Horné Považie | 98 | Veľká Bytča (807745) | 842 |
| Trenčiansko | 316 | Stredné Ponitrie | 60 | Bánovce nad Bebravou (800805) | 838 |
| Trenčiansko | 316 | Stredné Považie | 120 | Trenčín (864528) | 848 |
| Trnavsko | 341 | Dolné Považie | 112 | Trnava (864790) | 770 |
| Trnavsko | 341 | Malokarpatsko | 36 | Smolenice (856771) | 766 |
| Trnavsko | 341 | Stredné Považie | 28 | Piešťany (846309) | 798 |
| Trnavsko | 341 | Žitný ostrov | 152 | Dunajská Streda (813664) | 762 |
| Turiec | 361 | Turiec | 83 | Martin (836168) | 851 |
| Zamagurie | 403 | Zamagurie | 20 | Matiašovce (836401) | 816 |
| Zvolensko | 422 | Hont | 5 | Babiná (800333) | 868 |
| Zvolensko | 422 | Podpoľanie | 27 | Detva (810363) | 868 |
| Zvolensko | 422 | Stredné Pohronie | 68 | Zvolen (873705) | 869 |
| Záhorie | 382 | Bratislava | 1 | Marianka (836079) | 767 |
| Záhorie | 382 | Záhorie | 103 | Skalica (855618) | 803 |
| Šariš | 274 | Abov | 5 | Trebejov (864137) | 830 |
| Šariš | 274 | Košice | 1 | Kavečany (823678) | 830 |
| Šariš | 274 | Šariš | 373 | Prešov (849502) | 830 |
| Žilinsko a Kysuce | 443 | Horné Považie | 52 | Žilina (874604) | 848 |
| Žilinsko a Kysuce | 443 | Kysuce | 46 | Kysucké Nové Mesto (830283) | 841 |
