"""
Ortak STRIPS Sembolik Planlama Motoru (ortak_veriler/strips_motoru.py)

Bu modul, JSON formatindaki STRIPS planlama problemlerini okur, eylem semalarini
somutlastirir (grounding), durum gecislerini uygular ve tum ekip uyelerinin
(Ali, Zahraa, Abdul Rahman) planlayicilari icin ortak calisma altyapisi saglar.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import AbstractSet, Any, Dict, FrozenSet, List, Tuple


@dataclass(frozen=True)
class SomutEylem:
    """Parametreleri yerlestirilmis (grounded) tek bir STRIPS eylemini temsil eder."""

    ad: str
    on_kosullar: FrozenSet[str]
    eklenen_etkiler: FrozenSet[str]
    silinen_etkiler: FrozenSet[str]
    maliyet: float


@dataclass
class StripsProblemi:
    """JSON dosyasindan yuklenen STRIPS planlama probleminin tum verilerini tutar."""

    problem_id: str
    alan_adi: str
    zorluk_seviyesi: str
    veri_seti_turu: str
    nesneler: List[str]
    baslangic_durumu: FrozenSet[str]
    hedef_durumu: FrozenSet[str]
    eylemler: Dict[str, SomutEylem]
    gecerli_eylem_havuzu: List[str]


class StripsMotoru:
    """
    STRIPS planlama kurallarini yuruten temel sembolik motor.
    Durumlar degismez kume (frozenset) olarak islenir; bu sayede arama agaclarinda
    ve genetik algoritma populasyonlarinda hizli ve guvenli kopyalama saglanir.
    """

    def __init__(self, problem: StripsProblemi) -> None:
        self.problem = problem

    @classmethod
    def dosyadan_yukle(cls, dosya_yolu: str | Path) -> StripsMotoru:
        """Verilen JSON problem dosyasini okur ve hazir bir StripsMotoru dondurur."""
        yol = Path(dosya_yolu)
        with yol.open("r", encoding="utf-8") as dosya:
            veri = json.load(dosya)

        semalar: Dict[str, Dict[str, Any]] = {
            sema["eylem_adi"]: sema for sema in veri["eylem_semalari"]
        }

        somut_eylemler: Dict[str, SomutEylem] = {}
        for eylem_metni in veri["gecerli_eylem_havuzu"]:
            eylem_adi, argumanlar = cls._eylem_metnini_ayristir(eylem_metni)
            if eylem_adi not in semalar:
                raise ValueError(f"Tanimsiz eylem semasi: {eylem_adi}")

            sema = semalar[eylem_adi]
            parametreler = sema["parametreler"]
            if len(parametreler) != len(argumanlar):
                raise ValueError(
                    f"Parametre sayisi uyusmuyor: {eylem_metni} icin {len(parametreler)} bekleniyordu."
                )

            eslesme = dict(zip(parametreler, argumanlar))
            on_kosullar = frozenset(
                cls._parametre_yerlestir(kosul, eslesme) for kosul in sema["on_kosullar"]
            )
            eklenen_etkiler = frozenset(
                cls._parametre_yerlestir(etki, eslesme) for etki in sema["eklenen_etkiler"]
            )
            silinen_etkiler = frozenset(
                cls._parametre_yerlestir(etki, eslesme) for etki in sema["silinen_etkiler"]
            )

            somut_eylemler[eylem_metni] = SomutEylem(
                ad=eylem_metni,
                on_kosullar=on_kosullar,
                eklenen_etkiler=eklenen_etkiler,
                silinen_etkiler=silinen_etkiler,
                maliyet=float(sema.get("maliyet", 1.0)),
            )

        problem = StripsProblemi(
            problem_id=veri["problem_id"],
            alan_adi=veri["alan_adi"],
            zorluk_seviyesi=veri["zorluk_seviyesi"],
            veri_seti_turu=veri["veri_seti_turu"],
            nesneler=list(veri["nesneler"]),
            baslangic_durumu=frozenset(veri["baslangic_durumu"]),
            hedef_durumu=frozenset(veri["hedef_durumu"]),
            eylemler=somut_eylemler,
            gecerli_eylem_havuzu=list(veri["gecerli_eylem_havuzu"]),
        )
        return cls(problem)

    @staticmethod
    def _eylem_metnini_ayristir(eylem_metni: str) -> Tuple[str, List[str]]:
        """Ornek: 'USTTEN_AL(A, B)' -> ('USTTEN_AL', ['A', 'B'])"""
        eslesme = re.match(r"^([A-Za-z0-9_]+)\((.*)\)$", eylem_metni.strip())
        if not eslesme:
            raise ValueError(f"Gecersiz eylem formati: {eylem_metni}")
        eylem_adi = eslesme.group(1)
        ham_argumanlar = eslesme.group(2).strip()
        if not ham_argumanlar:
            return eylem_adi, []
        argumanlar = [parca.strip() for parca in ham_argumanlar.split(",")]
        return eylem_adi, argumanlar

    @staticmethod
    def _parametre_yerlestir(onerme: str, eslesme: Dict[str, str]) -> str:
        """Onerme icindeki '?x' gibi degiskenleri gercek nesne adlariyla degistirir."""
        def degistir(yakalanan: re.Match[str]) -> str:
            degisken = yakalanan.group(0)
            if degisken not in eslesme:
                raise ValueError(f"Onermede eslesmeyen degisken bulundu: {degisken}")
            return eslesme[degisken]

        return re.sub(r"\?[A-Za-z0-9_]+", degistir, onerme)

    def gecerli_mi(self, mevcut_durum: AbstractSet[str], eylem_adi: str) -> bool:
        """Verilen eylemin on kosullarinin mevcut durumda saglanip saglanmadigini kontrol eder."""
        eylem = self.problem.eylemler.get(eylem_adi)
        if eylem is None:
            return False
        return eylem.on_kosullar.issubset(mevcut_durum)

    def uygula(
        self, mevcut_durum: AbstractSet[str], eylem_adi: str
    ) -> Tuple[FrozenSet[str], bool, float]:
        """
        Eylemi mevcut duruma uygular.
        Donus: (yeni_durum, gecerli_mi, eylem_maliyeti)
        Eylem gecersizse durum degismez, False ve 0.0 maliyeti dondurulur.
        """
        eylem = self.problem.eylemler.get(eylem_adi)
        if eylem is None or not eylem.on_kosullar.issubset(mevcut_durum):
            return frozenset(mevcut_durum), False, 0.0

        yeni_durum = (frozenset(mevcut_durum) - eylem.silinen_etkiler) | eylem.eklenen_etkiler
        return yeni_durum, True, eylem.maliyet

    def gecerli_eylemleri_getir(self, mevcut_durum: AbstractSet[str]) -> List[str]:
        """Mevcut durumda uygulanabilecek tum yasal eylemlerin listesini dondurur."""
        return [
            eylem_adi
            for eylem_adi in self.problem.gecerli_eylem_havuzu
            if self.problem.eylemler[eylem_adi].on_kosullar.issubset(mevcut_durum)
        ]

    def hedefe_ulasildi_mi(self, mevcut_durum: AbstractSet[str]) -> bool:
        """Hedef durumdaki tum kosullarin mevcut durumda saglanip saglanmadigini kontrol eder."""
        return self.problem.hedef_durumu.issubset(mevcut_durum)

    def eksik_hedef_sayisi(self, mevcut_durum: AbstractSet[str]) -> int:
        """Hedefe kalan eksik kosul sayisini dondurur (sezgisel ve uygunluk hesabi icin)."""
        return len(self.problem.hedef_durumu - mevcut_durum)

    def plani_simule_et(
        self,
        plan_adimlari: List[str],
        hedefte_dur: bool = True,
    ) -> Dict[str, Any]:
        """
        Bir eylem dizisini baslangic durumundan itibaren adim adim calistirir.
        Ozellikle Genetik Algoritma uygunluk (fitness) ve onarim degerlendirmeleri icindir.
        """
        durum = self.problem.baslangic_durumu
        toplam_maliyet = 0.0
        gecersiz_sayisi = 0
        yurutulen_gecerli_adimlar: List[str] = []

        for eylem_adi in plan_adimlari:
            if hedefte_dur and self.hedefe_ulasildi_mi(durum):
                break

            yeni_durum, basarili, maliyet = self.uygula(durum, eylem_adi)
            if basarili:
                durum = yeni_durum
                toplam_maliyet += maliyet
                yurutulen_gecerli_adimlar.append(eylem_adi)
            else:
                gecersiz_sayisi += 1

        hedef_tamam = self.hedefe_ulasildi_mi(durum)
        return {
            "son_durum": durum,
            "hedefe_ulasildi_mi": hedef_tamam,
            "plan_gecerli_mi": gecersiz_sayisi == 0,
            "gecersiz_eylem_sayisi": gecersiz_sayisi,
            "toplam_maliyet": toplam_maliyet,
            "gecerli_adim_sayisi": len(yurutulen_gecerli_adimlar),
            "yurutulen_gecerli_adimlar": yurutulen_gecerli_adimlar,
            "eksik_hedef_sayisi": self.eksik_hedef_sayisi(durum),
        }


def sonuclari_json_kaydet(sonuclar: List[Dict[str, Any]], cikti_yolu: str | Path) -> None:
    """Planlayici deney sonuclarini VERI_SOZLESMESI_TR.md standardina uygun olarak kaydeder."""
    yol = Path(cikti_yolu)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with yol.open("w", encoding="utf-8") as dosya:
        json.dump(sonuclar, dosya, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # Dogrudan calistirildiginda ortak veri setleri uzerinde gercek dogrulama yapar.
    temel_dizin = Path(__file__).resolve().parent

    blok_motoru = StripsMotoru.dosyadan_yukle(temel_dizin / "egitim" / "bloklar_01_kolay.json")
    ornek_blok_plani = [
        "USTTEN_AL(A, B)",
        "MASAYA_KOY(A)",
        "YERDEN_AL(B)",
        "USTUNE_KOY(B, C)",
        "YERDEN_AL(A)",
        "USTUNE_KOY(A, B)",
    ]
    blok_sonuc = blok_motoru.plani_simule_et(ornek_blok_plani)
    assert blok_sonuc["plan_gecerli_mi"] and blok_sonuc["hedefe_ulasildi_mi"]
    print(f"[BASARILI] Bloklar Dunyasi Dogrulamasi -> Maliyet: {blok_sonuc['toplam_maliyet']}")

    depo_motoru = StripsMotoru.dosyadan_yukle(temel_dizin / "egitim" / "depo_01_kolay.json")
    ornek_depo_plani = [
        "PAKET_AL(R1, Paket1, YuklemeAlani)",
        "GIT(R1, YuklemeAlani, Koridor1)",
        "GIT(R1, Koridor1, RafA)",
        "PAKET_BIRAK(R1, Paket1, RafA)",
    ]
    depo_sonuc = depo_motoru.plani_simule_et(ornek_depo_plani)
    assert depo_sonuc["plan_gecerli_mi"] and depo_sonuc["hedefe_ulasildi_mi"]
    print(f"[BASARILI] Depo Robotu Dogrulamasi -> Maliyet: {depo_sonuc['toplam_maliyet']}")