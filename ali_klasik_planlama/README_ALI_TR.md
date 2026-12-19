# Sembolik Klasik Planlama Modülü (`ali_klasik_planlama`)

Bu modül, `ortak_veriler/strips_motoru.py` altyapısı üzerine inşa edilmiş deterministik klasik planlama (A* ve BFS) ile rastgele yürüyüş (Random Walk) taban çizgisi deneylerini içerir.

## Dosya Yapısı
- `sembolik_motor.py`: Ortak STRIPS motoru ile uyumlu durum geçiş ve doğrulama sarmalayıcısı (US-1.1).
- `problem_uretici.py`: Eğitim ve test veri setlerindeki JSON senaryolarını yükleyen yardımcı modül.
- `planlayicilar.py`: Admissible sezgisel fonksiyonlu `KlasikPlanlayici` (A* / BFS) ve `RastgelePlanlayici` sınıfları (US-1.2, US-1.3, US-1.4).
- `deneyleri_calistir.py`: Tüm problemler ve zor test senaryoları üzerinde deneyleri çalıştırıp JSON raporları üreten ana betik (US-1.5).

## Çalıştırma
Proje kök dizininden aşağıdaki komutu çalıştırın:

```bash
python ali_klasik_planlama/deneyleri_calistir.py