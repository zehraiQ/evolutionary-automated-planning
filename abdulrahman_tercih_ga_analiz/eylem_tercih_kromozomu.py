"""
Eylem Tercih Kromozomu (abdulrahman_tercih_ga_analiz/eylem_tercih_kromozomu.py)

Bu modul, her somut STRIPS eylemine bir oncelik/tercih agirligi atayan
EylemTercihKromozomu yapisini ve bu kromozomdan her zaman gecerli (yasal)
bir eylem plani ureten kod cozucu (decoder) mekanizmasini saglar.
"""

from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

# Ust proje kok dizinini Python yoluna ekle
PROJE_KOKU = Path(__file__).resolve().parent.parent
if str(PROJE_KOKU) not in sys.path:
    sys.path.insert(0, str(PROJE_KOKU))

from ortak_veriler.strips_motoru import StripsMotoru


@dataclass
class EylemTercihKromozomu:
    """
    Her gecerli eylem icin bir oncelik agirligi (float) tutan kromozom sinifi.
    Yuksek agirlikli eylem, mevcut durumda uygulanabilirse daha once secilir.
    """

    eylem_agirliklari: Dict[str, float]
    dongu_cezasi: float = 0.25  # Ayni eylemin pes pese tekrarlanmasini azaltmak icin

    @classmethod
    def rastgele_olustur(
        cls,
        eylem_havuzu: List[str],
        rng: random.Random,
        alt_sinir: float = 0.0,
        ust_sinir: float = 1.0,
    ) -> EylemTercihKromozomu:
        """Verilen eylem havuzu icin rastgele agirliklarla yeni bir kromozom uretir."""
        agirliklar = {
            eylem: rng.uniform(alt_sinir, ust_sinir) for eylem in eylem_havuzu
        }
        return cls(eylem_agirliklari=agirliklar)

    def kopyala(self) -> EylemTercihKromozomu:
        """Kromozomun bagimsiz bir kopyasini dondurur."""
        return EylemTercihKromozomu(
            eylem_agirliklari=dict(self.eylem_agirliklari),
            dongu_cezasi=self.dongu_cezasi,
        )

    def en_iyi_eylemi_sec(
        self,
        gecerli_eylemler: List[str],
        kullanim_sayilari: Optional[Dict[str, int]] = None,
    ) -> Optional[str]:
        """
        Mevcut durumda yasal olan eylemler arasindan en yuksek etkin agirliga
        sahip eylemi dondurur. Eylem secimi sadece gecerli_eylemler icinden yapilir.
        """
        if not gecerli_eylemler:
            return None

        def etkin_skor(eylem_adi: str) -> float:
            temel_agirlik = self.eylem_agirliklari.get(eylem_adi, 0.0)
            if not kullanim_sayilari:
                return temel_agirlik
            tekrar = kullanim_sayilari.get(eylem_adi, 0)
            return temel_agirlik - (tekrar * self.dongu_cezasi)

        # Esitlik durumunda kararli (deterministik) kalmasi icin eylem adini da kullan
        return max(gecerli_eylemler, key=lambda e: (etkin_skor(e), e))

    def plana_coz(
        self,
        motor: StripsMotoru,
        maksimum_adim: int = 40,
    ) -> Dict[str, Any]:
        """
        Kromozomu baslangic durumundan itibaren adim adim cozerek (decode)
        her zaman yasal olan bir STRIPS plani uretir ve sonuc ozetini dondurur.
        """
        durum = motor.problem.baslangic_durumu
        plan_adimlari: List[str] = []
        kullanim_sayilari: Dict[str, int] = {}
        toplam_maliyet = 0.0

        for _ in range(maksimum_adim):
            if motor.hedefe_ulasildi_mi(durum):
                break

            gecerli_eylemler = motor.gecerli_eylemleri_getir(durum)
            if not gecerli_eylemler:
                break

            secilen_eylem = self.en_iyi_eylemi_sec(
                gecerli_eylemler,
                kullanim_sayilari=kullanim_sayilari,
            )
            if secilen_eylem is None:
                break

            yeni_durum, basarili, maliyet = motor.uygula(durum, secilen_eylem)
            if not basarili:
                break

            durum = yeni_durum
            toplam_maliyet += maliyet
            plan_adimlari.append(secilen_eylem)
            kullanim_sayilari[secilen_eylem] = kullanim_sayilari.get(secilen_eylem, 0) + 1

        hedef_tamam = motor.hedefe_ulasildi_mi(durum)
        return {
            "son_durum": durum,
            "plan_adimlari": plan_adimlari,
            "plan_uzunlugu": len(plan_adimlari),
            "toplam_maliyet": toplam_maliyet,
            "hedefe_ulasildi_mi": hedef_tamam,
            "plan_gecerli_mi": True,  # Sadece gecerli_eylemleri_getir icinden secildigi icin daima yasal
            "gecersiz_eylem_sayisi": 0,
            "eksik_hedef_sayisi": motor.eksik_hedef_sayisi(durum),
        }

    def caprazla(
        self,
        diger: EylemTercihKromozomu,
        rng: random.Random,
    ) -> EylemTercihKromozomu:
        """Iki ebeveyn kromozomun agirliklarini aritmetik/tekduze karistirarak cocuk uretir."""
        yeni_agirliklar: Dict[str, float] = {}
        tum_eylemler = set(self.eylem_agirliklari.keys()) | set(diger.eylem_agirliklari.keys())
        for eylem in tum_eylemler:
            w1 = self.eylem_agirliklari.get(eylem, 0.0)
            w2 = diger.eylem_agirliklari.get(eylem, 0.0)
            alfa = rng.random()
            yeni_agirliklar[eylem] = alfa * w1 + (1.0 - alfa) * w2
        return EylemTercihKromozomu(
            eylem_agirliklari=yeni_agirliklar,
            dongu_cezasi=self.dongu_cezasi,
        )

    def mutasyon_uygula(
        self,
        rng: random.Random,
        mutasyon_orani: float = 0.2,
        mutasyon_gucu: float = 0.35,
    ) -> None:
        """Belirli olasilikla secilen eylem agirliklarina kucuk rastgele degisim uygular."""
        for eylem in list(self.eylem_agirliklari.keys()):
            if rng.random() < mutasyon_orani:
                degisim = rng.uniform(-mutasyon_gucu, mutasyon_gucu)
                yeni_deger = self.eylem_agirliklari[eylem] + degisim
                # Agirliklari [0.0, 1.0] araliginda sinirla
                self.eylem_agirliklari[eylem] = max(0.0, min(1.0, yeni_deger))


if __name__ == "__main__":
    # Dogrudan calistirildiginda gercek bir problem uzerinde test eder.
    ornek_dosya = PROJE_KOKU / "ortak_veriler" / "egitim" / "bloklar_01_kolay.json"
    motor = StripsMotoru.dosyadan_yukle(ornek_dosya)
    rng = random.Random(42)

    kromozom = EylemTercihKromozomu.rastgele_olustur(motor.problem.gecerli_eylem_havuzu, rng)
    cozum = kromozom.plana_coz(motor, maksimum_adim=20)

    print(f"[TEST] Problem: {motor.problem.problem_id}")
    print(f"[TEST] Plan gecerli mi? -> {cozum['plan_gecerli_mi']}")
    print(f"[TEST] Gecersiz eylem sayisi -> {cozum['gecersiz_eylem_sayisi']}")
    print(f"[TEST] Plan uzunlugu -> {cozum['plan_uzunlugu']}")
    print(f"[TEST] Hedefe ulasildi mi? -> {cozum['hedefe_ulasildi_mi']}")
    print(f"[TEST] Ilk 5 adim -> {cozum['plan_adimlari'][:5]}")