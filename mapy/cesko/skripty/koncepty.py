#!/usr/bin/env python3
"""Podoby mapy Česka (A3, PNG + PDF + SVG).

Spuštění z kořene projektu:  .venv/bin/python -I mapy/cesko/skripty/koncepty.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skripty"))
import katalog
from koncept_prehledny import prehledna
from koncepty_spolecne import ZDROJE, nacti

MAPA = katalog.mapa_skriptu(__file__)
POZN = (f"Verze {MAPA.VERZE} · Čechy: širší oblasti podle přehledné mapy Kartografie Praha, uvnitř oblasti podle J. Vařeky 2007, vedené "
        "po správních obvodech; Morava a Slezsko podle mapy Moravy; hranice jsou přibližné")


def main():
    prehledna(nacti(MAPA, 90), "koncept_A_prehledna", (0, 1200), 1240000, MAPA.BARVY, "ČESKO",
              "národopisné oblasti Čech, Moravy a Slezska", POZN, ZDROJE, MAPA.LEGENDA, sloupcu=6, mesto_od=12000,
              vysvetlivky=[("srafa", "původně převážně německé\nobyvatelstvo, po roce 1945 nově osídleno"),
                           ("prechod", "přechodné pásmo"), ("podoblast", "oblasti J. Vařeky, podregiony Slovácka"),
                           ("prazdne", "prameny k žádné oblasti neřadí")],
              nazvy={"Krnovsko – Osoblažsko": "Krnovsko –\nOsoblažsko", "Těšínské Slezsko": "Těšínské\nSlezsko",
                     "Opavské Slezsko": "Opavské\nSlezsko", "Horní Haná": "Horní\nHaná", "Malá Haná": "Malá\nHaná",
                     "Moravské Horácko": "Moravské\nHorácko", "České Horácko": "České Horácko", "Kraj pražský": "Kraj\npražský",
                     "Západní Čechy": "Západní\nČechy", "Podkrkonoší a Podorlicko": "Podkrkonoší\na Podorlicko"},
              reky=[("Labe", 0.35), ("Labe", 0.8), ("Vltava", 0.3), ("Vltava", 0.75), ("Ohře", 0.6), ("Berounka", 0.5), ("Sázava", 0.5),
                    ("Morava", 0.5), ("Dyje", 0.5), ("Odra", 0.4), ("Otava", 0.5), ("Lužnice", 0.5), ("Jizera", 0.5), ("Svratka", 0.4)])


if __name__ == "__main__":
    main()
