"""
Ortak STRIPS motoru ve veri setleri icin baglanti modulu (abdulrahman_tercih_ga_analiz).
Ali ve Zahraa'nin modulleriyle ayni proje kokunu ve ortak_veriler/strips_motoru.py dosyasini kullanir.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List

# Proje kok dizinini Python arama yoluna ekle
PROJE_KOKU = Path(__file__).resolve().parent.parent
if str(PROJE_KOKU) not in sys.path:
    sys.path.insert(0, str(PROJE_KOKU))

from ortak_veriler.strips_motoru import (
    SomutEylem,
    StripsMotoru,
    StripsProblemi,
    sonuclari_json_kaydet,
)

ORTAK_VERILER_DIZINI = PROJE_KOKU / "ortak_veriler"
EGITIM_DIZINI = ORTAK_VERILER_DIZINI / "egitim"
TEST_DIZINI = ORTAK_VERILER_DIZINI / "test"
ZOR_TESTLER_DIZINI = ORTAK_VERILER_DIZINI / "zor_testler"
SONUCLAR_DIZINI = Path(__file__).resolve().parent / "sonuclar"


def tum_problem_dosyalarini_getir() -> List[Path]:
    """ortak_veriler/ altindaki tum JSON problem dosyalarini sirali olarak dondurur."""
    dosyalar: List[Path] = []
    for klasor in (EGITIM_DIZINI, TEST_DIZINI, ZOR_TESTLER_DIZINI):
        if klasor.exists():
            dosyalar.extend(sorted(klasor.glob("*.json")))
    return dosyalar


def baglantiyi_dogrula() -> None:
    """Ortak motorun ve veri setlerinin hatasiz yuklendigini test eder."""
    problem_dosyalari = tum_problem_dosyalarini_getir()
    print(f"[BILGI] Bulunan toplam problem dosyasi: {len(problem_dosyalari)}")
    for dosya in problem_dosyalari:
        motor = StripsMotoru.dosyadan_yukle(dosya)
        ilk_eylemler = motor.gecerli_eylemleri_getir(motor.problem.baslangic_durumu)
        print(
            f"  - {motor.problem.problem_id} ({motor.problem.veri_seti_turu}, {motor.problem.alan_adi}) "
            f"-> Baslangicta gecerli eylem sayisi: {len(ilk_eylemler)}"
        )


if __name__ == "__main__":
    baglantiyi_dogrula()