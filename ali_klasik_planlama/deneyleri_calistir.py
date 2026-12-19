from pathlib import Path
from typing import Any, Dict, List

from planlayicilar import KlasikPlanlayici, RastgelePlanlayici
from problem_uretici import tum_problem_dosyalarini_getir, zor_test_dosyalarini_getir
from sembolik_motor import SembolikMotorSarmalayici, sonuclari_json_kaydet

KLASOR_DIZINI = Path(__file__).resolve().parent


def deneyleri_yurut() -> None:
    tum_dosyalar = tum_problem_dosyalarini_getir()
    klasik_sonuclar: List[Dict[str, Any]] = []
    rastgele_sonuclar: List[Dict[str, Any]] = []

    print(f"Toplam {len(tum_dosyalar)} problem dosyasi uzerinde deneyler baslatiliyor...\n")

    for dosya_yolu in tum_dosyalar:
        motor = SembolikMotorSarmalayici(dosya_yolu)

        # 1. Klasik A* Planlayıcı Deneyi
        klasik_planlayici = KlasikPlanlayici(motor, algoritm="astar")
        k_sonuc = klasik_planlayici.planla()
        klasik_sonuclar.append(k_sonuc)

        durum_metni = "BASARILI" if k_sonuc["basarili_mi"] else "BASARISIZ"
        print(
            f"[Klasik A*] {k_sonuc['problem_id']} ({k_sonuc['veri_seti_turu']}): "
            f"{durum_metni} | Adim: {k_sonuc['adim_sayisi']} | "
            f"Dugum: {k_sonuc['genisletilen_dugum']} | Sure: {k_sonuc['cikarim_suresi_sn']}s"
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
        motor = SembolikMotorSarmalayici(z_dosya)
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
    sonuclari_json_kaydet(klasik_sonuclar, KLASOR_DIZINI / "klasik_sonuclar.json")
    sonuclari_json_kaydet(rastgele_sonuclar, KLASOR_DIZINI / "rastgele_sonuclar.json")
    sonuclari_json_kaydet(zor_test_raporu, KLASOR_DIZINI / "zor_testler.json")

    print("\nTum deneyler tamamlandi ve JSON raporlari kaydedildi:")
    print(f"- {KLASOR_DIZINI / 'klasik_sonuclar.json'}")
    print(f"- {KLASOR_DIZINI / 'rastgele_sonuclar.json'}")
    print(f"- {KLASOR_DIZINI / 'zor_testler.json'}")


if __name__ == "__main__":
    deneyleri_yurut()