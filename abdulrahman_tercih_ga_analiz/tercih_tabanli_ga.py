"""
Tercih Tabanli Genetik Algoritma Planlayicisi
(abdulrahman_tercih_ga_analiz/tercih_tabanli_ga.py)

EylemTercihKromozomu temsilini kullanarak her adimda yalnizca
gecerli_eylemleri_getir(durum) icinden en yuksek agirlikli eylemi secen
ve agirliklari evrimlestiren hibrit GA planlayici.
"""

from __future__ import annotations

import random
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Ust proje kok dizinini Python yoluna ekle
PROJE_KOKU = Path(__file__).resolve().parent.parent
if str(PROJE_KOKU) not in sys.path:
    sys.path.insert(0, str(PROJE_KOKU))

from abdulrahman_tercih_ga_analiz.eylem_tercih_kromozomu import EylemTercihKromozomu
from ortak_veriler.strips_motoru import StripsMotoru


@dataclass
class TercihTabanliGAParametreleri:
    """Genetik algoritma hiperparametreleri."""

    populasyon_boyutu: int = 40
    nesil_sayisi: int = 101
    maksimum_adim: int = 40
    turnuva_boyutu: int = 3
    caprazlama_orani: float = 0.85
    mutasyon_orani: float = 0.25
    mutasyon_gucu: float = 0.35
    elit_sayisi: int = 2
    dongu_cezasi: float = 0.25


