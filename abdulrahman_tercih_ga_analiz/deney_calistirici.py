"""
Tercih Tabanli GA Deney Calistirici
(abdulrahman_tercih_ga_analiz/deney_calistirici.py)

Tum ortak problem dosyalari (egitim, test, zor_testler) uzerinde
TercihTabanliGAPlanlayici algoritmasini 10 bagimsiz tohum (seed) ile
calistirir ve sonuclari VERI_SOZLESMESI_TR.md standardina tam uyumlu olarak
sonuclar/tercih_ga_sonuclar.json dosyasina kaydeder.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any, Dict, List

# Ust proje kok dizinini Python yoluna ekle
PROJE_KOKU = Path(__file__).resolve().parent.parent
if str(PROJE_KOKU) not in sys.path:
    sys.path.insert(0, str(PROJE_KOKU))

from abdulrahman_tercih_ga_analiz.tercih_tabanli_ga import (
    TercihTabanliGAParametreleri,
    TercihTabanliGAPlanlayici,
)
from ortak_veriler.strips_motoru import StripsMotoru, sonuclari_json_kaydet

# 10 bagimsiz rastgelelik tohumu
TOHUMLAR: List[int] = [42, 101, 202, 303, 404, 505, 606, 707, 808, 909]


def tum_problem_dosyalarini_bul() -> List[Path]:
    """ortak_veriler altindaki egitim, test ve zor_testler JSON dosyalarini toplar."""
    ortak_dizin = PROJE_KOKU / "ortak_veriler"
    alt_klasorler = ["egitim", "test", "zor_testler"]
    dosyalar: List[Path] = []

    for klasor in alt_klasorler:
        klasor_yolu = ortak_dizin / klasor
        if klasor_yolu.exists():
            dosyalar.extend(sorted(klasor_yolu.glob("*.json")))

    return dosyalar


def sozlesmeye_uygun_kayit_olustur(
    ham_sonuc: Dict[str, Any],
    parametreler: TercihTabanliGAParametreleri,
    calistirma_no: int,
    duvar_saati_sn: float,
) -> Dict[str, Any]:
    """Ham GA sonucunu VERI_SOZLESMESI_TR.md JSON semasina donusturur."""
    hedef_tamam = bool(ham_sonuc["hedefe_ulasildi_mi"])
    egitim_sn = float(ham_sonuc["egitim_suresi_sn"])
    cikarim_sn = float(ham_sonuc["cikarim_suresi_sn"])
    toplam_sn = round(egitim_sn + cikarim_sn, 6)

    if hedef_tamam:
        basarisizlik_nedeni = None
    elif not ham_sonuc["plan_gecerli_mi"]:
        basarisizlik_nedeni = "gecersiz_eylem_uretildi"
    else:
        basarisizlik_nedeni = "maksimum_adim_veya_nesil_icinde_hedefe_ulasilamadi"

    return {
        "problem_id": ham_sonuc["problem_id"],
        "alan_adi": ham_sonuc["alan_adi"],
        "veri_seti_turu": ham_sonuc["veri_seti_turu"],
        "planlayici_adi": "TercihTabanliGAPlanlayici",
        "kromozom_turu": "eylem_tercih_agirligi",
        "onarim_modu": "dahili_secici",
        "calistirma_no": calistirma_no,
        "tohum_seed": ham_sonuc["tohum"],
        "plan_gecerli_mi": bool(ham_sonuc["plan_gecerli_mi"]),
        "hedefe_ulasildi_mi": hedef_tamam,
        "plan_adimlari": ham_sonuc["plan_adimlari"],
        "plan_uzunlugu": int(ham_sonuc["plan_uzunlugu"]),
        "toplam_maliyet": float(ham_sonuc["toplam_maliyet"]),
        "gecersiz_eylem_sayisi": int(ham_sonuc["gecersiz_eylem_sayisi"]),
        "arama_emegi": int(parametreler.populasyon_boyutu * parametreler.nesil_sayisi),
        "egitim_suresi_sn": egitim_sn,
        "cikarim_suresi_sn": cikarim_sn,
        "toplam_duvar_saati_sn": toplam_sn,
        "basarisizlik_nedeni": basarisizlik_nedeni,
    }


def deneyleri_calistir() -> None:
    problem_dosyalari = tum_problem_dosyalarini_bul()
    if not problem_dosyalari:
        raise FileNotFoundError("ortak_veriler altinda hic problem JSON dosyasi bulunamadi.")

    parametreler = TercihTabanliGAParametreleri()
    tum_sonuclar: List[Dict[str, Any]] = []

    print(
        f"[BASLATILDI] {len(problem_dosyalari)} problem x {len(TOHUMLAR)} tohum "
        f"= {len(problem_dosyalari) * len(TOHUMLAR)} toplam calistirma"
    )

    for dosya in problem_dosyalari:
        motor = StripsMotoru.dosyadan_yukle(dosya)
        planlayici = TercihTabanliGAPlanlayici(motor, parametreler=parametreler)
        basari_sayisi = 0

        for sira, seed in enumerate(TOHUMLAR, start=1):
            t0 = time.perf_counter()
            ham_sonuc = planlayici.coz(tohum=seed)
            gecen_sn = time.perf_counter() - t0

            kayit = sozlesmeye_uygun_kayit_olustur(
                ham_sonuc=ham_sonuc,
                parametreler=parametreler,
                calistirma_no=sira,
                duvar_saati_sn=gecen_sn,
            )
            tum_sonuclar.append(kayit)
            if kayit["hedefe_ulasildi_mi"]:
                basari_sayisi += 1

        print(
            f"  - {motor.problem.problem_id} ({motor.problem.veri_seti_turu}): "
            f"{basari_sayisi}/{len(TOHUMLAR)} basarili"
        )

    cikti_yolu = (
        Path(__file__).resolve().parent / "sonuclar" / "tercih_ga_sonuclar.json"
    )
    sonuclari_json_kaydet(tum_sonuclar, cikti_yolu)
    print(f"\n[TAMAMLANDI] Toplam {len(tum_sonuclar)} kayit kaydedildi -> {cikti_yolu}")


if __name__ == "__main__":
    deneyleri_calistir()