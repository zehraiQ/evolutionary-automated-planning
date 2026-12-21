# Evrimsel Otomatik Planlama: Dizi Tabanlı ve Tercih Tabanlı Genetik Algoritmaların Klasik STRIPS Planlamasıyla Karşılaştırmalı Değerlendirmesi

**Abdul Rahman Arour, Ali, Zahraa**

**20 Aralık 2026**

## Özet

Bu çalışma, STRIPS tabanlı otomatik planlama problemlerinde evrimsel yöntemlerin kromozom temsilinin klasik sembolik planlama ile karşılaştırmalı performansını incelemektedir. Ortak bir STRIPS doğrulama motoru ve ortak veri sözleşmesi üzerinde, Bloklar Dünyası ve Depo Robotu alanlarından yedi problemde beş planlayıcı değerlendirilmiştir: rastgele yürüyüş, kısıtsız dizi tabanlı genetik algoritma, hibrit dizi tabanlı genetik algoritma, eylem tercihi tabanlı genetik algoritma ve A* tabanlı klasik planlayıcı.

Her stokastik planlayıcı her problemde 10 bağımsız rastgele tohumla çalıştırılmıştır. Sonuçlar başarı oranı, plan uzunluğu, plan maliyeti, arama emeği, eğitim süresi, çıkarım süresi ve duvar saati süresi açısından raporlanmıştır. Başarı oranları için Wilson %95 güven aralıkları ve planlayıcılar arası karşılaştırmalar için Fisher kesin testi kullanılmıştır. Evrimsel dizi yöntemlerine 4040 uygunluk değerlendirmesi, tercih tabanlı GA'ya eşdeğer 4040 değerlendirme bütçesi verilmiştir.

Yedi problem ortalamasında hedefe ulaşma başarısı sırasıyla rastgele yürüyüş için %11,43, kısıtsız dizi GA için %1,43, hibrit dizi GA için %28,57, tercih tabanlı GA için %88,57 ve klasik A* için %100 olarak ölçülmüştür. Tercih tabanlı temsil, kısıtsız dizi temsiline göre başarımı belirgin biçimde artırmıştır. En zorlu problem olan depo_zor_03 üzerinde klasik A* %100, tercih tabanlı GA %30 başarı göstermiştir. A* için kullanılan sezgisel, her problemde Dijkstra ile hesaplanan optimal başlangıç maliyetiyle karşılaştırılarak alt sınır olduğunun uygulanabilir test kapsamı korunmuştur.

**Anahtar Kelimeler:** otomatik planlama, STRIPS, genetik algoritma, eylem tercihi kromozomu, A* araması, değişken izolasyonu çalışması.

---

## 1. Giriş

Otomatik planlama, belirli bir başlangıç durumundan hedef duruma ulaşan geçerli bir eylem dizisinin bulunması problemidir. STRIPS temsilinde her eylem önkoşullar, ekleme listesi ve silme listesi ile tanımlanır. Bir eylem yalnızca önkoşullar mevcut durumun alt kümesi ise uygulanabilir.

Durum uzayı büyüdükçe klasik arama yöntemlerinin bellek ve zaman gereksinimi artar. Evrimsel yöntemler tüm durum uzayını sistematik biçimde gezmek yerine bir aday planlar popülasyonu üzerinde seçim, çaprazlama ve mutasyon yoluyla arama yapar. Ancak rastgele üretilen eylem dizileri STRIPS önkoşullarını ihlal edebilir. Bu nedenle kromozom temsilinin plan geçerliliği, arama başarısı ve hesaplama maliyeti üzerindeki etkisi önemlidir.

Bu çalışmanın amaçları şunlardır:

1. Aynı ortak STRIPS motoru, veri sözleşmesi ve problem kümesi üzerinde beş planlayıcıyı tekrarlanabilir biçimde karşılaştırmak.
2. Kısıtsız eylem dizisi, hibrit eylem dizisi ve eylem tercihi temsillerinin başarı, plan kalitesi ve maliyet üzerindeki etkisini ölçmek.
3. Geçersiz planların reddedilmesi, onarılması ve yalnızca geçerli üretilmesi seçeneklerini karşılaştırmak.
4. Zor depo problemlerinde evrimsel yöntemlerin sınırlarını belirlemek.
5. 10 bağımsız seed, güven aralıkları ve Fisher kesin testiyle bulguları istatistiksel olarak desteklemek.

