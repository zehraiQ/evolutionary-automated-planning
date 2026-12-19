import sys
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

# Ortak motoru yuklemek icin proje kok dizinini Python arama yoluna ekler.
PROJE_KOK_DIZINI = Path(__file__).resolve().parent.parent
if str(PROJE_KOK_DIZINI) not in sys.path:
    sys.path.insert(0, str(PROJE_KOK_DIZINI))

from ortak_veriler.strips_motoru import StripsMotoru, sonuclari_json_kaydet


class SembolikMotor:
    """
    Klasik STRIPS Motoru Sarmalayıcısı (US-1.1).
    ortak_veriler/strips_motoru.py altyapısını kullanarak ön koşulları,
    etkileri ve hedef durumlarını doğrular.
    """

    def __init__(self, dosya_yolu: Optional[Path] = None) -> None:
        self.motor: Optional[StripsMotoru] = None
        if dosya_yolu is not None:
            self.problem_yukle(dosya_yolu)

    def problem_yukle(self, dosya_yolu: Path) -> None:
        self.motor = StripsMotoru.dosyadan_yukle(dosya_yolu)

    @property
    def problem_id(self) -> str:
        return self.motor.problem.problem_id

    @property
    def alan_adi(self) -> str:
        return self.motor.problem.alan_adi

    @property
    def veri_seti_turu(self) -> str:
        return self.motor.problem.veri_seti_turu

    @property
    def baslangic_durumu(self) -> FrozenSet[str]:
        return self.motor.problem.baslangic_durumu

    @property
    def hedef_durumu(self) -> FrozenSet[str]:
        return self.motor.problem.hedef_durumu

    def gecerli_mi(self, mevcut_durum: FrozenSet[str], eylem_adi: str) -> bool:
        return self.motor.gecerli_mi(mevcut_durum, eylem_adi)

    def uygula(self, mevcut_durum: FrozenSet[str], eylem_adi: str) -> Tuple[FrozenSet[str], float]:
        yeni_durum, _, maliyet = self.motor.uygula(mevcut_durum, eylem_adi)
        return yeni_durum, maliyet

    def gecerli_eylemleri_listele(self, mevcut_durum: FrozenSet[str]) -> List[str]:
        return self.motor.gecerli_eylemleri_getir(mevcut_durum)

    def hedefe_ulasildi_mi(self, mevcut_durum: FrozenSet[str]) -> bool:
        return self.motor.hedefe_ulasildi_mi(mevcut_durum)

    def plan_dogrula(self, plan: List[str]) -> Dict[str, Any]:
        return self.motor.plani_simule_et(plan)


# Eski dosya adinda kullanan kodlar icin geriye donuk uyumluluk saglanir.
SembolikMotorSarmalayici = SembolikMotor