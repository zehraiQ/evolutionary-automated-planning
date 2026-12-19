import heapq
import json
from pathlib import Path
from typing import Dict, FrozenSet, List, Tuple

PROJE_KOK_DIZINI = Path(__file__).resolve().parent.parent
ORTAK_VERILER_DIZINI = PROJE_KOK_DIZINI / "ortak_veriler"


class DepoRobotu:
    """Depo planlama alaninin konum ve baglanti modelini temsil eder."""

    def __init__(self, konumlar: List[str], baglantilar: Dict[str, List[str]]) -> None:
        self.konumlar = konumlar
        self.baglantilar = baglantilar


class ProblemUretici:
    """Cozulebilir DepoRobotu STRIPS problemleri olusturur ve JSON olarak kaydeder."""

    def _eylem_semalari(self) -> List[Dict[str, object]]:
        return [
            {
                "eylem_adi": "GIT",
                "parametreler": ["?r", "?nereden", "?nereye"],
                "on_kosullar": ["Konum(?r, ?nereden)", "Bagli(?nereden, ?nereye)"],
                "eklenen_etkiler": ["Konum(?r, ?nereye)"],
                "silinen_etkiler": ["Konum(?r, ?nereden)"],
                "maliyet": 1.0,
            },
            {
                "eylem_adi": "PAKET_AL",
                "parametreler": ["?r", "?p", "?yer"],
                "on_kosullar": ["Konum(?r, ?yer)", "PaketKonum(?p, ?yer)", "RobotBos(?r)"],
                "eklenen_etkiler": ["Tasiyor(?r, ?p)"],
                "silinen_etkiler": ["PaketKonum(?p, ?yer)", "RobotBos(?r)"],
                "maliyet": 1.5,
            },
            {
                "eylem_adi": "PAKET_BIRAK",
                "parametreler": ["?r", "?p", "?yer"],
                "on_kosullar": ["Konum(?r, ?yer)", "Tasiyor(?r, ?p)"],
                "eklenen_etkiler": ["PaketKonum(?p, ?yer)", "RobotBos(?r)"],
                "silinen_etkiler": ["Tasiyor(?r, ?p)"],
                "maliyet": 1.5,
            },
        ]

    def _problem(
        self,
        problem_id: str,
        zorluk_seviyesi: str,
        konumlar: List[str],
        baglantilar: Dict[str, List[str]],
        paket_yerleri: Dict[str, str],
        hedef_yerleri: Dict[str, str],
        baslangic_robot_yeri: str,
    ) -> Dict[str, object]:
        nesneler = ["R1"] + [f"Paket{i}" for i in range(1, len(paket_yerleri) + 1)] + konumlar
        baslangic = [f"Konum(R1, {baslangic_robot_yeri})", "RobotBos(R1)"]
        hedef = ["RobotBos(R1)", f"Konum(R1, {baslangic_robot_yeri})"]
        for paket, yer in paket_yerleri.items():
            baslangic.append(f"PaketKonum({paket}, {yer})")
        for paket, yer in hedef_yerleri.items():
            hedef.append(f"PaketKonum({paket}, {yer})")
        for nereden, nereyeler in baglantilar.items():
            for nereye in nereyeler:
                baslangic.append(f"Bagli({nereden}, {nereye})")

        havuz: List[str] = []
        for nereden, nereyeler in baglantilar.items():
            for nereye in nereyeler:
                havuz.append(f"GIT(R1, {nereden}, {nereye})")
        for paket in paket_yerleri:
            for yer in konumlar:
                havuz.append(f"PAKET_AL(R1, {paket}, {yer})")
                havuz.append(f"PAKET_BIRAK(R1, {paket}, {yer})")

        return {
            "problem_id": problem_id,
            "alan_adi": "DepoRobotu",
            "zorluk_seviyesi": zorluk_seviyesi,
            "veri_seti_turu": "test",
            "nesneler": nesneler,
            "baslangic_durumu": baslangic,
            "hedef_durumu": hedef,
            "eylem_semalari": self._eylem_semalari(),
            "gecerli_eylem_havuzu": havuz,
        }

    def uretilecek_problem_setleri(self) -> List[Dict[str, object]]:
        depo1 = {
            "SarjIstasyonu": ["YuklemeAlani"],
            "YuklemeAlani": ["SarjIstasyonu", "Koridor1"],
            "Koridor1": ["YuklemeAlani", "RafA"],
            "RafA": ["Koridor1"],
        }
        depo2 = {
            "SarjIstasyonu": ["YuklemeAlani"],
            "YuklemeAlani": ["SarjIstasyonu", "Koridor1"],
            "Koridor1": ["YuklemeAlani", "RafA", "RafB"],
            "RafA": ["Koridor1"],
            "RafB": ["Koridor1"],
        }
        depo3 = {
            "SarjIstasyonu": ["YuklemeAlani"],
            "YuklemeAlani": ["SarjIstasyonu", "Koridor1", "RafC"],
            "Koridor1": ["YuklemeAlani", "RafA", "RafB"],
            "RafA": ["Koridor1"],
            "RafB": ["Koridor1"],
            "RafC": ["YuklemeAlani"],
        }
        return [
            self._problem(
                "depo_zor_01", "kolay", list(depo1),
                depo1, {"Paket1": "YuklemeAlani"}, {"Paket1": "RafA"},
                "SarjIstasyonu",
            ),
            self._problem(
                "depo_zor_02", "zor", list(depo2),
                depo2,
                {"Paket1": "YuklemeAlani", "Paket2": "RafB"},
                {"Paket1": "RafA", "Paket2": "YuklemeAlani"},
                "SarjIstasyonu",
            ),
            self._problem(
                "depo_zor_03", "zor", list(depo3),
                depo3,
                {"Paket1": "RafC", "Paket2": "RafB", "Paket3": "YuklemeAlani"},
                {"Paket1": "RafA", "Paket2": "RafC", "Paket3": "RafB"},
                "SarjIstasyonu",
            ),
        ]

    def cozum_var_mi(self, problem: Dict[str, object]) -> bool:
        """Uretilen problemi somut STRIPS gecisleriyle Dijkstra ile cozer."""
        semalar = {item["eylem_adi"]: item for item in problem["eylem_semalari"]}
        durum: FrozenSet[str] = frozenset(problem["baslangic_durumu"])
        hedef: FrozenSet[str] = frozenset(problem["hedef_durumu"])
        kuyruk: List[Tuple[float, int, FrozenSet[str]]] = [(0.0, 0, durum)]
        en_iyi = {durum: 0.0}
        sayac = 0
        while kuyruk:
            maliyet, _, mevcut = heapq.heappop(kuyruk)
            if maliyet != en_iyi[mevcut]:
                continue
            if hedef.issubset(mevcut):
                return True
            for metin in problem["gecerli_eylem_havuzu"]:
                parantez = metin.find("(")
                ad = metin[:parantez]
                ic = metin[parantez + 1:-1]
                argumanlar = [] if not ic else [p.strip() for p in ic.split(",")]
                sema = semalar[ad]
                eslesme = dict(zip(sema["parametreler"], argumanlar))
                on_kosullar = frozenset(self._yerlestir(x, eslesme) for x in sema["on_kosullar"])
                if not on_kosullar.issubset(mevcut):
                    continue
                eklenen = frozenset(self._yerlestir(x, eslesme) for x in sema["eklenen_etkiler"])
                silinen = frozenset(self._yerlestir(x, eslesme) for x in sema["silinen_etkiler"])
                yeni = (mevcut - silinen) | eklenen
                yeni_maliyet = maliyet + float(sema["maliyet"])
                if yeni_maliyet < en_iyi.get(yeni, float("inf")):
                    sayac += 1
                    en_iyi[yeni] = yeni_maliyet
                    heapq.heappush(kuyruk, (yeni_maliyet, sayac, yeni))
        return False

    @staticmethod
    def _yerlestir(metin: str, eslesme: Dict[str, str]) -> str:
        import re
        return re.sub(r"\?[A-Za-z0-9_]+", lambda esles: eslesme[esles.group(0)], metin)

    def tum_zor_testleri_uret(self, cikti_dizini: Path) -> List[Path]:
        cikti_dizini.mkdir(parents=True, exist_ok=True)
        dosyalar: List[Path] = []
        for problem in self.uretilecek_problem_setleri():
            if not self.cozum_var_mi(problem):
                raise RuntimeError(f"Cozulemeyen problem olusturuldu: {problem['problem_id']}")
            yol = cikti_dizini / f"{problem['problem_id']}.json"
            with yol.open("w", encoding="utf-8") as dosya:
                json.dump(problem, dosya, ensure_ascii=False, indent=2)
            dosyalar.append(yol)
        return dosyalar


def tum_problem_dosyalarini_getir() -> List[Path]:
    dosyalar: List[Path] = []
    for alt_klasor in ["egitim", "test", "zor_testler"]:
        klasor_yolu = ORTAK_VERILER_DIZINI / alt_klasor
        if klasor_yolu.exists():
            dosyalar.extend(sorted(klasor_yolu.glob("*.json")))
    return dosyalar


def zor_test_dosyalarini_getir() -> List[Path]:
    test_klasoru = ORTAK_VERILER_DIZINI / "zor_testler"
    if not test_klasoru.exists():
        return []
    return sorted(test_klasoru.glob("*.json"))
