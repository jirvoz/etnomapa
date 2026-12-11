import csv, sys
Z1="NULK_verbunk_2000-2003"; Z2="NULK_LidoveTance_Slovacko_web"
rows=[]
def add(z,k,names,pozn=""):
    for n in names:
        ku=""; p=pozn
        if isinstance(n,tuple): n,ku,*r=n; p=(r[0] if r else pozn)
        rows.append([z,k,n,p,ku,""])
# --- Díl I Kyjovsko
add(Z1,"Kyjovsko – jižní",["Dubňany","Milotice",("Svatobořice-Mistřín","Svatobořice;Mistřín"),"Ratíškovice","Vacenovice"],"díl I (2000), s. 7")
add(Z1,"Kyjovsko – severní",[("Bukovany","Bukovany u Kyjova"),"Čeložnice","Hýsly","Ježov","Kelčany",("Kostelec","Kostelec u Kyjova"),"Labuty",("Moravany","Moravany u Kyjova"),("Skalka","Skalka u Ježova"),"Skoronice","Sobůlky",("Vlkoš","Vlkoš u Kyjova"),"Vřesovice","Žádovice","Kyjov",("Bohuslavice","Bohuslavice u Kyjova","část Kyjova"),("Boršov","Boršov u Kyjova","část Kyjova"),("Nětčice","Nětčice u Kyjova","část Kyjova")],"díl I (2000), s. 7")
# --- Díl IV
add(Z1,"Strážnicko",["Strážnice",("Petrov","Petrov u Hodonína","vč. bývalé obce Zvolenov"),"Sudoměřice",("Radějov","Radějov u Strážnice")],"díl IV (2002), s. 8")
add(Z1,"Strážnicko – nejblíže (nezařazeno)",["Rohatec"],"díl IV: novější badatelé nezařazují, „má nejblíže ke Strážnicku“")
add(Z1,"Veselsko",[("Veselí nad Moravou","Veselí nad Moravou;Veselí-Předměstí;Milokošť;Zarazice"),"Hroznová Lhota","Kozojídky","Žeraviny",("Tasov","Tasov nad Veličkou"),("Vnorovy","Vnorovy;Lidéřovice na Moravě","s dříve samostatnými Lidéřovicemi"),"Tvarožná Lhota","Kněždub",("Moravský Písek","","Klvaňa řadí do Veselska jen zčásti")],"díl IV (2002), s. 8")
add(Z1,"Uherskoostrožsko",[("Blatnice pod Svatým Antonínkem","","Veselsko nejnověji; podle kroje Uherskoostrožsko"),("Blatnička","","Veselsko nejnověji; podle kroje Uherskoostrožsko"),"Ostrožská Lhota",("Ostrožská Nová Ves","Ostrožská Nová Ves;Chylice"),("Uherský Ostroh","Uherský Ostroh;Ostrožské Předměstí;Kvačice")],"díl IV (2002), s. 8; verbuňkem tíhne k Veselsku/Strážnicku")
add(Z1,"Uherskoostrožsko (kroj) / Uherskohradišťsko (verbuňk)",[("Hluk","Hluk")],"díl IV a V")
# --- Díl V
add(Z1,"Uherskohradišťsko",["Babice",("Bílovice","Bílovice u Uherského Hradiště"),("Boršice","Boršice u Buchlovic"),"Břestek","Březolupy","Buchlovice","Částkov","Halenkovice","Hostějov","Huštěnovice","Jalubí",("Jankovice","Jankovice u Uherského Hradiště"),"Kněžpole",("Komárov","Komárov u Napajedel"),"Kostelany nad Moravou","Košíky","Kudlovice",("Kunovice","Kunovice u Uherského Hradiště"),("Medlovice","Medlovice u Uherského Hradiště"),("Mistřice","Mistřice I;Mistřice II"),("Modrá","Modrá u Velehradu"),"Nedachlebice","Napajedla","Nedakonice",("Ořechov","Ořechov u Uherského Hradiště"),"Osvětimany",("Podolí","Podolí nad Olšavou"),"Polešovice",("Popovice","Popovice u Uherského Hradiště"),("Salaš","Salaš u Velehradu"),"Spytihněv",("Staré Hutě","Staré Hutě na Moravě"),("Staré Město","Staré Město u Uherského Hradiště"),"Stříbrnice","Stupava","Sušice","Svárov","Šarovy","Topolná","Traplice","Tučapy","Tupesy",("Uherské Hradiště","Uherské Hradiště;Mařatice;Jarošov u Uherského Hradiště;Sady;Vésky;Míkovice nad Olšavou","vč. Mařatic, Jarošova, Sadů (dříve Derfle), Vések a Míkovic"),("Vážany","Vážany u Uherského Hradiště"),"Velehrad","Zlámanec","Zlechov"],"díl V (2002), s. 10–11; vč. obcí kroje osvětimansko-domanínského a buchlovského")
add(Z1,"Uherskobrodsko",["Bánov",("Boršice u Blatnice",""),"Bystřice pod Lopeníkem","Dolní Němčí","Drslavice","Horní Němčí","Hradčovice","Korytná","Nivnice","Pašovice","Prakšice","Rudice",("Slavkov","Slavkov u Uherského Brodu"),("Suchá Loz",""),"Šumice",("Uherský Brod","Uherský Brod;Havřice;Těšov;Maršov u Uherského Brodu","vč. Havřic, Těšova a Maršova"),("Újezdec","Újezdec u Luhačovic"),"Veletiny","Vlčnov"],"díl V (2002), s. 11")
add(Z1,"mimo Uherskobrodsko (Kopanice v širším smyslu)",["Strání",("Březová","Březová u Uherského Brodu")],"díl V: Jelínková je do Uherskobrodska nezahrnuje")
# --- Díl II Podluží
add(Z1,"Podluží – jižní",["Hlohovec","Hrušky","Charvátská Nová Ves","Ladná","Lanžhot","Kostice","Moravská Nová Ves","Poštorná",("Stará Břeclav","Břeclav"),"Tvrdonice","Týnec"],"díl II (2001), s. 8")
add(Z1,"Podluží – severní",["Dolní Bojanovice","Josefov","Lužice",("Mikulčice","Mikulčice;Těšice u Mikulčic","s připojenými Těšicemi"),"Prušánky","Starý Poddvorov"],"díl II (2001), s. 8")
add(Z1,"Podluží – přejatý podlužácký kroj (přechod)",["Mutěnice","Nový Poddvorov","Podivín"],"díl II, s. 9: slavnostní podlužácký kroj se dnes nosí i zde")
# --- Díl III Hanácké Slovácko
add(Z1,"Hanácké Slovácko – sever: Ždánicko",["Lovčice","Ždánice","Nechvalín","Ostrovánky","Věteřov","Strážovice","Uhřice","Žarošice","Archlebov","Dražůvky","Želetice","Nenkovice","Stavěšice","Dambořice","Velké Hostěrádky","Násedlovice"],"díl III (2001), s. 9; vymezení podle R. Jeřábka")
add(Z1,"Hanácké Slovácko – sever: Kloboucko",["Borkovany","Kašnice","Klobouky u Brna","Krumvíř","Diváky","Boleradice","Horní Bojanovice","Morkůvky","Brumovice"],"díl III (2001), s. 9; vymezení podle R. Jeřábka")
add(Z1,"Hanácké Slovácko – jih",["Kobylí","Vrbice","Bořetice","Němčičky","Velké Pavlovice","Velké Bílovice","Moravský Žižkov","Čejkovice","Nový Poddvorov","Šakvice","Starovičky","Rakvice"],"díl III (2001), s. 9; vymezení podle R. Jeřábka")
add(Z1,"Hanácké Slovácko – dříve (dnes kroj Podluží)",["Podivín"],"díl III, s. 9")
add(Z1,"Hanácké Slovácko – nově se hlásí",["Hustopeče"],"díl III, s. 9–10")
# --- Díl VI
add(Z1,"Horňácko",["Louka","Lipov","Malá Vrbka","Hrubá Vrbka","Kuželov","Velká nad Veličkou","Javorník",("Nová Lhota","","vč. Vápenek"),"Suchov"],"díl VI (2003), s. 9")
# --- web Lidové tance (Z. Jelínková)
add(Z2,"Kyjovsko – jihozápad",["Šardice"],"„v těsném sousedství Hovoran a Čejče“")
add(Z2,"Kyjovsko – jižní (zmíněné)",[("Vlkoš","Vlkoš u Kyjova"),"Skoronice","Vacenovice","Rohatec"],"zmíněno v textu o tancích Kyjovska")
add(Z2,"Veselsko s Moravskopíseckem a Bzeneckem",["Veselí nad Moravou","Hroznová Lhota","Kněždub","Tvarožná Lhota","Vnorovy",("Tasov","Tasov nad Veličkou"),"Moravský Písek","Těmice","Bzenec"],"taneční oblast podle Jelínkové")
add(Z2,"Strážnicko",["Strážnice",("Petrov","Petrov u Hodonína"),("Radějov","Radějov u Strážnice"),"Sudoměřice"],"„Strážnice a nejbližší Strážnicko“")
add(Z2,"Uherskohradišťsko s Napajedelskem",["Uherské Hradiště",("Staré Město","Staré Město u Uherského Hradiště"),"Napajedla","Kudlovice",("Jankovice","Jankovice u Uherského Hradiště"),"Velehrad","Tupesy","Břestek","Buchlovice","Žlutava","Halenkovice","Kněžpole",("Bílovice","Bílovice u Uherského Hradiště"),"Topolná","Březolupy","Částkov",("Jarošov","Jarošov u Uherského Hradiště"),"Mařatice",("Kunovice","Kunovice u Uherského Hradiště"),"Sady",("Podolí","Podolí nad Olšavou"),"Hluk"],"Žlutava a Halenkovice: původem valašské osídlení")
add(Z2,"Uherskobrodsko",["Nivnice","Dolní Němčí","Korytná","Bánov",("Suchá Loz",""),"Bystřice pod Lopeníkem","Vlčnov","Drslavice","Havřice","Hradčovice","Veletiny","Prakšice","Pašovice",("Maršov","Maršov u Uherského Brodu"),("Újezdec","Újezdec u Luhačovic"),"Těšov","Polichno",("Slavkov","Slavkov u Uherského Brodu"),("Boršice u Blatnice",""),"Horní Němčí"],"okrsky podle tanečního hlediska")
add(Z2,"Moravské Kopanice",["Starý Hrozenkov","Vápenice","Vyškovec","Žítková","Lopeník"],"Lopeník se tancem i krojem blíží Březové")
add(Z2,"Luhačovské Zálesí – jmenované body hranice",["Luhačovice","Bojkovice","Provodov","Velký Ořechov","Březnice"],"hranice: od vlárské trati (Újezdec u Luhačovic – Bojkovice) na sever po trať Otrokovice–Vizovice; na východě ke Slavičínu")

