"""Tum ortak STRIPS problemlerinde kisitsiz GA deneylerini calistirir."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from ortak_veriler.strips_motoru import sonuclari_json_kaydet

from .dizi_degerlendirici import DiziDegerlendirici
from .kisitsiz_dizi_ga import KisitsizDiziGAPlanlayici


_KOK_DIZIN = Path(__file__).resolve().parents[1]
_ORTAK_VERILER_DIZINI = _KOK_DIZIN / "ortak_veriler"
_SONUC_DOSYASI = Path(__file__).resolve().parent / "sonuclar" / "kisitsiz_ga_sonuclar.json"
_TOHUM_SEEDLER = tuple(range(42, 52))
_POPULASYON_BUYUKLUGU = 40
_NESIL_SAYISI = 100


def tum_problemleri_yukle() -> List[Path]:
    """Egitim, test ve zor_testler dizinlerindeki tum JSON problemlerini listeler."""
    dosyalar = sorted(
        dosya
        for veri_turu in ("egitim", "test", "zor_testler")
        for dosya in (_ORTAK_VERILER_DIZINI / veri_turu).glob("*.json")
    )
    if not dosyalar:
        raise FileNotFoundError(f"STRIPS problemi bulunamadi: {_ORTAK_VERILER_DIZINI}")
    return dosyalar


def deneyleri_calistir() -> List[Dict[str, Any]]:
    """Tum problemleri 10 bagimsiz seed ile calistirip sozlesme uyumlu kaydeder."""
    sonuclar: List[Dict[str, Any]] = []
    for problem_dosyasi in tum_problemleri_yukle():
        degerlendirici = DiziDegerlendirici.dosyadan_yukle(problem_dosyasi)
        problem = degerlendirici.motor.problem
        planlayici = KisitsizDiziGAPlanlayici(
            degerlendirici,
            populasyon_buyuklugu=_POPULASYON_BUYUKLUGU,
            nesil_sayisi=_NESIL_SAYISI,
        )

        for calistirma_no, tohum_seed in enumerate(_TOHUM_SEEDLER, start=1):
            deney = planlayici.planla(tohum_seed)
            kromozom = deney["kromozom"]
            degerlendirme = deney["degerlendirme"]
            if degerlendirme["gecersiz_eylem_sayisi"]:
                basarisizlik_nedeni = "Plan gecersiz eylem iceriyor."
            elif not degerlendirme["hedefe_ulasildi_mi"]:
                basarisizlik_nedeni = "Hedef duruma ulasilamadi."
            else:
                basarisizlik_nedeni = None

            sonuclar.append(
                {
                    "problem_id": problem.problem_id,
                    "alan_adi": problem.alan_adi,
                    "veri_seti_turu": problem.veri_seti_turu,
                    "planlayici_adi": "KisitsizDiziGAPlanlayici",
                    "kromozom_turu": "EylemDizisiKromozomu",
                    "onarim_modu": "yok",
                    "calistirma_no": calistirma_no,
                    "tohum_seed": tohum_seed,
                    "plan_gecerli_mi": degerlendirme["plan_gecerli_mi"],
                    "hedefe_ulasildi_mi": degerlendirme["hedefe_ulasildi_mi"],
                    "plan_adimlari": list(kromozom.eylemler),
                    "plan_uzunlugu": len(kromozom.eylemler),
                    "toplam_maliyet": degerlendirme["toplam_maliyet"],
                    "gecersiz_eylem_sayisi": degerlendirme["gecersiz_eylem_sayisi"],
                    "arama_emegi": deney["arama_emegi"],
                    "egitim_suresi_sn": 0.0,
                    "cikarim_suresi_sn": deney["calisma_suresi_sn"],
                    "toplam_duvar_saati_sn": deney["calisma_suresi_sn"],
                    "basarisizlik_nedeni": basarisizlik_nedeni,
                    "populasyon_buyuklugu": _POPULASYON_BUYUKLUGU,
                    "nesil_sayisi": _NESIL_SAYISI,
                    "benzersiz_degerlendirme_sayisi": deney[
                        "benzersiz_degerlendirme_sayisi"
                    ],
                    "aday_plan_sayisi": deney["arama_emegi"],
                    "gecersiz_aday_sayisi": deney["gecersiz_aday_sayisi"],
                    "gecersiz_aday_yuzdesi": deney["gecersiz_aday_yuzdesi"],
                    "basarisiz_aday_sayisi": deney["basarisiz_aday_sayisi"],
                    "basarisiz_aday_yuzdesi": deney["basarisiz_aday_yuzdesi"],
                }
            )

    sonuclari_json_kaydet(sonuclar, _SONUC_DOSYASI)
    _ozeti_yazdir(sonuclar)
    return sonuclar


def _ozeti_yazdir(sonuclar: List[Dict[str, Any]]) -> None:
    toplam_aday = sum(sonuc["aday_plan_sayisi"] for sonuc in sonuclar)
    gecersiz_aday = sum(sonuc["gecersiz_aday_sayisi"] for sonuc in sonuclar)
    basarisiz_aday = sum(sonuc["basarisiz_aday_sayisi"] for sonuc in sonuclar)
    gecersiz_en_iyi = sum(not sonuc["plan_gecerli_mi"] for sonuc in sonuclar)
    basarisiz_en_iyi = sum(
        not sonuc["plan_gecerli_mi"] or not sonuc["hedefe_ulasildi_mi"]
        for sonuc in sonuclar
    )
    hedefe_ulasan = sum(sonuc["hedefe_ulasildi_mi"] for sonuc in sonuclar)
    aday_orani = 100.0 * gecersiz_aday / toplam_aday if toplam_aday else 0.0
    aday_basarisiz_orani = (
        100.0 * basarisiz_aday / toplam_aday if toplam_aday else 0.0
    )
    en_iyi_orani = 100.0 * gecersiz_en_iyi / len(sonuclar) if sonuclar else 0.0
    en_iyi_basarisiz_orani = (
        100.0 * basarisiz_en_iyi / len(sonuclar) if sonuclar else 0.0
    )
    hedef_orani = 100.0 * hedefe_ulasan / len(sonuclar) if sonuclar else 0.0

    print(f"Kaydedilen calistirma: {len(sonuclar)}")
    print(
        f"Degerlendirilen adaylar: {toplam_aday}; gecersiz aday: {gecersiz_aday} "
        f"(%{aday_orani:.2f})"
    )
    print(
        f"Basarisiz adaylar (gecersiz veya hedefe ulasamayan): {basarisiz_aday} "
        f"(%{aday_basarisiz_orani:.2f})"
    )
    print(
        f"En iyi planlarda gecersiz: {gecersiz_en_iyi}/{len(sonuclar)} "
        f"(%{en_iyi_orani:.2f}); basarisiz: {basarisiz_en_iyi}/{len(sonuclar)} "
        f"(%{en_iyi_basarisiz_orani:.2f}); hedefe ulasma: %{hedef_orani:.2f}"
    )
    print(f"Sonuclar: {_SONUC_DOSYASI}")


if __name__ == "__main__":
    deneyleri_calistir()
