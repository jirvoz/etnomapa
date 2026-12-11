#!/usr/bin/env python3
"""Pracovní (!) návrh přiřazení katastrálních území k podregionům Slovácka.

Vstup : gis/slovacko_KU_zdroje.gpkg  (vytváří skripty/sparuj_obce.py)
        seznamy_obci/navrh_regionu_rucni_opravy.csv  (volitelné: KOD;region;poznamka)
Výstup: gis/slovacko_regiony_navrh.gpkg   vrstvy KU_navrh, regiony_navrh, obrys_slovacka
        seznamy_obci/navrh_prirazeni_KU.csv

Pravidla jsou jen první odhad podle Niederleho krojových typů (1923) a wiki seznamů;
slouží hlavně k tomu, aby šlo vykreslit koncepty vzhledu mapy. Sporné KÚ mají
vyplněný sloupec `sporne`.

Spuštění z kořene projektu:  .venv/bin/python -I skripty/navrh_regionu.py
"""
from pathlib import Path
import re
import pandas as pd
import geopandas as gpd
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parent.parent

REGIONY = [
    "Podluží", "Hanácké Slovácko", "Kyjovsko", "Strážnicko", "Uherskohradišťsko",
    "Uherskobrodsko", "Horňácko", "Moravské Kopanice", "Luhačovské Zálesí",
]

# Niederleho krojový typ -> (region, podoblast, sporné?)
KROJ = {
    "A1": ("Uherskohradišťsko", "hradišťský", ""),
    "A2": ("Uherskohradišťsko", "kunovský", ""),
    "A3": ("Uherskohradišťsko", "uherskoostrožský", ""),
    "A4": ("Uherskohradišťsko", "veselský", "Veselsko: Uherskohradišťsko nebo Strážnicko?"),
    "A5": ("Strážnicko", "strážnický", ""),
    "A6": ("Strážnicko", "rohatecký", ""),
    "B7": ("Kyjovsko", "jihokyjovský", ""),
    "B8": ("Kyjovsko", "mutěnsko-hovoranský", "přechod Kyjovsko / Podluží"),
    "B9": ("Podluží", "podlužácký", ""),
    "C10": ("Uherskobrodsko", "uherskobrodský", ""),
    "C11": ("Uherskobrodsko", "hradčovský", ""),
    "C12": ("Uherskobrodsko", "vlčnovský", ""),
    "C13": ("Uherskobrodsko", "nivnický", ""),
    "C14": ("Uherskobrodsko", "bánovský", ""),
    "C15": ("Uherskobrodsko", "straňanský", "Strání: Uherskobrodsko nebo širší Kopanice?"),
    "C16": ("Uherskobrodsko", "březovský", "Březová: Uherskobrodsko nebo širší Kopanice?"),
    "D17": ("Horňácko", "horňácký", ""),
    "E18": ("Moravské Kopanice", "kopaničářský", ""),
    "F19": ("Kyjovsko", "severokyjovský", ""),
    "F20": ("Kyjovsko", "vracovský", ""),
    "F21": ("Kyjovsko", "osvětimansko-domanínský", "Podchřibí: Kyjovsko nebo Uherskohradišťsko?"),
    "F22": ("Uherskohradišťsko", "buchlovský", ""),
    "F23": ("Kyjovsko", "žeravský", ""),
    "F24": ("Kyjovsko", "bohuslavský", ""),
    "G25": ("Luhačovské Zálesí", "luhačovsko-pozlovský", ""),
    "G26": ("Luhačovské Zálesí", "slavičsko-bojkovský", "přechod Zálesí / Valašsko (Slavičínsko, Bojkovsko)"),
    "H27": ("Hanácké Slovácko", "severní", ""),
    "H28": ("Hanácké Slovácko", "jižní", ""),
}


def podle_pravidel(r):
    """Vrátí (region, podoblast, sporne, duvod) nebo (None, ...)."""
    kroj = r["Niederle1923_kroje"] or ""
    wiki = r["Wikipedie_cs"] or ""
    jab = r["Jabornik2013_synteza_map"] or ""
    kody = re.findall(r"\b([A-H]\d{1,2})\b", kroj)
    sporne = []

    if "Horňácko" in wiki:
        return "Horňácko", "horňácký", "", "wiki + Niederle D17"
    if "Kopanice – v užším" in wiki:
        return "Moravské Kopanice", "kopaničářský", "", "wiki (užší vymezení)"
    if "Kopanice – v širším" in wiki:
        sporne.append("širší Kopanice (wiki) × uherskobrodský kroj (Niederle)")

    kandidati = []
    for k in kody:
        if k in KROJ:
            kandidati.append((k,) + KROJ[k])
    wiki_reg = None
    if "Podluží" in wiki or jab:
        wiki_reg = "Podluží"
    if "Hanácké Slovácko" in wiki:
        if wiki_reg == "Podluží":
            sporne.append("Podluží (DSO/Jaborník) × Hanácké Slovácko (Jelínková)")
        else:
            wiki_reg = "Hanácké Slovácko"
    if "Zálesí" in wiki:
        wiki_reg = "Luhačovské Zálesí"

    if kandidati:
        regs = {k[1] for k in kandidati}
        if len(regs) > 1:
            sporne.append("dva krojové typy: " + kroj)
        k = kandidati[0]
        reg, pod = k[1], k[2]
        if k[3]:
            sporne.append(k[3])
        if wiki_reg and wiki_reg != reg:
            sporne.append(f"kroj podle Niederleho: {reg} × novější vymezení: {wiki_reg}")
            # u Podluží dáváme přednost novější syntéze (Jaborník), jinak Niederlemu
            if wiki_reg == "Podluží" and jab:
                reg, pod = "Podluží", "podlužácký"
        return reg, pod, "; ".join(sporne), "Niederle " + k[0]
    if wiki_reg:
        return wiki_reg, "", "; ".join(sporne), "wiki / Jaborník"
    return None, "", "; ".join(sporne), ""


