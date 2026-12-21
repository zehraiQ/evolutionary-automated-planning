# Evolutionary Automated Planning

Bu depo, Russell ve Norvig'in *Artificial Intelligence: A Modern Approach*
(AIMA) kapsamındaki **Project 06 - Evolutionary Automated Planning** çalışmasını
uygulamaktadır.

Çalışma ortak bir STRIPS motoru üzerinde beş planlayıcıyı karşılaştırır:

- Klasik A* planlayıcı
- Rastgele yürüyüş taban çizgisi
- Kısıtsız dizi tabanlı GA
- Hibrit dizi tabanlı GA
- Eylem tercihi tabanlı GA

## Proje Yapısı

- `ortak_veriler/`: Ortak STRIPS motoru, veri sözleşmesi ve 7 problem.
- `ali_klasik_planlama/`: A* ve rastgele yürüyüş deneyleri.
- `zahraa_dizi_ga/`: Dizi GA, hibrit GA ve plan işleme stratejileri.
- `abdulrahman_tercih_ga_analiz/`: Tercih GA, istatistik, ablasyon ve rapor.
- `Makale_Tam_Metin_TR.md`: Türkçe makalenin tam metni.
- `Makale_Tam_Metin_TR_Guncel.docx`: Word/PDF için güncel makale dosyası.
- `Makale_Tam_Metin_TR.txt`: Metin biçiminde makale.

## Kurulum

Python 3.10 veya daha yeni bir sürüm kullanın:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

Windows PowerShell komutları proje kök dizininden çalıştırılır.

## Deneyleri Çalıştırma

```powershell
python ali_klasik_planlama\deneyleri_calistir.py
python -m zahraa_dizi_ga.kisitsiz_deney
python -m zahraa_dizi_ga.hibrit_deney
python abdulrahman_tercih_ga_analiz\deney_calistirici.py
python abdulrahman_tercih_ga_analiz\IstatistikAnaliz.py
python -m unittest discover -s . -p "test_*.py" -v
```

## Deney Protokolü

- 7 problem: 2 eğitim, 2 test ve 3 zor test problemi.
- Her stokastik planlayıcı: 10 bağımsız seed.
- Kısıtsız Dizi GA: 40 birey × (100 nesil + başlangıç popülasyonu) = 4040 değerlendirme.
- Hibrit Dizi GA: 4040 değerlendirme.
- Tercih Tabanlı GA: 40 birey × 101 nesil = 4040 değerlendirme.
- Plan uzunluğu yalnızca başarılı çalıştırmalar üzerinden hesaplanır.
- Süre tüm çalıştırmalar üzerinden hesaplanır.
- Başarı oranı Wilson %95 güven aralığıyla raporlanır.
- Planlayıcı çiftleri Fisher kesin testiyle karşılaştırılır.
- Çoklu ikili karşılaştırmalar Bonferroni düzeltmesiyle raporlanır.

## Temel Sonuçlar

| Planlayıcı | 70 çalıştırmadaki başarı |
|---|---:|
| Rastgele planlayıcı | 8 / 70 (%11,43) |
| Kısıtsız Dizi GA | 1 / 70 (%1,43) |
| Hibrit Dizi GA | 20 / 70 (%28,57) |
| Tercih Tabanlı GA | 62 / 70 (%88,57) |
| Klasik A* | 7 / 7 (%100) |

En zor problem olan `depo_zor_03` için A* %100, Tercih Tabanlı GA %30 başarı
göstermiştir. `depo_zor_02` için Tercih Tabanlı GA %90 başarı göstermiştir.

## Sonuç Dosyaları

- Ham JSON sonuçları: ilgili planlayıcının `sonuclar/` dizini.
- İstatistik CSV: `abdulrahman_tercih_ga_analiz/sonuclar/analiz_ciktilari/istatistik_ozeti.csv`.
- İstatistik LaTeX tablosu: `abdulrahman_tercih_ga_analiz/sonuclar/analiz_ciktilari/istatistik_ozeti.tex`.
- Fisher testleri: `abdulrahman_tercih_ga_analiz/sonuclar/analiz_ciktilari/basari_anlamlilik_testleri.csv`.
- Başarı grafiği: `abdulrahman_tercih_ga_analiz/sonuclar/analiz_ciktilari/basari_orani_grafigi.png`.
- Süre grafiği: `abdulrahman_tercih_ga_analiz/sonuclar/analiz_ciktilari/calisma_suresi_ga95_grafigi.png`.

## Veri ve Çıktı Sözleşmesi

Tüm problem dosyaları ve planlayıcı kayıtları
[VERI_SOZLESMESI_TR.md](ortak_veriler/VERI_SOZLESMESI_TR.md) standardını takip eder.
Veri sözleşmesi zorunlu problem alanlarını, arama emeğini, eğitim süresini,
çıkarım süresini, plan geçerliliğini ve başarısızlık nedenini tanımlar.

## Tekrarlanabilirlik Kontrolleri

Birim testleri şunları doğrular:

- Ortak STRIPS motorunun geçerli/geçersiz eylem uygulaması.
- Hedef ödülü ve maliyet cezaları.
- Hedefe ulaşıldıktan sonra gelen adımların simülasyonu.
- Hibrit stratejilerde yasal başlangıç üretimi ve onarım.
- Kısıtsız ve hibrit GA için seed tekrarlanabilirliği.
- Dizi ve tercih GA arasında eşit 4040 değerlendirme bütçesi.
- A* sezgiselinin problem üzerindeki alt sınır geçerliliği.

## Sınırlamalar

Yedi problem iki alanla sınırlıdır. 10 seed başlangıç akademik tekrarlanabilirlik
standartıdır, ancak güven aralıklarını daraltmak için daha fazla seed
kullanılabilir. Evrimsel parametreler bu problem kümesi üzerinde ayarlanmıştır;
daha geniş held-out kümeleri gelecekteki çalışmalara gereklidir.
