#!/usr/bin/env python3
"""Katastry Slovenska a jejich zařazení do regionů, ve dvou členěních, ze kterých si čtenář může vybrat:

- tradiční etnografické regiony první poloviny 20. století (sloupec region, vrstva regiony_navrh);
- dnešní kultúrne regióny z roku 2025 (sloupec a vrstva region_2025).

Vstup : gis/ugkk_usj_sk/ah_gpkg_0.zip (hranice katastrálních území, ÚGKK SR),
        seznamy_obci/pravidla_zarazeni.csv (tradiční regiony po okresech a obcích),
        literatura/kulturne_regiony_slovenska_2025/Tabuľky/Zoznam_obci_KRS.xlsx (Štatistický úrad SR a ÚESA SAV:
        každá obec Slovenska patří do jednoho z 31 dnešních regionů)
        a výjimky tradičního členění seznamy_obci/zarazeni_KU.csv (nepovinné; KOD;region;podoblast;okrsek;prechod;poznamka)
Výstup: gis/regiony_navrh.gpkg, seznamy_obci/navrh_prirazeni_KU.csv

Seznam z roku 2025 je po obcích, všechny katastry obce tedy dostanou stejný region. Okres je v seznamu zkratkou (podle
značek aut); plné jméno se k ní najde podle toho, ve kterém okrese leží nejvíc jejích obcí.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/slovensko/skripty/navrh_regionu.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys
import warnings
import xml.etree.ElementTree as ET
import zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import geopandas as gpd
import katalog
import uzemi

warnings.filterwarnings("ignore", message="Non-conformant content")
MAPA = katalog.mapa_skriptu(__file__)
HRANICE = f"/vsizip/{katalog.ROOT}/gis/ugkk_usj_sk/ah_gpkg_0.zip/USJ_hranice_0.gpkg"
SEZNAM = katalog.ROOT / "literatura/kulturne_regiony_slovenska_2025/Tabuľky/Zoznam_obci_KRS.xlsx"


def seznam_obci():
    """Řádky listu „T 1“: (obec, zkratka okresu, region)."""
    n = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(SEZNAM) as z:
        texty = ["".join(t.text or "" for t in s.iter(n + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        radky = []
        for r in ET.fromstring(z.read("xl/worksheets/sheet2.xml")).iter(n + "row"):
            b = {re.match("[A-Z]+", c.get("r"))[0]: texty[int(c.find(n + "v").text)]
                 for c in r.iter(n + "c") if c.get("t") == "s" and c.find(n + "v") is not None}
            if {"A", "B", "C"} <= set(b) and b["A"] != "Obec":
                radky.append((b["A"].strip().replace(" - mestská časť ", "-"), b["B"].strip(), b["C"].strip()))
    return radky


def main():
    ku = gpd.read_file(HRANICE, layer="ku_0", columns=["IDN5", "NM5", "NM4", "NM3"])
    ku = ku.rename(columns={"IDN5": "KOD", "NM5": "NAZEV", "NM4": "OBEC", "NM3": "OKRES"}).to_crs(5514)
    ku["KOD"] = ku["KOD"].astype(int).astype(str)
    seznam = seznam_obci()
    okresy_obce = defaultdict(set)
    for obec, okres in zip(ku["OBEC"], ku["OKRES"]):
        okresy_obce[obec].add(okres)
    hlasy = defaultdict(Counter)
    for obec, zkr, _ in seznam:
        hlasy[zkr].update(okresy_obce.get(obec, ()))
    okres = {zkr: h.most_common(1)[0][0] for zkr, h in hlasy.items() if h}
    region = {(obec, okres.get(zkr)): reg for obec, zkr, reg in seznam}
    klic = list(zip(ku["OBEC"], ku["OKRES"]))
    ku["region_2025"] = [region.get(k, uzemi.NEZARAZENO) for k in klic]
    if nenalezene := sorted(str(k) for k in set(region) - set(klic)):
        raise SystemExit("obce ze seznamu nejsou v hranicích ÚGKK: " + ", ".join(nenalezene))
    for k in sorted({k for k, r in zip(klic, ku["region_2025"]) if r == uzemi.NEZARAZENO}):
        print("  bez regionu v seznamu 2025:", *k)
    ku["region"] = uzemi.NEZARAZENO
    ku = uzemi.prirad_pravidla(ku, MAPA.SEZNAMY / "pravidla_zarazeni.csv", ku["KOD"] != "")
    ku = uzemi.prirad(ku, MAPA.SEZNAMY / "zarazeni_KU.csv")
    uzemi.ostruvky(ku)
    uzemi.zapis(MAPA, ku, dalsi=["region_2025"])


if __name__ == "__main__":
    main()
