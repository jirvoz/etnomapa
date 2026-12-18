#!/usr/bin/env python3
"""Obce Maďarska a jejich zařazení do národopisných regionů.

Maďarsko nemá katastry jako ČR a Slovensko; nejmenší jednotkou mapy je obec (település), Budapešť je jedna obec. Ve vrstvách
mapy se proto obec zapisuje do sloupců katastru (KOD, NAZEV) i obce (OBEC); OKRES je župa (vármegye), OBVOD okres (járás).
Pravidla na úrovni „okres“ tedy platí pro celou župu, na úrovni „obvod“ pro okres a na úrovni „obec“ pro jednotlivou obec.

Vstup : gis/osm_hranice_obci/osm_hranice_obci.gpkg (hranice obcí a státu z OpenStreetMap; stahni_hranice.py),
        gis/ksh_helysegnevtar_hu/ v kořeni projektu (helységnévtár KSH: kód, župa, okres, právní postavení, obyvatelé),
        seznamy_obci/pravidla_zarazeni.csv (uroven;jmeno;okres;region;podoblast;prechod;opora)
        a výjimky seznamy_obci/zarazeni_KU.csv (nepovinné; KOD;region;podoblast;okrsek;prechod;poznamka)
Výstup: gis/regiony_navrh.gpkg, seznamy_obci/navrh_prirazeni_KU.csv

Obce z OSM se s helységnévtárem párují podle jména (jména obcí jsou v Maďarsku jedinečná). Kódem obce (KOD) je kód KSH.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/madarsko/skripty/navrh_regionu.py
"""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import shapely
import katalog
import uzemi

MAPA = katalog.mapa_skriptu(__file__)
HRANICE = MAPA.GIS / "osm_hranice_obci/osm_hranice_obci.gpkg"
HNT = katalog.ROOT / "gis/ksh_helysegnevtar_hu/hnt_letoltes_2026.xlsx"
STATUS = {"főváros": "4", "megyei jogú város": "4", "város": "3"}      # jinak (község, nagyközség) 2


def helysegnevtar():
    """Řádky helységnévtáru: jméno → (kód KSH, právní postavení, župa, okres, obyvatelé)."""
    n = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(HNT) as z:
        texty = ["".join(t.text or "" for t in s.iter(n + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        list1 = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    obce = {}
    for r in list1.iter(n + "row"):
        b = {}
        for c in r.iter(n + "c"):
            v = c.find(n + "v")
            if v is not None:
                b[re.match("[A-Z]+", c.get("r"))[0]] = texty[int(v.text)] if c.get("t") == "s" else v.text
        if int(r.get("r")) <= 3 or not b.get("B") or b.get("C", "").strip() == "fővárosi kerület":
            continue
        zupa = b.get("D") or "Budapest"      # Budapešť župu ani okres nemá
        obce[b["A"]] = (b["B"], b["C"].strip(), zupa, b.get("F") or zupa, int(float(b["K"])))
    return obce


def hranice():
    """Obce s kódem KSH, župou, okresem, právním postavením a počtem obyvatel (S-JTSK)."""
    g = gpd.read_file(HRANICE).to_crs(5514)
    hu = g[g["osm_id"] == "21335"].geometry.iloc[0]
    g = g[(g["admin_level"] == "8") & shapely.contains(hu.buffer(200), g.geometry.representative_point().values)].copy()
    g["NAZEV"] = g["name_hu"].str.strip()
    hnt = helysegnevtar()
    if chybi := sorted(set(g["NAZEV"]) - set(hnt)):
        raise SystemExit(f"obce z OSM nejsou v helységnévtáru ({len(chybi)}): {', '.join(chybi[:20])}")
    if chybi := sorted(set(hnt) - set(g["NAZEV"])):
        raise SystemExit(f"obce helységnévtáru chybějí v OSM ({len(chybi)}): {', '.join(chybi[:20])}")
    if g["NAZEV"].duplicated().any():
        raise SystemExit("obec je v OSM dvakrát: " + ", ".join(g["NAZEV"][g["NAZEV"].duplicated()]))
    g["KOD"], g["status"], g["OKRES"], g["OBVOD"], g["obyv"] = zip(*(hnt[n] for n in g["NAZEV"]))
    g["status"] = g["status"].map(STATUS).fillna("2")
    g["OBEC"] = g["NAZEV"]
    print(f"  obcí: {len(g)}, okresů: {g['OBVOD'].nunique()}, žup: {g['OKRES'].nunique()}")
    return g[["KOD", "NAZEV", "OBEC", "OKRES", "OBVOD", "status", "obyv", "geometry"]].reset_index(drop=True)


def main():
    ku = hranice()
    ku["region"] = uzemi.NEZARAZENO
    ku = uzemi.prirad_pravidla(ku, MAPA.SEZNAMY / "pravidla_zarazeni.csv", ku["KOD"] != "")
    ku = uzemi.prirad(ku, MAPA.SEZNAMY / "zarazeni_KU.csv")
    uzemi.ostruvky(ku)
    uzemi.zapis(MAPA, ku, dalsi=[c for c in getattr(MAPA, "DALSI_CLENENI", ())])


if __name__ == "__main__":
    main()
