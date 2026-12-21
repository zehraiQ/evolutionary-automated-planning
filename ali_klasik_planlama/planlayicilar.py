from collections import deque
import heapq
import random
import time
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

try:
    from .sembolik_motor import SembolikMotor
except ImportError:
    from sembolik_motor import SembolikMotor


def _sezgisel_hesapla(
    durum: FrozenSet[str],
    hedef: FrozenSet[str],
    motor: SembolikMotor,
) -> float:
    """Her eylem maliyeti ve hedef kazancına göre güvenli alt sınır hesabı."""
    eksik_sayisi = len(hedef - durum)
    if eksik_sayisi == 0:
        return 0.0

    eylemler = motor.motor.problem.eylemler
    en_kucuk_maliyet = min((eylem.maliyet for eylem in eylemler.values()), default=1.0)
    en_buyuk_hedef_kazanci = max(
        (len(eylem.eklenen_etkiler & hedef) for eylem in eylemler.values()),
        default=1,
    )
    en_buyuk_hedef_kazanci = max(1, en_buyuk_hedef_kazanci)
    gerekli_eylem_sayisi = (
        eksik_sayisi + en_buyuk_hedef_kazanci - 1
    ) // en_buyuk_hedef_kazanci
    return float(gerekli_eylem_sayisi * en_kucuk_maliyet)


class KlasikPlanlayici:
    """
    A* ve BFS destekli Klasik Deterministik Planlayıcı (US-1.2 & US-1.3).
    """

    def __init__(self, motor: SembolikMotor, algoritm: str = "astar") -> None:
        self.motor = motor
        self.algoritm = algoritm.lower()

    def planla(self, maks_dugum: int = 50000, zaman_asimi_sn: float = 10.0) -> Dict[str, Any]:
        baslangic_zamani = time.perf_counter()
        baslangic = self.motor.baslangic_durumu
        hedef = self.motor.hedef_durumu

        if self.motor.hedefe_ulasildi_mi(baslangic):
            return {
                "problem_id": self.motor.problem_id,
                "alan_adi": self.motor.alan_adi,
                "veri_seti_turu": self.motor.veri_seti_turu,
                "planlayici_adi": "KlasikPlanlayici",
                "kromozom_turu": "yok",
                "onarim_modu": "yok",
                "calistirma_no": 1,
                "tohum_seed": 42,
                "plan_gecerli_mi": True,
                "hedefe_ulasildi_mi": True,
                "plan_adimlari": [],
                "plan_uzunlugu": 0,
                "toplam_maliyet": 0.0,
                "gecersiz_eylem_sayisi": 0,
                "arama_emegi": 0,
                "egitim_suresi_sn": 0.0,
                "cikarim_suresi_sn": 0.0,
                "toplam_duvar_saati_sn": 0.0,
                "basarisizlik_nedeni": None,
            }

        ziyaret_edilen: Dict[FrozenSet[str], float] = {baslangic: 0.0}
        genisletilen_dugum = 0

        if self.algoritm == "bfs":
            kuyruk: deque[Tuple[FrozenSet[str], List[str], float]] = deque([(baslangic, [], 0.0)])
            while kuyruk:
                if time.perf_counter() - baslangic_zamani > zaman_asimi_sn:
                    return self._basarisiz_sonuc("Zaman asimi", genisletilen_dugum, baslangic_zamani)
                if genisletilen_dugum >= maks_dugum:
                    return self._basarisiz_sonuc("Maksimum dugum siniri asildi", genisletilen_dugum, baslangic_zamani)

                durum, yol, maliyet = kuyruk.popleft()
                genisletilen_dugum += 1

                for eylem in self.motor.gecerli_eylemleri_listele(durum):
                    yeni_durum, adim_maliyeti = self.motor.uygula(durum, eylem)
                    yeni_maliyet = maliyet + adim_maliyeti
                    yeni_yol = yol + [eylem]

                    if self.motor.hedefe_ulasildi_mi(yeni_durum):
                        return self._basarili_sonuc(yeni_yol, yeni_maliyet, genisletilen_dugum, baslangic_zamani)

                    if yeni_durum not in ziyaret_edilen:
                        ziyaret_edilen[yeni_durum] = yeni_maliyet
                        kuyruk.append((yeni_durum, yeni_yol, yeni_maliyet))

            return self._basarisiz_sonuc("Cozum uzayi tukendi", genisletilen_dugum, baslangic_zamani)

        # Varsayılan: A* Algoritması
        oncelik_kuyrugu: List[Tuple[float, int, FrozenSet[str], List[str], float]] = []
        sayac = 0
        h0 = _sezgisel_hesapla(baslangic, hedef, self.motor)
        heapq.heappush(oncelik_kuyrugu, (float(h0), sayac, baslangic, [], 0.0))

        while oncelik_kuyrugu:
            if time.perf_counter() - baslangic_zamani > zaman_asimi_sn:
                return self._basarisiz_sonuc("Zaman asimi", genisletilen_dugum, baslangic_zamani)
            if genisletilen_dugum >= maks_dugum:
                return self._basarisiz_sonuc("Maksimum dugum siniri asildi", genisletilen_dugum, baslangic_zamani)

            _, _, durum, yol, g_maliyet = heapq.heappop(oncelik_kuyrugu)
            genisletilen_dugum += 1

            if self.motor.hedefe_ulasildi_mi(durum):
                return self._basarili_sonuc(yol, g_maliyet, genisletilen_dugum, baslangic_zamani)

            for eylem in self.motor.gecerli_eylemleri_listele(durum):
                yeni_durum, adim_maliyeti = self.motor.uygula(durum, eylem)
                yeni_g = g_maliyet + adim_maliyeti

                if yeni_durum not in ziyaret_edilen or yeni_g < ziyaret_edilen[yeni_durum]:
                    ziyaret_edilen[yeni_durum] = yeni_g
                    sayac += 1
                    f_degeri = yeni_g + _sezgisel_hesapla(yeni_durum, hedef, self.motor)
                    heapq.heappush(oncelik_kuyrugu, (f_degeri, sayac, yeni_durum, yol + [eylem], yeni_g))

        return self._basarisiz_sonuc("Cozum uzayi tukendi", genisletilen_dugum, baslangic_zamani)

    def _basarili_sonuc(
        self, plan: List[str], maliyet: float, genisletilen: int, baslangic_zamani: float
    ) -> Dict[str, Any]:
        sure = round(time.perf_counter() - baslangic_zamani, 6)
        return {
            "problem_id": self.motor.problem_id,
            "alan_adi": self.motor.alan_adi,
            "veri_seti_turu": self.motor.veri_seti_turu,
            "planlayici_adi": "KlasikPlanlayici",
            "kromozom_turu": "yok",
            "onarim_modu": "yok",
            "calistirma_no": 1,
            "tohum_seed": 42,
            "plan_gecerli_mi": True,
            "hedefe_ulasildi_mi": True,
            "plan_adimlari": plan,
            "plan_uzunlugu": len(plan),
            "toplam_maliyet": round(maliyet, 2),
            "gecersiz_eylem_sayisi": 0,
            "arama_emegi": genisletilen,
            "egitim_suresi_sn": 0.0,
            "cikarim_suresi_sn": sure,
            "toplam_duvar_saati_sn": sure,
            "basarisizlik_nedeni": None,
        }

    def _basarisiz_sonuc(
        self, neden: str, genisletilen: int, baslangic_zamani: float
    ) -> Dict[str, Any]:
        sure = round(time.perf_counter() - baslangic_zamani, 6)
        return {
            "problem_id": self.motor.problem_id,
            "alan_adi": self.motor.alan_adi,
            "veri_seti_turu": self.motor.veri_seti_turu,
            "planlayici_adi": "KlasikPlanlayici",
            "kromozom_turu": "yok",
            "onarim_modu": "yok",
            "calistirma_no": 1,
            "tohum_seed": 42,
            "plan_gecerli_mi": False,
            "hedefe_ulasildi_mi": False,
            "plan_adimlari": [],
            "plan_uzunlugu": 0,
            "toplam_maliyet": 0.0,
            "gecersiz_eylem_sayisi": 0,
            "arama_emegi": genisletilen,
            "egitim_suresi_sn": 0.0,
            "cikarim_suresi_sn": sure,
            "toplam_duvar_saati_sn": sure,
            "basarisizlik_nedeni": neden,
        }


