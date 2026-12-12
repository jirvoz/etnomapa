#!/usr/bin/env python3
"""Vyřízne předlohy motivů výšivek ze stažených volných děl do ornamenty_a_fotky/predlohy_motivu/.

Zdroje (musí být stažené, v gitu nejsou):
  ornamenty_a_fotky/vzorniky_PD/1890_Wanklova_Moravske_ornamenty_II_vysivky.pdf
  ornamenty_a_fotky/Moravske_Slovensko_II_1922_barevne_tabulky_PD/tab_u_s*.jpg
  literatura/Moravske_Slovensko_II_1922_KFBZ_volne_dilo/kap_VIII_…/s05*.jpg

Strany Wanklové se vykreslí přes pdftoppm (200 dpi) do dočasné složky. Začátek názvu výřezu
je klíč motivu ve skripty/vysivky.py; popis výřezů je v predlohy_motivu/README.md.
Spuštění: .venv/bin/python -I skripty/predlohy_motivu.py
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
O = ROOT / "ornamenty_a_fotky/predlohy_motivu"
WANKLOVA = ROOT / "ornamenty_a_fotky/vzorniky_PD/1890_Wanklova_Moravske_ornamenty_II_vysivky.pdf"
N = ROOT / "literatura/Moravske_Slovensko_II_1922_KFBZ_volne_dilo/kap_VIII_Klvana_Kretz_Vytvarne_umeni_vysivky_s549-594"
T = ROOT / "ornamenty_a_fotky/Moravske_Slovensko_II_1922_barevne_tabulky_PD"

# (výstup, zdroj, výřez v podílech šířky a výšky: x0, y0, x1, y1);
# zdroj je číslo strany PDF Wanklové, nebo cesta k obrázku strany
VYREZY = [
    ("lanzhot_vir__Wanklova1890_titulni_list_lanzhotske_obojky.jpg", 1, (0.02, 0.03, 0.98, 0.97)),
    ("lanzhot_karafiat__Wanklova1890_tab_I_satka_Lanzhot_1811.jpg", 9, (0.04, 0.04, 0.96, 0.96)),
    ("vlcnov_hvezda__Wanklova1890_tab_III_8_naramek_Vlcnov.jpg", 11, (0.52, 0.55, 0.96, 0.72)),
    ("veseli_hacek__Wanklova1890_tab_III_9_obojek_Veseli.jpg", 11, (0.03, 0.74, 0.49, 0.94)),
    ("veseli_hacek__Wanklova1890_tab_III_10_obojek_Hrozna_Lhota.jpg", 11, (0.51, 0.74, 0.97, 0.94)),
    ("Wanklova1890_tab_III_cela_naramky_a_obojky_Sumice_UBrod_Nivnice_Vlcnov_Veseli_HLhota.jpg", 11,
     (0.02, 0.03, 0.98, 0.97)),
    ("velka_chamy__Wanklova1890_tab_IV_4_Velka.jpg", 12, (0.49, 0.17, 0.97, 0.36)),
    ("dynko__Wanklova1890_tab_V_dynka_Kunovice_Vlcnov_HLhota_obojek_Nedakonice.jpg", 13, (0.02, 0.03, 0.98, 0.97)),
    ("kyjov_ruze_tulipan__Niederle1922_tab_XLIII_zasterka_Kyjov.jpg", T / "tab_u_s576a.jpg", (0.0, 0.0, 1.0, 1.0)),
    ("uh_srdce_ruze_zakrutka__Niederle1922_tab_XLV_uvodnice_UHradiste.jpg", T / "tab_u_s592a.jpg", (0.0, 0.0, 1.0, 1.0)),
    ("dynko__Niederle1922_tab_XLIV_cepec_s_dynkem.jpg", T / "tab_u_s584a.jpg", (0.0, 0.0, 1.0, 1.0)),
    ("hrozenkov_stromecek__Niederle1922_obr_397_398_St_Hrozenkov.jpg", N / "s0575.jpg", (0.15, 0.04, 0.97, 0.78)),
    ("luhacovice_sit__Niederle1922_obr_413_koutnice_Luhacovice.jpg", N / "s0586.jpg", (0.04, 0.02, 0.97, 0.98)),
    ("Niederle1922_obr_400_cip_kosile_Lanzhot.jpg", N / "s0577.jpg", (0.04, 0.03, 0.97, 0.98)),
    ("Niederle1922_obr_402_406_naramky_Kostelany_StMesto_Maratice_Brezolupy_UOstroh.jpg", N / "s0580.jpg",
     (0.04, 0.03, 0.97, 0.98)),
    ("Niederle1922_obr_386_387_obojky_Cejc_Lanzhot.jpg", N / "s0569.jpg", (0.04, 0.02, 0.97, 0.98)),
    ("Niederle1922_obr_411_kordulka_Kunovice.jpg", N / "s0583.jpg", (0.04, 0.02, 0.97, 0.98)),
]


def main():
    O.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        strany = {}
        for str_ in sorted({z for _, z, _ in VYREZY if isinstance(z, int)}):
            subprocess.run(["pdftoppm", "-r", "200", "-jpeg", "-f", str(str_), "-l", str(str_),
                            str(WANKLOVA), str(tmp / "s")], check=True)
            strany[str_] = next(tmp.glob(f"s-*{str_}.jpg"))
        for jm, zdroj, (x0, y0, x1, y1) in VYREZY:
            src = strany[zdroj] if isinstance(zdroj, int) else zdroj
            im = Image.open(src).convert("RGB")
            w, h = im.size
            im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))).save(O / jm, quality=90)
            print(jm, im.size)


if __name__ == "__main__":
    main()
