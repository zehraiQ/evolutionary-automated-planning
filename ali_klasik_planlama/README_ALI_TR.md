# Ali'nin Sembolik ve Klasik Planlama Modülü

Bu dizin, `ortak_veriler/strips_motoru.py` ortak STRIPS motoru üzerinde gerçek
durum geçişleri, klasik A* araması ve rastgele yürüyüş taban çizgisi deneylerini
çalıştırmaktadır.

## STRIPS Kuralları

Her JSON problemi aşağıdaki alanlardan oluşur:

- `baslangic_durumu`: Başlangıçta doğru olan önermeler kümesi.
- `hedef_durumu`: Hedefe ulaşıldığını belirleyen önermeler kümesi.
- `eylem_semalari`: Parametreli ön koşul, ekleme ve silme etkileri.
- `gecerli_eylem_havuzu`: Somutlaştırılmış uygulanabilir eylemler.

Bir eylem ancak `on_kosullar` kümesi mevcut durumun alt kümesi ise uygulanır.
Uygulamada önce `silinen_etkiler` çıkarılır, ardından `eklenen_etkiler`
eklenir. Motor hedefi, hedef kümesinin mevcut durumun alt kümesi olup
olmadığını kontrol eder.

## Ortamlar

### Bloklar Dünyası

Bloklar üstten alınabilir, masaya bırakılabilir, yerden alınabilir ve başka
bir blokun üstüne konulabilir. Kolay ve orta problemler ortak motorla
çalıştırılır ve üretilen planlar motor üzerinde yeniden doğrulanır.

### Depo Robotu

Robot, bağlı konumlar arasında hareket eder; bir paketi bulunduğu konumdan
alıp başka bir konuma bırakır. Hareket, paket alma ve paket bırakma maliyetleri
sırasıyla `1.0`, `1.5` ve `1.5` birimdir.

`DepoRobotu`, depo konumlarını ve bağlantılarını temsil eder.
`ProblemUretici`, üç çözümü doğrulanmış ve kademeli zorlukta depo problemi
üretilir; dosyaları `ortak_veriler/zor_testler/` dizinine kaydeder. Kaydetmeden
önce her problemi Dijkstra aramasıyla çözülebilir olduğunu doğrular.

Üretilen zorluk dağılımı bir orta, bir zor ve bir daha yüksek düğüm sayısına
sahip zor problem biçimindedir.

## Dosya Yapısı

- `sembolik_motor.py`: Ortak motoru kullanan `SembolikMotor` sarmalayıcısı.
- `problem_uretici.py`: `DepoRobotu` modeli ve `ProblemUretici`.
- `planlayicilar.py`: A* kullanan `KlasikPlanlayici` ve `RastgelePlanlayici`.
- `deneyleri_calistir.py`: Tüm problemler üzerinde deneyleri çalıştıran ana betik.
- `sonuclar/klasik_sonuclar.json`: Klasik planlayıcının gerçek sonuçları.
- `sonuclar/rastgele_sonuclar.json`: 1-10 arasındaki on bağımsız tohumu içeren sonuçlar.
- `sonuclar/sembolik_dogrulama_sonuclari.json`: Bloklar dünyasında reddedilen hareketlerin gerçek doğrulaması.
- `zor_testler.json`: Üç zor depo problemi için BFS ve A* karşılaştırması.

## Gerçek Sonuç Özeti

| Problem | Klasik sonuç | Rastgele 10 seed başarılı çalışma |
|---|---:|---:|
| bloklar_01_kolay | Başarılı, 6 adım, maliyet 6 | 0/10 |
| depo_01_kolay | Başarılı, 4 adım, maliyet 5 | 6/10 |
| bloklar_02_orta | Başarılı, 8 adım, maliyet 8 | 0/10 |
| depo_02_zor | Başarılı, 12 adım, maliyet 14 | 0/10 |

## Hızlı Çalıştırma

Proje kök dizininden çalıştırın:

```bash
python ali_klasik_planlama/deneyleri_calistir.py
```

Ortak motor doğrulamasını çalıştırmak için:

```bash
python ortak_veriler/strips_motoru.py
```

## Sonuç Sözleşmesi

Deney betiği `VERI_SOZLESMESI_TR.md` ile uyumlu şu alanları kaydeder:

- `plan_gecerli_mi`
- `hedefe_ulasildi_mi`
- `plan_adimlari`
- `plan_uzunlugu`
- `toplam_maliyet`
- `gecersiz_eylem_sayisi`
- `arama_emegi`
- `egitim_suresi_sn`
- `cikarim_suresi_sn`
- `toplam_duvar_saati_sn`
- `basarisizlik_nedeni`

Klasik deneylerde `egitim_suresi_sn` her zaman `0.0` olur. Rastgele planlayıcı
her problem için 1-10 arasındaki on bağımsız seed değerini kullanır. Başarısız
çalışmalarda `basarisizlik_nedeni` Türkçe açıklanır.