class RastgelePlanlayici:
    """
    Karşılaştırma amaçlı Rastgele Yürüyüş (Random Walk) taban çizgisi (US-1.4).
    """

    def __init__(self, motor: SembolikMotor, maks_adim: int = 40) -> None:
        self.motor = motor
        self.maks_adim = maks_adim

    def planla(self, calistirma_no: int = 1, tohum_seed: Optional[int] = None) -> Dict[str, Any]:
        baslangic_zamani = time.perf_counter()
        uretici = random.Random(tohum_seed)
        mevcut_durum = self.motor.baslangic_durumu
        secilen_eylemler: List[str] = []
        toplam_maliyet = 0.0
        gecersiz_eylem_sayisi = 0

        for _ in range(self.maks_adim):
            if self.motor.hedefe_ulasildi_mi(mevcut_durum):
                break
            gecerli_eylemler = self.motor.gecerli_eylemleri_listele(mevcut_durum)
            if not gecerli_eylemler:
                break
            eylem = uretici.choice(gecerli_eylemler)
            yeni_durum, basarili, maliyet = self.motor.motor.uygula(mevcut_durum, eylem)
            if not basarili:
                gecersiz_eylem_sayisi += 1
                break
            mevcut_durum = yeni_durum
            secilen_eylemler.append(eylem)
            toplam_maliyet += maliyet

        ulasildi = self.motor.hedefe_ulasildi_mi(mevcut_durum)
        sure = round(time.perf_counter() - baslangic_zamani, 6)
        plan_gecerli_mi = gecersiz_eylem_sayisi == 0

        return {
            "problem_id": self.motor.problem_id,
            "alan_adi": self.motor.alan_adi,
            "veri_seti_turu": self.motor.veri_seti_turu,
            "planlayici_adi": "RastgelePlanlayici",
            "kromozom_turu": "yok",
            "onarim_modu": "yok",
            "calistirma_no": calistirma_no,
            "tohum_seed": tohum_seed,
            "plan_gecerli_mi": plan_gecerli_mi,
            "hedefe_ulasildi_mi": ulasildi,
            "plan_adimlari": secilen_eylemler if ulasildi else [],
            "plan_uzunlugu": len(secilen_eylemler) if ulasildi else 0,
            "toplam_maliyet": round(toplam_maliyet, 2),
            "gecersiz_eylem_sayisi": gecersiz_eylem_sayisi,
            "arama_emegi": len(secilen_eylemler),
            "egitim_suresi_sn": 0.0,
            "cikarim_suresi_sn": sure,
            "toplam_duvar_saati_sn": sure,
            "basarisizlik_nedeni": None if ulasildi else "Rastgele yuruyus sirasinda hedefe ulasilamadi",
        }