## 2. Literatür Taraması

### 2.1. Klasik Otomatik Planlama

Klasik otomatik planlama, durum uzayı aramasına ve STRIPS temsiline dayanır. Fikes ve Nilsson tarafından geliştirilen STRIPS her eylemi önkoşullar, ekleme ve silme etkileriyle tanımlar. Modern sezgisel planlayıcılar durum uzayı patlamasını azaltmak için farklı tahminler ve arama politikaları kullanır. Fast-Forward kaldırılan etkiler üzerinden planlama grafiği oluştururken, Fast Downward STRIPS problemlerini çok değerli değişkenlere dönüştürür ve nedensel yapılar kullanır.

A* arama algoritması, durumun mevcut maliyetini g(n) ve kalan maliyet tahminini h(n) birleştirerek f(n)=g(n)+h(n) değeriyle sıralama yapar. Heuristik kullanılmıyorsa UCS davranışı oluşur. Optimal çözüm garantisi korunacaksa heuristik için admissibility özelliği ve tutarlı genişleme koşullarının sağlanması gerekir.

Bu çalışmada klasik planlayıcı olarak A* kullanılmıştır. Hesaplanan sezgisel, hedefte henüz bulunmayan önerme sayısını tek adımda elde edilebilecek en büyük hedef kazancına böler ve en küçük eylem maliyetiyle çarpar. Bu yapı, her problemde bir alt sınır olarak Dijkstra optimum değeriyle karşılaştırılmış ve testler yoluyla doğrulanmıştır.

### 2.2. Evrimsel ve Hibrit Planlama

Genetik algoritmalar popülasyondan bireyler seçerek çaprazlama ve mutasyonla arama yapar. Temsil biçimi arama uzayını ve geçerlilik oranını doğrudan etkiler. Eylem dizisi şeklindeki kısıtsız kromozomlar önkoşulları göz ardı edebilir.

Hibrit planlama, evrimsel arama ile sembolik planlama motorunu birleştirir. Westerberg ve Levine'nin GenPlan çalışması genetik programlama ile plan yürütücüyü birleştirmiştir. Aler, Borrajo ve Isasi, doğrudan plan aramak yerine sembolik planlayıcıyı yönlendiren eylem tercihlerinin evrimsel olarak öğrenilebileceğini göstermiştir.

Bu çalışma Aler ve diğerlerinin kontrol bilgisini evrimsel olarak öğrenme yaklaşımından yararlanarak her grounded eyleme bir tercih ağırlığı atamıştır. Böylece kromozom sabit bir eylem dizisi değil, mevcut durumda uygulanabilir eylemler arasından seçim yapan bir politika hâline gelmiştir.

## 3. Araştırma Boşluğu

Literatürde klasik planlama ile evrimsel planlama arasında belirgin bir ödünleşim bulunmaktadır:

- Klasik sembolik planlayıcılar plan geçerliliğini ve optimal plan özelliklerini sağlar; geniş ve zorlayıcı problemlerde durum uzayı patlamasına duyarlıdır.
- Kısıtsız evrimsel planlayıcılar esnek küresel keşif sunar; ancak önkoşul ihlali nedeniyle düşük geçerli plan oranına sahip olabilir.
- Hibrit ve tercih tabanlı modellerin farklı temsil, bütçe ve problem kümeleri üzerinde ortak, tekrarlanabilir ve istatistiksel çerçeveyle karşılaştırılması eksiktir.

Bu çalışma, ortak STRIPS motoru, aynı problem kümesi, 10 bağımsız seed, açık arama bütçesi ve istatistiksel güven aralıkları kullanarak bu boşluğu nicel olarak incelemektedir.

## 4. Ölçülebilir Hipotezler

### 4.1. Ana Hipotez

