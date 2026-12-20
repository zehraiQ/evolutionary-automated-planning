"""Yasal olmayan planlari reddetme, onarma ve yasal eylemlerle uretme stratejileri."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Sequence, Tuple

from ortak_veriler.strips_motoru import StripsMotoru


@dataclass(frozen=True)
class PlanIslemeSonucu:
    """Bir stratejinin urettigi plan ve dogrulama bilgileri."""

    plan_adimlari: Tuple[str, ...]
    plan_gecerli_mi: bool
    hedefe_ulasildi_mi: bool
    kabul_edildi_mi: bool
    degistirilen_eylem_sayisi: int = 0
    silinen_eylem_sayisi: int = 0


def _sonuc_olustur(
    motor: StripsMotoru,
    plan_adimlari: Sequence[str],
    kabul_edildi_mi: bool,
    degistirilen_eylem_sayisi: int = 0,
    silinen_eylem_sayisi: int = 0,
    yasal_olmasi_bekleniyor: bool = False,
) -> PlanIslemeSonucu:
    plan = tuple(plan_adimlari)
    simule_sonuc = motor.plani_simule_et(list(plan), hedefte_dur=False)
    if yasal_olmasi_bekleniyor and not simule_sonuc["plan_gecerli_mi"]:
        raise RuntimeError("Yasal plan uretim stratejisi gecersiz eylem olusturdu.")

    return PlanIslemeSonucu(
        plan_adimlari=plan,
        plan_gecerli_mi=simule_sonuc["plan_gecerli_mi"],
        hedefe_ulasildi_mi=simule_sonuc["hedefe_ulasildi_mi"],
        kabul_edildi_mi=kabul_edildi_mi,
        degistirilen_eylem_sayisi=degistirilen_eylem_sayisi,
        silinen_eylem_sayisi=silinen_eylem_sayisi,
    )


class Reddetme:
    """Gecersiz eylem iceren kromozomlari degistirmeden reddeder."""

    def __init__(self, motor: StripsMotoru) -> None:
        self.motor = motor

    def uygula(self, plan_adimlari: Sequence[str]) -> PlanIslemeSonucu:
        plan = tuple(plan_adimlari)
        simule_sonuc = self.motor.plani_simule_et(
            list(plan), hedefte_dur=False
        )
        return PlanIslemeSonucu(
            plan_adimlari=plan,
            plan_gecerli_mi=simule_sonuc["plan_gecerli_mi"],
            hedefe_ulasildi_mi=simule_sonuc["hedefe_ulasildi_mi"],
            kabul_edildi_mi=simule_sonuc["plan_gecerli_mi"],
        )


class Onarma:
    """Gecersiz adimlari, hedefe yaklastiran dusuk maliyetli yasal adimlarla degistirir."""

    def __init__(self, motor: StripsMotoru) -> None:
        self.motor = motor

    def uygula(self, plan_adimlari: Sequence[str]) -> PlanIslemeSonucu:
        durum = self.motor.problem.baslangic_durumu
        onarilmis_plan = []
        degistirilen = 0
        silinen = 0

        for onerilen_eylem in plan_adimlari:
            yasal_eylemler = self.motor.gecerli_eylemleri_getir(durum)
            if onerilen_eylem in yasal_eylemler:
                secilen_eylem = onerilen_eylem
            elif yasal_eylemler:
                secilen_eylem = min(
                    yasal_eylemler,
                    key=lambda eylem: self._onarim_puani(durum, eylem),
                )
                degistirilen += 1
            else:
                silinen += 1
                continue

            durum, basarili, _ = self.motor.uygula(durum, secilen_eylem)
            if not basarili:
                raise RuntimeError(
                    f"Yasal eylem listesinde uygulanamayan eylem bulundu: {secilen_eylem}"
                )
            onarilmis_plan.append(secilen_eylem)

        return _sonuc_olustur(
            self.motor,
            onarilmis_plan,
            kabul_edildi_mi=True,
            degistirilen_eylem_sayisi=degistirilen,
            silinen_eylem_sayisi=silinen,
            yasal_olmasi_bekleniyor=True,
        )

    def _onarim_puani(self, durum: frozenset[str], eylem: str) -> Tuple[int, float, str]:
        yeni_durum, basarili, maliyet = self.motor.uygula(durum, eylem)
        if not basarili:
            raise RuntimeError(f"Yasal olmayan onarim adayi: {eylem}")
        return (
            self.motor.eksik_hedef_sayisi(yeni_durum),
            maliyet,
            eylem,
        )


class SadeceGecerliUretim:
    """Kromozomlari kurarken ve mutate ederken yalnizca mevcut yasal eylemleri secer."""

    def __init__(self, motor: StripsMotoru) -> None:
        self.motor = motor

    def uret(self, uzunluk: int, tohum_seed: int) -> PlanIslemeSonucu:
        if uzunluk < 0:
            raise ValueError("Plan uzunlugu negatif olamaz.")

        rastgele = random.Random(tohum_seed)
        durum = self.motor.problem.baslangic_durumu
        plan = []
        for _ in range(uzunluk):
            yasal_eylemler = self.motor.gecerli_eylemleri_getir(durum)
            if not yasal_eylemler:
                break
            eylem = rastgele.choice(yasal_eylemler)
            durum, basarili, _ = self.motor.uygula(durum, eylem)
            if not basarili:
                raise RuntimeError(f"Yasal eylem uygulanamadi: {eylem}")
            plan.append(eylem)

        return _sonuc_olustur(
            self.motor,
            plan,
            kabul_edildi_mi=True,
            yasal_olmasi_bekleniyor=True,
        )

    def gecersiz_plan_yerine_uret(
        self, plan_adimlari: Sequence[str], tohum_seed: int
    ) -> PlanIslemeSonucu:
        """Gecersiz kromozomu onarmak yerine ayni uzunlukta yasal bir diziyle degistirir."""
        plan = tuple(plan_adimlari)
        simule_sonuc = self.motor.plani_simule_et(list(plan), hedefte_dur=False)
        if simule_sonuc["plan_gecerli_mi"]:
            raise ValueError("Yalnizca gecersiz planlar yasal uretimle degistirilebilir.")
        return self.uret(len(plan), tohum_seed)

    def mutasyon(
        self,
        plan_adimlari: Sequence[str],
        tohum_seed: int,
        mutasyon_indeksi: int | None = None,
    ) -> PlanIslemeSonucu:
        ebeveyn = tuple(plan_adimlari)
        ebeveyn_simulasyonu = self.motor.plani_simule_et(
            list(ebeveyn), hedefte_dur=False
        )
        if not ebeveyn_simulasyonu["plan_gecerli_mi"]:
            raise ValueError("Yasal uretim mutasyonu yalnizca yasal ebeveyn kabul eder.")

        rastgele = random.Random(tohum_seed)
        if mutasyon_indeksi is None:
            mutasyon_indeksi = rastgele.randrange(len(ebeveyn) + 1)
        if not 0 <= mutasyon_indeksi <= len(ebeveyn):
            raise ValueError("Mutasyon indeksi plan sinirlari disinda.")

        on_ek = list(ebeveyn[:mutasyon_indeksi])
        durum = self._durumu_hesapla(on_ek)
        yasal_eylemler = self.motor.gecerli_eylemleri_getir(durum)
        if not yasal_eylemler:
            return _sonuc_olustur(
                self.motor,
                on_ek,
                kabul_edildi_mi=True,
                silinen_eylem_sayisi=len(ebeveyn) - len(on_ek),
                yasal_olmasi_bekleniyor=True,
            )

        onceki_eylem = (
            ebeveyn[mutasyon_indeksi]
            if mutasyon_indeksi < len(ebeveyn)
            else None
        )
        alternatifler = [
            eylem for eylem in yasal_eylemler if eylem != onceki_eylem
        ]
        secenekler = alternatifler or yasal_eylemler
        yeni_plan = on_ek
        yeni_eylem = rastgele.choice(secenekler)
        durum, basarili, _ = self.motor.uygula(durum, yeni_eylem)
        if not basarili:
            raise RuntimeError(f"Yasal mutasyon eylemi uygulanamadi: {yeni_eylem}")
        yeni_plan.append(yeni_eylem)

        kalan_uzunluk = max(0, len(ebeveyn) - mutasyon_indeksi - 1)
        for _ in range(kalan_uzunluk):
            yasal_eylemler = self.motor.gecerli_eylemleri_getir(durum)
            if not yasal_eylemler:
                break
            eylem = rastgele.choice(yasal_eylemler)
            durum, basarili, _ = self.motor.uygula(durum, eylem)
            if not basarili:
                raise RuntimeError(f"Yasal mutasyon eylemi uygulanamadi: {eylem}")
            yeni_plan.append(eylem)

        ortak_uzunluk = min(len(ebeveyn), len(yeni_plan))
        degistirilen = sum(
            ebeveyn[indeks] != yeni_plan[indeks]
            for indeks in range(ortak_uzunluk)
        )
        silinen = max(0, len(ebeveyn) - len(yeni_plan))
        return _sonuc_olustur(
            self.motor,
            yeni_plan,
            kabul_edildi_mi=True,
            degistirilen_eylem_sayisi=degistirilen,
            silinen_eylem_sayisi=silinen,
            yasal_olmasi_bekleniyor=True,
        )

    def _durumu_hesapla(self, plan_adimlari: Sequence[str]) -> frozenset[str]:
        durum = self.motor.problem.baslangic_durumu
        for eylem in plan_adimlari:
            durum, basarili, _ = self.motor.uygula(durum, eylem)
            if not basarili:
                raise ValueError(f"Mutasyon on eki yasal degil: {eylem}")
        return durum
