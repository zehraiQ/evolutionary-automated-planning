import unittest
import heapq
from pathlib import Path

from ali_klasik_planlama.planlayicilar import _sezgisel_hesapla
from ali_klasik_planlama.sembolik_motor import SembolikMotor


class AstarHeuristicTestleri(unittest.TestCase):
    def test_heuristic_her_problemde_klasik_optimal_maliyetten_kucuk_esit(self):
        kok = Path(__file__).resolve().parent.parent
        for dosya in sorted((kok / "ortak_veriler").glob("*/*.json")):
            motor = SembolikMotor(dosya)
            durum = motor.baslangic_durumu
            hedef = motor.hedef_durumu

            ulasilabilir = {durum}
            gecisler = {}
            kuyruk = [(durum)]
            while kuyruk:
                mevcut = kuyruk.pop()
                gecisler[mevcut] = []
                for eylem in motor.gecerli_eylemleri_listele(mevcut):
                    yeni, maliyet = motor.uygula(mevcut, eylem)
                    gecisler[mevcut].append((yeni, maliyet))
                    if yeni not in ulasilabilir:
                        ulasilabilir.add(yeni)
                        kuyruk.append(yeni)

            ters_gecisler = {durum: [] for durum in ulasilabilir}
            hedef_durumlar = []
            for kaynak, gecis_listesi in gecisler.items():
                if motor.motor.hedefe_ulasildi_mi(kaynak):
                    hedef_durumlar.append(kaynak)
                for yeni_durum, maliyet in gecis_listesi:
                    ters_gecisler[yeni_durum].append((kaynak, maliyet))
            for kaynak in ulasilabilir:
                if motor.motor.hedefe_ulasildi_mi(kaynak):
                    hedef_durumlar.append(kaynak)

            hedef_durumlar = list(set(hedef_durumlar))
            self.assertTrue(hedef_durumlar, dosya.name)

            hedefe_uzaklik = {hedef_durum: 0.0 for hedef_durum in hedef_durumlar}
            dijkstra = [(0.0, hedef_durum) for hedef_durum in hedef_durumlar]
            heapq.heapify(dijkstra)
            while dijkstra:
                maliyet, mevcut = heapq.heappop(dijkstra)
                if maliyet != hedefe_uzaklik[mevcut]:
                    continue
                for onceki, gecis_maliyeti in ters_gecisler[mevcut]:
                    toplam = maliyet + gecis_maliyeti
                    if toplam < hedefe_uzaklik.get(onceki, float("inf")):
                        hedefe_uzaklik[onceki] = toplam
                        heapq.heappush(dijkstra, (toplam, onceki))

            for mevcut in ulasilabilir:
                h = _sezgisel_hesapla(mevcut, hedef, motor)
                optimal = hedefe_uzaklik.get(mevcut)
                self.assertIsNotNone(optimal, f"{dosya.name}: {mevcut}")
                self.assertLessEqual(h, optimal, f"{dosya.name}: {mevcut}")


if __name__ == "__main__":
    unittest.main()
