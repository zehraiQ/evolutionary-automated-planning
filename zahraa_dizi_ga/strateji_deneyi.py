"""Uc plan isleme stratejisini gecersiz plan ornekleriyle karsilastirir."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Dict, List

from ortak_veriler.strips_motoru import StripsMotoru

from .plan_isleme_stratejileri import Onarma, Reddetme, SadeceGecerliUretim


_KOK_DIZIN = Path(__file__).resolve().parents[1]
_ORTAK_VERILER_DIZINI = _KOK_DIZIN / "ortak_veriler"
_SONUC_DOSYASI = (
    Path(__file__).resolve().parent
    / "sonuclar"
    / "strateji_karsilastirmasi.json"
)
_GECERSIZ_PLAN_SAYISI = 20
_TOHUM_SEED = 2300


def _problem_dosyalari() -> List[Path]:
    dosyalar = sorted(
        dosya
        for veri_turu in ("egitim", "test")
        for dosya in (_ORTAK_VERILER_DIZINI / veri_turu).glob("*.json")
    )
    if not dosyalar:
        raise FileNotFoundError(f"Problem dosyasi bulunamadi: {_ORTAK_VERILER_DIZINI}")
    return dosyalar


def _gecersiz_plan_ornekleri_uret(
    motor: StripsMotoru, adet: int, tohum_seed: int
) -> List[List[str]]:
    rastgele = random.Random(tohum_seed)
    havuz = motor.problem.gecerli_eylem_havuzu
    en_uzun = max(4, len(motor.problem.nesneler) * 2)
    planlar: List[List[str]] = []
    gorulenler = set()
    deneme_sayisi = 0

    while len(planlar) < adet and deneme_sayisi < 10000:
        deneme_sayisi += 1
        plan = [
            rastgele.choice(havuz)
            for _ in range(rastgele.randint(1, en_uzun))
        ]
        anahtar = tuple(plan)
        if anahtar in gorulenler:
            continue
        gorulenler.add(anahtar)
        if motor.plani_simule_et(plan, hedefte_dur=False)["gecersiz_eylem_sayisi"]:
            planlar.append(plan)

    if len(planlar) != adet:
        raise RuntimeError(
            f"{adet} farkli gecersiz plan uretilemedi; bulunan: {len(planlar)}"
        )
    return planlar


def _oran(pay: int, payda: int) -> float:
    return 100.0 * pay / payda if payda else 0.0


def deneyleri_calistir() -> Dict[str, Any]:
    problem_sonuclari: List[Dict[str, Any]] = []
    strateji_toplamlari: Dict[str, Dict[str, int]] = {
        ad: {
            "gecersiz_girdi_sayisi": 0,
            "gecerli_cikti_sayisi": 0,
            "reddedilen_sayi": 0,
            "gecersizden_gecerliye_donusum_sayisi": 0,
        }
        for ad in ("Reddetme", "Onarma", "SadeceGecerliUretim")
    }

    for problem_no, dosya in enumerate(_problem_dosyalari()):
        motor = StripsMotoru.dosyadan_yukle(dosya)
        problem = motor.problem
        gecersiz_planlar = _gecersiz_plan_ornekleri_uret(
            motor,
            _GECERSIZ_PLAN_SAYISI,
            _TOHUM_SEED + problem_no,
        )
        stratejiler = {
            "Reddetme": Reddetme(motor),
            "Onarma": Onarma(motor),
            "SadeceGecerliUretim": SadeceGecerliUretim(motor),
        }

        for strateji_adi, strateji in stratejiler.items():
            gecerli_cikti_sayisi = 0
            reddedilen_sayi = 0
            donusum_sayisi = 0

            for plan_no, plan in enumerate(gecersiz_planlar):
                if strateji_adi == "Reddetme":
                    sonuc = strateji.uygula(plan)
                elif strateji_adi == "Onarma":
                    sonuc = strateji.uygula(plan)
                else:
                    sonuc = strateji.gecersiz_plan_yerine_uret(
                        plan,
                        tohum_seed=_TOHUM_SEED + problem_no * 100 + plan_no,
                    )

                if sonuc.plan_gecerli_mi:
                    gecerli_cikti_sayisi += 1
                    donusum_sayisi += 1
                if not sonuc.kabul_edildi_mi:
                    reddedilen_sayi += 1

            problem_sonuclari.append(
                {
                    "problem_id": problem.problem_id,
                    "veri_seti_turu": problem.veri_seti_turu,
                    "strateji": strateji_adi,
                    "gecersiz_girdi_sayisi": len(gecersiz_planlar),
                    "gecerli_cikti_sayisi": gecerli_cikti_sayisi,
                    "gecerli_cikti_orani_yuzde": _oran(
                        gecerli_cikti_sayisi, len(gecersiz_planlar)
                    ),
                    "gecersizden_gecerliye_donusum_sayisi": donusum_sayisi,
                    "gecersizden_gecerliye_donusum_orani_yuzde": _oran(
                        donusum_sayisi, len(gecersiz_planlar)
                    ),
                    "reddedilen_sayi": reddedilen_sayi,
                    "reddetme_orani_yuzde": _oran(
                        reddedilen_sayi, len(gecersiz_planlar)
                    ),
                }
            )

            toplam = strateji_toplamlari[strateji_adi]
            toplam["gecersiz_girdi_sayisi"] += len(gecersiz_planlar)
            toplam["gecerli_cikti_sayisi"] += gecerli_cikti_sayisi
            toplam["reddedilen_sayi"] += reddedilen_sayi
            toplam["gecersizden_gecerliye_donusum_sayisi"] += donusum_sayisi

    genel_ozet = []
    for strateji_adi, toplam in strateji_toplamlari.items():
        adet = toplam["gecersiz_girdi_sayisi"]
        genel_ozet.append(
            {
                "strateji": strateji_adi,
                **toplam,
                "gecerli_cikti_orani_yuzde": _oran(
                    toplam["gecerli_cikti_sayisi"], adet
                ),
                "gecersizden_gecerliye_donusum_orani_yuzde": _oran(
                    toplam["gecersizden_gecerliye_donusum_sayisi"], adet
                ),
                "reddetme_orani_yuzde": _oran(toplam["reddedilen_sayi"], adet),
            }
        )

    sonuc: Dict[str, Any] = {
        "deney_ayarlari": {
            "problem_sayisi": len(_problem_dosyalari()),
            "gecersiz_plan_ornegi_problem_basina": _GECERSIZ_PLAN_SAYISI,
            "tohum_seed_baz": _TOHUM_SEED,
            "toplam_gecersiz_girdi": _GECERSIZ_PLAN_SAYISI
            * len(_problem_dosyalari()),
            "simulasyon": "ortak StripsMotoru.plani_simule_et(hedefte_dur=False)",
        },
        "genel_ozet": genel_ozet,
        "problem_bazli_sonuclar": problem_sonuclari,
    }
    _SONUC_DOSYASI.parent.mkdir(parents=True, exist_ok=True)
    with _SONUC_DOSYASI.open("w", encoding="utf-8") as dosya:
        json.dump(sonuc, dosya, ensure_ascii=False, indent=2)

    for ozet in genel_ozet:
        print(
            f"{ozet['strateji']}: yasal cikti "
            f"%{ozet['gecerli_cikti_orani_yuzde']:.2f}, donusum "
            f"%{ozet['gecersizden_gecerliye_donusum_orani_yuzde']:.2f}, "
            f"reddetme %{ozet['reddetme_orani_yuzde']:.2f}"
        )
    print(f"Sonuclar: {_SONUC_DOSYASI}")
    return sonuc


if __name__ == "__main__":
    deneyleri_calistir()
