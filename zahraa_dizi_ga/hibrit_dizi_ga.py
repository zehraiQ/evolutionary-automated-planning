"""Yasal plan uretimi ve plan onarimini genetik aramayla birlestirir."""

from __future__ import annotations

import random
import time
from typing import Any, Dict, List

from .dizi_degerlendirici import DiziDegerlendirici
from .kisitsiz_dizi_ga import Caprazlama, EylemDizisiKromozomu
from .plan_isleme_stratejileri import Onarma, SadeceGecerliUretim


class HibritDiziGAPlanlayici:
    """Yasal bireyler uretir, caprazlama sonuclarini onarir ve fitness ile arar."""

    def __init__(
        self,
        degerlendirici: DiziDegerlendirici,
        populasyon_buyuklugu: int = 40,
        nesil_sayisi: int = 100,
        caprazlama_orani: float = 0.8,
        mutasyon_orani: float = 0.15,
        turnuva_buyuklugu: int = 3,
        azami_dizi_uzunlugu: int | None = None,
    ) -> None:
        if populasyon_buyuklugu < 2:
            raise ValueError("Populasyon buyuklugu en az 2 olmalidir.")
        if nesil_sayisi < 0:
            raise ValueError("Nesil sayisi negatif olamaz.")
        if not 0.0 <= caprazlama_orani <= 1.0:
            raise ValueError("Caprazlama orani 0 ile 1 arasinda olmalidir.")
        if not 0.0 <= mutasyon_orani <= 1.0:
            raise ValueError("Mutasyon orani 0 ile 1 arasinda olmalidir.")

        self.degerlendirici = degerlendirici
        self.motor = degerlendirici.motor
        self.onarma = Onarma(self.motor)
        self.yasal_uretim = SadeceGecerliUretim(self.motor)
        self.populasyon_buyuklugu = populasyon_buyuklugu
        self.nesil_sayisi = nesil_sayisi
        self.caprazlama_orani = caprazlama_orani
        self.mutasyon_orani = mutasyon_orani
        self.turnuva_buyuklugu = min(max(2, turnuva_buyuklugu), populasyon_buyuklugu)
        varsayilan_uzunluk = max(12, len(self.motor.problem.nesneler) * 4 + 4)
        self.azami_dizi_uzunlugu = (
            varsayilan_uzunluk
            if azami_dizi_uzunlugu is None
            else azami_dizi_uzunlugu
        )
        if self.azami_dizi_uzunlugu < 1:
            raise ValueError("Azami dizi uzunlugu en az 1 olmalidir.")

    def planla(self, tohum_seed: int) -> Dict[str, Any]:
        """Bir seed ile evrimsel egitimi ve son plan cikarimini ayri surelerle olcer."""
        rastgele = random.Random(tohum_seed)
        arama_emegi = 0
        onarilan_gecersiz_kromozom_sayisi = 0
        onarilan_eylem_sayisi = 0
        yasal_mutasyon_sayisi = 0
        egitim_baslangici = time.perf_counter()

        populasyon = [
            self._yasal_kromozom_uret(rastgele)
            for _ in range(self.populasyon_buyuklugu)
        ]
        uygunluklar = [
            self._uygunluk_hesapla(kromozom) for kromozom in populasyon
        ]
        arama_emegi += len(populasyon)

        for _ in range(self.nesil_sayisi):
            en_iyi_indeks = max(range(len(populasyon)), key=uygunluklar.__getitem__)
            yeni_populasyon = [populasyon[en_iyi_indeks]]

            while len(yeni_populasyon) < self.populasyon_buyuklugu:
                ebeveyn_1 = self._turnuvadan_sec(populasyon, uygunluklar, rastgele)
                ebeveyn_2 = self._turnuvadan_sec(populasyon, uygunluklar, rastgele)
                if rastgele.random() < self.caprazlama_orani:
                    cocuklar = Caprazlama(
                        ebeveyn_1,
                        ebeveyn_2,
                        rastgele,
                        self.azami_dizi_uzunlugu,
                    )
                else:
                    cocuklar = (ebeveyn_1, ebeveyn_2)

                for cocuk in cocuklar:
                    if len(yeni_populasyon) >= self.populasyon_buyuklugu:
                        break

                    onarim_oncesi = self.motor.plani_simule_et(
                        list(cocuk.eylemler), hedefte_dur=False
                    )
                    if not onarim_oncesi["plan_gecerli_mi"]:
                        onarilan_gecersiz_kromozom_sayisi += 1

                    onarim_sonucu = self.onarma.uygula(cocuk.eylemler)
                    if not onarim_sonucu.plan_gecerli_mi:
                        raise RuntimeError("Plan onarma gecersiz bir yavru uretti.")
                    onarilan_eylem_sayisi += (
                        onarim_sonucu.degistirilen_eylem_sayisi
                        + onarim_sonucu.silinen_eylem_sayisi
                    )
                    yeni_kromozom = EylemDizisiKromozomu(
                        onarim_sonucu.plan_adimlari
                    )

                    if rastgele.random() < self.mutasyon_orani:
                        mutasyon_indeksi = (
                            rastgele.randrange(len(yeni_kromozom.eylemler))
                            if yeni_kromozom.eylemler
                            else 0
                        )
                        mutasyon_sonucu = self.yasal_uretim.mutasyon(
                            yeni_kromozom.eylemler,
                            tohum_seed=rastgele.getrandbits(64),
                            mutasyon_indeksi=mutasyon_indeksi,
                        )
                        if not mutasyon_sonucu.plan_gecerli_mi:
                            raise RuntimeError(
                                "Yasal mutasyon gecersiz bir yavru uretti."
                            )
                        yeni_kromozom = EylemDizisiKromozomu(
                            mutasyon_sonucu.plan_adimlari
                        )
                        yasal_mutasyon_sayisi += 1

                    yeni_populasyon.append(yeni_kromozom)

            populasyon = yeni_populasyon
            uygunluklar = [
                self._uygunluk_hesapla(kromozom) for kromozom in populasyon
            ]
            arama_emegi += len(populasyon)

        egitim_suresi = time.perf_counter() - egitim_baslangici
        en_iyi_indeks = max(range(len(populasyon)), key=uygunluklar.__getitem__)
        en_iyi_kromozom = populasyon[en_iyi_indeks]
        en_iyi_uygunluk = uygunluklar[en_iyi_indeks]

        cikarim_baslangici = time.perf_counter()
        son_simulasyon = self.motor.plani_simule_et(
            list(en_iyi_kromozom.eylemler), hedefte_dur=False
        )
        cikarim_suresi = time.perf_counter() - cikarim_baslangici
        if not son_simulasyon["plan_gecerli_mi"]:
            raise RuntimeError("Hibrit planlayici son planda gecersiz eylem buldu.")

        return {
            "kromozom": en_iyi_kromozom,
            "uygunluk": en_iyi_uygunluk,
            "simulasyon": son_simulasyon,
            "arama_emegi": arama_emegi,
            "egitim_suresi_sn": egitim_suresi,
            "cikarim_suresi_sn": cikarim_suresi,
            "toplam_duvar_saati_sn": egitim_suresi + cikarim_suresi,
            "onarilan_gecersiz_kromozom_sayisi": onarilan_gecersiz_kromozom_sayisi,
            "onarilan_eylem_sayisi": onarilan_eylem_sayisi,
            "yasal_mutasyon_sayisi": yasal_mutasyon_sayisi,
        }

    def _yasal_kromozom_uret(
        self, rastgele: random.Random
    ) -> EylemDizisiKromozomu:
        uzunluk = rastgele.randint(1, self.azami_dizi_uzunlugu)
        sonuc = self.yasal_uretim.uret(
            uzunluk,
            tohum_seed=rastgele.getrandbits(64),
        )
        return EylemDizisiKromozomu(sonuc.plan_adimlari)

    def _uygunluk_hesapla(self, kromozom: EylemDizisiKromozomu) -> float:
        return self.degerlendirici.UygunlukHesapla(list(kromozom.eylemler))

    def _turnuvadan_sec(
        self,
        populasyon: List[EylemDizisiKromozomu],
        uygunluklar: List[float],
        rastgele: random.Random,
    ) -> EylemDizisiKromozomu:
        aday_indeksleri = rastgele.sample(
            range(len(populasyon)), self.turnuva_buyuklugu
        )
        kazanan_indeksi = max(
            aday_indeksleri, key=lambda indeks: uygunluklar[indeks]
        )
        return populasyon[kazanan_indeksi]
