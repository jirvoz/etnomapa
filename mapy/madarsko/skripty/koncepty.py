#!/usr/bin/env python3
"""Podoba mapy Maďarska (A3, PNG + PDF + SVG): střední národopisné regiony, uvnitř nich pojmenované skupiny a malé kraje.
Texty jsou česky, jména regionů, skupin a sídel maďarsky.

Spuštění z kořene projektu:  .venv/bin/python -I mapy/madarsko/skripty/koncepty.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import katalog
from koncept_prehledny import prehledna
from koncepty_spolecne import WEB, nacti

MAPA = katalog.mapa_skriptu(__file__)
ZDROJE = ("Podkladová data: hranice obcí, řeky, sídla a silnice – mapová data z OpenStreetMap, licence ODbL, openstreetmap.org/copyright · "
          "počty obyvatel obcí: Forrás: KSH (Magyarország helységnévtára 2026, licence CC BY 4.0) · reliéf: produced using Copernicus "
          "WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European "
          "Union and ESA; all rights reserved. Organizace odpovědné za program Copernicus nenesou odpovědnost za jakékoli užití "
          "Copernicus WorldDEM-30. · Mapa © 2026 Etnomapa Kosárky.cz, licence CC BY 4.0. Odkazy na licence a odvozená data "
          f"z OpenStreetMap: {WEB}/#licence")
POZN = (f"Verze {MAPA.VERZE} · střední regiony podle B. Borsose (Magyarország Nemzeti Atlasza – Állam és nemzet, 2024), "
        "uvnitř nich skupiny a malé kraje podle Magyar Néprajzi Lexikonu a místních soupisů obcí. Stav kolem roku 1900, hranice "
        "vedené po dnešních obcích jsou přibližné.")
NAZVY = {"Kisalföld és Nyugat-Dunántúl": "Kisalföld és\nNyugat-Dunántúl", "Közép- és Kelet-Dunántúl": "Közép- és\nKelet-Dunántúl",
         "Észak-alföldi peremvidék": "Észak-alföldi\nperemvidék", "Nyugat- és Közép-Felföld": "Nyugat- és\nKözép-Felföld",
         "Jászság és Közép-Tisza mente": "Jászság és\nKözép-Tisza mente", "Kiskunság és Duna mente": "Kiskunság\nés Duna mente",
         "Nagykunság, Hajdúság és Körösök vidéke": "Nagykunság,\nHajdúság és\nKörösök vidéke", "Nyírség és környéke": "Nyírség\nés környéke",
         "Szatmár és Bereg": "Szatmár\nés Bereg"}
REKY = [("Dunaj", 0.25), ("Dunaj", 0.62), ("Tisa", 0.3), ("Tisa", 0.7), ("Dráva", 0.5), ("Rába", 0.5), ("Zagyva", 0.5), ("Sajó", 0.5),
        ("Hernád", 0.5), ("Körös", 0.5), ("Berettyó", 0.5), ("Maros", 0.5), ("Zala", 0.5), ("Sió", 0.5), ("Kapos", 0.5), ("Ipoly", 0.5)]


def main():
    prehledna(nacti(MAPA, 70), "koncept_A_prehledna", (0, -3000), 1400000, MAPA.BARVY, "MAĎARSKO",
              "národopisné regiony: " + " · ".join(MAPA.VELKE), POZN, ZDROJE, MAPA.LEGENDA, sloupcu=4, mesto_od=30000,
              vysvetlivky=[("podoblast", "pojmenované skupiny a malé kraje\nse soupisem obcí")],
              nazvy=NAZVY, reky=REKY, okolni_mesto_od=100000, velke=MAPA.VELKE)


if __name__ == "__main__":
    main()