**H1:** Aynı STRIPS doğrulama motoru ve ortak problem kümesi üzerinde çalıştırıldığında, tercihe dayalı evrimsel planlayıcı ve hibrit dizi GA, kısıtsız dizi tabanlı GA'ya göre hedefe ulaşma oranında anlamlı bir artış sağlar.

**H0:** Tercih tabanlı ve hibrit GA ile kısıtsız dizi GA arasında hedefe ulaşma başarı oranı açısından anlamlı fark yoktur.

### 4.2. Alt Hipotezler

**H1a – Plan geçerliliği ve kalitesi:** Tercih tabanlı temsil, her adımda yalnızca uygulanabilir eylemleri seçerek geçerli plan oranını ve plan uzunluğu kararlılığını artırır.

**H1b – Zor problemler:** Problem karmaşıklığı arttıkça evrimsel yönlendirme kullanan modeller klasik rastgele yürüyüşe göre daha yüksek başarı ve daha dengeli arama davranışı gösterir.

**H1c – İstatistiksel doğrulama:** Her problem için en az 10 bağımsız seed üzerinden ortalama, standart sapma, Wilson güven aralığı ve Fisher kesin testi hesaplanır.

### 4.3. İstatistiksel Kararlar

Başarı oranları ikili sonuçlara bağlıdır. Her oran için Wilson %95 güven aralığı kullanılmıştır. İki planlayıcının başarılarını karşılaştırmak için Fisher kesin testi uygulanmıştır. Altı ikili karşılaştırma bulunduğundan Bonferroni düzeltmesi raporlanmıştır. Süre ve plan uzunluğu için Student t dağılımına dayanan güven aralığı kullanılmıştır.

## 5. Yöntem

### 5.1. Ortak STRIPS Motoru

Tüm planlayıcılar ortak STRIPS motorunu kullanmıştır. Bir eylem yalnızca önkoşullar mevcut durumun alt kümesi ise uygulanır. Uygulamada önce silme etkileri çıkarılır, ardından ekleme etkileri eklenir. Hedefe ulaşma, hedef kümesinin mevcut durumun alt kümesi olup olmamasına göre belirlenir.

Her çalışma aşağıdaki alanları içeren bir kayıt üretir:

- problem_id
- alan_adi
- veri_seti_turu
- planlayici_adi
- kromozom_turu
- onarım_modu
- calistirma_no
- tohum_seed
- plan_gecerli_mi
- hedefe_ulasildi_mi
- plan_adimlari
- plan_uzunlugu
- toplam_maliyet
- gecersiz_eylem_sayisi
- arama_emegi
- egitim_suresi_sn
- cikarim_suresi_sn
- toplam_duvar_saati_sn
- basarisizlik_nedeni

Bu alanlar ortak veri sözleşmesinde tanımlanmıştır.

### 5.2. Problem Kümesi

Yedi problem kullanılmıştır:

| Problem | Alan | Veri Kümesi | Klasik A* Plan Uzunluğu | Toplam Maliyet | Genişletilen Düğüm |
|---|---|---|---:|---:|---:|
| bloklar_01_kolay | Bloklar Dünyası | eğitim | 6 | 6 | 14 |
| depo_01_kolay | Depo Robotu | eğitim | 4 | 5 | 8 |
| bloklar_02_orta | Bloklar Dünyası | test | 8 | 8 | 33 |
| depo_02_zor | Depo Robotu | test | 12 | 14 | 124 |
| depo_zor_01 | Depo Robotu | test/zor_testler | 8 | 9 | 20 |
| depo_zor_02 | Depo Robotu | test/zor_testler | 12 | 14 | 124 |
| depo_zor_03 | Depo Robotu | test/zor_testler | 18 | 21 | 1493 |

Bloklar Dünyası problemlerinde blokların üstten alınması, masaya bırakılması, yerden alınması ve üstüne konulması işlemleri tanımlıdır. Depo Robotu problemlerinde hareket, paket alma ve paket bırakma maliyetleri sırasıyla 1,0, 1,5 ve 1,5'tir.

### 5.3. Klasik ve Rastgele Planlayıcılar

Klasik planlayıcı deterministik A* araması kullanır. Heuristic, eksik hedef önermelerinin sayısının her adımda elde edilebilecek en büyük hedef kazancına bölünüp en düşük eylem maliyetiyle çarpılmasıyla hesaplanır.

