"""DiziDegerlendirici icin ortak egitim problemlerini kullanan testler."""

import unittest

from zahraa_dizi_ga import DiziDegerlendirici


class DiziDegerlendiriciTestleri(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.degerlendiriciler = DiziDegerlendirici.egitim_problemlerini_yukle()

    def test_bloklar_egitim_plani_hedef_odulunu_ve_cezalari_hesaplar(self) -> None:
        degerlendirici = self.degerlendiriciler["bloklar_01_kolay"]
        plan = [
            "USTTEN_AL(A, B)",
            "MASAYA_KOY(A)",
            "YERDEN_AL(B)",
            "USTUNE_KOY(B, C)",
            "YERDEN_AL(A)",
            "USTUNE_KOY(A, B)",
        ]

        sonuc = degerlendirici.degerlendir(plan)

        self.assertTrue(sonuc["hedefe_ulasildi_mi"])
        self.assertTrue(sonuc["plan_gecerli_mi"])
        self.assertEqual(sonuc["toplam_maliyet"], 6.0)
        self.assertEqual(sonuc["uygunluk"], 88.0)
        self.assertEqual(degerlendirici.UygunlukHesapla(plan), 88.0)

    def test_depo_egitim_plani_maliyetleri_dogrulastirir(self) -> None:
        sonuc = self.degerlendiriciler["depo_01_kolay"].degerlendir(
            [
                "PAKET_AL(R1, Paket1, YuklemeAlani)",
                "GIT(R1, YuklemeAlani, Koridor1)",
                "GIT(R1, Koridor1, RafA)",
                "PAKET_BIRAK(R1, Paket1, RafA)",
            ]
        )

        self.assertTrue(sonuc["hedefe_ulasildi_mi"])
        self.assertTrue(sonuc["plan_gecerli_mi"])
        self.assertEqual(sonuc["toplam_maliyet"], 5.0)
        self.assertEqual(sonuc["uygunluk"], 91.0)

    def test_gecersiz_eylemi_ve_tum_adimlari_cezalandirir(self) -> None:
        sonuc = self.degerlendiriciler["bloklar_01_kolay"].degerlendir(
            ["USTTEN_AL(A, B)", "USTTEN_AL(A, B)"]
        )

        self.assertFalse(sonuc["plan_gecerli_mi"])
        self.assertEqual(sonuc["gecersiz_eylem_sayisi"], 1)
        self.assertEqual(sonuc["plan_uzunlugu"], 2)
        self.assertEqual(sonuc["toplam_maliyet"], 1.0)
        self.assertEqual(sonuc["uygunluk"], -13.0)

    def test_hedef_sonrasi_yasal_adim_da_simule_edilir(self) -> None:
        degerlendirici = self.degerlendiriciler["bloklar_01_kolay"]
        plan = [
            "USTTEN_AL(A, B)",
            "MASAYA_KOY(A)",
            "YERDEN_AL(B)",
            "USTUNE_KOY(B, C)",
            "YERDEN_AL(A)",
            "USTUNE_KOY(A, B)",
            "USTTEN_AL(A, B)",
        ]

        sonuc = degerlendirici.degerlendir(plan)

        self.assertFalse(sonuc["hedefe_ulasildi_mi"])
        self.assertEqual(sonuc["plan_uzunlugu"], 7)
        self.assertEqual(sonuc["toplam_maliyet"], 7.0)


if __name__ == "__main__":
    unittest.main()
