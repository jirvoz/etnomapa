#!/usr/bin/env python3
"""Pracovní (!) návrh přiřazení katastrálních území k podregionům Slovácka.

Vstup : gis/slovacko_KU_zdroje.gpkg  (vytváří skripty/sparuj_obce.py)
        seznamy_obci/navrh_regionu_rucni_opravy.csv  (volitelné: KOD;region;podoblast;prechod;okrsek;poznamka;sporne;NAZEV)
Výstup: gis/slovacko_regiony_navrh.gpkg   vrstvy KU_navrh, regiony_navrh, obrys_slovacka
        seznamy_obci/navrh_prirazeni_KU.csv

Pravidla (v tomto pořadí): seznamy obcí NÚLK z brožur o verbuňku (2000–2003), web NÚLK
Lidové tance (Jelínková), Niederleho krojové typy (1923), wiki seznamy a Jaborník 2013;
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
    "A4": ("Strážnicko", "veselský", "Veselsko: Strážnicko nebo Uherskohradišťsko (Ostrožsko)?"),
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
    "H27": ("Hanácké Slovácko", "hanáckoslovácký severní", ""),
    "H28": ("Hanácké Slovácko", "hanáckoslovácký jižní", ""),
}


# NÚLK, Mužské taneční projevy I–VI (2000–2003): kategorie -> (region, podoblast, poznámka ke sporu)
# Pořadí je důležité – konkrétnější předpony napřed.
NULK_VERBUNK = [
    ("Horňácko", "Horňácko", "horňácký", ""),
    ("mimo Uherskobrodsko", "Moravské Kopanice", None,
     "NÚLK: k Uherskobrodsku nepatří (Kopanice v širším smyslu) × Niederle: kroj uherskobrodského okruhu"),
    ("Uherskoostrožsko", "Uherskohradišťsko", "uherskoostrožský",
     "Ostrožsko: krojem samostatné, verbuňkem blíž Veselsku a Strážnicku (NÚLK)"),
    ("Uherskohradišťsko", "Uherskohradišťsko", None, ""),
    ("Uherskobrodsko", "Uherskobrodsko", None, ""),
    ("Veselsko", "Strážnicko", "veselský",
     "Veselsko: samostatná skupina mezi Strážnickem a Uherskohradišťskem (NÚLK)"),
    ("Strážnicko – nejblíže", "Strážnicko", None, "„má nejblíže ke Strážnicku“ (NÚLK), jinak nezařazeno"),
    ("Strážnicko", "Strážnicko", None, ""),
    ("Kyjovsko", "Kyjovsko", None, ""),
    ("Hanácké Slovácko – dříve", "Podluží", None, "dříve Hanácké Slovácko, dnes kroj Podluží (NÚLK)"),
    ("Hanácké Slovácko – nově", "Hanácké Slovácko", None, "k Hanáckému Slovácku se hlásí nově (NÚLK)"),
    ("Hanácké Slovácko", "Hanácké Slovácko", None, ""),
    ("Podluží – přejatý", None, None, "přejatý podlužácký kroj – přechod k Podluží (NÚLK)"),
    ("Podluží", "Podluží", None, ""),
]
# web NÚLK, Lidové tance (Z. Jelínková) – použije se, jen když chybí vymezení z brožur o verbuňku
NULK_WEB = [
    ("Uherskohradišťsko", "Uherskohradišťsko", ""),
    ("Uherskobrodsko", "Uherskobrodsko", ""),
    ("Moravské Kopanice", "Moravské Kopanice", ""),
    ("Strážnicko", "Strážnicko", ""),
    ("Kyjovsko", "Kyjovsko", ""),
    ("Veselsko", None, "Jelínková řadí tanečně k Veselsku (s Moravskopíseckem a Bzeneckem)"),
]


def niederle(r):
    """(region, podoblast, [sporné]) podle Niederleho krojového typu, nebo (None, "", [])."""
    kody = re.findall(r"\b([A-H]\d{1,2})\b", r["Niederle1923_kroje"] or "")
    kand = [(k,) + KROJ[k] for k in kody if k in KROJ]
    if not kand:
        return None, "", [], ""
    sp = []
    if len({k[1] for k in kand}) > 1:
        sp.append("dva krojové typy: " + r["Niederle1923_kroje"])
    k = kand[0]
    reg, pod = k[1], k[2]
    if k[3]:
        sp.append(k[3])
    # slavičsko-bojkovský typ: Bojkovsko (okr. UH) kreslíme k Uherskobrodsku,
    # Slavičínsko (okr. Zlín) jako přechod Zálesí / Valašsko
    if k[0] == "G26" and r["OKRES"] == "Uherské Hradiště":
        reg, pod = "Uherskobrodsko", "bojkovský"
    return reg, pod, sp, k[0]


def podle_pravidel(r):
    """Vrátí (region, podoblast, sporne, duvod) nebo (None, ...)."""
    wiki = r["Wikipedie_cs"] or ""
    jab = r["Jabornik2013_synteza_map"] or ""
    nv = r.get("NULK_verbunk_2000-2003", "") or ""
    nw = r.get("NULK_LidoveTance_Slovacko_web", "") or ""
    boh = r.get("Bohac1922_hranice_MS", "") or ""
    reg_n, pod_n, sp_n, kod_n = niederle(r)
    sporne = []
    if "mimo MS" in boh:
        sporne.append("Boháč 1922: mimo Moravské Slovensko (vklíněná obec)")

    if "Horňácko" in wiki:
        return "Horňácko", "horňácký", "", "wiki + Niederle D17 + NÚLK"
    if "Kopanice – v užším" in wiki:
        return "Moravské Kopanice", "kopaničářský", "", "wiki (užší vymezení)"

    wiki_reg = None
    if "Podluží" in wiki or jab:
        wiki_reg = "Podluží"
    if "Hanácké Slovácko" in wiki:
        wiki_reg = "Hanácké Slovácko" if wiki_reg is None else wiki_reg
    if "Zálesí" in wiki:
        wiki_reg = "Luhačovské Zálesí"

    # 1) NÚLK – brožury o verbuňku (nejnovější odborné vymezení po obcích)
    reg, pod = None, None
    for kat in [k.strip() for k in nv.split("|") if k.strip()]:
        for pred, rg, pd_, pozn in NULK_VERBUNK:
            if kat.startswith(pred):
                if pozn:
                    sporne.append(pozn)
                if rg and reg is None:
                    reg, pod = rg, pd_
                break
    if reg:
        if wiki_reg == "Podluží" and reg == "Hanácké Slovácko":
            sporne.append("NÚLK (podle Jeřábka): Hanácké Slovácko × DSO Region Podluží / syntéza map (Jaborník)")
        return reg, (pod or pod_n or ""), "; ".join(dict.fromkeys(sporne)), "NÚLK verbuňk 2000–2003"

    # 2) NÚLK – web Lidové tance (Jelínková)
    for kat in [k.strip() for k in nw.split("|") if k.strip()]:
        for pred, rg, pozn in NULK_WEB:
            if kat.startswith(pred):
                if pozn:
                    sporne.append(pozn)
                if rg and reg is None:
                    reg = rg
                break
    if reg:
        if reg_n and reg_n != reg:
            sporne.append(f"kroj podle Niederleho: {reg_n} × Jelínková (tance): {reg}")
        return reg, (pod_n or ""), "; ".join(dict.fromkeys(sporne)), "NÚLK web Lidové tance (Jelínková)"

    # 3) Niederle (krojové typy) a wiki / Jaborník
    if "Kopanice – v širším" in wiki:
        sporne.append("širší Kopanice (wiki) × uherskobrodský kroj (Niederle)")
    if reg_n:
        reg, pod = reg_n, pod_n
        sporne += sp_n
        if wiki_reg and wiki_reg != reg:
            sporne.append(f"kroj podle Niederleho: {reg} × novější vymezení: {wiki_reg}")
            if wiki_reg == "Podluží" and jab:
                reg, pod = "Podluží", "podlužácký"
        return reg, pod, "; ".join(dict.fromkeys(sporne)), "Niederle " + kod_n
    if wiki_reg:
        return wiki_reg, "", "; ".join(dict.fromkeys(sporne)), "wiki / Jaborník"
    return None, "", "; ".join(dict.fromkeys(sporne)), ""


PRAMENY_PRAVIDEL = ["Niederle1923_kroje", "Niederle1923_Klvana_zapadni_hranice", "Niederle1923_seznam_obci_MS", "Wikipedie_cs",
                    "Jabornik2013_synteza_map", "NULK_verbunk_2000-2003", "NULK_LidoveTance_Slovacko_web",
                    "Bohac1922_hranice_MS", "Bartos1886_Dialektologie"]

# okrsky (pro popisky a odstíny) odvozené z krojového typu; další se zadávají v ručních opravách
OKRSEK_Z_PODOBLASTI = {("Strážnicko", "veselský"): "Veselsko", ("Uherskohradišťsko", "uherskoostrožský"): "Ostrožsko",
                       ("Uherskobrodsko", "bojkovský"): "Bojkovsko", ("Luhačovské Zálesí", "slavičsko-bojkovský"): "Slavičínsko",
                       ("Kyjovsko", "mutěnsko-hovoranský"): "Mutěnsko-Hovoransko",
                       ("Uherskohradišťsko", "buchlovský"): "Buchlovsko"}


def main():
    ku = gpd.read_file(ROOT / "gis/slovacko_KU_zdroje.gpkg", layer="KU_zdroje")
    for c in ku.columns:
        if ku[c].dtype == object:
            ku[c] = ku[c].fillna("")
    ku["KOD"] = ku["KOD"].astype(str)
    res = ku.apply(podle_pravidel, axis=1, result_type="expand")
    res.columns = ["region", "podoblast", "sporne", "duvod"]
    ku = pd.concat([ku, res], axis=1)
    for c in ["region", "podoblast", "sporne", "duvod"]:
        ku[c] = ku[c].fillna("")
    # „má pramen“ se počítá jen z pramenů, se kterými pracují pravidla; později přidané sloupce
    # (Klvaňa 1899, nominace verbuňku 2004) slouží k porovnání a doplňování podle sousedů neovlivňují
    ma_zdroj = (ku[[c for c in PRAMENY_PRAVIDEL if c in ku.columns]] != "").any(axis=1)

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
            sporne[i] = (sporne[i] + "; " if sporne[i] else "") + "prameny neuvádějí krojový typ, zařazeno podle sousedů"
            zmena = True
        if not zmena:
            break
    ku["region"], ku["duvod"], ku["sporne"] = region, duvod, sporne
    ku["region"] = ku["region"].fillna("")

    # --- přechody a okrsky podle pravidel (ruční opravy je mohou přepsat)
    ku["prechod"] = ""
    ku["okrsek"] = ""

    # --- ruční opravy: KOD;region;podoblast;prechod;okrsek;poznamka;sporne
    #     region "-" = vyřadit ze Slovácka, prázdný region = neměnit; podoblast/prechod/okrsek "-" = vymazat
    opr = ROOT / "seznamy_obci/navrh_regionu_rucni_opravy.csv"
    rucne = {}
    if opr.exists():
        o = pd.read_csv(opr, sep=";", dtype=str, comment="#").fillna("")
        for _, r in o.iterrows():
            m = ku["KOD"] == r["KOD"].strip()
            if not m.any():
                print("!! ruční oprava: neznámý KOD", r["KOD"])
                continue
            reg = r["region"].strip()
            if reg:
                ku.loc[m, "region"] = "" if reg == "-" else reg
                ku.loc[m, "duvod"] = "ruční oprava: " + r.get("poznamka", "")
            for c in ("podoblast", "prechod", "okrsek"):
                v = r.get(c, "").strip()
                if v:
                    rucne.setdefault(r["KOD"].strip(), {})[c] = "" if v == "-" else v
            if r.get("sporne", ""):
                ku.loc[m, "sporne"] = "" if r["sporne"].strip() == "-" else r["sporne"]
    spatne = set(ku["region"]) - set(REGIONY) - {""}
    assert not spatne, spatne

    ku.loc[(ku["region"] == "Luhačovské Zálesí") & (ku["podoblast"] == "slavičsko-bojkovský"), "prechod"] = "Valašsko"
    for (reg, pod), okr in OKRSEK_Z_PODOBLASTI.items():
        ku.loc[(ku["region"] == reg) & (ku["podoblast"] == pod), "okrsek"] = okr
    nulk = ku["NULK_verbunk_2000-2003"]
    ku.loc[(ku["region"] == "Hanácké Slovácko") & nulk.str.contains("Ždánicko"), "okrsek"] = "Ždánicko"
    ku.loc[(ku["region"] == "Hanácké Slovácko") & nulk.str.contains("Kloboucko"), "okrsek"] = "Kloboucko"
    for kod, d in rucne.items():
        for c, v in d.items():
            ku.loc[ku["KOD"] == kod, c] = v
    ku.loc[ku["region"] == "", ["prechod", "okrsek"]] = ""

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
    cols = ["KOD", "NAZEV", "OBEC", "OKRES", "region", "podoblast", "okrsek", "prechod", "sporne", "duvod",
            "NULK_verbunk_2000-2003", "NULK_LidoveTance_Slovacko_web", "Niederle1923_kroje", "Wikipedie_cs",
            "Jabornik2013_synteza_map", "Bohac1922_hranice_MS", "Bartos1886_Dialektologie",
            "Niederle1923_seznam_obci_MS"]
    sl.drop(columns="geometry")[cols].sort_values(["region", "OBEC", "NAZEV"]).to_csv(
        ROOT / "seznamy_obci/navrh_prirazeni_KU.csv", index=False)
    print(reg[["region", "pocet_KU", "plocha_km2"]].to_string(index=False))
    print("KÚ ve Slovácku:", len(sl), "| sporných:", (sl["sporne"] != "").sum(),
          "| plocha km2:", round(sl.area.sum() / 1e6))


if __name__ == "__main__":
    main()