Rastgele planlayıcı her adımda mevcut durumda uygulanabilir eylemler arasından uniform rastgele seçim yapar ve en fazla 40 adımda durur. Her problem için 10 bağımsız seed kullanılmıştır.

### 5.4. Kısıtsız Dizi GA

Kromozom, grounded STRIPS eylemlerinden oluşan sabit eylem dizisidir. Başlangıç popülasyonu rastgele seçilen eylemlerden oluşur. Çaprazlama önkoşul kontrolü yapmadan uygulanır; mutasyon da grounded havuzundan rastgele eylemleri değiştirir. Planın geçerliliği yalnızca uygunluk değerlendirmesinde sembolik motorla kontrol edilir.

Hesaplama bütçesi:

- Popülasyon büyüklüğü: 40
- Nesil sayısı: 100
- Başlangıç popülasyonu dahil değerlendirme: 40 × (100 + 1) = 4040

### 5.5. Hibrit Dizi GA

Hibrit yöntem başlangıç popülasyonunu yalnızca mevcut durumda uygulanabilir eylemlerden üretir. Çaprazlama sonrasında geçersiz hâle gelen eylemler mevcut durumda uygulanabilir alternatiflerle değiştirilir veya silinir. Mutasyon da yine yasal eylem üreten mekanizma kullanır.

Bu planlayıcı da 4040 uygunluk değerlendirmesi bütçesi kullanır.

### 5.6. Tercih Tabanlı GA

Tercih tabanlı GA, kromozomu eylem adı-ağırlık eşlemeleri olarak temsil eder. Decoder başlangıç durumundan itibaren her adımda uygulanabilir eylemler listesini oluşturur. En yüksek etkin ağırlıklı eylemi seçer. Aynı eylem tekrarlandıkça döngü cezası uygulanır.

GA parametreleri:

- Popülasyon büyüklüğü: 40
- Nesil sayısı: 101
- Toplam değerlendirme bütçesi: 40 × 101 = 4040
- Çaprazlama oranı: 0,85
- Mutasyon oranı: 0,25
- Elit birey sayısı: 2

Tercih tabanlı yaklaşımın ürettiği bütün planlar yalnızca uygulanabilir eylemlerden oluştuğu için yapısal olarak geçerli plan garantisine sahiptir.

### 5.7. Adil Bütçe ve Tekrarlanabilirlik

Stokastik Dizi GA, Hibrit Dizi GA ve Tercih Tabanlı GA için popülasyon büyüklüğü ve toplam fitness değerlendirme bütçesi eşitlenmiştir. Her seed bağımsızdır. Fiziksel duvar saati ölçümü eğitim ve nihai plan doğrulaması ayrı olarak yapılmıştır.

Tüm sonuçlar JSON sözleşmesiyle kaydedilmiştir. İstatistik betiği sonuç dosyalarını okuyarak CSV, LaTeX tablosu, grafikler, Wilson güven aralıkları ve Fisher testini üretmiştir.

## 6. Deneysel Bulgular

### 6.1. Başarı Oranları

Yedi problemde stokastik yöntemlerin toplam başarı sayıları:

| Planlayıcı | Başarılı Çalıştırma | Toplam Çalıştırma | Ortalama Başarı |
|---|---:|---:|---:|
| Rastgele planlayıcı | 8 | 70 | %11,43 |
| Kısıtsız dizi GA | 1 | 70 | %1,43 |
| Hibrit dizi GA | 20 | 70 | %28,57 |
| Tercih tabanlı GA | 62 | 70 | %88,57 |
| Klasik A* | 7 | 7 | %100 |

**Şekil 1: Problemlere göre hedefe ulaşma başarı oranları**

![Problemlere göre hedefe ulaşma başarı oranları](abdulrahman_tercih_ga_analiz/sonuclar/analiz_ciktilari/basari_orani_grafigi.png)

