from pathlib import Path
from typing import List

PROJE_KOK_DIZINI = Path(__file__).resolve().parent.parent
ORTAK_VERILER_DIZINI = PROJE_KOK_DIZINI / "ortak_veriler"


def tum_problem_dosyalarini_getir() -> List[Path]:
    """ortak_veriler altındaki tüm eğitim ve test JSON problemlerini sıralı döndürür."""
    dosyalar: List[Path] = []
    for alt_klasor in ["egitim", "test"]:
        klasor_yolu = ORTAK_VERILER_DIZINI / alt_klasor
        if klasor_yolu.exists():
            dosyalar.extend(sorted(klasor_yolu.glob("*.json")))
    return dosyalar


def zor_test_dosyalarini_getir() -> List[Path]:
    """Sadece zorluk seviyesi 'zor' olan test problemlerini döndürür."""
    test_klasoru = ORTAK_VERILER_DIZINI / "test"
    if not test_klasoru.exists():
        return []
    return sorted(test_klasoru.glob("*_zor.json"))