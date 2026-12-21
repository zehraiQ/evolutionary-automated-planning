# Ortak Veri ve Çıktı Sözleşmesi (STRIPS Planlama Projesi)

Bu belge, tüm ekip üyelerinin (`Ali`, `Zahraa`, `Abdul Rahman`) kendi Git dallarında (`branch`) üretecekleri gerçek deney sonuçlarının birbiriyle tam uyumlu olmasını sağlar.

## 1. Problem Dosyası Yapısı (`egitim/*.json` ve `test/*.json`)
- `problem_id`: Benzersiz problem kimliği.
- `alan_adi`: Planlama alanı (`BloklarDunyasi` veya `DepoRobotu`).
- `zorluk_seviyesi`: `kolay`, `orta` veya `zor`.
- `veri_seti_turu`: `egitim` (parametre ayarı için) veya `test` (genelleme testi için).
- `baslangic_durumu`: Başlangıçta doğru olan STRIPS önermeleri listesi.
- `hedef_durumu`: Hedef durumda sağlanması gereken STRIPS önermeleri listesi.
- `eylem_semalari`: Parametreli eylem kuralları (`on_kosullar`, `eklenen_etkiler`, `silinen_etkiler`, `maliyet`).
- `gecerli_eylem_havuzu`: Alandaki tüm somut (grounded) eylemlerin listesi.

## 2. Planlayıcı Çıktı Dosyası Formatı (`sonuclar/*.json`)
Her ekip üyesi, çalıştırdığı planlayıcının çıktısını aşağıdaki JSON şemasına uygun bir liste (`List[Dict]`) olarak kaydetmelidir:

```json
[
  {
    "problem_id": "bloklar_01_kolay",
    "alan_adi": "BloklarDunyasi",
    "veri_seti_turu": "egitim",
    "planlayici_adi": "KlasikPlanlayici",
    "kromozom_turu": "yok",
    "onarim_modu": "yok",
    "calistirma_no": 1,
    "tohum_seed": 42,
    "plan_gecerli_mi": true,
    "hedefe_ulasildi_mi": true,
    "plan_adimlari": ["USTTEN_AL(A, B)", "MASAYA_KOY(A)"],
    "plan_uzunlugu": 6,
    "toplam_maliyet": 6.0,
    "gecersiz_eylem_sayisi": 0,
    "arama_emegi": 120,
    "egitim_suresi_sn": 0.0,
    "cikarim_suresi_sn": 0.015,
    "toplam_duvar_saati_sn": 0.015,
    "basarisizlik_nedeni": null
  }
]
```

## 3. Arama ve zaman alanlari
- `arama_emegi`: Arama sirasinda yapilan uygunluk (`UygunlukHesapla`) degerlendirmesi sayisi.
- `egitim_suresi_sn`: Populasyon olusturma, evrim, onarma ve uygunluk degerlendirmeleri icin harcanan sure.
- `cikarim_suresi_sn`: Secilen son planin ortak STRIPS motoruyla simule edilip dogrulanmasi icin harcanan sure; egitim suresine dahil edilmez.
- `toplam_duvar_saati_sn`: Egitim ve cikarim surelerinin toplami.

## 4. Evrimsel adil butce ve istatistik
- Evrimsel planlayicilar esdeger fitness degerlendirme butcesi kullanmalidir.
- Stokastik planlayicilar en az 10 bagimsiz seed ile calistirilmalidir.
- Basari oranlari %95 Wilson guven araligi ile raporlanmalidir.
- Planlayicilar arasi basarilar Fisher kesin testi ile karsilastirilmalidir.
- Birden fazla cift karsilastirilirsa Bonferroni duzeltilmis p-degeri raporlanmalidir.