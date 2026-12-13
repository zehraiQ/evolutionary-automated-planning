"""Kisitsiz GA kromozom ve operator testleri."""

import random
import unittest

from zahraa_dizi_ga import (
    Caprazlama,
    DiziDegerlendirici,
    EylemDizisiKromozomu,
    KisitsizDiziGAPlanlayici,
    Mutasyon,
)


class KisitsizDiziGATestleri(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.degerlendirici = DiziDegerlendirici.egitim_problemlerini_yukle()[
            "bloklar_01_kolay"
        ]

    def test_operatorler_eylemlerin_on_kosullarini_onarmaz(self) -> None:
        gecersiz_eylem = "MASAYA_KOY(A)"
        ebeveyn = EylemDizisiKromozomu((gecersiz_eylem,))
        diger_ebeveyn = EylemDizisiKromozomu(("YERDEN_AL(B)",))

        cocuklar = Caprazlama(
            ebeveyn, diger_ebeveyn, random.Random(12), azami_uzunluk=8
        )
        degismemis = Mutasyon(
            ebeveyn,
            self.degerlendirici.motor.problem.gecerli_eylem_havuzu,
            random.Random(12),
            mutasyon_orani=0.0,
            azami_uzunluk=8,
        )

        self.assertIn(gecersiz_eylem, cocuklar[0].eylemler + cocuklar[1].eylemler)
        self.assertEqual(degismemis, ebeveyn)
        self.assertFalse(
            self.degerlendirici.degerlendir(list(degismemis.eylemler))[
                "plan_gecerli_mi"
            ]
        )

    def test_seed_ayni_oldugunda_arama_tekrarlanabilir(self) -> None:
        planlayici = KisitsizDiziGAPlanlayici(
            self.degerlendirici,
            populasyon_buyuklugu=8,
            nesil_sayisi=3,
            azami_dizi_uzunlugu=8,
        )

        ilk = planlayici.planla(73)
        ikinci = planlayici.planla(73)

        self.assertEqual(ilk["kromozom"], ikinci["kromozom"])
        self.assertEqual(
            ilk["degerlendirme"]["uygunluk"],
            ikinci["degerlendirme"]["uygunluk"],
        )
        self.assertEqual(ilk["arama_emegi"], 32)
        self.assertLessEqual(ilk["gecersiz_aday_sayisi"], ilk["arama_emegi"])
        self.assertLessEqual(
            ilk["gecersiz_aday_sayisi"], ilk["basarisiz_aday_sayisi"]
        )
        self.assertLessEqual(ilk["basarisiz_aday_sayisi"], ilk["arama_emegi"])
        self.assertAlmostEqual(
            ilk["gecersiz_aday_yuzdesi"],
            100.0 * ilk["gecersiz_aday_sayisi"] / ilk["arama_emegi"],
        )
        self.assertAlmostEqual(
            ilk["basarisiz_aday_yuzdesi"],
            100.0 * ilk["basarisiz_aday_sayisi"] / ilk["arama_emegi"],
        )


if __name__ == "__main__":
    unittest.main()