Şekil 1'de görülüyor ki tercih tabanlı GA, yedi problemin beşinde %100 başarı göstermiştir. Hibrit dizi GA problem derinliği arttıkça başarı oranını kaybetmiş, kısıtsız dizi GA ise yalnızca depo_01_kolay probleminde başarı elde edebilmiştir. Klasik A*, yedi problemin tamamında hedefe ulaşmıştır.

Başarı oranındaki farklılıklar açıkça temsil biçimiyle ilişkilidir. Kısıtsız dizi GA yalnızca depo_01_kolay probleminde 1 başarı elde ederken, hibrit dizi GA 20 başarı ve tercih tabanlı GA 62 başarı göstermiştir.

### 6.2. Problem Bazında Tercih Tabanlı GA

Tercih tabanlı GA:

- bloklar_01_kolay: %100
- depo_01_kolay: %100
- bloklar_02_orta: %100
- depo_02_zor: %100
- depo_zor_01: %100
- depo_zor_02: %90
- depo_zor_03: %30

Başarılı çalışmalarda plan uzunluğu depo_zor_03 dışındaki problemler için klasik referans çözümle aynıdır. depo_zor_03 üzerinde başarılı çalışmaların ortalama plan uzunluğu 24,67 ± 6,43'tür. Klasik referans plan 18 adımdır.

### 6.3. İstatistiksel Testler

Fisher exact test karşılaştırmaları 70 stokastik çalışma bazında yapılmıştır. Tercih tabanlı GA, diğer üç stokastik yönteme göre anlamlı biçimde daha fazla başarı göstermiştir.

- Hibrit GA vs Kısıtsız Dizi GA: p=4,96×10⁻⁶
- Hibrit GA vs Rastgele: p=0,019
- Hibrit GA vs Tercih Tabanlı GA: p≈0
- Kısıtsız Dizi GA vs Rastgele: p=0,033
- Kısıtsız Dizi GA vs Tercih Tabanlı GA: p≈0
- Rastgele vs Tercih Tabanlı GA: p≈0

Bonferroni düzeltmeli karşılaştırmalarda hibrit GA'nın tercih tabanlı GA'ya farkı ve tercih tabanlı GA'nın tüm temel yöntemlere farkı anlamlı kalmıştır. Birden fazla karşılaştırma nedeniyle tek tek p değerleri düzeltme öncesi farklı yorumlanmalıdır.

## 7. Değişken İzolasyonu

Değişken izolasyonu çalışması temel çizgiden tercih temsiline geçişi incelemiştir:

| Planlayıcı | Ortalama Başarı | 0% Problem | 100% Problem | Ortalama Süre | Arama Emeği |
|---|---:|---:|---:|---:|---:|
| Rastgele | %11,43 | 5/7 | 0/7 | 0,0002 sn | 26–40 |
| Kısıtsız Dizi GA | %1,43 | 6/7 | 0/7 | 0,0222 sn | 4040 |
| Hibrit Dizi GA | %28,57 | 3/7 | 1/7 | 0,0815 sn | 4040 |
| Tercih Tabanlı GA | %88,57 | 0/7 | 5/7 | 0,5525 sn | 4040 |
| Klasik A* | %100 | 0/7 | 7/7 | 0,0064 sn | 8–1493 |

Kısıtsız dizi GA, rastgele yürüyüşün başarı oranının bile altında kalmıştır. Bunun nedeni kromozomun rastgele üretilen geçersiz adımlar içermesi ve uygunluk değerinin hedefe yönelik seçilim baskısına yeterince katkı sağlamamasıdır.

Hibrit mekanizma aynı bütçede başarıyı %28,57'ye çıkarmıştır. Ancak derinlik 12 ve 18 olan problemde bu yöntem hedefe ulaşamamıştır.

Tercih temsili 4040 değerlendirme bütçesinde ortalama başarıyı %88,57'ye çıkarmıştır. Bu yaklaşım yedi problemin hiçbirinde tamamen başarısız olmamış ve altı problemin beşinde %100 başarı sağlamıştır.

## 8. Hesaplama Maliyeti ve Zor Problemler