def main():
    ku = gpd.read_file(ROOT / "gis/slovacko_KU_zdroje.gpkg", layer="KU_zdroje")
    for c in ku.columns:
        if ku[c].dtype == object:
            ku[c] = ku[c].fillna("")
    ku["KOD"] = ku["KOD"].astype(str)
    res = ku.apply(podle_pravidel, axis=1, result_type="expand")
    res.columns = ["region", "podoblast", "sporne", "duvod"]
    ku = pd.concat([ku, res], axis=1)
    ma_zdroj = ku["pocet_zdroju"].astype(int) > 0

    # --- sousednost s délkou společné hranice
    geoms = list(ku.geometry.values)
    tree = STRtree(geoms)
    sousede = {i: {} for i in range(len(geoms))}
    for i, g in enumerate(geoms):
        for j in tree.query(g.buffer(2)):
            j = int(j)
            if j <= i:
                continue
            d = g.buffer(2).intersection(geoms[j].boundary).length
            if d > 50:
                sousede[i][j] = d
                sousede[j][i] = d
    obvod = [g.length for g in geoms]

    # --- doplnění podle sousedů (iterativně)
    region = ku["region"].tolist()
    duvod = ku["duvod"].tolist()
    sporne = ku["sporne"].tolist()
    for kolo in range(12):
        zmena = False
        novy = {}
        for i in range(len(geoms)):
            if region[i]:
                continue
            vahy = {}
            for j, d in sousede[i].items():
                if region[j]:
                    vahy[region[j]] = vahy.get(region[j], 0) + d
            if not vahy:
                continue
            nej = max(vahy, key=vahy.get)
            podil = sum(vahy.values()) / obvod[i]
            if ma_zdroj.iloc[i] and podil > 0.15:
                novy[i] = (nej, "doplněno podle sousedů (KÚ je v pramenech bez krojového typu)")
            elif (not ma_zdroj.iloc[i]) and podil >= 0.62:
                novy[i] = (nej, "doplněno podle sousedů (KÚ není v žádném prameni, ale je obklopeno)")
        for i, (r, d) in novy.items():
            region[i] = r
            duvod[i] = d
            sporne[i] = (sporne[i] + "; " if sporne[i] else "") + "automaticky doplněno – ověřit"
            zmena = True
        if not zmena:
            break
    ku["region"], ku["duvod"], ku["sporne"] = region, duvod, sporne
    ku["region"] = ku["region"].fillna("")

    # --- ruční opravy
    opr = ROOT / "seznamy_obci/navrh_regionu_rucni_opravy.csv"
    if opr.exists():
        o = pd.read_csv(opr, sep=";", dtype=str, comment="#").fillna("")
        for _, r in o.iterrows():
            m = ku["KOD"] == r["KOD"].strip()
            if not m.any():
                print("!! ruční oprava: neznámý KOD", r["KOD"])
                continue
            reg = r["region"].strip()
            ku.loc[m, "region"] = "" if reg == "-" else reg
            if r.get("podoblast", ""):
                ku.loc[m, "podoblast"] = r["podoblast"].strip()
            ku.loc[m, "duvod"] = "ruční oprava: " + r.get("poznamka", "")
            if r.get("sporne", ""):
                ku.loc[m, "sporne"] = r["sporne"]
    spatne = set(ku["region"]) - set(REGIONY) - {""}
    assert not spatne, spatne

    ku["prechod"] = ""
    ku.loc[ku["podoblast"] == "slavičsko-bojkovský", "prechod"] = "Valašsko"

    out = ROOT / "gis/slovacko_regiony_navrh.gpkg"
    if out.exists():
        out.unlink()
    ku.to_file(out, layer="KU_navrh", driver="GPKG")
    sl = ku[ku["region"] != ""]
    reg = sl.dissolve("region", as_index=False)[["region", "geometry"]]
    reg["geometry"] = reg.geometry.buffer(15).buffer(-15)
    reg["plocha_km2"] = (reg.area / 1e6).round(0)
    reg["pocet_KU"] = reg["region"].map(sl["region"].value_counts())
    reg.to_file(out, layer="regiony_navrh", driver="GPKG")
    obrys = gpd.GeoDataFrame({"nazev": ["Slovácko (pracovní obrys)"]},
                             geometry=[sl.geometry.buffer(15).union_all().buffer(-15)], crs=ku.crs)
    obrys.to_file(out, layer="obrys_slovacka", driver="GPKG")
    cols = ["KOD", "NAZEV", "OBEC", "OKRES", "region", "podoblast", "prechod", "sporne", "duvod",
            "Niederle1923_kroje", "Wikipedie_cs", "Jabornik2013_synteza_map", "Niederle1923_seznam_obci_MS"]
    sl.drop(columns="geometry")[cols].sort_values(["region", "OBEC", "NAZEV"]).to_csv(
        ROOT / "seznamy_obci/navrh_prirazeni_KU.csv", index=False)
    print(reg[["region", "pocet_KU", "plocha_km2"]].to_string(index=False))
    print("KÚ ve Slovácku:", len(sl), "| sporných:", (sl["sporne"] != "").sum(),
          "| plocha km2:", round(sl.area.sum() / 1e6))


if __name__ == "__main__":
    main()
