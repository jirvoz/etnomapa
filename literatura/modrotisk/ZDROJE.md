# Fotografie modrotiskových součástí kroje (podklad pro vzory konceptu I)

Fotografie sbírkových předmětů Národního ústavu lidové kultury (NÚLK) z portálu eSbírky, licence CC BY-NC 4.0
(https://creativecommons.org/licenses/by-nc/4.0/). Staženo 13. 12. 2026 skriptem `skripty/modrotisk.py`, který
chybějící soubory stáhne znovu. Fotografie samotné se nezveřejňují; ven jde jen vektorová kresba vzoru
v `skripty/modrotisk_vzory.json` s uvedením původu.

Předměty byly vyhledány v eSbírkách (dotazy „modrotisk“, „modrotisku“, „modrotisková“, „sukně“, „zástěra“ a názvy
obcí a podregionů) a vybrány podle toho, že jsou ze Slovácka, mají v popisu modrotisk a fotografii s rovnou částí látky.
Z Podluží, Hanáckého Slovácka, Moravských Kopanic a Luhačovského Zálesí se modrotiskový kus s otevřenou licencí
nenašel; tyto podregiony jsou v mapě jednobarevné (důvody u slovníku `BEZ_VZORU` ve `skripty/modrotisk.py`).

| soubor | předmět | obec (NÚLK) | inv. č. | stránka předmětu |
|---|---|---|---|---|
| `NULK_38046_da554af0.jpg` | sukně | Radějov | 38046 | https://www.esbirky.cz/predmet/sukne-vrchni-sesita-63655241 |
| `NULK_5439_90388fe5.jpg` | sukně | Syrovín | 5439 | https://www.esbirky.cz/predmet/sukne-vrchni-nesesita-63728833 |
| `NULK_6157_9ea7e53e.jpg` | sukně | Buchlovice | 6157 | https://www.esbirky.cz/predmet/sukne-vrchni-nesesita-63728941 |
| `NULK_5297_a4154657.jpg` | sukně | Strání | 5297 | https://www.esbirky.cz/predmet/sukne-vrchni-nesesita-63728689 |
| `NULK_4906_4aa7d835.jpg` | zástěra | Louka | 4906 | https://www.esbirky.cz/predmet/zastera-zenska-63575468 |

Adresy samotných fotografií jsou ve slovníku `VZORY` ve `skripty/modrotisk.py` (pole `foto`).

## Podregiony bez vzoru: co je doloženo (stav 13. 12. 2026)

Kromě eSbírek byly prohledány Digitální badatelna oděvních sbírek NÚLK (https://badatelna.nulk.cz), weby souborů,
obcí, muzeí a modrotiskových dílen, Wikimedia Commons, Flickr (licence CC), Europeana a regionální sborníky.
Kus s fotografií pod otevřenou licencí se pro žádný ze čtyř podregionů nenašel.

### Moravské Kopanice: modrotisk doložen, fotografie s otevřenou licencí chybí

Typickou součástí ženského kroje byla „prešporská záscera“, přední zástěra z modrotisku tištěného dvojtiskem
(bílá, žlutá, zelená a světle modrá na tmavém indigu). Plátno se kupovalo v Prešpurku (Bratislavě), kam se chodilo
na sezonní práce; kopanická je tedy nošením, ne místem výroby. Dvojtisk pro nové záscery dnes znovu tiskne dílna
ve Strážnici.

- Digitální mapa tradiční kultury, heslo Moravské Kopanice – lidový oděv:
  https://www.folklornamapa.sk/cs/p/moravske-kopanice-ludovy-odev/
- Ženský sbor Čečera, Starý Hrozenkov, stránka Kroj (archivní kopie):
  https://web.archive.org/web/20160519170530/http://www.cecera.cz/index.php?lan=cz&page=kroj
- Folklorní soubor Javorník Brno, Obnova prešporských záscer (29. 3. 2026):
  https://www.javornikbrno.cz/novinky/obnova-presporskych-zascer/
- Stránka Hrozenské šaty (Informační středisko pro rozvoj Moravských Kopanic), příspěvky z 22. 3. a 6. 12. 2026,
  s fotografiemi celých záscer rozložených naplocho: https://www.facebook.com/hrozenskesaty
- Sborník Slovácko 2004, typologie textilní sbírky Slováckého muzea: torzo modrotiskové přední zástěry z Kopanic
  „s potiskem žlutých a zelených velkých květů a obilních klasů“ ze sběrů ve 40. letech 20. století:
  https://eknihy.slovackemuzeum.cz/slovacko/slovacko-2004-01.pdf

### Hanácké Slovácko: modrotisk doložen, fotografie tištěného kusu chybí

Kolem roku 1800 byl modrotisk oblíbený, na trzích v Hustopečích se prodávalo indigově modré plátno, starší zástěry
byly vyvazované nebo indigově modré.

- H. Seifertová, RegioM 2009, rekonstrukce slavnostního kroje, s. 153–154: https://www.rmm.cz/regiom/2009/seifertova_kroj.pdf
- Prokešová, RegioM 2014, zpráva o semináři v Hustopečích (barvení sukní a zástěr indigem, rekonstrukce modrých
  fěrtochů): https://www.rmm.cz/regiom/2014/12_prokesova.pdf
- Zástěra z Kobylí, polovina 19. století, Vlastivědné muzeum v Olomouci, inv. č. E 170, eSbírky, CC BY 4.0:
  https://www.esbirky.cz/predmet/zastera-5696982 . Vyvazování a modrotisk; vzor tvoří jen řídké šité linky a drobné
  čárky, jako plošný vzor se proto nepoužil.

### Podluží: modrotisk v kroji nedoložen

- Digitální badatelna oděvních sbírek NÚLK: z Podluží 50 předmětů s fotografií (Lanžhot, Josefov, Dolní Bojanovice,
  Mutěnice), modrotisk mezi nimi není, modré zástěry jsou jednobarevné:
  https://badatelna.nulk.cz/katalog?region=Podlu%C5%BE%C3%AD&photo=true
- Káňová, RegioM 2014, dětský oděv ve sbírce břeclavského muzea: dívčí zástěry „bleděmodré barvy“ nebo „z modrého
  plátna“, modrotisk nezmiňuje: https://www.rmm.cz/regiom/2014/10_kanova.pdf
- Havlíková, Slovácko 2014: typ s přední a zadní zástěrou (fěrtoch, šorec, kasanka) uvádí na Kopanicích, Horňácku,
  Uherskobrodsku a Uherskohradišťsku, ne na Podluží: https://eknihy.slovackemuzeum.cz/slovacko/slovacko-2014-02.pdf

### Luhačovské Zálesí: modrotisk v kroji nedoložen

- Digitální badatelna oděvních sbírek NÚLK: ze Zálesí 7 předmětů, žádný z modrotisku.
- Muzeum luhačovického Zálesí: výstava „Modrá – modrá barva v tradiční kultuře“ (2020–2021) s předměty z jiných
  muzeí (https://www.14-15.cz/1002a-modra), ve stálé expozici modrotiskové formy.
- Český rozhlas o výstavě krojů Zálesí (2008): kroj se po roce 1848 přeorientoval na tovární látky, modrotisk
  nezmiňuje: https://cesky.radio.cz/v-luhacovicich-probiha-vystava-kroju-ze-zalesi-8599872

### Obecně

- Dílna Jochových ve Strážnici tiskla regionální vzory pro Strážnicko, Horňácko a skalické Záhorie:
  https://www.straznicky-modrotisk.cz/o-nas-a-modrotisku/z-historie-dilny/
- NÚLK, Technologie výroby modrotisku: obyvatelé jednotlivých oblastí upřednostňovali určité vzory a vybarvení:
  https://www.nulk.cz/2017/02/07/technologie-vyroby-modrotisku/
- Slovácko 2004: modrotiskové šátky se žlutým vzorem velkých teček nebo trojlístků (Velká nad Veličkou, Vlčnov);
  horňácké zadní sukně se žlutými vzory v podélných pásech, nazývanými „parožkové“ a „slimáčkové“; přední zástěry
  z vyvazovaného modrotisku na Kyjovsku.
- Uherskobrodsko: po roce 1820 modrotiskové šátky z dílen uherskobrodských barvířů Dlabalů:
  https://www.folklornamapa.sk/cs/p/ujezdec-ludovy-odev/

## Koho požádat o fotografii nebo svolení

- **Moravské Kopanice:** Informační středisko pro rozvoj Moravských Kopanic, o.p.s., Starý Hrozenkov (stránka
  Hrozenské šaty a publikace o kopanickém kroji); Slovácké muzeum v Uherském Hradišti (torzo záscery ze sbírky);
  Strážnický modrotisk (metráž dvojtisku); Folklorní soubor Javorník Brno.
- **Hanácké Slovácko:** Vlastivědné muzeum v Olomouci (další kusy z téhož sběru jako E 170; v eSbírkách publikuje
  pod CC BY); Městské muzeum a galerie Hustopeče; Muzeum obce Kobylí.
- **Podluží (ověřit, zda modrotisk opravdu chybí):** Masarykovo muzeum v Hodoníně, Městské muzeum Břeclav,
  Regionální muzeum v Mikulově, muzeum v Lanžhotě.
- **Luhačovské Zálesí:** Muzeum jihovýchodní Moravy ve Zlíně / Muzeum luhačovického Zálesí; publikace Lidový kroj
  luhačovického Zálesí; A. Václavík, Luhačovské Zálesí (1930), hesla modrotisk, barvíř, modrák.
