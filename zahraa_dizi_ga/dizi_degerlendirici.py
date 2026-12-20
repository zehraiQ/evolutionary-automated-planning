"""STRIPS planlarini ortak motorla degerlendiren uygunluk hesaplayicisi."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from ortak_veriler.strips_motoru import StripsMotoru


_ORTAK_VERILER_DIZINI = Path(__file__).resolve().parents[1] / "ortak_veriler"


class DiziDegerlendirici:
    """Fitness = hedef odulu - gecersiz eylem - adim - maliyet cezalaridir."""

    def __init__(
        self,
        motor: StripsMotoru,
        hedef_odulu: float = 100.0,
        gecersiz_eylem_cezasi: float = 10.0,
        adim_cezasi: float = 1.0,
        maliyet_cezasi: float = 1.0,
    ) -> None:
        self.motor = motor
        self.hedef_odulu = hedef_odulu
        self.gecersiz_eylem_cezasi = gecersiz_eylem_cezasi
        self.adim_cezasi = adim_cezasi
        self.maliyet_cezasi = maliyet_cezasi

    @classmethod
    def dosyadan_yukle(cls, dosya_yolu: str | Path) -> DiziDegerlendirici:
        """Bir STRIPS JSON problem dosyasindan degerlendirici olusturur."""
        return cls(StripsMotoru.dosyadan_yukle(dosya_yolu))

    @classmethod
    def egitim_problemlerini_yukle(cls) -> Dict[str, DiziDegerlendirici]:
        """ortak_veriler/egitim altindaki tum JSON problemlerini yukler."""
        egitim_dizini = _ORTAK_VERILER_DIZINI / "egitim"
        dosyalar = sorted(egitim_dizini.glob("*.json"))
        if not dosyalar:
            raise FileNotFoundError(f"Egitim problemi bulunamadi: {egitim_dizini}")

        degerlendiriciler: Dict[str, DiziDegerlendirici] = {}
        for dosya in dosyalar:
            degerlendirici = cls.dosyadan_yukle(dosya)
            degerlendiriciler[degerlendirici.motor.problem.problem_id] = degerlendirici
        return degerlendiriciler

    def degerlendir(self, plan_adimlari: List[str]) -> Dict[str, Any]:
        """Plani tamamen simule eder ve uygunluk puaninin bilesenlerini dondurur."""
        simule_sonucu = self.motor.plani_simule_et(plan_adimlari, hedefte_dur=False)
        hedef_odul_puani = self.hedef_odulu if simule_sonucu["hedefe_ulasildi_mi"] else 0.0
        gecersiz_eylem_puani = (
            self.gecersiz_eylem_cezasi * simule_sonucu["gecersiz_eylem_sayisi"]
        )
        adim_puani = self.adim_cezasi * len(plan_adimlari)
        maliyet_puani = self.maliyet_cezasi * simule_sonucu["toplam_maliyet"]
        uygunluk = (
            hedef_odul_puani
            - gecersiz_eylem_puani
            - adim_puani
            - maliyet_puani
        )

        return {
            "uygunluk": uygunluk,
            "hedefe_ulasildi_mi": simule_sonucu["hedefe_ulasildi_mi"],
            "plan_gecerli_mi": simule_sonucu["plan_gecerli_mi"],
            "plan_uzunlugu": len(plan_adimlari),
            "gecersiz_eylem_sayisi": simule_sonucu["gecersiz_eylem_sayisi"],
            "toplam_maliyet": simule_sonucu["toplam_maliyet"],
            "hedef_odul_puani": hedef_odul_puani,
            "gecersiz_eylem_puani": gecersiz_eylem_puani,
            "adim_puani": adim_puani,
            "maliyet_puani": maliyet_puani,
            "simulasyon": simule_sonucu,
        }

    def UygunlukHesapla(self, plan_adimlari: List[str]) -> float:
        """Genetik algoritma icin tek sayisal uygunluk degerini dondurur."""
        return self.degerlendir(plan_adimlari)["uygunluk"]
