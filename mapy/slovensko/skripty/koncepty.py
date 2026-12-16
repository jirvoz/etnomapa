#!/usr/bin/env python3
"""Podoby mapy Slovenska (A3, PNG + PDF + SVG), každá s jiným členěním téhož území; texty jsou slovensky.

A – tradiční etnografické regiony první poloviny 20. století, B – dnešní kultúrne regióny (2025).

Spuštění z kořene projektu:  .venv/bin/python -I mapy/slovensko/skripty/koncepty.py [A B]
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import katalog
from koncept_prehledny import prehledna
from koncepty_spolecne import WEB, nacti

MAPA = katalog.mapa_skriptu(__file__)
ZDROJE = ("Podkladové údaje: GKÚ Bratislava, ZBGIS®, licencia CC BY 4.0 (upravené: výber územia, generalizácia, zmena zobrazenia) · "
          "mapové údaje z OpenStreetMap, licencia ODbL, openstreetmap.org/copyright · reliéf: produced using Copernicus WorldDEM-30 "
          "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and "
          "ESA; all rights reserved. Organizácie zodpovedné za program Copernicus nenesú zodpovednosť za akékoľvek použitie Copernicus "
          "WorldDEM-30. · Mapa © 2026 Etnomapa Kosárky.cz, licencia CC BY 4.0. Odkazy na licencie a odvodené údaje "
          f"z OpenStreetMap: {WEB}/#licence")
SPOLECNE = dict(stred=(-1400, -2500), meritko=1080000, zdroje=ZDROJE, pata=51, mesto_od=9000, popis_meritka="pri tlači A3",
                reky=[("Váh", 0.3), ("Váh", 0.7), ("Hron", 0.4), ("Hron", 0.8), ("Nitra", 0.5), ("Dunaj", 0.5), ("Hornád", 0.5), ("Ipeľ", 0.5),
                      ("Laborec", 0.5), ("Ondava", 0.5), ("Topľa", 0.5), ("Torysa", 0.5), ("Orava", 0.5), ("Poprad", 0.5),
                      ("Malý Dunaj", 0.5), ("Morava", 0.6), ("Slaná", 0.4)])

# tradiční etnografické regiony první poloviny 20. století (zařazení: seznamy_obci/pravidla_zarazeni.csv)
TRADICNI = ["Abov", "Dolný Zemplín", "Gemer", "Hont", "Horehronie", "Horný Zemplín", "Liptov", "Malokarpatsko", "Myjavsko",
            "Nitriansko", "Novohrad", "Orava", "Spiš", "Tekov", "Trenčiansko", "Trnavsko", "Turiec", "Zamagurie",
            "Zvolensko", "Záhorie", "Šariš", "Žilinsko a Kysuce"]
BARVY_TRADICNI = {"Abov": "#e6b04a", "Dolný Zemplín": "#d995ad", "Gemer": "#6b9dc2", "Hont": "#b5758f", "Horehronie": "#a8b85f",
                  "Horný Zemplín": "#c98f6b", "Liptov": "#e0cf6a", "Malokarpatsko": "#6b9dc2", "Myjavsko": "#e0cf6a",
                  "Nitriansko": "#d9705f", "Novohrad": "#93c0a0", "Orava": "#d995ad", "Spiš": "#9a82b8", "Tekov": "#5fa8a0",
                  "Trenčiansko": "#a8b85f", "Trnavsko": "#e6b04a", "Turiec": "#9a82b8", "Zamagurie": "#b5758f",
                  "Zvolensko": "#c98f6b", "Záhorie": "#8fa8d6", "Šariš": "#6aa573", "Žilinsko a Kysuce": "#6aa573"}


def tradicni():
    prehledna(nacti(MAPA, 70, regiony=TRADICNI), "koncept_A_tradicne_regiony", barvy=BARVY_TRADICNI, legenda=TRADICNI, titul="SLOVENSKO",
              podtitul="tradičné etnografické regióny prvej polovice 20. storočia",
              poznamka="Vydanie december 2026 · regióny podľa R. Stoličnej-Mikolajovej a K. Novákovej (Ústav etnológie SAV 2012); hranice "
                       "vedené po obciach, na okrajoch približné, prevažne podľa žúp v roku 1910 (J. Majo, Štatistický úrad SR 2012)",
              nazvy={"Žilinsko a Kysuce": "Žilinsko\na Kysuce", "Dolný Zemplín": "Dolný\nZemplín", "Horný Zemplín": "Horný\nZemplín",
                     "Malokarpatsko": "Malo-\nkarpatsko"}, sloupcu=5, **SPOLECNE)


def dnesni():
    prehledna(nacti(MAPA, 70, sloupec="region_2025"), "koncept_B_kulturne_regiony_2025", barvy=MAPA.BARVY, legenda=MAPA.LEGENDA,
              titul="SLOVENSKO", podtitul="dnešné kultúrne regióny",
              poznamka="Vydanie december 2026 · regióny podľa publikácie Kultúrne regióny Slovenska (Štatistický úrad SR a Ústav etnológie "
                       "a sociálnej antropológie SAV, 2025), zaradenie po obciach",
              nazvy={"Dolný Zemplín": "Dolný\nZemplín", "Horný Zemplín": "Horný\nZemplín", "Stredné Pohronie": "Stredné\nPohronie",
                     "Stredné Ponitrie": "Stredné\nPonitrie", "Stredné Považie": "Stredné\nPovažie", "Dolné Považie": "Dolné\nPovažie",
                     "Horné Považie": "Horné\nPovažie", "Dolná Nitra": "Dolná\nNitra", "Horná Nitra": "Horná\nNitra",
                     "Žitný ostrov": "Žitný\nostrov", "Malokarpatsko": "Malo-\nkarpatsko"}, sloupcu=7, **SPOLECNE)


KONCEPTY = {"A": tradicni, "B": dnesni}

if __name__ == "__main__":
    for k in [a.upper() for a in sys.argv[1:]] or KONCEPTY:
        KONCEPTY[k]()
