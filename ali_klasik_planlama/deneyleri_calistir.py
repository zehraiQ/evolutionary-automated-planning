from pathlib import Path
from typing import Any, Dict, List

try:
    from .planlayicilar import KlasikPlanlayici, RastgelePlanlayici
    from .problem_uretici import tum_problem_dosyalarini_getir, zor_test_dosyalarini_getir
    from .sembolik_motor import SembolikMotor, sonuclari_json_kaydet
except ImportError:
    from planlayicilar import KlasikPlanlayici, RastgelePlanlayici
    from problem_uretici import tum_problem_dosyalarini_getir, zor_test_dosyalarini_getir
    from sembolik_motor import SembolikMotor, sonuclari_json_kaydet

KLASOR_DIZINI = Path(__file__).resolve().parent


def deneyleri_yurut() -> None:
    try:
        from .problem_uretici import ProblemUretici
        ProblemUretici().tum_zor_testleri_uret(KLASOR_DIZINI.parent / "ortak_veriler" / "zor_testler")
    except ImportError:
        from problem_uretici import ProblemUretici
        ProblemUretici().tum_zor_testleri_uret(KLASOR_DIZINI.parent / "ortak_veriler" / "zor_testler")

    tum_dosyalar = tum_problem_dosyalarini_getir()
    klasik_sonuclar: List[Dict[str, Any]] = []
    rastgele_sonuclar: List[Dict[str, Any]] = []

    print(f"Toplam {len(tum_dosyalar)} problem dosyasi uzerinde deneyler baslatiliyor...\n")

    for dosya_yolu in tum_dosyalar:
        motor = SembolikMotor(dosya_yolu)

        # 1. Klasik A* Planlayıcı Deneyi
        klasik_planlayici = KlasikPlanlayici(motor, algoritm="astar")
        k_sonuc = klasik_planlayici.planla()
        klasik_sonuclar.append(k_sonuc)

        durum_metni = "BASARILI" if k_sonuc["hedefe_ulasildi_mi"] else "BASARISIZ"
        print(
            f"[Klasik A*] {k_sonuc['problem_id']} ({k_sonuc['veri_seti_turu']}): "
            f"{durum_metni} | Adim: {k_sonuc['plan_uzunlugu']} | "
            f"Dugum: {k_sonuc['arama_emegi']} | Sure: {k_sonuc['cikarim_suresi_sn']}s"
        )

        # 2. Rastgele Planlayıcı (10 Farklı Tohum / Seed)
        basari_sayisi = 0
        for seed in range(1, 11):
            r_planlayici = RastgelePlanlayici(motor, maks_adim=40)
            r_sonuc = r_planlayici.planla(calistirma_no=seed, tohum_seed=seed)
            rastgele_sonuclar.append(r_sonuc)
            if r_sonuc["hedefe_ulasildi_mi"]:
                basari_sayisi += 1

        print(f"   -> [Rastgele] {motor.problem_id} -> 10 tohumda basari orani: {basari_sayisi}/10")

    # 3. Zor Test Senaryoları Analizi (US-1.5)
    zor_dosyalar = zor_test_dosyalarini_getir()
    zor_test_raporu: List[Dict[str, Any]] = []
    for z_dosya in zor_dosyalar:
        motor = SembolikMotor(z_dosya)
        bfs_planlayici = KlasikPlanlayici(motor, algoritm="bfs")
        astar_planlayici = KlasikPlanlayici(motor, algoritm="astar")

        bfs_sonuc = bfs_planlayici.planla(maks_dugum=50000, zaman_asimi_sn=10.0)
        astar_sonuc = astar_planlayici.planla(maks_dugum=50000, zaman_asimi_sn=10.0)

        zor_test_raporu.append(
            {
                "problem_id": motor.problem_id,
                "alan_adi": motor.alan_adi,
                "bfs_sonuc": bfs_sonuc,
                "astar_sonuc": astar_sonuc,
            }
        )

    # Sonuçları JSON olarak kaydet (Önce liste, sonra dosya yolu)
    sonuclar_dizini = KLASOR_DIZINI / "sonuclar"
    sonuclari_json_kaydet(klasik_sonuclar, sonuclar_dizini / "klasik_sonuclar.json")
    sonuclari_json_kaydet(rastgele_sonuclar, sonuclar_dizini / "rastgele_sonuclar.json")
    sonuclari_json_kaydet(zor_test_raporu, KLASOR_DIZINI / "zor_testler.json")
    sembolik_dogrulama: List[Dict[str, Any]] = []
    for dosya_yolu in [
        KLASOR_DIZINI.parent / "ortak_veriler" / "egitim" / "bloklar_01_kolay.json",
        KLASOR_DIZINI.parent / "ortak_veriler" / "test" / "bloklar_02_orta.json",
    ]:
        motor = SembolikMotor(dosya_yolu)
        gecersiz_eylem = next(
            eylem
            for eylem in motor.motor.problem.gecerli_eylem_havuzu
            if not motor.gecerli_mi(motor.baslangic_durumu, eylem)
        )
        _, gecersiz_basarili, gecersiz_maliyet = motor.motor.uygula(
            motor.baslangic_durumu, gecersiz_eylem
        )
        sembolik_dogrulama.append(
            {
                "problem_id": motor.problem_id,
                "gecersiz_eylem": gecersiz_eylem,
                "gecersiz_eylem_reddedildi_mi": not gecersiz_basarili,
                "gecersiz_eylem_maliyeti": gecersiz_maliyet,
            }
        )
    sonuclari_json_kaydet(
        sembolik_dogrulama,
        sonuclar_dizini / "sembolik_dogrulama_sonuclari.json",
    )

    print("\nTum deneyler tamamlandi ve JSON raporlari kaydedildi:")
    print(f"- {sonuclar_dizini / 'klasik_sonuclar.json'}")
    print(f"- {sonuclar_dizini / 'rastgele_sonuclar.json'}")
    print(f"- {KLASOR_DIZINI / 'zor_testler.json'}")


if __name__ == "__main__":
    deneyleri_yurut()