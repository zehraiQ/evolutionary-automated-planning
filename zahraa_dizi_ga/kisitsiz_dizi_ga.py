"""Onarim yapmadan eylem dizileri uzerinde genetik arama."""

from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

from .dizi_degerlendirici import DiziDegerlendirici


@dataclass(frozen=True)
class EylemDizisiKromozomu:
    """Grounded eylemlerden olusan, degismez bir kromozom."""

    eylemler: Tuple[str, ...]

    @classmethod
    def rasgele_olustur(
        cls,
        eylem_havuzu: List[str],
        azami_uzunluk: int,
        rastgele: random.Random,
    ) -> EylemDizisiKromozomu:
        if not eylem_havuzu:
            raise ValueError("Kromozom olusturmak icin eylem havuzu bos olamaz.")
        if azami_uzunluk < 1:
            raise ValueError("Azami kromozom uzunlugu en az 1 olmalidir.")

        uzunluk = rastgele.randint(1, azami_uzunluk)
        return cls(tuple(rastgele.choice(eylem_havuzu) for _ in range(uzunluk)))


def Caprazlama(
    ebeveyn_1: EylemDizisiKromozomu,
    ebeveyn_2: EylemDizisiKromozomu,
    rastgele: random.Random,
    azami_uzunluk: int,
) -> Tuple[EylemDizisiKromozomu, EylemDizisiKromozomu]:
    """Iki diziyi tek kesim noktasinda caprazlar; eylemleri onarmaz."""
    kesim_1 = rastgele.randint(0, len(ebeveyn_1.eylemler))
    kesim_2 = rastgele.randint(0, len(ebeveyn_2.eylemler))
    cocuk_1 = ebeveyn_1.eylemler[:kesim_1] + ebeveyn_2.eylemler[kesim_2:]
    cocuk_2 = ebeveyn_2.eylemler[:kesim_2] + ebeveyn_1.eylemler[kesim_1:]
    return (
        EylemDizisiKromozomu(cocuk_1[:azami_uzunluk]),
        EylemDizisiKromozomu(cocuk_2[:azami_uzunluk]),
    )


def Mutasyon(
    kromozom: EylemDizisiKromozomu,
    eylem_havuzu: List[str],
    rastgele: random.Random,
    mutasyon_orani: float,
    azami_uzunluk: int,
) -> EylemDizisiKromozomu:
    """Eylem degistirme, ekleme veya silme mutasyonu uygular; on kosul denetlemez."""
    if not eylem_havuzu:
        raise ValueError("Mutasyon icin eylem havuzu bos olamaz.")

    eylemler = list(kromozom.eylemler)
    for indeks, eylem in enumerate(eylemler):
        if rastgele.random() < mutasyon_orani:
            eylemler[indeks] = rastgele.choice(eylem_havuzu)

    if rastgele.random() < mutasyon_orani:
        secenekler = ["degistir"]
        if eylemler:
            secenekler.append("sil")
        if len(eylemler) < azami_uzunluk:
            secenekler.append("ekle")

        islem = rastgele.choice(secenekler)
        if islem == "sil":
            del eylemler[rastgele.randrange(len(eylemler))]
        elif islem == "ekle":
            konum = rastgele.randrange(len(eylemler) + 1)
            eylemler.insert(konum, rastgele.choice(eylem_havuzu))
        elif eylemler:
            eylemler[rastgele.randrange(len(eylemler))] = rastgele.choice(eylem_havuzu)
        elif len(eylemler) < azami_uzunluk:
            eylemler.append(rastgele.choice(eylem_havuzu))

    return EylemDizisiKromozomu(tuple(eylemler[:azami_uzunluk]))


