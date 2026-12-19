"""Hibrit Dizi GA'yi ortak veri dizinlerindeki tum problemlerde calistirir."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Tuple

from ortak_veriler.strips_motoru import sonuclari_json_kaydet

from .dizi_degerlendirici import DiziDegerlendirici
from .hibrit_dizi_ga import HibritDiziGAPlanlayici


_KOK_DIZIN = Path(__file__).resolve().parents[1]
_ORTAK_VERILER_DIZINI = _KOK_DIZIN / "ortak_veriler"
_SONUC_DOSYASI = (
    Path(__file__).resolve().parent
    / "sonuclar"
    / "hibrit_dizi_ga_sonuclar.json"
)
_VERI_KLASORLERI = ("egitim", "test", "zor_testler")
_TOHUM_SEEDLER = tuple(range(42, 52))
_POPULASYON_BUYUKLUGU = 40
_NESIL_SAYISI = 100


def problem_dosyalari() -> List[Tuple[Path, str]]:
    """egitim, test ve varsa zor_testler altindaki JSON problemlerini bulur."""
    bulunanlar = [
        (dosya, veri_turu)
        for veri_turu in _VERI_KLASORLERI
        for dosya in sorted((_ORTAK_VERILER_DIZINI / veri_turu).glob("*.json"))
    ]
    if not bulunanlar:
        raise FileNotFoundError(f"STRIPS problemi bulunamadi: {_ORTAK_VERILER_DIZINI}")
    return bulunanlar


def deneyleri_calistir() -> List[Dict[str, Any]]:
    """Her problem icin 10 bagimsiz seed calistirip sonuclari kaydeder."""
    sonuclar: List[Dict[str, Any]] = []
    for problem_dosyasi, veri_turu in problem_dosyalari():
        degerlendirici = DiziDegerlendirici.dosyadan_yukle(problem_dosyasi)
        problem = degerlendirici.motor.problem
        planlayici = HibritDiziGAPlanlayici(
            degerlendirici,
            populasyon_buyuklugu=_POPULASYON_BUYUKLUGU,
            nesil_sayisi=_NESIL_SAYISI,
        )

        for calistirma_no, tohum_seed in enumerate(_TOHUM_SEEDLER, start=1):
            deney = planlayici.planla(tohum_seed)
            kromozom = deney["kromozom"]
            simulasyon = deney["simulasyon"]
            if not simulasyon["hedefe_ulasildi_mi"]:
                basarisizlik_nedeni = (
                    f"{_NESIL_SAYISI} nesil sonunda hedef duruma ulasilamadi "
                    f"(en iyi uygunluk: {deney['uygunluk']:.2f})."
                )
            else:
                basarisizlik_nedeni = None

            sonuclar.append(
                {
                    "problem_id": problem.problem_id,
                    "alan_adi": problem.alan_adi,
                    "veri_seti_turu": veri_turu,
                    "planlayici_adi": "HibritDiziGAPlanlayici",
                    "kromozom_turu": "EylemDizisiKromozomu",
                    "onarim_modu": "Onarma+SadeceGecerliUretim",
                    "calistirma_no": calistirma_no,
                    "tohum_seed": tohum_seed,
                    "plan_gecerli_mi": simulasyon["plan_gecerli_mi"],
                    "hedefe_ulasildi_mi": simulasyon["hedefe_ulasildi_mi"],
                    "plan_adimlari": list(kromozom.eylemler),
                    "plan_uzunlugu": len(kromozom.eylemler),
                    "toplam_maliyet": simulasyon["toplam_maliyet"],
                    "gecersiz_eylem_sayisi": simulasyon["gecersiz_eylem_sayisi"],
                    "arama_emegi": deney["arama_emegi"],
                    "egitim_suresi_sn": deney["egitim_suresi_sn"],
                    "cikarim_suresi_sn": deney["cikarim_suresi_sn"],
                    "toplam_duvar_saati_sn": deney["toplam_duvar_saati_sn"],
                    "basarisizlik_nedeni": basarisizlik_nedeni,
                    "uygunluk": deney["uygunluk"],
                    "populasyon_buyuklugu": _POPULASYON_BUYUKLUGU,
                    "nesil_sayisi": _NESIL_SAYISI,
                    "onarilan_gecersiz_kromozom_sayisi": deney[
                        "onarilan_gecersiz_kromozom_sayisi"
                    ],
                    "onarilan_eylem_sayisi": deney["onarilan_eylem_sayisi"],
                    "yasal_mutasyon_sayisi": deney["yasal_mutasyon_sayisi"],
                }
            )

    sonuclari_json_kaydet(sonuclar, _SONUC_DOSYASI)
    _ozeti_yazdir(sonuclar)
    return sonuclar


def _ozeti_yazdir(sonuclar: List[Dict[str, Any]]) -> None:
    toplam = len(sonuclar)
    hedef_sayisi = sum(sonuc["hedefe_ulasildi_mi"] for sonuc in sonuclar)
    gecersiz = sum(not sonuc["plan_gecerli_mi"] for sonuc in sonuclar)
    ortalama_egitim = (
        sum(sonuc["egitim_suresi_sn"] for sonuc in sonuclar) / toplam
        if toplam
        else 0.0
    )
    ortalama_cikarim = (
        sum(sonuc["cikarim_suresi_sn"] for sonuc in sonuclar) / toplam
        if toplam
        else 0.0
    )
    print(f"Kaydedilen calistirma: {toplam}")
    print(f"Hedefe ulasan: {hedef_sayisi}/{toplam}; gecersiz plan: {gecersiz}")
    print(f"Ortalama egitim: {ortalama_egitim:.6f} sn")
    print(f"Ortalama cikarim: {ortalama_cikarim:.6f} sn")
    print(f"Toplam fitness degerlendirmesi: {sum(s['arama_emegi'] for s in sonuclar)}")
    print(f"Sonuclar: {_SONUC_DOSYASI}")


if __name__ == "__main__":
    deneyleri_calistir()