# --- Boháč 1922 (Moravské Slovensko II, kap. XI, s. 800–801): vnější hranice podle Niederla a Klvani
Z3="Bohac1922_hranice_MS"
add(Z3,"krajní obce – jihozápad (Dyje, jazyková hranice)",["Ladná","Podivín","Rakvice"],"„slovenské obce Lanštorf, Podivín a Rakvice až po Hustopeč“")
add(Z3,"krajní obce – západ (okr. hustopečský)",["Šakvice","Velké Pavlovice",("Vrbice","Vrbice u Velkých Pavlovic"),("Němčičky","Němčičky u Hustopečí"),("Kobylí","Kobylí na Moravě")],"s. 800")
add(Z3,"mimo MS – vklíněné (okr. hustopečský)",["Starovičky",("Bořetice","Bořetice u Hustopečí")],"s. 800 pozn.: „nepatříce podle tohoto nejnovějšího určení do slovenské oblasti“")
add(Z3,"krajní obce – západ (okr. kloboucký)",["Morkůvky","Brumovice","Krumvíř"],"s. 800")
add(Z3,"krajní obce – západ (okr. ždánický)",[("Karlín","Karlín na Moravě"),"Nenkovice",("Želetice","Želetice u Kyjova"),"Ostrovánky"],"s. 800–801 (ve správním výčtu uvádí 5 obcí okr. ždánického, jako krajní jmenuje tyto 4)")
add(Z3,"krajní obce – severozápad (okr. kyjovský)",[("Bukovany","Bukovany u Kyjova"),("Bohuslavice","Bohuslavice u Kyjova"),"Jestřabice","Koryčany","Blišice","Lískovec","Stupava"],"s. 801; dál hranice = hřeben Chřibů")
add(Z3,"krajní obce – sever (okr. uh.-hradišťský)",[("Staré Hutě","Staré Hutě na Moravě"),("Salaš","Salaš u Velehradu"),("Jankovice","Jankovice u Uherského Hradiště")],"s. 801")
add(Z3,"krajní obce – sever (okr. napajedelský)",["Košíky","Halenkovice","Žlutava","Napajedla",("Komárov","Komárov u Napajedel"),"Šarovy"],"s. 801; hranice až po ústí Dřevnice do Moravy")
add(Z3,"krajní obce – severovýchod (Luhačovicko)",["Doubravy","Březůvky",("Pradlisko","Ludkovice"),"Řetechov",("Podhradí","Podhradí u Luhačovic"),"Pozlovice",("Petrůvka","Petrůvka u Slavičína")],"s. 801; okr. uh.-brodský a bojkovský")
add(Z3,"krajní obce – severovýchod (okr. val.-kloboucký a vizovský)",["Nevšová",("Lipová","Lipová u Slavičína"),"Haluzice","Vlachova Lhota","Slopné"],"s. 801; Slopné = jediná obec okr. vizovského, sevřena valašskými")
add(Z3,"krajní obce – východ (údolí Říky a Vláry)",["Vlachova Lhota","Křekov","Vlachovice","Vrbětice",("Bohuslavice","Bohuslavice nad Vláří"),"Divnice",("Rokytnice","Rokytnice u Slavičína"),"Šanov"],"s. 801; „Roketnice“ = Rokytnice; dál až k Lanžhotu = zemská hranice")

