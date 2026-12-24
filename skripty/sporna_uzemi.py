"""Sporná území: společná část pro všechny mapy – výběr katastrů, kresba detailů a přehled sporne_body/PREHLED.md.

Texty má každá mapa ve svém mapy/<kód>/skripty/sporne_prehled.py v seznamu BODY. Jedno území je slovník:

  cislo, nazev   pořadí a jméno
  kod            předpona souborů s detailem mapy (prázdný = bez detailu)
  uvod           odstavec: o jaké území jde a v čem se prameny liší
  nazory         [(část území nebo "", [(názor, [kdo ho zastává a o co se opírá])])]
  mapy           [co ukazují mapy jiných autorů]
  vyrez          ([co má být v detailu vidět], okraj v km); zápis viz `Sporna.vyber`
  ku             [([katastry], co o nich píší prameny)] – řádky tabulky „Po katastrech“; může chybět
  podklady       [(soubor od složky mapy, oddíl)] – kde jsou podrobné prameny; může chybět

Texty jen popisují, jak území dělí prameny: bez doporučení, hodnocení a rozhodnutí (AGENTS.md, oddíl 5).
Slovácko má kvůli většímu množství dokladů vlastní tabulky a přehled, výběr katastrů a kresba jsou odsud.
HTML pro web skládá web_sporna.py.
"""
import html
import re
import warnings
from functools import cached_property

import geopandas as gpd
import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.colors import to_rgb
from matplotlib.patches import Patch

warnings.filterwarnings("ignore")

TIRAZ_CUZK = "Podkladová data: ČÚZK, 2026 (RÚIAN a ZABAGED®, CC BY 4.0; upraveno: výběr, generalizace)"
TIRAZ_MAPY = "Mapa © 2026 Etnomapy Kosárky.cz, CC BY 4.0 · licence a podmínky: etnomapy.kosarky.cz/#licence"
HORNI_PALCE = 1.15      # výška záhlaví detailu v palcích
SIRKA_PALCE = 12.0


