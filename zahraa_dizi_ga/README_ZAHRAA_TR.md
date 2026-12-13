# Hibrit Dizi Genetik Algoritması — Teknik Dokümantasyon

## 1. Amaç ve ortak altyapı

`HibritDiziGAPlanlayici`, genetik algoritmayı ortak STRIPS motoruyla birlikte
çalıştırır. Problem verileri [`ortak_veriler/`](../ortak_veriler/) altındaki JSON
dosyalarından yüklenir. Durum geçişleri, eylem önkoşulları ve hedef doğrulaması
için [`strips_motoru.py`](../ortak_veriler/strips_motoru.py) kullanılır.

Çalıştırma kapsamı, mevcut `egitim/` ve `test/` dizinlerindeki tüm problem
dosyalarıdır. Bu veri kümesinde eğitimde iki kolay problem; testte ise orta
zorluktaki `bloklar_02_orta` ve zor `depo_02_zor` bulunur. Zorluk seviyesi,
dosyanın `zorluk_seviyesi` alanından okunur. Ayrı bir `zor_testler/` dizini
bulunmadığından zor problem `test/depo_02_zor.json` üzerinden değerlendirilir.

## 2. Kromozom gösterimi

`EylemDizisiKromozomu`, grounded STRIPS eylemlerinden oluşan değişmez bir
dizidir:

```text
EylemDizisiKromozomu(eylemler: tuple[str, ...])
```

Her gen, örneğin `USTTEN_AL(A, B)` veya `GIT(R1, Koridor1, RafA)` gibi,
`gecerli_eylem_havuzu` içinden alınmış somut bir eylemdir. Havuzda bulunması,
eylemin dizinin o konumunda uygulanabilir olduğu anlamına gelmez; uygulanabilirlik
mevcut durumdaki STRIPS önkoşullarına bağlıdır.

## 3. Uygunluk fonksiyonu

`DiziDegerlendirici.UygunlukHesapla` her planı başlangıç durumundan itibaren
ortak motorun `plani_simule_et(..., hedefte_dur=False)` metodu ile tamamen
çalıştırır. Böylece hedefe ulaşıldıktan sonra gelen genler de değerlendirilir.

Kullanılan denklem:

```text
F(P) = 100 × I_hedef(P)
       − 10 × N_geçersiz(P)
       − 1 × |P|
       − 1 × C(P)
```

- `I_hedef(P)`, simülasyon sonundaki durum hedefi sağlıyorsa 1, aksi halde 0’dır.
- `N_geçersiz(P)`, uygulanamayan eylem sayısıdır.
- `|P|`, kromozomdaki toplam eylem sayısıdır.
- `C(P)`, uygulanabilen eylemlerin toplam maliyetidir; maliyetler problem
  dosyasındaki eylem şemalarından gelir.

Bu katsayılar ortak veri sözleşmesinde tanımlanmadığından, bu deneylerde
kullanılan ve ekip üyesi tarafından onaylanan değerlerdir; ekip geneli için
standart kabul edilmeden önce sözleşmeye eklenmelidir.

## 4. Hibrit evrim ve sembolik işlem

Her çalıştırmada aşağıdaki sıra uygulanır:

1. **Başlangıç topluluğu:** `SadeceGecerliUretim`, her gen için mevcut durumdaki
   yasal eylemleri `gecerli_eylemleri_getir(durum)` ile seçer.
2. **Seçim:** Turnuva seçiminde üç aday arasından uygunluğu en yüksek olan
   ebeveynler seçilir.
3. **Çaprazlama:** Tek kesim noktalı çaprazlama uygulanır. Ebeveynler yasal olsa
   bile birleşen yavrunun eylem sırası önkoşulları bozabileceğinden çaprazlama
   sonrasında onarım yapılır.
4. **Onarım:** `Onarma`, mevcut durumda yasal olmayan geni, yine
   `gecerli_eylemleri_getir(durum)` ile bulunan eylemlerden biriyle değiştirir.
   Seçim, önce hedefte eksik koşul sayısını azaltmaya, eşitlikte düşük maliyete
   ve son olarak eylem adına göre sıralamaya dayanır. Yasal eylem yoksa ilgili
   gen silinir. Onarım tamamında ortak motorla doğrulanır.
5. **Mutasyon:** Mutasyon olasılığı gerçekleşirse
   `SadeceGecerliUretim.mutasyon`, yalnızca mevcut durumdaki yasal alternatifleri
   kullanır ve değişen durumdan sonraki kuyruğu yeniden yasal olarak üretir.
6. **Elitizm:** Her neslin en iyi bireyi sonraki nesle korunur.

`Reddetme` ayrı bir strateji olarak geçersiz planı değiştirmeden dışlar; hibrit
planlayıcının etkin akışı ise yasal başlangıç üretimi, çaprazlama sonrası onarım
ve yasal mutasyondur.

## 5. Deney parametreleri ve ölçümler

Varsayılan deney parametreleri:

| Parametre | Değer |
|---|---:|
| Topluluk büyüklüğü (`populasyon_buyuklugu`) | 40 |
| Nesil sayısı (`nesil_sayisi`) | 100 |
| Çaprazlama olasılığı (`caprazlama_orani`) | 0.80 |
| Mutasyon olasılığı (`mutasyon_orani`) | 0.15 |
| Turnuva büyüklüğü (`turnuva_buyuklugu`) | 3 |
| Elit birey sayısı | 1 |
| Azami kromozom uzunluğu | `max(12, 4 × nesne sayısı + 4)` |
| Rastgele tohumlar | 42–51 (her problem için 10 çalıştırma) |

- `arama_emegi`, evrim sırasında yapılan `UygunlukHesapla` çağrılarının
  sayısıdır. Varsayılan ayarlarda her çalıştırma için
  `40 × (100 + 1) = 4.040` değerlendirme yapılır.
- `egitim_suresi_sn`, başlangıç topluluğunun üretilmesi, evrim, onarım ve
  uygunluk değerlendirmelerinin süresini kapsar.
- `cikarim_suresi_sn`, en iyi kromozomun arama bittikten sonra ortak STRIPS
  motoruyla son kez simüle edilip doğrulanma süresidir; eğitim süresine dahil
  değildir.
- `toplam_duvar_saati_sn`, bu iki sürenin toplamıdır.

Bu tanımlar [ortak veri ve çıktı sözleşmesi](../ortak_veriler/VERI_SOZLESMESI_TR.md)
ile uyumludur.

## 6. Gerçek deney sonucu

Sonuçlar [`sonuclar/hibrit_dizi_ga_sonuclar.json`](sonuclar/hibrit_dizi_ga_sonuclar.json)
dosyasında tutulur. Dört problem için toplam 40 çalıştırma ve 161.600 uygunluk
değerlendirmesi kaydedilmiştir. Tüm dönen planlar eylem bakımından yasaldır;
17 çalıştırma hedefe ulaşmıştır. `depo_02_zor` problemi 10 tohumun hiçbirinde
çözülememiştir. Bu başarısızlıklar `basarisizlik_nedeni` alanında Türkçe olarak
belirtilmiştir.

## 7. Çalıştırma

Python 3.10 veya üzeri gerekir; harici Python paketi kullanılmaz. Depo kökünden:

```powershell
python -m zahraa_dizi_ga.hibrit_deney
python -m unittest discover -s zahraa_dizi_ga -p "test_*.py" -v
```

İlk komut mevcut problem dosyalarını yeniden çalıştırır ve
`zahraa_dizi_ga/sonuclar/hibrit_dizi_ga_sonuclar.json` dosyasını günceller. İkinci
komut birim testlerini çalıştırır.