# --- Bartoš 1886, Dialektologie moravská I (volné dílo, archive.org)
Z4="Bartos1886_Dialektologie"
add(Z4,"Záhoří / Zálešáci – různořečí záhorské (farní osady)",["Velký Ořechov","Březolupy",("Provodov","Provodov na Moravě"),("Horní Lhota","Horní Lhota u Luhačovic"),"Pozlovice","Luhačovice","Uherský Brod","Hradčovice",("Újezdec","Újezdec u Luhačovic","Bartoš: Dolní Újezd"),"Nezdenice","Šumice","Vlčnov","Rudice","Slavičín","Pitín","Bojkovice","Komňa","Bánov","Nivnice","Horní Němčí","Dolní Němčí"],"s. 28: Slovákům na Uherskobrodsku říkají na Zlínsku Záhořané, jinde Zálešáci")
add(Z4,"uherskoslovenská různořečí (18 osad)",["Halenkovice","Bystřice pod Lopeníkem","Blatnička",("Boršice u Blatnice",""),("Radějov","Radějov u Strážnice"),"Kuželov","Malá Vrbka","Hrubá Vrbka","Lipov",("Louka","Louka u Ostrohu"),"Velká nad Veličkou",("Javorník","Javorník nad Veličkou"),("Nová Lhota","Nová Lhota u Veselí nad Moravou","s kolonií Vápenkami"),"Suchov","Strání",("Březová","Březová u Uherského Brodu","s blízkým Olšovcem"),("Starý Hrozenkov","","s kopanicemi Žítková, Vápenice, Vyškovec"),("Lopeník","","kopanice příslušející do Březové")],"s. 33–34")
add(Z4,"Doláci kroje slovenského (nářečí dolské)",["Spytihněv","Kudlovice","Jalubí",("Sušice","Sušice u Uherského Hradiště"),("Babice","Babice u Uherského Hradiště"),"Huštěnovice","Traplice","Kostelany nad Moravou","Velehrad",("Boršice","Boršice u Buchlovic"),"Polešovice","Domanín","Syrovín","Osvětimany","Buchlovice"],"s. 46: „Spytinov čili Spytihněv“")
add(Z4,"Doláci kroje „polohanáckého“ (nářečí dolské)",["Vracov","Skoronice",("Vlkoš","Vlkoš u Kyjova"),"Ježov",("Bohuslavice","Bohuslavice u Kyjova"),("Kostelec","Kostelec u Kyjova"),"Kyjov",("Želetice","Želetice u Kyjova","vyjma Dražůvky"),"Násedlovice","Krumvíř","Brumovice",("Němčičky","Němčičky u Hustopečí"),"Starovičky","Rakvice","Velké Bílovice","Velké Pavlovice",("Bořetice","Bořetice u Hustopečí"),("Kobylí","Kobylí na Moravě"),"Čejkovice","Šardice"],"s. 48")
add(Z4,"západní mez nářečí slovenského (pomoravského) – farní osady",["Ratíškovice",("Milotice","Milotice u Kyjova"),"Mistřín","Hovorany","Prušánky","Podivín"],"s. 3 a 29: od Rohatce na sever po pravém břehu Moravy podél hranic těchto farností; Podluží = „od Podivína k Prušánkám a odtud k Břeclavě“")

