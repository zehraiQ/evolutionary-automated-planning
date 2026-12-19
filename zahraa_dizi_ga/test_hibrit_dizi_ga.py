"""Hibrit planlayicinin arama, onarim ve sure olcumlerini test eder."""

import unittest

from zahraa_dizi_ga import DiziDegerlendirici, HibritDiziGAPlanlayici


class HibritDiziGATestleri(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.degerlendirici = DiziDegerlendirici.egitim_problemlerini_yukle()[
            "bloklar_01_kolay"
        ]

    def test_arama_is_yuku_ve_sureler_ayri_raporlanir(self) -> None:
        planlayici = HibritDiziGAPlanlayici(
            self.degerlendirici,
            populasyon_buyuklugu=8,
            nesil_sayisi=3,
            azami_dizi_uzunlugu=8,
        )

        sonuc = planlayici.planla(tohum_seed=57)

        self.assertEqual(sonuc["arama_emegi"], 32)
        self.assertGreaterEqual(sonuc["egitim_suresi_sn"], 0.0)
        self.assertGreaterEqual(sonuc["cikarim_suresi_sn"], 0.0)
        self.assertEqual(
            sonuc["toplam_duvar_saati_sn"],
            sonuc["egitim_suresi_sn"] + sonuc["cikarim_suresi_sn"],
        )
        self.assertTrue(sonuc["simulasyon"]["plan_gecerli_mi"])


if __name__ == "__main__":
    unittest.main()