Tercih tabanlı GA ortalama 0,5525 saniye ile hibrit dizi GA'dan daha yavaş, klasik A* ve rastgele yürüyüşten daha yavaştır. Bu farkın nedeni tercih tabanlı kromozomun her nesilde tüm bireyleri yeniden çözümlemesi ve her adımda uygulanabilir eylemleri filtrelemesidir.

**Şekil 2: Problemlere göre ortalama çalışma süresi ve %95 güven aralığı**

![Problemlere göre ortalama çalışma süresi](abdulrahman_tercih_ga_analiz/sonuclar/analiz_ciktilari/calisma_suresi_ga95_grafigi.png)

Şekil 2, stokastik ve klasik planlayıcıların ortalama çalışma sürelerini %95 güven aralıklarıyla göstermektedir. Tercih tabanlı GA, daha yüksek başarı oranına rağmen uygulanabilir eylemlerin taranması nedeniyle hibrit dizi GA ve kısıtsız dizi GA'dan daha uzun çalışmıştır. Klasik A* ve rastgele planlayıcı bu problem kümesinde milisaniye düzeyinde sonuç vermiştir.

Zor problemlerden elde edilen sonuçlar:

- depo_zor_01, 8 adım: Kısıtsız %0, hibrit %30, rastgele %20, tercih tabanlı %100.
- depo_02_zor, 12 adım: Rastgele, kısıtsız ve hibrit %0; tercih tabanlı %100.
- depo_zor_02, 12 adım: Rastgele, kısıtsız ve hibrit %0; tercih tabanlı %90.
- depo_zor_03, 18 adım: Rastgele, kısıtsız ve hibrit %0; A* %100; tercih tabanlı %30.

depo_zor_03 en zor problem olarak bulunmuştur. Klasik planlayıcı 1493 düğüm genişletirken tercih tabanlı GA sabit 4040 değerlendirme bütçesinde üç çalışma hedefe ulaşabilmiştir.

## 9. Geçerlilik ve Sınırlamalar

Bu çalışma aşağıdaki sınırlara sahiptir:

1. Yedi problem yalnızca iki alanı içerir. Bulular Bloklar Dünyası ve Depo Robotu dışındaki alanlara doğrudan genellenemez.
2. Eğitim/test ayrımı açıkça tanımlansa da evrimsel parametrelerin tümü bu problem kümesinde belirlenmiştir.
3. Dizi temsili ve tercih temsili farklı arama mekanizması kullandığından, yalnızca temsil farkı değil hedefli decoder farkı da karşılaştırılmaktadır.
4. Plan uzunluğu yalnızca başarılı çalışmalardan hesaplanmıştır. %0 başarı olan problemler için uzunluk verisi yoktur.
5. Süreler farklı çalışma makinelerinde farklılaşabilir. Bu yüzden arama emeği ve duvar saati birlikte raporlanmıştır.
6. 10 seed akademik bir başlangıçtır; daha yüksek seed sayıları güven aralıklarını daraltabilir.
7. Yerel optimum mekanizmasını doğrulamak için nesil bazlı uygunluk eğrileri henüz raporlanmamıştır.

Yine de ortak motor, 10 seed, aynı problem kümesi, açık bütçe ve istatistiksel testler sonucunun tekrarlanabilirliğini artırmaktadır.

## 10. Sonuç

Bu çalışmada ortak bir STRIPS motoru üzerinde yedi problem ve beş planlayıcı karşılaştırılmıştır. Temel bulgular şunlardır:

1. Kromozom temsili başarıyı belirgin biçimde etkiler.
2. Kısıtsız dizi GA ortalama %1,43 başarı gösterirken hibrit dizi GA %28,57 ve tercih tabanlı GA %88,57 başarı göstermiştir.
3. Tercih tabanlı GA eşit 4040 değerlendirme bütçesinde dizi GA'lara göre daha yüksek başarı sağlamıştır.
4. Başarılı tercih tabanlı çalışmalarda altı problemde plan uzunluğu optimal veya referansla aynıdır.
5. En zor depo probleminde evrimsel yöntemler sınıra ulaşmış; yalnızca klasik A* tamamen güvenilir çözüm bulmuştur.
6. A* bu problem kümesinde tüm evrimsel yöntemlerden daha yüksek başarı ve daha düşük ortalama arama maliyeti göstermiştir.

