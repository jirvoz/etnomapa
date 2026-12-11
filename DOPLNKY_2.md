# Doplňky 2 – dohledané podklady (2026-12-11)

Druhé kolo sběru: věci, které se při prvním sběru přehlédly. Všechno je staženo z veřejných stránek
(vyhledávání a veřejná API).

## 1. Nejcennější nálezy

1. **NÚLK – řada „Mužské taneční projevy“ (slovácký verbuňk), díly I–VI, 2000–2003.** Šest brožur, každá má kapitolu
   *Územní vymezení* s **výčtem obcí** a schematickou mapku. Tím je poprvé pokryto **dělení Dolňácka po obcích**:
   Kyjovsko (severní / jižní), Strážnicko, Veselsko, Uherskoostrožsko, Uherskohradišťsko (48 obcí), Uherskobrodsko (19 obcí),
   plus Podluží (jižní / severní), Hanácké Slovácko (Ždánicko, Kloboucko, jih) a Horňácko.
2. **Mapa R. Jeřábka „Národopisné oblasti Moravy a Slezska“** (kartografie K. Zpěvák) v rozlišení 4724 × 3406 px – mapa
   z *Lidové kultury na Moravě* / *Národopisné encyklopedie*, kterou README vedlo jako „není online“.
3. **A. Boháč 1922 (Moravské Slovensko II, volné dílo): slovní popis vnější hranice** Moravského Slovenska „podle určení
   prof. Niederla a řed. Klvani“ s výčtem všech krajních obcí (od Lanžhota přes Hustopečsko, Chřiby, Napajedla, Luhačovicko
   po Vláru). Svazek II je v Krameriu KFBZ Zlín volně; svazek I (kroje, hranice) jen v DNNT.
4. **F. Bartoš 1886, Dialektologie moravská I (volné dílo)** – nářeční členění s výčty obcí: Záhoří/Zálešáci
   (Uherskobrodsko + Luhačovicko), 18 „uherskoslovenských“ osad (Horňácko, Kopanice, Strání, Březová, Radějov, Halenkovice…),
   Doláci kroje slovenského a „polohanáckého“ (Kyjovsko + Hanácké Slovácko), západní mez slovenského nářečí.
5. **Tematický atlas Jihomoravského kraje (2017), mapa „Národopisné oblasti“ 1 : 900 000** – výřez 4400 × 3230 px.
6. **Staré mapy z MZK (volná díla) ve vysokém rozlišení** – Šembera 1881, Chytil 1907 (národnostní mapa), Lepař 1854.
7. **Volné ornamenty a obrazy**: barevné tabulky výšivek z *Moravského Slovenska II*, Wanklová *Moravské ornamenty* I–II
   a 10 obrázků z Wikimedia Commons.

## 2. Přidané soubory

