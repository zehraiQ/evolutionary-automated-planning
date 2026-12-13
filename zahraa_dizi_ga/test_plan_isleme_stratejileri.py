"""Plan isleme stratejilerinin STRIPS yasaligini korudugunu dogrular."""

import unittest

from zahraa_dizi_ga import (
    DiziDegerlendirici,
    Onarma,
    Reddetme,
    SadeceGecerliUretim,
)


class PlanIslemeStratejileriTestleri(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.motor = DiziDegerlendirici.egitim_problemlerini_yukle()[
            "bloklar_01_kolay"
        ].motor

    def test_reddetme_gecersiz_kromozomu_degistirmeden_dislar(self) -> None:
        plan = ["MASAYA_KOY(A)"]

        sonuc = Reddetme(self.motor).uygula(plan)

        self.assertEqual(sonuc.plan_adimlari, tuple(plan))
        self.assertFalse(sonuc.plan_gecerli_mi)
        self.assertFalse(sonuc.kabul_edildi_mi)

    def test_reddetme_yasal_kromozomu_kabul_eder(self) -> None:
        sonuc = Reddetme(self.motor).uygula(["USTTEN_AL(A, B)"])

        self.assertTrue(sonuc.plan_gecerli_mi)
        self.assertTrue(sonuc.kabul_edildi_mi)

    def test_onarma_gecersiz_adimi_yasal_eylemle_degistirir(self) -> None:
        sonuc = Onarma(self.motor).uygula(["MASAYA_KOY(A)"])

        self.assertTrue(sonuc.plan_gecerli_mi)
        self.assertTrue(sonuc.kabul_edildi_mi)
        self.assertEqual(sonuc.degistirilen_eylem_sayisi, 1)
        self.assertEqual(
            sonuc.plan_adimlari,
            ("USTTEN_AL(A, B)",),
        )

    def test_sadece_yasal_uretim_ve_mutasyon_yasal_kalir(self) -> None:
        strateji = SadeceGecerliUretim(self.motor)
        ebeveyn = ["USTTEN_AL(A, B)", "MASAYA_KOY(A)"]

        uretilen = strateji.uret(12, tohum_seed=44)
        mutate_edilen = strateji.mutasyon(
            ebeveyn,
            tohum_seed=44,
            mutasyon_indeksi=0,
        )

        self.assertTrue(uretilen.plan_gecerli_mi)
        self.assertTrue(mutate_edilen.plan_gecerli_mi)
        self.assertTrue(
            self.motor.plani_simule_et(
                list(uretilen.plan_adimlari), hedefte_dur=False
            )["plan_gecerli_mi"]
        )
        self.assertTrue(
            self.motor.plani_simule_et(
                list(mutate_edilen.plan_adimlari), hedefte_dur=False
            )["plan_gecerli_mi"]
        )

    def test_sadece_yasal_mutasyon_gecersiz_ebeveyni_kabul_etmez(self) -> None:
        with self.assertRaises(ValueError):
            SadeceGecerliUretim(self.motor).mutasyon(
                ["MASAYA_KOY(A)"],
                tohum_seed=1,
            )

    def test_sadece_yasal_uretim_gecersiz_kromozomu_yeni_diziyle_degistirir(self) -> None:
        sonuc = SadeceGecerliUretim(self.motor).gecersiz_plan_yerine_uret(
            ["MASAYA_KOY(A)"],
            tohum_seed=12,
        )

        self.assertTrue(sonuc.plan_gecerli_mi)
        with self.assertRaises(ValueError):
            SadeceGecerliUretim(self.motor).gecersiz_plan_yerine_uret(
                ["USTTEN_AL(A, B)"],
                tohum_seed=12,
            )


if __name__ == "__main__":
    unittest.main()