Sonuç olarak evrimsel yöntemlerin bu durumda klasik planlamanın yerine daha iyi bir alternatif sunduğu söylenemez. Evrimsel temsilin etkisi ise net şekilde ölçülmüş ve klasik sembolik doğrulama ile birleştirildiğinde arama başarısının arttığı görülmüştür.

## 11. Gelecek Çalışmalar

Gelecek çalışmalar aşağıdaki maddeleri kapsamalıdır:

- Başarı oranları için probleme göre ve genel olarak daha kapsamlı Fisher, permutation ve bootstrap testleri.
- Dizi GA, hibrit GA ve tercih GA arasında tek değişken izolasyonu deneyleri.
- Popülasyon büyüklüğü ve nesil sayısı için bütçe eşitliğine dayalı ablasyon çalışmaları.
- Tercih tabanlı GA ile klasik A* heuristic'lerinin birlikte kullanıldığı hibrit tasarım.
- Nesil bazlı uygunluk eğrileri ve yerel optimum analizleri.
- Daha büyük Bloklar Dünyası ve Depo Robotu problem kümeleri.
- Farklı alanlara transfer yeteneğinin ölçülmesi.
- Eğitim süresi ve çıkarım süresi için ayrı işletim sistemi ve donanım kontrolleri.
- FF ve Fast Downward gibi modern klasik planlayıcıların ek referans olarak kullanılması.

## Ek A. Problem Bazında Tam Performans Özeti

