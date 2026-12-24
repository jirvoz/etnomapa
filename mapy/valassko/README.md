# Valašsko

Mapa třinácti národopisných podoblastí moravského Valašska (kód `valassko`, https://etnomapy.kosarky.cz/valassko/). Vnější hranice je
stejná jako na mapě Moravy a Slezska. Postup od podkladů k mapě je v `AGENTS.md`, oddíl 4.

## 1. Obsah složky

| co | kde |
|---|---|
| nastavení mapy | `mapa.py`, texty stránky `web_obsah.py` |
| zařazení 180 katastrů (1 999 km²) do 13 podoblastí, okrsky, přechodná pásma a poznámky, kde se prameny liší | **`seznamy_obci/zarazeni_KU.csv`** (tady se zařazení mění), výsledek `navrh_prirazeni_KU.csv` |
| výčty obcí M. Václavka (1898) a J. Klvani (1916, 1918) převedené na dnešní katastry | `seznamy_obci/matice_KU_x_zdroje.csv` |
| území po katastrech; skript ohlásí, když se rozsah liší od Valašska na mapě Moravy | `skripty/navrh_regionu.py` → `gis/regiony_navrh.gpkg` |
| podklad pro kresbu | `gis/podklad_mapy_TM.gpkg`, `gis/relief_TM.npz` |
| podoby A „podrobná“ (A3), B „atlasová s reliéfem“ (A3 na výšku), C „jednoduchá“ (A5) | `skripty/koncepty.py [A B C]` → `koncepty/` |
| čtrnáct sporných území: názory pramenů, detailní mapy a tabulky po katastrech | `skripty/sporne_prehled.py [kód …]` → `sporne_body/PREHLED.md`, `sporne_body/mapy/`; zúžené čtení mapy `seznamy_obci/cteni_map_KU.csv` |

Po změně zařazení: `mapy/valassko/skripty/navrh_regionu.py`, `skripty/priprav_podklad.py valassko`, `mapy/valassko/skripty/koncepty.py`,
`mapy/valassko/skripty/sporne_prehled.py` a `skripty/web.py`. Změní-li se rozsah Valašska, upravit nejdřív mapu `morava`.

## 2. Jak prameny Valašsko dělí

| pramen | podle čeho | dělení |
|---|---|---|
| M. Václavek, *Adresář a popis Valašska* 1898, s. 17–22 | neuvádí („dle starého rozdělení Valašska“) | 13 podoblastí s výčty obcí, bez Zlína a Slavičínska; volné dílo |
| J. Klvaňa, *Soupis krojů valašských na Moravě* 1916 | kroj | 18 okrsků s výčty obcí, od Hranicka po Brumovsko a Malenovsko; volné dílo |
| A. Kubeša, *Valašské kroje* 1947 | kroj | ke Klvaňovi přidává Frenštátsko, Štrambersko, Příborsko a Bystřicko |
| J. Válek 1910, 1929 a 1930 | vědomí obyvatel, panství, místní názvy | severní a jižní Valašsko, 203 obcí |
| J. Štika, *Etnografický region Moravské Valašsko* 1973 | vědomí obyvatel a sousedů, lidová kultura | jádro, okrajové území, přechodná oblast |
| Z. Jelínková, *Lidové tance – Valašsko* 1994 | tanec a hudba | sever, střed, jih |
| A. Jeřábková, *Národopisná encyklopedie* 2007 | kroj | severní, jižní a smíšený typ |
| Valašské muzeum v přírodě, *Uchováno budoucím generacím* 2015 | přehled dokumentace | Rožnovsko, Vsetínsko, Valašskomeziříčsko, Senicko, přilehlé Kelečsko, enklávy |
| K. Kuča, mapa krojových oblastí 2021 | kroj | Rožnovsko-Meziříčská, Vsetínská, Jihovalašská |

## 3. Jak je mapa udělaná

- **Rozsah** je převzatý z mapy `morava`, aby se obě mapy nelišily. Okraje, které prameny řadí i jinam, jsou v přechodné šrafě: Frenštátsko
  a Hodslavsko k Lašsku, Lešensko ke Kravařsku, Podhoří k Záhoří, Fryštácko, Zádveřice, Raková a Veselá k Hané, Zlínsko k Hané
  a Slovácku, Slavičínsko ke Slovácku.
- **Podoblasti** vycházejí z Václavkových, Klvaňových a muzejních výčtů. Jména: Václavkovo Vsacko je na mapě Vsetínsko, Klobucko Valašskokloboucko, Záhorsko
  Újezdsko (aby se nepletlo se Záhořím), Slušovsko je součástí Vizovicka. Podhoří je jméno z Klvani pro obce kolem Branek a Loučky,
  tady rozšířené až po Chvalčov.
- **Velké a Malé Karlovice** jsou na Rožnovsku podle Václavka, Klvani i muzea, přestože leží v údolí Vsetínské Bečvy.
- **Leskovec, Valašská Polanka, Prlov a Pozděchov** jsou v Údolí Senice podle muzea.
- **Zašová a Střítež** jsou na Rožnovsku podle Klvani a muzea, Veselá, obě Lhoty, Brňov a Malá Bystřice na Valašskomeziříčsku podle Václavka
  a Klvani.
- **Slovenská strana** Javorníků a Bílých Karpat se jako Valašsko nekreslí (sporné území 14).