def md2html(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def nazory_kratce(b):
    """Názory na území do přehledové tabulky: [(část území bez závorky, „názor · názor · …“)]."""
    return [(re.sub(r"\s*\(.*\)$", "", cast), " · ".join(n for n, _ in nazory)) for cast, nazory in b["nazory"]]


def _odstin(barva, i):
    """Světlejší nebo tmavší odstín barvy regionu pro i-tou oblast uvnitř něj."""
    cil, podil = [("white", 0.45), ("black", 0.2), ("white", 0.7), ("black", 0.38), ("white", 0.25)][i % 5]
    a, b = to_rgb(barva), to_rgb(cil)
    return tuple(x + (y - x) * podil for x, y in zip(a, b))


def popis(n):
    return n.replace(" u ", "\nu ").replace(" nad ", "\nn. ").replace(" pod ", "\np. ").replace(" na ", "\nna ")


class Sporna:
    """Sporná území jedné mapy. Co se mezi mapami liší, jsou pojmenované parametry:

    cteni       [(sloupec v cteni_map_KU, nadpis)] – strojově přečtené mapy jiných autorů do tabulky po katastrech
    matice      [(sloupec v matice_KU_x_zdroje.csv, nadpis)] – výčty obcí ze starších pramenů do téže tabulky; `matice_pozn` je vysvětlí
    cteni_hlavicka  řádky komentáře do zúžené cteni_map_KU.csv
    barvy, druhe    barvy regionů; druhý sloupec s regiony (Slovensko: dnešní členění), kreslí se čárkovaně
    jednotka    (jeden, více, „po katastrech“) – Maďarsko má místo katastrů obce
    tiraz       řádek o původu podkladových dat
    nadpis_v_mape   nadpis sloupce se zařazením v mapě
    """

    def __init__(self, mapa, body, cteni=(), cteni_hlavicka=(), cteni_opravy=None, cteni_pozn="", barvy=None, druhe=None,
                 jednotka=("katastr", "katastry", "po katastrech"), tiraz=TIRAZ_CUZK, nadpis_v_mape="v mapě", okresy="okresy", uvod="",
                 matice=(), matice_pozn=""):
        self.mapa, self.body, self.cteni, self.cteni_hlavicka = mapa, body, list(cteni), cteni_hlavicka
        self.cteni_opravy = cteni_opravy or {}      # {jméno katastru: údaj}, kde strojové čtení nestačí (šrafa); jen první mapa
        self.barvy, self.druhe, self.jednotka, self.tiraz = barvy or mapa.BARVY, druhe, jednotka, tiraz
        self.cteni_pozn = cteni_pozn                # vysvětlivka podílu pod tabulku (Morava: šrafa přechodných pásem)
        self.nadpis_v_mape, self.okresy, self.uvod = nadpis_v_mape, okresy, uvod
        self.matice, self.matice_pozn = list(matice), matice_pozn
        self.obrazky = mapa.SPORNE / "mapy"
        self._vrstvy = {}

    # --- data -------------------------------------------------------------------------------------------------------
    def vrstva(self, n):
        if n not in self._vrstvy:
            self._vrstvy[n] = gpd.read_file(self.mapa.PODKLAD, layer=n)
        return self._vrstvy[n]

    def vyber(self, polozky):
        """Katastry (řádky vrstvy ku) podle zápisu: "@Region", "#Podoblast", "k:Katastr", "k:Katastr|Okres", kód katastru,
        "Obec" nebo ("Obec", "Okres"). Co nic nenajde nebo není jednoznačné, skončí chybou."""
        ku = self.vrstva("ku")
        m = pd.Series(False, index=ku.index)
        for o in [polozky] if isinstance(polozky, (str, tuple)) else polozky:
            jedna = True
            if isinstance(o, tuple):
                mm = (ku["OBEC"] == o[0]) & (ku["OKRES"] == o[1])
            elif o.startswith("@"):
                mm, jedna = ku["region"] == o[1:], False
            elif o.startswith("#"):
                mm, jedna = ku["podoblast"] == o[1:], False
            elif o.startswith("k:"):
                jm, _, okres = o[2:].partition("|")
                mm = (ku["NAZEV"] == jm) & ((ku["OKRES"] == okres) | (not okres))
                if mm.sum() > 1:
                    raise SystemExit(f"katastr „{jm}“ je v okresech {', '.join(ku[mm]['OKRES'])}; připište okres")
            elif o.isdigit():
                mm = ku["KOD"].astype(str) == o
            else:
                mm = ku["OBEC"] == o
            if not mm.any():
                raise SystemExit(f"nenalezeno: {o}")
            if jedna and ku[mm]["OKRES"].nunique() > 1:
                raise SystemExit(f"obec „{o}“ je v okresech {', '.join(sorted(ku[mm]['OKRES'].unique()))}; připište okres")
            m |= mm
        return ku[m]

    def okno(self, polozky, okraj_km):
        """Rozsah detailu (bbox v souřadnicích mapy) a kódy vybraných katastrů."""
        v = self.vyber(polozky)
        b, k = v.total_bounds, okraj_km * 1000
        return (b[0] - k, b[1] - k, b[2] + k, b[3] + k), set(v["KOD"].astype(str))

    def kody_ku(self, b):
        """Kódy katastrů, o kterých je v území `b` řeč."""
        return {k for kde, _ in b.get("ku", []) for k in self.vyber(kde)["KOD"].astype(str)}

    @cached_property
    def cteni_map(self):
        """Čtení map jiných autorů jen pro katastry v tabulkách. Plnou tabulku má jen autor (čte skeny map), bez ní
        se použije zúžená z gitu."""
        if not self.cteni:
            return None
        vse, zuzene = (self.mapa.SEZNAMY / f"cteni_map_KU{p}.csv" for p in ("_vse", ""))
        kody = set().union(*(self.kody_ku(b) for b in self.body))
        cm = pd.read_csv(vse if vse.exists() else zuzene, dtype=str, comment="#").fillna("")
        cm = cm[cm["KOD"].isin(kody)]
        chybi = sorted(kody - set(cm["KOD"]))
        if chybi:
            print(f"   ! čtení map chybí u {len(chybi)} katastrů ({', '.join(chybi[:5])}{' …' if len(chybi) > 5 else ''})")
        for jm, udaj in self.cteni_opravy.items():
            cm.loc[cm["NAZEV"] == jm, [self.cteni[0][0], f"{self.cteni[0][0]}_podil"]] = udaj, ""
        if vse.exists():
            sl = ["KOD", "NAZEV", "OBEC", "OKRES"] + [s for c, _ in self.cteni for s in (c, f"{c}_podil")]
            with open(zuzene, "w", encoding="utf-8", newline="") as f:
                f.write("".join(r + "\n" for r in self.cteni_hlavicka))
                cm[sl].sort_values("KOD").to_csv(f, index=False, lineterminator="\n")
        return cm.set_index("KOD")

    @cached_property
    def matice_ku(self):
        return pd.read_csv(self.mapa.SEZNAMY / "matice_KU_x_zdroje.csv", dtype=str, comment="#").fillna("").set_index("KOD")

    def zarazeni(self, r, sloupec="region"):
        """Zařazení katastru v mapě slovy: region, v závorce podoblast, za lomítkem druhý region přechodného pásma."""
        t = {"nezařazeno": "", None: ""}.get(r[sloupec], r[sloupec]) or "—"
        if sloupec == "region":
            t += f" ({r['podoblast']})" if r.get("podoblast") else ""
            t += f", přechod: {r['prechod']}" if r.get("prechod") else ""
        return t

    def tabulka(self, b):
        """(nadpisy, řádky) tabulky po katastrech, nebo None."""
        if not b.get("ku"):
            return None
        obec = self.jednotka[0] != "obec"
        hl = [self.jednotka[0]] + (["obec"] if obec else []) + [self.nadpis_v_mape] + ([self.druhe[1]] if self.druhe else []) + \
             [n for _, n in self.matice + self.cteni] + ["co uvádějí prameny"]
        radky = []
        for kde, doklad in b["ku"]:
            for _, r in self.vyber(kde).fillna("").sort_values(["region", "NAZEV"]).iterrows():
                rd = [r["NAZEV"]] + ([r["OBEC"]] if obec else []) + [self.zarazeni(r)] + \
                     ([self.zarazeni(r, self.druhe[0])] if self.druhe else [])
                for c, _ in self.matice:
                    rd.append((self.matice_ku.at[r["KOD"], c] if r["KOD"] in self.matice_ku.index else "") or "—")
                for c, _ in self.cteni:
                    m = self.cteni_map.loc[r["KOD"]] if r["KOD"] in self.cteni_map.index else {}
                    p = m.get(f"{c}_podil", "")
                    rd.append((m.get(c, "") + (f" ({p})" if m.get(c) and p and float(p) < 0.6 else "")) or "—")
                radky.append(rd + [doklad])
        return hl, radky

    # --- kresba -----------------------------------------------------------------------------------------------------
    def detail(self, kod, titul, bb, vyber, zvyraznit=False, popisy_vse=False, legenda_pevna=False):
        """Detail zařazení po katastrech do sporne_body/mapy/<kod>_0_navrh.png; `vyber` = kódy katastrů s tučným popisem
        (se `zvyraznit` mají i obrys). Bez `popisy_vse` se popisy, které by se překrývaly, vynechají."""
        mapa, barvy = self.mapa, self.barvy
        ku = self.vrstva("ku").cx[bb[0]:bb[2], bb[1]:bb[3]].copy()
        for s in ("region", "sporne", "prechod", "podoblast"):
            ku[s] = ku[s].fillna("")
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        S = SIRKA_PALCE
        VY = S * h / w + HORNI_PALCE
        fig = plt.figure(figsize=(S, VY), dpi=150)
        ax = fig.add_axes([0, 0, 1, (S * h / w) / VY])
        ku[ku["region"] == ""].plot(ax=ax, color="#f1efe9", edgecolor="#b9b4a8", linewidth=0.4)
        podoblasti = ku[(ku["podoblast"] != "") & (ku["region"] != "Slovácko")] if not legenda_pevna else ku[:0]
        plochy = []      # (jméno do legendy, barva); oblasti uvnitř regionů mají odstín jeho barvy
        for r, c in barvy.items():
            d = ku[ku["region"] == r]
            if len(d):
                d.plot(ax=ax, color=c, edgecolor="#5c5a55", linewidth=0.45, alpha=0.92)
                if r != "nezařazeno":
                    plochy.append((r, c))
            for i, p in enumerate(sorted(podoblasti.loc[podoblasti["region"] == r, "podoblast"].unique())):
                odstin = _odstin(c, i)
                d[d["podoblast"] == p].plot(ax=ax, color=odstin, edgecolor="#5c5a55", linewidth=0.45)
                plochy.append((f"{r}: {p}", odstin))
        pr = ku[(ku["prechod"] != "") & (ku["prechod"] != "po roce 1945")]
        if len(pr):
            pr.plot(ax=ax, facecolor="none", edgecolor="#2b2b2b", hatch="///", linewidth=0.0, alpha=0.6)
        po = getattr(mapa, "PO_1945", ())
        n45 = ku[(ku["prechod"] == "po roce 1945") | ku["region"].isin(po) | ku["podoblast"].isin(po)]
        if len(n45):
            n45.plot(ax=ax, facecolor="none", edgecolor="#2b2b2b", hatch="..", linewidth=0.0, alpha=0.7 if legenda_pevna else 0.35)
        if len(podoblasti):
            podoblasti.dissolve("podoblast").boundary.plot(ax=ax, color="#1c1c1c", linewidth=1.3, linestyle=(0, (4, 2)))
        self.vrstva("regiony").boundary.plot(ax=ax, color="#1c1c1c", linewidth=1.9)
        if self.druhe:
            ku.dissolve(self.druhe[0]).boundary.plot(ax=ax, color="#c2185b", linewidth=2.0, linestyle=(0, (5, 2.5)))
        else:
            self.vrstva("okresy").boundary.plot(ax=ax, color="#7b2fa0", linewidth=0.9, linestyle=(0, (6, 3)), alpha=0.8)
        self.vrstva("reky").cx[bb[0]:bb[2], bb[1]:bb[3]].plot(ax=ax, color="#3f8fd0", linewidth=0.7, alpha=0.7)
        staty = self.vrstva("staty")      # první je stát, který mapa zobrazuje
        staty.iloc[[0]].boundary.plot(ax=ax, color="#c0392b", linewidth=1.6)
        if zvyraznit and vyber:
            v = ku[ku["KOD"].astype(str).isin(vyber)]
            gpd.GeoSeries([v.union_all()], crs=ku.crs).boundary.plot(ax=ax, color="#123c9c", linewidth=2.6)
        self._popisy(ax, ku, bb, vyber, popisy_vse)
        ax.set_xlim(bb[0], bb[2]); ax.set_ylim(bb[1], bb[3]); ax.set_aspect("equal"); ax.axis("off")
        km = 5 if w < 70e3 else 10 if w < 140e3 else 20
        x0, y0 = bb[0] + 0.03 * w, bb[1] + 0.03 * h
        ax.plot([x0, x0 + km * 1000], [y0, y0], color="#111", linewidth=3, solid_capstyle="butt", zorder=8)
        ax.text(x0 + km * 500, y0 + 0.012 * h, f"{km} km", ha="center", fontsize=8, zorder=8,
                path_effects=[pe.withStroke(linewidth=2, foreground="white")])
        ax.text(bb[2] - 0.006 * w, bb[1] + 0.008 * h, f"{self.tiraz}\n{TIRAZ_MAPY}",      # zdroje dat podle licencí
                ha="right", va="bottom", fontsize=5.6, color="#444", zorder=8, linespacing=1.3,
                path_effects=[pe.withStroke(linewidth=1.8, foreground="white", alpha=0.85)])
        hnd = [Patch(facecolor=c, edgecolor="#5c5a55", label=jm) for jm, c in plochy]
        if legenda_pevna or len(pr):
            hnd.append(Patch(facecolor="white", edgecolor="#2b2b2b", hatch="///", label="přechodné pásmo"))
        if legenda_pevna:
            hnd += [Patch(facecolor="white", edgecolor="#2b2b2b", hatch="..", label="tradice po roce 1945")]
        elif len(n45):
            hnd += [Patch(facecolor="white", edgecolor="#2b2b2b", hatch="..", label="do roku 1945 většinou německé obyvatelstvo")]
        if legenda_pevna or ku["region"].isin(["", "nezařazeno"]).any():
            hnd.append(Patch(facecolor="#f1efe9", edgecolor="#b9b4a8", label="mimo vymezení v mapě"))
        fig.text(0.006, 1 - 0.07 / VY, f"{titul} – zařazení v mapě {self.jednotka[2]}", fontsize=11, fontweight="bold", va="top")
        if legenda_pevna:
            cary = "tučně: katastry sporného území · černě: hranice podregionů v mapě · fialově čárkovaně: okresy"
        else:
            cary = f"tučně{' a modrým obrysem' if zvyraznit else ''}: {self.jednotka[1]}, o které jde · černě: hranice regionů v mapě" + \
                   (" · čárkovaně: oblasti uvnitř regionů" if len(podoblasti) else "") + \
                   (f" · růžově čárkovaně: {self.druhe[2]}" if self.druhe else f" · fialově čárkovaně: {self.okresy}")
        fig.text(0.006, 1 - 0.34 / VY, cary + " · červeně: státní hranice", fontsize=7.5, va="top", color="#333")
        for radku in (1, 2, 3):      # legenda, která se nevejde na šířku, se zalomí
            leg = fig.legend(handles=hnd, loc="upper left", ncol=-(-len(hnd) // radku), fontsize=7.2 if len(hnd) < 10 else 6.2, frameon=False,
                             columnspacing=1.0, handlelength=1.4, bbox_to_anchor=(0.0, 1 - (0.56 if radku == 1 else 0.48) / VY))
            if leg.get_window_extent(fig.canvas.get_renderer()).x1 <= fig.bbox.x1:
                break
            leg.remove()
        self.obrazky.mkdir(parents=True, exist_ok=True)
        fig.savefig(self.obrazky / f"{kod}_0_navrh.png", dpi=150)
        plt.close(fig)

    def _popisy(self, ax, ku, bb, vyber, vse):
        """Jména katastrů. Když se nevejdou všechna, mají přednost katastry, o kterých je řeč, a pak ty s víc obyvateli."""
        radky = list(ku.itertuples())
        if not vse:
            radky.sort(key=lambda r: (str(r.KOD) not in vyber, -float(r.obyv or 0)))
        na_palec = (bb[2] - bb[0]) / SIRKA_PALCE
        w, h = bb[2] - bb[0], bb[3] - bb[1]      # místo pro měřítko a tiráž
        obsazeno = [] if vse else [(bb[0], bb[1], bb[0] + 0.2 * w, bb[1] + 0.05 * w), (bb[2] - 0.38 * w, bb[1], bb[2], bb[1] + 0.022 * w)]
        for r in radky:
            p = r.geometry.representative_point()
            if not (bb[0] < p.x < bb[2] and bb[1] < p.y < bb[3]):
                continue
            tucne, y = str(r.KOD) in vyber, p.y
            t, vel = popis(r.NAZEV), 7.4 if tucne else 6.4
            if not vse:
                casti = t.split("\n")      # odhad velikosti popisu: šířka písmene asi 0,55 výšky
                sx = max(map(len, casti)) * vel * 0.56 / 72 * na_palec / 2
                sy = len(casti) * vel * 1.05 / 72 * na_palec / 2
                for posun in (0, 2.2 * sy, -2.2 * sy) if tucne else (0,):      # popis katastru, o který jde, se zkusí posunout
                    y = p.y + posun
                    box = (p.x - sx, y - sy, p.x + sx, y + sy)
                    if box[0] >= bb[0] and box[2] <= bb[2] and not any(
                            box[0] < o[2] and o[0] < box[2] and box[1] < o[3] and o[1] < box[3] for o in obsazeno):
                        break
                else:
                    continue
                obsazeno.append(box)
            ax.text(p.x, y, t, fontsize=vel, ha="center", va="center",
                    fontweight="bold" if tucne else "normal", color="#111" if r.region else "#6d6a63", linespacing=0.9,
                    path_effects=[pe.withStroke(linewidth=1.8, foreground="white", alpha=0.8)], zorder=6)

    # --- přehled ----------------------------------------------------------------------------------------------------
    def prehled(self):
        """Zapíše sporne_body/PREHLED.md."""
        jm = self.jednotka
        md = [f"# Sporná území: různé názory na rozdělení {self.mapa.NAZEV_2P}", "", f"Stav k {self.mapa.DATUM}. {self.uvod}", "",
              "Soubor vytváří skript `skripty/sporne_prehled.py` ve složce mapy; texty se upravují tam.", "",
              "## Přehled", "", "| č. | území | názory v pramenech |", "|---|---|---|"]
        for b in self.body:
            md.append(f"| {b['cislo']} | {b['nazev']} | " +
                      "<br>".join((f"**{c}:** " if c else "") + n for c, n in nazory_kratce(b)) + " |")
        md.append("")
        for b in self.body:
            md += [f"## {b['cislo']}. {b['nazev']}", "", b["uvod"], ""]
            for cast, nazory in b["nazory"]:
                md += [f"### {cast}", ""] if cast else []
                for nazor, doklady in nazory:
                    md += [f"**{nazor}**", ""] + [f"- {x}" for x in doklady] + [""]
            md += ["### Co ukazují mapy", ""] + [f"- {x}" for x in b["mapy"]] + [""]
            t = self.tabulka(b)
            if t:
                hl, radky = t
                md += [f"### {jm[2][0].upper()}{jm[2][1:]}", ""] + ([self.matice_pozn, ""] if self.matice_pozn else []) + \
                      ([f"Strojové čtení map je orientační; číslo v závorce je podíl barvy, pokud je pod 0,6{self.cteni_pozn}.", ""] if self.cteni else []) + \
                      ["| " + " | ".join(hl) + " |", "|" + "---|" * len(hl)] + ["| " + " | ".join(r) + " |" for r in radky] + [""]
            if b.get("podklady"):
                md += ["Podrobné prameny: " + "; ".join(f"[{s}](../{s}), {o}" for s, o in b["podklady"]) + ".", ""]
        self.mapa.SPORNE.mkdir(exist_ok=True)
        (self.mapa.SPORNE / "PREHLED.md").write_text("\n".join(md), encoding="utf-8")
        print("zapsáno:", (self.mapa.SPORNE / "PREHLED.md").relative_to(self.mapa.SLOZKA.parents[1]))

    def hlavni(self, chci=()):
        """Spuštění skriptu sporne_prehled.py: přehled a detaily (všechny, nebo jen vyjmenované kódy)."""
        self.prehled()
        for b in self.body:
            if b["kod"] and (not chci or b["kod"] in chci):
                bb, _ = self.okno(*b["vyrez"])
                kody = self.kody_ku(b)
                print(f"{b['kod']}: {(bb[2] - bb[0]) / 1000:.0f} × {(bb[3] - bb[1]) / 1000:.0f} km, v tabulce {len(kody)}")
                self.detail(b["kod"], b["nazev"], bb, kody, zvyraznit=bool(kody))