class TercihTabanliGAPlanlayici:
    """
    Eylem oncelik/tercih agirliklarini evrimlestiren GA planlayici.
    Uretilen tum planlar, secim yalnizca yasal eylemler icinden yapildigi icin
    daima gecerli (plan_gecerli_mi=True) olur.
    """

    def __init__(
        self,
        motor: StripsMotoru,
        parametreler: Optional[TercihTabanliGAParametreleri] = None,
    ) -> None:
        self.motor = motor
        self.parametreler = parametreler or TercihTabanliGAParametreleri()
        self.eylem_havuzu = list(self.motor.problem.gecerli_eylem_havuzu)

    def uygunluk_hesapla(self, cozum: Dict[str, Any]) -> float:
        """
        Cozum sozlugune gore uygunluk (fitness) skorunu hesaplar.
        Daha yuksek skor daha iyi cozum anlamina gelir.
        """
        toplam_hedef = max(1, len(self.motor.problem.hedef_durumu))
        eksik = cozum["eksik_hedef_sayisi"]
        tamamlanan_orani = (toplam_hedef - eksik) / toplam_hedef
        plan_uzunlugu = cozum["plan_uzunlugu"]

        if cozum["hedefe_ulasildi_mi"]:
            # Hedefe ulasan planlar yuksek taban puani alir; kisa plan daha cok odullendirilir
            return 1000.0 + (self.parametreler.maksimum_adim - plan_uzunlugu) * 5.0 - cozum["toplam_maliyet"]

        # Hedefe ulasilamadiysa tamamlanan hedef oranina gore kismi odul verilir
        return (tamamlanan_orani * 200.0) - (eksik * 40.0) - (plan_uzunlugu * 0.2)

    def _turnuva_secimi(
        self,
        degerlendirilmis: List[Tuple[EylemTercihKromozomu, float, Dict[str, Any]]],
        rng: random.Random,
    ) -> EylemTercihKromozomu:
        """Turnuva secimi ile bir ebeveyn kromozom dondurur."""
        k = min(self.parametreler.turnuva_boyutu, len(degerlendirilmis))
        adaylar = rng.sample(degerlendirilmis, k)
        kazanan = max(adaylar, key=lambda item: item[1])
        return kazanan[0]

    def coz(self, tohum: int = 42) -> Dict[str, Any]:
        """
        Verilen rastgelelik tohumu (seed) ile GA dongusunu calistirir ve
        ortak veri sozlesmesine uyumlu sonuc sozlugunu dondurur.
        """
        baslangic_zamani = time.perf_counter()
        rng = random.Random(tohum)
        p = self.parametreler

        # Baslangic populasyonunu olustur
        populasyon: List[EylemTercihKromozomu] = []
        for _ in range(p.populasyon_boyutu):
            birey = EylemTercihKromozomu.rastgele_olustur(self.eylem_havuzu, rng)
            birey.dongu_cezasi = p.dongu_cezasi
            populasyon.append(birey)

        en_iyi_skor = float("-inf")
        en_iyi_cozum: Optional[Dict[str, Any]] = None
        en_iyi_nesil = 0
        uygunluk_gecmisi: List[float] = []

        for nesil in range(1, p.nesil_sayisi + 1):
            degerlendirilmis: List[Tuple[EylemTercihKromozomu, float, Dict[str, Any]]] = []
            for birey in populasyon:
                cozum = birey.plana_coz(self.motor, maksimum_adim=p.maksimum_adim)
                skor = self.uygunluk_hesapla(cozum)
                degerlendirilmis.append((birey, skor, cozum))

            # Yuksek skordan dusuk skora sirala
            degerlendirilmis.sort(key=lambda item: item[1], reverse=True)
            nesil_en_iyi_birey, nesil_en_iyi_skor, nesil_en_iyi_cozum = degerlendirilmis[0]
            uygunluk_gecmisi.append(round(nesil_en_iyi_skor, 4))

            if nesil_en_iyi_skor > en_iyi_skor:
                en_iyi_skor = nesil_en_iyi_skor
                en_iyi_cozum = nesil_en_iyi_cozum
                en_iyi_nesil = nesil

            # Elit bireyleri yeni nesle dogrudan aktar
            yeni_populasyon: List[EylemTercihKromozomu] = [
                item[0].kopyala() for item in degerlendirilmis[: p.elit_sayisi]
            ]

            # Kalan bireyleri caprazlama ve mutasyon ile uret
            while len(yeni_populasyon) < p.populasyon_boyutu:
                ebeveyn1 = self._turnuva_secimi(degerlendirilmis, rng)
                ebeveyn2 = self._turnuva_secimi(degerlendirilmis, rng)

                if rng.random() < p.caprazlama_orani:
                    cocuk = ebeveyn1.caprazla(ebeveyn2, rng)
                else:
                    cocuk = ebeveyn1.kopyala()

                cocuk.mutasyon_uygula(
                    rng,
                    mutasyon_orani=p.mutasyon_orani,
                    mutasyon_gucu=p.mutasyon_gucu,
                )
                yeni_populasyon.append(cocuk)

            populasyon = yeni_populasyon

        assert en_iyi_cozum is not None
        egitim_suresi_sn = time.perf_counter() - baslangic_zamani
        cikarim_baslangici = time.perf_counter()
        son_simulasyon = self.motor.plani_simule_et(
            en_iyi_cozum["plan_adimlari"], hedefte_dur=False
        )
        cikarim_suresi_sn = time.perf_counter() - cikarim_baslangici
        if not son_simulasyon["plan_gecerli_mi"]:
            raise RuntimeError("Tercih GA nihai plani ortak STRIPS motorunda gecerli degil.")

        return {
            "algoritma": "TercihTabanliGAPlanlayici",
            "problem_id": self.motor.problem.problem_id,
            "alan_adi": self.motor.problem.alan_adi,
            "veri_seti_turu": self.motor.problem.veri_seti_turu,
            "tohum": tohum,
            "hedefe_ulasildi_mi": en_iyi_cozum["hedefe_ulasildi_mi"],
            "plan_gecerli_mi": en_iyi_cozum["plan_gecerli_mi"],
            "gecersiz_eylem_sayisi": en_iyi_cozum["gecersiz_eylem_sayisi"],
            "eksik_hedef_sayisi": en_iyi_cozum["eksik_hedef_sayisi"],
            "plan_uzunlugu": en_iyi_cozum["plan_uzunlugu"],
            "toplam_maliyet": en_iyi_cozum["toplam_maliyet"],
            "en_iyi_uygunluk": round(en_iyi_skor, 4),
            "en_iyi_nesil": en_iyi_nesil,
            "egitim_suresi_sn": round(egitim_suresi_sn, 6),
            "cikarim_suresi_sn": round(cikarim_suresi_sn, 6),
            "toplam_duvar_saati_sn": round(egitim_suresi_sn + cikarim_suresi_sn, 6),
            "plan_adimlari": en_iyi_cozum["plan_adimlari"],
        }


if __name__ == "__main__":
    ornek_dosya = PROJE_KOKU / "ortak_veriler" / "egitim" / "bloklar_01_kolay.json"
    motor = StripsMotoru.dosyadan_yukle(ornek_dosya)
    planlayici = TercihTabanliGAPlanlayici(motor)
    sonuc = planlayici.coz(tohum=42)

    print(f"[TEST] Algoritma: {sonuc['algoritma']}")
    print(f"[TEST] Problem: {sonuc['problem_id']}")
    print(f"[TEST] Hedefe ulasildi mi? -> {sonuc['hedefe_ulasildi_mi']}")
    print(f"[TEST] Plan gecerli mi? -> {sonuc['plan_gecerli_mi']}")
    print(f"[TEST] Plan uzunlugu -> {sonuc['plan_uzunlugu']}")
    print(f"[TEST] En iyi uygunluk -> {sonuc['en_iyi_uygunluk']} (Nesil: {sonuc['en_iyi_nesil']})")
    print(f"[TEST] Egitim sure (sn) -> {sonuc['egitim_suresi_sn']}")
    print(f"[TEST] Cikarim sure (sn) -> {sonuc['cikarim_suresi_sn']}")
    print(f"[TEST] Plan adimlari -> {sonuc['plan_adimlari']}")