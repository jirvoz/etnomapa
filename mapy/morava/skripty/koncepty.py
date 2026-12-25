#!/usr/bin/env python3
"""Podoby mapy Moravy a Slezska (A3, PNG + PDF + SVG).

Spuštění z kořene projektu:  .venv/bin/python -I mapy/morava/skripty/koncepty.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import katalog
from koncept_prehledny import prehledna
from koncepty_spolecne import ZDROJE, nacti

MAPA = katalog.mapa_skriptu(__file__)
POZN = (f"Verze {MAPA.VERZE} · hranice podle Lidových tanců z Čech, Moravy a Slezska (NÚLK 1994–1997), R. Jeřábka (2007), R. Malacha "
        "a M. Války (2015) a dalších pramenů, složené z katastrálních území, na okrajích přibližné")


def main():
    prehledna(nacti(MAPA, 60), "koncept_A_prehledna", (-600, -1800), 880000, MAPA.BARVY, "MORAVA A SLEZSKO",
              "národopisné a kulturní regiony kolem roku 1900", POZN, ZDROJE, MAPA.LEGENDA, sloupcu=2, panel=78, mesto_od=5000,
              vysvetlivky=[("srafa", "původně německé obyvatelstvo,\npo roce 1945 nové osídlení"), ("prechod", "přechodné pásmo"),
                           ("podoblast", "podregiony Slovácka")],
              nazvy={"Krnovsko – Osoblažsko": "Krnovsko –\nOsoblažsko", "Těšínské Slezsko": "Těšínské\nSlezsko",
                     "Opavské Slezsko": "Opavské\nSlezsko", "Horní Haná": "Horní\nHaná", "Malá Haná": "Malá\nHaná"},
              reky=[("Morava", 0.3), ("Morava", 0.75), ("Dyje", 0.5), ("Svratka", 0.4), ("Jihlava", 0.5), ("Bečva", 0.5),
                    ("Odra", 0.4), ("Opava", 0.5), ("Svitava", 0.4), ("Moravice", 0.5), ("Oslava", 0.5), ("Olšava", 0.5)],
              km=(0, 10, 20, 30, 40), posuny={"Hřebečsko": (-3000, 4700)})


if __name__ == "__main__":
    main()