class KisitsizDiziGAPlanlayici:
    """Eylem dizilerini GA ile arar; yalnizca fitness icin sembolik simulasyon yapar."""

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
        self.eylem_havuzu = degerlendirici.motor.problem.gecerli_eylem_havuzu
        if not self.eylem_havuzu:
            raise ValueError("Planlama problemi icin eylem havuzu bos olamaz.")

        self.populasyon_buyuklugu = populasyon_buyuklugu
        self.nesil_sayisi = nesil_sayisi
        self.caprazlama_orani = caprazlama_orani
        self.mutasyon_orani = mutasyon_orani
        self.turnuva_buyuklugu = min(max(2, turnuva_buyuklugu), populasyon_buyuklugu)
        varsayilan_uzunluk = max(12, len(degerlendirici.motor.problem.nesneler) * 4 + 4)
        self.azami_dizi_uzunlugu = (
            varsayilan_uzunluk
            if azami_dizi_uzunlugu is None
            else azami_dizi_uzunlugu
        )
        if self.azami_dizi_uzunlugu < 1:
            raise ValueError("Azami dizi uzunlugu en az 1 olmalidir.")

    def planla(self, tohum_seed: int) -> Dict[str, Any]:
        """Tek bir seed ile GA calistirir ve en iyi kromozom ile deney olcumlerini verir."""
        baslangic_zamani = time.perf_counter()
        rastgele = random.Random(tohum_seed)
        degerlendirme_onbellegi: Dict[Tuple[str, ...], Dict[str, Any]] = {}
        aday_sayisi = 0
        gecersiz_aday_sayisi = 0
        basarisiz_aday_sayisi = 0

        def uygunlugu_hesapla(kromozom: EylemDizisiKromozomu) -> float:
            nonlocal aday_sayisi, gecersiz_aday_sayisi, basarisiz_aday_sayisi
            aday_sayisi += 1
            anahtar = kromozom.eylemler
            if anahtar not in degerlendirme_onbellegi:
                degerlendirme_onbellegi[anahtar] = self.degerlendirici.degerlendir(
                    list(anahtar)
                )
            sonuc = degerlendirme_onbellegi[anahtar]
            if not sonuc["plan_gecerli_mi"]:
                gecersiz_aday_sayisi += 1
            if not sonuc["plan_gecerli_mi"] or not sonuc["hedefe_ulasildi_mi"]:
                basarisiz_aday_sayisi += 1
            return sonuc["uygunluk"]

        populasyon = [
            EylemDizisiKromozomu.rasgele_olustur(
                self.eylem_havuzu, self.azami_dizi_uzunlugu, rastgele
            )
            for _ in range(self.populasyon_buyuklugu)
        ]
        uygunluklar = [uygunlugu_hesapla(kromozom) for kromozom in populasyon]

        for _ in range(self.nesil_sayisi):
            en_iyi_indeks = max(range(len(populasyon)), key=uygunluklar.__getitem__)
            yeni_populasyon = [populasyon[en_iyi_indeks]]

            while len(yeni_populasyon) < self.populasyon_buyuklugu:
                ebeveyn_1 = self._turnuvadan_sec(populasyon, uygunluklar, rastgele)
                ebeveyn_2 = self._turnuvadan_sec(populasyon, uygunluklar, rastgele)
                if rastgele.random() < self.caprazlama_orani:
                    cocuk_1, cocuk_2 = Caprazlama(
                        ebeveyn_1,
                        ebeveyn_2,
                        rastgele,
                        self.azami_dizi_uzunlugu,
                    )
                else:
                    cocuk_1, cocuk_2 = ebeveyn_1, ebeveyn_2

                yeni_populasyon.append(
                    Mutasyon(
                        cocuk_1,
                        self.eylem_havuzu,
                        rastgele,
                        self.mutasyon_orani,
                        self.azami_dizi_uzunlugu,
                    )
                )
                if len(yeni_populasyon) < self.populasyon_buyuklugu:
                    yeni_populasyon.append(
                        Mutasyon(
                            cocuk_2,
                            self.eylem_havuzu,
                            rastgele,
                            self.mutasyon_orani,
                            self.azami_dizi_uzunlugu,
                        )
                    )

            populasyon = yeni_populasyon
            uygunluklar = [uygunlugu_hesapla(kromozom) for kromozom in populasyon]

        en_iyi_indeks = max(range(len(populasyon)), key=uygunluklar.__getitem__)
        en_iyi_kromozom = populasyon[en_iyi_indeks]
        en_iyi_degerlendirme = degerlendirme_onbellegi[en_iyi_kromozom.eylemler]
        toplam_sure = time.perf_counter() - baslangic_zamani

        return {
            "kromozom": en_iyi_kromozom,
            "degerlendirme": en_iyi_degerlendirme,
            "arama_emegi": aday_sayisi,
            "benzersiz_degerlendirme_sayisi": len(degerlendirme_onbellegi),
            "gecersiz_aday_sayisi": gecersiz_aday_sayisi,
            "gecersiz_aday_yuzdesi": (
                100.0 * gecersiz_aday_sayisi / aday_sayisi if aday_sayisi else 0.0
            ),
            "basarisiz_aday_sayisi": basarisiz_aday_sayisi,
            "basarisiz_aday_yuzdesi": (
                100.0 * basarisiz_aday_sayisi / aday_sayisi if aday_sayisi else 0.0
            ),
            "calisma_suresi_sn": toplam_sure,
        }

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
