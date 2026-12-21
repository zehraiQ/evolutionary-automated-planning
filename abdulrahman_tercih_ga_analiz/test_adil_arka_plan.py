import unittest

from abdulrahman_tercih_ga_analiz.tercih_tabanli_ga import TercihTabanliGAParametreleri
from zahraa_dizi_ga.kisitsiz_dizi_ga import KisitsizDiziGAPlanlayici
from zahraa_dizi_ga.dizi_degerlendirici import DiziDegerlendirici
from ortak_veriler.strips_motoru import StripsMotoru
from pathlib import Path


class AdilButceTestleri(unittest.TestCase):
    def test_dizi_ve_tercih_ga_varsayilan_degerlendirme_butcesi_esit(self):
        tercih = TercihTabanliGAParametreleri()
        self.assertEqual(
            tercih.populasyon_boyutu * tercih.nesil_sayisi,
            4040,
        )

        kok = Path(__file__).resolve().parent.parent
        motor = StripsMotoru.dosyadan_yukle(
            kok / "ortak_veriler" / "egitim" / "bloklar_01_kolay.json"
        )
        dizi = KisitsizDiziGAPlanlayici(
            DiziDegerlendirici(motor),
            populasyon_buyuklugu=40,
            nesil_sayisi=100,
        )
        test_butcesi = dizi.populasyon_buyuklugu * (dizi.nesil_sayisi + 1)
        tercih_butcesi = tercih.populasyon_boyutu * tercih.nesil_sayisi
        self.assertEqual(test_butcesi, tercih_butcesi)


if __name__ == "__main__":
    unittest.main()