| cesta | co to je | zdroj | licence | k čemu |
|---|---|---|---|---|
| `seznamy_obci/doplnky_seznamy_obci.csv` | **382 řádků nových seznamů obcí** ve stejném formátu jako `zdrojove_seznamy_obci.csv` (zdroj · kategorie · název · poznámka · KU_explicitne); zdroje `NULK_verbunk_2000-2003`, `NULK_LidoveTance_Slovacko_web`, `Bohac1922_hranice_MS`, `Bartos1886_Dialektologie`. Všechny názvy ověřeny proti KÚ v `matice_KU_x_zdroje.csv` (0 nespárovaných). | přepis z níže uvedených pramenů | vlastní přepis faktů | přímo použitelné v `sparuj_obce.py` (stačí připojit k hlavnímu CSV) |
| `seznamy_obci/doplnky/mkcsv_doplnky.py` | skript, který CSV generuje a validuje (`.venv/bin/python -I seznamy_obci/doplnky/mkcsv_doplnky.py <out.csv> seznamy_obci/matice_KU_x_zdroje.csv`) | – | – | opravy přepisu |
| `seznamy_obci/doplnky/NULK_verbunk_*_uvod_s1-14.txt` | text úvodních stran 6 brožur (kapitoly Územní vymezení) | viz další řádek | © NÚLK | citace, kontrola přepisu |
| `seznamy_obci/doplnky/lidovakultura_*.txt` | texty webu NÚLK k 10 tanečním oblastem Slovácka (Z. Jelínková) + stránka Etnografické regiony | https://www.lidovakultura.cz/lidove-tance/slovacko-2-cast/ aj. | © NÚLK | slovní vymezení Kyjovska, Veselska, UH, UB, Zálesí, Kopanic |
| `literatura/lidovakultura_cz_regiony/*.pdf` (7 PDF, 92 MB) | *Lidové tance z Čech, Moravy a Slezska, řada druhá: Mužské taneční projevy*, díl I Kyjovsko, II Podluží, III Hanácké Slovácko, IV Strážnicko–Veselsko–Uherskoostrožsko, V Uherskohradišťsko a Uherskobrodsko, VI Horňácko; + *Slovácko 3* (popisy tanců) | https://www.lidovakultura.cz/wp-content/uploads/2026/02/kyjovsko.pdf (a obdobně `podluzi`, `hanacke-slovacko`, `straznicko-veselsko-a-uherskoostrozsko`, `uherskohradistsko-a-uherskobrodsko`, `hornacko`); https://www.lidovakultura.cz/wp-content/uploads/2019/07/Slovacko3.pdf | © NÚLK, studijní | hlavní pramen pro dělení Dolňácka |
| `mapy_hranic/nulk_verbunk_2000-2003/*.png` (6) | schematické mapky regionů z těchto brožur, 300 dpi (Kyjovsko sev./již. se sousedy, Podluží, Hanácké Slovácko A/B, Strážnicko–Veselsko–Ostrožsko, UH/UB, Horňácko) | tamtéž | © NÚLK, studijní | tvar a sousedství podregionů |
| `mapy_hranic/nulk_lidovakultura_cz/mapa_regiony_morava.jpg` | **Jeřábek: Národopisné oblasti Moravy a Slezska**, 4724 × 3406 | https://www.lidovakultura.cz/wp-content/uploads/2016/11/mapa_regiony_morava.jpg | © autoři/NÚLK, studijní | druhá odborná mapa vedle Malach–Válka; vyznačuje i „Zálesí (do pol. 19. stol.)“ na Uherskobrodsku a Charváty |
| `mapy_hranic/nulk_lidovakultura_cz/etnografické-oblasti-page-001.jpg`, `Cesko_EtnoOblasti.cz_.jpg`, `mapa_regiony_cechy_2.jpg` | přehledové mapy etnografických oblastí ČR | https://www.lidovakultura.cz/lidova-kultura/lidova-kultura-v-cr/etnograficke-regiony/ | © NÚLK | kontext, sousedé |
| `mapy_hranic/jmk_tematicky_atlas_2017/*.png` + `literatura/Tematicky_atlas_JMK_3_vydani.pdf` | mapa Národopisné oblasti 1 : 900 000 (celá strana 300 dpi, výřez mapy 600 dpi) | https://mapy.jmk.cz/geoportal/JMKStranky/files/documents/tematicky_atlas_jmk_3_vydani.pdf | © JMK / Kartografie Praha | třetí nezávislá mapa; Dolňácko, Hanácké Slovácko, Podluží, Horňácko, Luhačovické Zálesí |
| `literatura/Moravske_Slovensko_II_1922_KFBZ_volne_dilo/` (91 MB; skeny stran + `OCR_text.txt`) | Niederle (ed.): *Moravské Slovensko II* – kap. XI Boháč (statistika, **hranice**), XIII Klvaňa (Moravští Hrvati), VII Folprecht (nářečí), VIII Klvaňa–Kretz (výšivky), seznamy tabulek a obsah | https://www.digitalniknihovna.cz/kfbz/uuid/uuid:ceaef91b-ebe0-4a77-bddb-1a97ce9398e7 , …/uuid:e5c53ef5-4e28-4a03-b0d2-bada300c5213 | volné dílo (Kramerius „public“) | vnější hranice; ornamenty podle obvodů |
| `literatura/stare_tisky_volna_dila/1886_Bartos_Dialektologie_moravska_I_*.pdf` + `_OCR.txt` | F. Bartoš: *Dialektologie moravská I* (nářečí slovenské, dolské, valašské, lašské) | https://archive.org/details/dialektologiemor01bartuoft | volné dílo | nářeční hranice a výčty obcí z r. 1886 |
| `mapy_hranic/historicke_mapy/1881_Sembera_*_HR.jpg` (4 listy), `1907_Chytil_*_HR.jpg` (mapa + 4 listy příloh), `1854_Lepac_*_HR.jpg` (2) | A. V. Šembera: *Mapa země Moravské* 1881, 1 : 288 000 (**Slovácko je na listu 4**); A. Chytil: *Národnostní mapa Moravy* 1907; J. Lepař: *Národopisná mapka Moravy* 1854 (jen česko-německá hranice). Delší strana 9000 px (originály skenů až 23923 px) | Kramerius MZK: uuid:04f156c1-3b5f-469b-83b9-54d331e984ec, uuid:85de9983-2456-41c0-9441-8e9f049f29db, uuid:30a8f15c-dda6-4992-91a5-aa9b226c2703 (https://www.digitalniknihovna.cz/mzk/uuid/…) | volná díla | hranice německých obcí u Podluží a Hanáckého Slovácka; dekorativní podklad |
| `literatura/clanky_regiony/2007_Siwek_Bogdova_*.pdf` | České kulturně-historické regiony ve vědomí svých obyvatel (Sociologický časopis 2007) | https://sreview.soc.cas.cz/pdfs/csr/2007/05/09.pdf | © autoři, volně přístupné | vnímání regionů |
| `literatura/clanky_regiony/2013_Sery_Simacek_*.pdf` | Vnímání hranic obyvatelstvem regionů (Geografie 2013) | https://geografie.cz/media/pdf/geo_2013118040392.pdf | © ČGS | metodika mentálních hranic |
| `literatura/clanky_regiony/2020_Holubec_Mocickova_*.pdf` | Národnostní hranice na mapách 1820–1940 (Historická geografie) | https://www.hiu.cas.cz/user_uploads/…/holubec_mocickova_narodnostni_hranice_web.pdf | © HÚ AV ČR | kontext k národnostním mapám |
| `literatura/clanky_regiony/2009_Seifertova_*.pdf` | Rekonstrukce slavnostního kroje na hanáckém Slovácku (RegioM 2009) | https://www.rmm.cz/regiom/2009/seifertova_kroj.pdf | © RMM | Klvaňovo dělení Hanáckého Slovácka |
| `literatura/slovacko_sbornik_SM/*.pdf` (6) | články sborníku *Slovácko* (Kondrová 2004 – krojové okrsky ve sbírce; Habartová 2006; Floriánová 2007 – Kopanice; Tarcalová 2014; Hrbáčová 2020 – jižní Kyjovsko) | https://eknihy.slovackemuzeum.cz/slovacko/slovacko-2004-01.pdf aj. (viz `ZDROJ.txt`) | © Slovácké muzeum | krojové okrsky, jižní Kyjovsko |
| `literatura/SlovackeMuzeum_Lidove_stavby_zname_nezname_Uherskohradistsko.pdf` | Lidové stavby známé neznámé – Uherskohradišťsko (88 s.) | https://www.slovackemuzeum.cz/cardfiles/card-slovackemuzeum/card-4265/files/lidove-stavby-zname-nezname-uherskohradistsko.pdf | © Slovácké muzeum | regionální charakteristiky, ilustrace |
| `literatura/2021_Gabrhelova_BP_UK_*.pdf` | BP UK: Tradiční aspekty života na Moravských Kopanicích | https://dspace.cuni.cz/bitstream/20.500.11956/172939/1/130328021.pdf | © autorka | vymezení Kopanic (4 obce, dříve i Lopeník) |
| `literatura/verbunk_UNESCO/ZLK_krajsky_seznam_Slovacky_verbunk_popis_statku.pdf` | popis statku pro krajský seznam (6 typů verbuňku, regionální kola UH/UB) | https://zlinskykraj.cz/file/641c23b454915632a60d88dc | veřejný dokument | doplněk k nominaci |
| `ornamenty_a_fotky/Moravske_Slovensko_II_1922_barevne_tabulky_PD/` (6 JPG) | barevné tabulky: vyšívání na zástěrce od Kyjova, vyšívaná úvodnice od Uh. Hradiště, čepec s dýnkem, keramika, Uprka – jízda králů ve Vlčnově, družičky z Hroznové Lhoty | Kramerius KFBZ (viz výše) | volné dílo | předlohy ornamentů; jen 1500 px – pro tisk stáhnout znovu ve vyšším rozlišení |
| `ornamenty_a_fotky/vzorniky_PD/*.pdf` | M. Wanklová: *Moravské ornamenty* I (1888), II (1890, výšivky) | https://archive.org/details/moravske_ornamenty-I , …-II | volné dílo | vektorizovatelné vzory (pozor: převážně hanácké) |
| `ornamenty_a_fotky/commons_kroje_a_slavnosti/` + `ZDROJE.txt` | **jen 10 souborů**: 8 detailů krojů ze Slováckých slavností vína 2011 (Atillak; region v popisu neuveden) a 2 obrazy J. Uprky (Poslední velká pouť u sv. Antonínka 4124 px; Úvodnice z Velké). Seznam dalších kandidátů a kategorií podle obcí je v `ZDROJE.txt` | https://commons.wikimedia.org/wiki/Category:Traditional_clothing_of_Moravské_Slovácko | Uprka = volné dílo; Atillak = CC BY-SA 3.0 | ilustrace; **CC BY-SA znamená sdílet plakát pod stejnou licencí** |

## 3. Co nového víme o hranicích

**Dělení Dolňácka (NÚLK, verbuňk I, IV, V; vymezení autorů J. M. Krista a K. Pavlištíka s odkazy na Klvaňu a Jelínkovou):**
- **Kyjovsko – jižní:** Dubňany, Milotice, Svatobořice-Mistřín, Ratíškovice, Vacenovice.
  **Severní:** Bukovany, Čeložnice, Hýsly, Ježov, Kelčany, Kostelec, Labuty, Moravany, Skalka, Skoronice, Sobůlky, Vlkoš,
  Vřesovice, Žádovice, Kyjov (s Bohuslavicemi, Boršovem, Nětčicemi). Sousedé podle mapky: A jižní Haná, B Bzenecko–Moravskopísecko,
  C Veselsko–Ostrožsko, D Strážnicko, E Mutěnsko-Hovoransko, F Hanácké Slovácko sever. „Širší Kyjovsko“ zahrnuje i Bzenecko,
  Moravskopísecko, Hodonínsko a Ždánsko, ale ty národopisně patří jinam. Web NÚLK přidává Šardice (jihozápad).
- **Strážnicko:** Strážnice, Petrov (se Zvolenovem), Sudoměřice, Radějov; Rohatec „má nejblíže ke Strážnicku“.
- **Veselsko:** Veselí n. M. (s Milokoští a Zarazicemi), Hroznová Lhota, Kozojídky, Žeraviny, Tasov, Vnorovy (s Lidéřovicemi),
  Tvarožná Lhota, Kněždub, Moravský Písek (zčásti); Jelínková spojuje Veselsko s Moravskopíseckem a Bzeneckem (Těmice, Bzenec).
- **Uherskoostrožsko:** Uherský Ostroh (s Kvačicemi), Ostrožská Nová Ves (s Chylicemi), Ostrožská Lhota, Blatnice, Blatnička, Hluk.
  Krojem samostatné, verbuňkem tíhne k Veselsku/Strážnicku (kromě Hluku → UH); Jelínková je tancem řadí k Uherskohradišťsku.
  → Na plakátu je to rozhodnutí: buď samostatná ploška „Veselsko a Ostrožsko“, nebo rozdělit mezi Strážnicko a UH (Plocek má jen Strážnicko a UH).
- **Uherskohradišťsko:** 48 obcí od Napajedel a Halenkovic po Osvětimany, Hluk a Nedachlebice, včetně krojů buchlovského a
  osvětimansko-domanínského. **Uherskobrodsko:** 19 obcí (Bánov, Boršice u Bl., Bystřice p. L., Dolní a Horní Němčí, Drslavice,
  Hradčovice, Korytná, Nivnice, Pašovice, Prakšice, Rudice, Slavkov, Suchá Loz, Šumice, Uh. Brod, Újezdec, Veletiny, Vlčnov).
  **Strání a Březová do Uherskobrodska výslovně nepatří** („ve shodě s převládajícím současným pojetím“).

**Ostatní podregiony:**
- **Podluží (díl II):** jižní – Hlohovec, Hrušky, Charvátská Nová Ves, Ladná, Lanžhot, Kostice, Mor. Nová Ves, Poštorná,
  Stará Břeclav, Tvrdonice, Týnec; severní – Dolní Bojanovice, Josefov, Lužice, Mikulčice (s Těšicemi), Prušánky, Starý Poddvorov.
  Podlužácký kroj nově i v Mutěnicích, Novém Poddvorově a Podivíně (přechod).
- **Hanácké Slovácko (díl III, podle Jeřábka):** Ždánicko 16 obcí, Kloboucko 9 obcí, jih 12 obcí (Kobylí, Vrbice, Bořetice, Němčičky,
  Velké Pavlovice, **Velké Bílovice, Moravský Žižkov, Čejkovice, Nový Poddvorov**, Šakvice, Starovičky, Rakvice). Podivín dříve
  sem, dnes kroj Podluží; Hustopeče se hlásí nově. → sporné obce z README tím mají odborné zařazení k Hanáckému Slovácku.
- **Horňácko:** potvrzeno 9 obcí (Vápenky jsou součást Nové Lhoty).
- **Kopanice:** jádro Starý Hrozenkov, Žítková, Vápenice, Vyškovec; Lopeník se tancem i krojem blíží Březové.
- **Luhačovské Zálesí (Jelínková):** od vlárské trati (Újezdec u Luhačovic – Bojkovice) na sever po trať Otrokovice–Vizovice,
  na východě ke Slavičínu, na západě k Uh. Brodu.
- **Vnější hranice (Boháč 1922):** krajní obce Ladná, Podivín, Rakvice – Šakvice, Velké Pavlovice, Vrbice, Němčičky, Kobylí –
  Morkůvky, Brumovice, Krumvíř – Karlín, Nenkovice, Želetice, Ostrovánky – Bukovany, Bohuslavice, Jestřabice, Koryčany, Blišice,
  Lískovec, Stupava – Staré Hutě, Salaš, Jankovice – Košíky, Halenkovice, Žlutava, Napajedla, Komárov, Šarovy – Doubravy, Březůvky,
  Pradlisko, Řetechov, Podhradí, Pozlovice, Petrůvka – Nevšová, Lipová, Haluzice, Vlachova Lhota, Slopné – Křekov, Vlachovice,
  Vrbětice, Bohuslavice n. Vl., Divnice, Rokytnice, Šanov. Starovičky a Bořetice v r. 1922 *mimo*. To je **užší západní hranice**
  než u Jeřábka (ten Ždánicko a Kloboucko zahrnuje).

**Opravy a ztotožnění historických názvů z README:**
- **Zvolenov je část Petrova** (Strážnicko), ne Vnorov. Znorovy = Vnorovy platí; k Vnorovům patří Lidéřovice.
- **Derfla = Sady** (dnes část Uh. Hradiště; KÚ Sady). **Spytinov = Spytihněv.** **Těšice = část Mikulčic.**
- **Roketnice = Rokytnice** (KÚ Rokytnice u Slavičína). **Olšovec** = osada u Březové (Bartoš: „Březová s blízkým Olšovcem“).
- **Mladotice** – pravděpodobně dnešní část Slavičína (můj odhad, ověřit). Březovice, Cerony a Keprník zůstávají neurčené.

## 4. Použité zdroje (URL)

- https://www.lidovakultura.cz/lidova-kultura/lidova-kultura-v-cr/etnograficke-regiony/
- https://www.lidovakultura.cz/lidove-tance/slovacko-2-cast/kyjovsko/ (a sousední stránky sekce Lidové tance)
- https://www.lidovakultura.cz/wp-content/uploads/2026/02/kyjovsko.pdf (a 5 dalších dílů)
- https://mapy.jmk.cz/geoportal/JMKStranky/files/documents/tematicky_atlas_jmk_3_vydani.pdf
- https://www.digitalniknihovna.cz/kfbz/uuid/uuid:ceaef91b-ebe0-4a77-bddb-1a97ce9398e7 (Moravské Slovensko II/2)
- https://archive.org/details/dialektologiemor01bartuoft
- https://archive.org/details/moravske_ornamenty-I
- https://eknihy.slovackemuzeum.cz/slovacko/slovacko-2020-01.pdf
- https://sreview.soc.cas.cz/pdfs/csr/2007/05/09.pdf
- https://geografie.cz/media/pdf/geo_2013118040392.pdf
- https://dspace.cuni.cz/bitstream/20.500.11956/172939/1/130328021.pdf
- https://commons.wikimedia.org/wiki/Category:Traditional_clothing_of_Moravské_Slovácko