| Planlayıcı | Problem | Başarı | Wilson %95 | Plan (Ort. ± SS) | Süre sn (Ort. ± SS) | Arama Emeği |
|---|---|---:|---:|---:|---:|---:|
| Hibrit Dizi GA | bloklar_01_kolay | %10 | [1,79%, 40,42%] | 6,00 ± 0,00 | 0,075791 ± 0,054772 | 4040 |
| Hibrit Dizi GA | depo_01_kolay | %100 | [72,25%, 100%] | 4,00 ± 0,00 | 0,157336 ± 0,029757 | 4040 |
| Hibrit Dizi GA | bloklar_02_orta | %60 | [31,27%, 83,18%] | 8,00 ± 0,00 | 0,140984 ± 0,089326 | 4040 |
| Hibrit Dizi GA | depo_02_zor | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,042377 ± 0,001292 | 4040 |
| Hibrit Dizi GA | depo_zor_01 | %30 | [10,78%, 60,32%] | 8,00 ± 0,00 | 0,062054 ± 0,037417 | 4040 |
| Hibrit Dizi GA | depo_zor_02 | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,042786 ± 0,001208 | 4040 |
| Hibrit Dizi GA | depo_zor_03 | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,048796 ± 0,006290 | 4040 |
| Kısıtsız Dizi GA | bloklar_01_kolay | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,017054 ± 0,001171 | 4040 |
| Kısıtsız Dizi GA | depo_01_kolay | %10 | [1,79%, 40,42%] | 4,00 ± 0,00 | 0,024191 ± 0,007126 | 4040 |
| Kısıtsız Dizi GA | bloklar_02_orta | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,029955 ± 0,005299 | 4040 |
| Kısıtsız Dizi GA | depo_02_zor | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,027617 ± 0,005825 | 4040 |
| Kısıtsız Dizi GA | depo_zor_01 | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,020215 ± 0,004865 | 4040 |
| Kısıtsız Dizi GA | depo_zor_02 | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,018028 ± 0,001834 | 4040 |
| Kısıtsız Dizi GA | depo_zor_03 | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,018050 ± 0,002397 | 4040 |
| Klasik A* | bloklar_01_kolay | %100 | [20,65%, 100%] | 6,00 ± 0,00 | 0,000267 ± 0,000000 | 14 |
| Klasik A* | depo_01_kolay | %100 | [20,65%, 100%] | 4,00 ± 0,00 | 0,000080 ± 0,000000 | 8 |
| Klasik A* | bloklar_02_orta | %100 | [20,65%, 100%] | 8,00 ± 0,00 | 0,000623 ± 0,000000 | 33 |
| Klasik A* | depo_02_zor | %100 | [20,65%, 100%] | 12,00 ± 0,00 | 0,002829 ± 0,000000 | 124 |
| Klasik A* | depo_zor_01 | %100 | [20,65%, 100%] | 8,00 ± 0,00 | 0,000166 ± 0,000000 | 20 |
| Klasik A* | depo_zor_02 | %100 | [20,65%, 100%] | 12,00 ± 0,00 | 0,001772 ± 0,000000 | 124 |
| Klasik A* | depo_zor_03 | %100 | [20,65%, 100%] | 18,00 ± 0,00 | 0,039259 ± 0,000000 | 1493 |
| Rastgele | bloklar_01_kolay | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,000174 ± 0,000007 | 40 |
| Rastgele | depo_01_kolay | %60 | [31,27%, 83,18%] | 16,33 ± 10,39 | 0,000106 ± 0,000077 | 26 |
| Rastgele | bloklar_02_orta | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,000148 ± 0,000014 | 40 |
| Rastgele | depo_02_zor | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,000165 ± 0,000039 | 40 |
| Rastgele | depo_zor_01 | %20 | [5,67%, 50,98%] | 35,00 ± 4,24 | 0,000171 ± 0,000104 | 39 |
| Rastgele | depo_zor_02 | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,000134 ± 0,000020 | 40 |
| Rastgele | depo_zor_03 | %0 | [0%, 27,75%] | 0,00 ± 0,00 | 0,000382 ± 0,000227 | 40 |
| Tercih Tabanlı GA | bloklar_01_kolay | %100 | [72,25%, 100%] | 6,00 ± 0,00 | 0,319908 ± 0,063021 | 4040 |
| Tercih Tabanlı GA | depo_01_kolay | %100 | [72,25%, 100%] | 4,00 ± 0,00 | 0,147467 ± 0,015549 | 4040 |
| Tercih Tabanlı GA | bloklar_02_orta | %100 | [72,25%, 100%] | 8,00 ± 0,00 | 0,384920 ± 0,021043 | 4040 |
| Tercih Tabanlı GA | depo_02_zor | %100 | [72,25%, 100%] | 12,00 ± 0,00 | 0,745355 ± 0,061600 | 4040 |
| Tercih Tabanlı GA | depo_zor_01 | %100 | [72,25%, 100%] | 8,00 ± 0,00 | 0,296250 ± 0,031665 | 4040 |
| Tercih Tabanlı GA | depo_zor_02 | %90 | [59,58%, 98,21%] | 12,00 ± 0,00 | 0,732694 ± 0,096658 | 4040 |
| Tercih Tabanlı GA | depo_zor_03 | %30 | [10,78%, 60,32%] | 24,67 ± 6,43 | 1,240656 ± 0,044600 | 4040 |

## Kaynakça

[1] Ricardo Aler, Daniel Borrajo and Pedro Isasi. “Using Genetic Programming to Learn and Improve Control Knowledge.” Artificial Intelligence, 141(1–2):29–56, 2002.

[2] Richard E. Fikes and Nils J. Nilsson. “STRIPS: A New Approach to the Application of Theorem Proving to Problem Solving.” Artificial Intelligence, 2(3–4):189–208, 1971.

[3] David E. Goldberg. Genetic Algorithms in Search, Optimization, and Machine Learning. Addison-Wesley, 1989.

[4] Malte Helmert. “The Fast Downward Planning System.” Journal of Artificial Intelligence Research, 26:191–246, 2006.

[5] Jörg Hoffmann and Bernhard Nebel. “The FF Planning System: Fast Plan Generation Through Heuristic Search.” Journal of Artificial Intelligence Research, 14:253–302, 2001.

[6] John H. Holland. Adaptation in Natural and Artificial Systems. MIT Press, 1992.

[7] Stuart J. Russell and Peter Norvig. Artificial Intelligence: A Modern Approach. Pearson, 4th edition, 2020.

[8] C. Henrik Westerberg and John Levine. “GenPlan: Combining Genetic Programming and Planning.” Proceedings of the 19th Workshop of the UK Planning and Scheduling Special Interest Group, 2001.