FIX={"Milotice":"Milotice u Kyjova","Vacenovice":"Vacenovice u Kyjova","Strážnice":"Strážnice na Moravě","Babice":"Babice u Uherského Hradiště","Kněžpole":"Kněžpole u Uherského Hradiště","Stříbrnice":"Stříbrnice u Uherského Hradiště","Sušice":"Sušice u Uherského Hradiště","Svárov":"Svárov u Uherského Hradiště","Tupesy":"Tupesy na Moravě","Pašovice":"Pašovice na Moravě","Týnec":"Týnec na Moravě","Josefov":"Josefov u Hodonína","Lužice":"Lužice u Hodonína","Lovčice":"Lovčice u Kyjova","Želetice":"Želetice u Kyjova","Kobylí":"Kobylí na Moravě","Vrbice":"Vrbice u Velkých Pavlovic","Bořetice":"Bořetice u Hustopečí","Hustopeče":"Hustopeče u Brna","Louka":"Louka u Ostrohu","Javorník":"Javorník nad Veličkou","Nová Lhota":"Nová Lhota u Veselí nad Moravou","Těmice":"Těmice u Hodonína","Vápenice":"Vápenice u Starého Hrozenkova","Provodov":"Provodov na Moravě","Březnice":"Březnice u Zlína"}
for r in rows:
    if not r[4] and r[2] in FIX: r[4]=FIX[r[2]]
    r[4]=r[4].replace("Skalka u Ježova","Skalka u Kyjova").replace("Mikulčice;Těšice u Mikulčic","Mikulčice")
w=csv.writer(open(sys.argv[1],"w",newline="",encoding="utf-8"))
w.writerow(["zdroj","kategorie","nazev","poznamka","KU_explicitne","poznamka_parovani"]); w.writerows(rows)
# validace proti KU
ku={}
for r in csv.DictReader(open(sys.argv[2],encoding="utf-8")): ku.setdefault(r["NAZEV"],[]).append(r["OKRES"])
bad=[]
for r in rows:
    names=[x for x in r[4].split(";") if x] or [r[2]]
    for n in names:
        if n not in ku: bad.append((r[1][:25],r[2],n,"CHYBI"))
        elif len(ku[n])>1: bad.append((r[1][:25],r[2],n,"VICE:"+",".join(ku[n])))
print(len(rows),"radku;","problemy:",len(bad))
for b in bad: print("  ",b)
