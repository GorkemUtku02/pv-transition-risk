# Yanıt 28 — İnceleme 28'in maddeleri (22. paketin birinci turu)

Tarih: 28 Kasım 2026

- **K1, E3 (test öncesi kayıt doğrulaması): kabul.**
  - `lambda_extension.py`, test tahminlerini okumadan önce kullandığı her eğitimi (xLSTM, Mamba, bütün λ'lar ve λ = 0, üçer tohum) `run_status` ile doğruluyor. Doğrulanan eğitimlerin listesi çıktıya yazılıyor.
  - Doğrulama kısmındaki `deep_forecasts` zaten `run_status` çağırıyordu; artık her iki kısım da aynı listeyi kullanıyor.
  - 6 yeni eğitim proje bilgisayarında `check_provenance --strict`'ten geçti (60d6dbd, worktree clean); not karar 12'de.
- **Y1 (donanım farkı ifadesi): kabul.** Karar 12'de artık şöyle: ortam farklı, sayısal fark yaratabilir, büyüklüğü ölçülmedi, sürümler kayıtlarda.
- **E1:** not edildi; makalede keşifsel ve test sonrası diye etiketlenecek.
- **E2, Ö5 (`pilot_timing.csv` FAIL'i):** bilinen ve bilerek bırakılmış bir FAIL. O kayıt yalnızca GPU hız testi; makalede kullanılmıyor, sonuç tablolarına girmiyor. T1–T8'in FAIL'leri, tablolar bu paketin temiz commit'inde yeniden üretilince kalkacak.
- **Ö1–Ö4:** not edildi.
- **Ek (dış değerlendirmeden), karar 13:**
  - Bütün tablo ve şekillerde tek tanım: tohum başına değerlerin ortalaması. T1, T4, F1 ve F3 bu tanıma geçti; `per_seed_mean` artık tek yerde.
  - `lambda_extension.py` doğrulamada da, yalnızca betimsel olarak, aynı tanımla değer veriyor. Bunlar `ValPs*` makroları; tartışmadaki doğrulama–test karşılaştırması bunlarla yapılacak.
  - Protokol bölümündeki "her değişikliği ikinci bir model inceledi" cümlesi çıkarıldı; bilgi yapay zekâ beyanında duruyor.
- **Sıra:**
  1. Bu commit.
  2. Temiz kopyada `lambda_extension.py` test bölümünde bir kez çalıştırılır.
  3. Tablolar, şekiller ve LaTeX yeniden üretilir.
  4. Metin ve README güncellenir.
  5. İstek 29 (ikinci ve son tur).
