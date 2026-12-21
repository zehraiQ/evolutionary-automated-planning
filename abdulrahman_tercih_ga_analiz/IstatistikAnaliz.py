"""
Istatistiksel Analiz ve Raporlama Modulu
(abdulrahman_tercih_ga_analiz/IstatistikAnaliz.py)

Proje kok dizinindeki tum 'sonuclar/*.json' dosyalarini otomatik olarak okur
(Abdul Rahman, Ali ve Zahraa'nin VERI_SOZLESMESI_TR.md uyumlu ciktilari),
her planlayici ve problem icin:
  - Basari Orani (%)
  - Ortalama
  - Standart Sapma
  - %95 Guven Araligi
hesaplar; sonuclari CSV, LaTeX (.tex) tablolari ve Turkce grafikler olarak kaydeder.
"""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

import matplotlib.pyplot as plt

PROJE_KOKU = Path(__file__).resolve().parent.parent
CIKTI_DIZINI = Path(__file__).resolve().parent / "sonuclar" / "analiz_ciktilari"

# VERI_SOZLESMESI_TR.md zorunlu alanlari
ZORUNLU_ALANLAR = {
    "problem_id",
    "alan_adi",
    "veri_seti_turu",
    "planlayici_adi",
    "plan_gecerli_mi",
    "hedefe_ulasildi_mi",
    "plan_uzunlugu",
    "toplam_maliyet",
    "arama_emegi",
    "cikarim_suresi_sn",
    "toplam_duvar_saati_sn",
}


def t_kritik_95(serbestlik_derecesi: int) -> float:
    """%95 guven araligi (iki yonlu, alfa=0.05) icin yaklasik Student-t kritik degeri."""
    tablo = {
        1: 12.706,
        2: 4.303,
        3: 3.182,
        4: 2.776,
        5: 2.571,
        6: 2.447,
        7: 2.365,
        8: 2.306,
        9: 2.262,
        10: 2.228,
        15: 2.131,
        20: 2.086,
        25: 2.060,
        30: 2.042,
    }
    if serbestlik_derecesi <= 0:
        return 0.0
    if serbestlik_derecesi in tablo:
        return tablo[serbestlik_derecesi]
    if serbestlik_derecesi > 30:
        return 1.960
    en_yakin = max(k for k in tablo if k < serbestlik_derecesi)
    return tablo[en_yakin]


def istatistik_hesapla(degerler: List[float]) -> Dict[str, float]:
    """Verilen sayi listesi icin Ortalama, Standart Sapma ve %95 Guven Araligi hesaplar."""
    n = len(degerler)
    if n == 0:
        return {
            "n": 0,
            "ortalama": 0.0,
            "std_sapma": 0.0,
            "ga_alt": 0.0,
            "ga_ust": 0.0,
            "hata_payi": 0.0,
        }

    ortalama = sum(degerler) / n
    if n == 1:
        return {
            "n": 1,
            "ortalama": ortalama,
            "std_sapma": 0.0,
            "ga_alt": ortalama,
            "ga_ust": ortalama,
            "hata_payi": 0.0,
        }

    varyans = sum((x - ortalama) ** 2 for x in degerler) / (n - 1)
    std_sapma = math.sqrt(varyans)
    t_degeri = t_kritik_95(n - 1)
    hata_payi = t_degeri * (std_sapma / math.sqrt(n))

    return {
        "n": n,
        "ortalama": ortalama,
        "std_sapma": std_sapma,
        "ga_alt": ortalama - hata_payi,
        "ga_ust": ortalama + hata_payi,
        "hata_payi": hata_payi,
    }


def wilson_basari_guven_araligi(basari: int, toplam: int, z: float = 1.96) -> Dict[str, float]:
    """Basari oranlari icin Wilson %95 guven araligi."""
    if toplam <= 0:
        return {"alt": 0.0, "ust": 0.0}
    oran = basari / toplam
    payda = 1.0 + z * z / toplam
    merkez = (oran + z * z / (2.0 * toplam)) / payda
    yari = z * math.sqrt((oran * (1.0 - oran) + z * z / (4.0 * toplam)) / toplam) / payda
    return {"alt": max(0.0, merkez - yari), "ust": min(1.0, merkez + yari)}


def kombinasyon(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    sonuc = 1
    for i in range(1, k + 1):
        sonuc = sonuc * (n - k + i) // i
    return sonuc


def fisher_exact_iki_yonlu(a: int, b: int, c: int, d: int) -> float:
    """2x2 Fisher kesin testinin iki-yonlu p-degeri."""
    satir1 = a + b
    satir2 = c + d
    sutun1 = a + c
    toplam = satir1 + satir2

    def olasilik(x: int) -> float:
        y = satir1 - x
        z = sutun1 - x
        t = satir2 - z
        return (
            kombinasyon(satir1, x)
            * kombinasyon(satir2, z)
            / kombinasyon(toplam, sutun1)
        )

    alt = max(0, sutun1 - satir2)
    ust = min(satir1, sutun1)
    olasiliklar = [(x, olasilik(x)) for x in range(alt, ust + 1)]
    gozlenen = olasilik(a)
    return min(1.0, sum(p for _, p in olasiliklar if p <= gozlenen + 1e-15))


def json_sonuc_dosyalarini_bul() -> List[Path]:
    """
    Proje kok dizinindeki tum 'sonuclar/*.json' dosyalarini otomatik bulur.
    Boylece Ali ve Zahraa'nin sonuclari eklendiginde kod degisikligi gerekmez.
    """
    dosyalar: List[Path] = []
    for yol in sorted(PROJE_KOKU.rglob("sonuclar/*.json")):
        if "analiz_ciktilari" in yol.parts:
            continue
        dosyalar.append(yol)
    return dosyalar


def sozlesme_uyumlu_verileri_yukle(dosyalar: Iterable[Path]) -> Tuple[List[Dict[str, Any]], List[Path]]:
    """JSON dosyalarini okur ve VERI_SOZLESMESI_TR.md semasina uyan kayitlari dondurur."""
    tum_kayitlar: List[Dict[str, Any]] = []
    kullanilan_dosyalar: List[Path] = []

    for dosya in dosyalar:
        try:
            with dosya.open("r", encoding="utf-8") as f:
                icerik = json.load(f)
        except Exception as hata:
            print(f"[UYARI] Okunamadi: {dosya} -> {hata}")
            continue

        if not isinstance(icerik, list) or not icerik:
            continue

        gecerli_kayitlar = [
            k for k in icerik if isinstance(k, dict) and ZORUNLU_ALANLAR.issubset(k.keys())
        ]
        if gecerli_kayitlar:
            tum_kayitlar.extend(gecerli_kayitlar)
            kullanilan_dosyalar.append(dosya)

    return tum_kayitlar, kullanilan_dosyalar


def ozet_istatistikleri_olustur(kayitlar: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Kayitlari (planlayici_adi, veri_seti_turu, problem_id) bazinda gruplayip ozetler."""
    gruplar: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = defaultdict(list)
    for k in kayitlar:
        anahtar = (str(k["planlayici_adi"]), str(k["veri_seti_turu"]), str(k["problem_id"]))
        gruplar[anahtar].append(k)

    ozet_satirlar: List[Dict[str, Any]] = []
    for (planlayici, veri_turu, problem_id), grup in sorted(gruplar.items()):
        toplam_n = len(grup)
        basarililar = [k for k in grup if bool(k["hedefe_ulasildi_mi"])]
        basari_orani = (len(basarililar) / toplam_n) * 100.0 if toplam_n else 0.0
        basari_ga95 = wilson_basari_guven_araligi(len(basarililar), toplam_n)

        # Basarili kosular varsa maliyet/uzunluk istatistikleri basarili kosular uzerinden alinir
        kaynak_uzunluk = basarililar if basarililar else grup
        uzunluk_ist = istatistik_hesapla([float(k["plan_uzunlugu"]) for k in kaynak_uzunluk])
        maliyet_ist = istatistik_hesapla([float(k["toplam_maliyet"]) for k in kaynak_uzunluk])
        emek_ist = istatistik_hesapla([float(k["arama_emegi"]) for k in grup])
        sure_ist = istatistik_hesapla([float(k["toplam_duvar_saati_sn"]) for k in grup])

        ozet_satirlar.append(
            {
                "planlayici_adi": planlayici,
                "veri_seti_turu": veri_turu,
                "problem_id": problem_id,
                "calistirma_sayisi": toplam_n,
                "basarili_sayisi": len(basarililar),
                "basari_orani_yuzde": round(basari_orani, 2),
                "basari_ga95_alt": round(basari_ga95["alt"] * 100.0, 2),
                "basari_ga95_ust": round(basari_ga95["ust"] * 100.0, 2),
                "plan_uzunlugu_ort": round(uzunluk_ist["ortalama"], 4),
                "plan_uzunlugu_std": round(uzunluk_ist["std_sapma"], 4),
                "plan_uzunlugu_ga95_alt": round(uzunluk_ist["ga_alt"], 4),
                "plan_uzunlugu_ga95_ust": round(uzunluk_ist["ga_ust"], 4),
                "toplam_maliyet_ort": round(maliyet_ist["ortalama"], 4),
                "toplam_maliyet_std": round(maliyet_ist["std_sapma"], 4),
                "arama_emegi_ort": round(emek_ist["ortalama"], 2),
                "sure_sn_ort": round(sure_ist["ortalama"], 6),
                "sure_sn_std": round(sure_ist["std_sapma"], 6),
                "sure_sn_ga95_alt": round(sure_ist["ga_alt"], 6),
                "sure_sn_ga95_ust": round(sure_ist["ga_ust"], 6),
            }
        )

    return ozet_satirlar


def csv_kaydet(ozet_satirlar: List[Dict[str, Any]], cikti_yolu: Path) -> None:
    if not ozet_satirlar:
        return
    alanlar = list(ozet_satirlar[0].keys())
    with cikti_yolu.open("w", encoding="utf-8-sig", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=alanlar)
        yazici.writeheader()
        yazici.writerows(ozet_satirlar)


def latex_kaydet(ozet_satirlar: List[Dict[str, Any]], cikti_yolu: Path) -> None:
    satirlar = [
        "% Otomatik uretilen LaTeX tablosu (IstatistikAnaliz.py)",
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Planlayici Performans Ozeti (Ortalama $\\pm$ Std. Sapma ve \\%95 Guven Araligi)}",
        "\\label{tab:planlayici_istatistik_ozeti}",
        "\\resizebox{\\textwidth}{!}{%",
        "\\begin{tabular}{llcccccc}",
        "\\hline",
        "\\textbf{Planlayici} & \\textbf{Problem} & \\textbf{Basari (\\%)} & \\textbf{Basari \\%95 GA} & \\textbf{Plan Uzunlugu (Ort. $\\pm$ SS)} & \\textbf{Sure (sn) (Ort. $\\pm$ SS)} & \\textbf{Sure \\%95 GA} & \\textbf{Arama Emegi} \\\\",
        "\\hline",
    ]

    for s in ozet_satirlar:
        planlayici = str(s["planlayici_adi"]).replace("_", "\\_")
        problem = str(s["problem_id"]).replace("_", "\\_")
        satirlar.append(
            f"{planlayici} & {problem} & {s['basari_orani_yuzde']:.1f}\\% & "
            f"[{s['basari_ga95_alt']:.1f}\\%, {s['basari_ga95_ust']:.1f}\\%] & "
            f"{s['plan_uzunlugu_ort']:.2f} $\\pm$ {s['plan_uzunlugu_std']:.2f} & "
            f"{s['sure_sn_ort']:.4f} $\\pm$ {s['sure_sn_std']:.4f} & "
            f"[{s['sure_sn_ga95_alt']:.4f}, {s['sure_sn_ga95_ust']:.4f}] & "
            f"{s['arama_emegi_ort']:.0f} \\\\"
        )

    satirlar.extend(
        [
            "\\hline",
            "\\end{tabular}%",
            "}",
            "\\end{table}",
        ]
    )

    cikti_yolu.write_text("\n".join(satirlar) + "\n", encoding="utf-8")


def grafikleri_uret(ozet_satirlar: List[Dict[str, Any]], cikti_dizini: Path) -> None:
    if not ozet_satirlar:
        return

    problemler = sorted({s["problem_id"] for s in ozet_satirlar})
    planlayicilar = sorted({s["planlayici_adi"] for s in ozet_satirlar})
    veri_haritasi = {(s["planlayici_adi"], s["problem_id"]): s for s in ozet_satirlar}

    x_indeksleri = list(range(len(problemler)))
    genislik = 0.8 / max(len(planlayicilar), 1)

    # 1. Grafik: Basari Orani (%)
    plt.figure(figsize=(11, 5.5))
    for i, planlayici in enumerate(planlayicilar):
        kaydirma = (i - (len(planlayicilar) - 1) / 2.0) * genislik
        degerler = [
            veri_haritasi[(planlayici, p)]["basari_orani_yuzde"]
            if (planlayici, p) in veri_haritasi
            else 0.0
            for p in problemler
        ]
        plt.bar([x + kaydirma for x in x_indeksleri], degerler, width=genislik, label=planlayici)

    plt.title("Problemlere Gore Hedefe Ulasma Basari Orani (%)")
    plt.xlabel("Problem Kimligi")
    plt.ylabel("Basari Orani (%)")
    plt.ylim(0, 110)
    plt.xticks(x_indeksleri, problemler, rotation=25, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(cikti_dizini / "basari_orani_grafigi.png", dpi=200)
    plt.close()

    # 2. Grafik: Ortalama Calisma Suresi (sn) ve %95 GA hata cubugu
    plt.figure(figsize=(11, 5.5))
    for i, planlayici in enumerate(planlayicilar):
        kaydirma = (i - (len(planlayicilar) - 1) / 2.0) * genislik
        ortalamalar = []
        hata_paylari = []
        for p in problemler:
            kayit = veri_haritasi.get((planlayici, p))
            if kayit:
                ortalamalar.append(kayit["sure_sn_ort"])
                hata_paylari.append(max(0.0, kayit["sure_sn_ga95_ust"] - kayit["sure_sn_ort"]))
            else:
                ortalamalar.append(0.0)
                hata_paylari.append(0.0)

        plt.bar(
            [x + kaydirma for x in x_indeksleri],
            ortalamalar,
            width=genislik,
            yerr=hata_paylari,
            capsize=4,
            label=planlayici,
        )

    plt.title("Problemlere Gore Ortalama Calisma Suresi (sn) ve %95 Guven Araligi")
    plt.xlabel("Problem Kimligi")
    plt.ylabel("Ortalama Calisma Suresi (sn)")
    plt.xticks(x_indeksleri, problemler, rotation=25, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(cikti_dizini / "calisma_suresi_ga95_grafigi.png", dpi=200)
    plt.close()


def basari_testleri_uret(kayitlar: List[Dict[str, Any]], cikti_dizini: Path) -> None:
    """Tum plansiz tohumlar uzerinde Fisher exact ciftlerine gore karsilastirma."""
    stochastic = [
        kayit for kayit in kayitlar
        if kayit["planlayici_adi"] != "KlasikPlanlayici"
    ]
    by_planner = defaultdict(list)
    for kayit in stochastic:
        by_planner[str(kayit["planlayici_adi"])].append(kayit)

    rows = []
    pair_count = sum(1 for _ in combinations(sorted(by_planner), 2))
    for planner_a, planner_b in combinations(sorted(by_planner), 2):
        success_a = sum(bool(k["hedefe_ulasildi_mi"]) for k in by_planner[planner_a])
        failure_a = len(by_planner[planner_a]) - success_a
        success_b = sum(bool(k["hedefe_ulasildi_mi"]) for k in by_planner[planner_b])
        failure_b = len(by_planner[planner_b]) - success_b
        p_value = fisher_exact_iki_yonlu(success_a, failure_a, success_b, failure_b)
        rows.append({
            "planlayici_a": planner_a,
            "planlayici_b": planner_b,
            "basari_a": success_a,
            "calisma_a": len(by_planner[planner_a]),
            "basari_b": success_b,
            "calisma_b": len(by_planner[planner_b]),
            "fisher_exact_p": round(p_value, 8),
            "bonferroni_duzeltilmis_p": round(min(1.0, p_value * pair_count), 8),
        })

    csv_path = cikti_dizini / "basari_anlamlilik_testleri.csv"
    alanlar = list(rows[0].keys()) if rows else []
    if alanlar:
        with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=alanlar)
            writer.writeheader()
            writer.writerows(rows)


def calistir() -> None:
    CIKTI_DIZINI.mkdir(parents=True, exist_ok=True)
    bulunan_dosyalar = json_sonuc_dosyalarini_bul()
    kayitlar, kullanilan_dosyalar = sozlesme_uyumlu_verileri_yukle(bulunan_dosyalar)

    if not kayitlar:
        raise RuntimeError("VERI_SOZLESMESI_TR.md uyumlu hicbir sonuc kaydi bulunamadi.")

    print(f"[BILGI] {len(kullanilan_dosyalar)} sonuc dosyasi okundu:")
    for d in kullanilan_dosyalar:
        print(f"  - {d.relative_to(PROJE_KOKU)}")

    ozet = ozet_istatistikleri_olustur(kayitlar)
    csv_yolu = CIKTI_DIZINI / "istatistik_ozeti.csv"
    tex_yolu = CIKTI_DIZINI / "istatistik_ozeti.tex"

    csv_kaydet(ozet, csv_yolu)
    latex_kaydet(ozet, tex_yolu)
    basari_testleri_uret(kayitlar, CIKTI_DIZINI)
    grafikleri_uret(ozet, CIKTI_DIZINI)

    print(f"\n[TAMAMLANDI] Toplam {len(ozet)} ozet satir uretildi.")
    print(f"  - CSV   : {csv_yolu.relative_to(PROJE_KOKU)}")
    print(f"  - LaTeX : {tex_yolu.relative_to(PROJE_KOKU)}")
    print(f"  - Grafik: {CIKTI_DIZINI.relative_to(PROJE_KOKU)}\\basari_orani_grafigi.png")
    print(f"  - Grafik: {CIKTI_DIZINI.relative_to(PROJE_KOKU)}\\calisma_suresi_ga95_grafigi.png")


if __name__ == "__main__":
    calistir()