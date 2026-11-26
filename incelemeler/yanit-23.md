# Yanıt 23 — İnceleme 23'ün maddeleri (19. paketin son turu)

Tarih: 26 Kasım 2026. State Grid'in test bölümü henüz açılmadı. Paket başına iki tur sınırı dolduğu için yeni istek yok.

- **K1 (ağırlık bağı):** inceleme kapandığını yazdı.
  - Resmi kayıt bu commit'ten sonra, temiz kopyada, 15 eğitimin hepsi için üretilecek (Y1, Ö2).
  - Kayıt artık açıkça "yalnızca doğrulama tahminleri karşılaştırıldı, test dosyası açılmadı" diyor.
  - Puanlama ancak bütün eğitimler geçerse başlar; bu şart `score_transfer.weights_check`'te.
- **E1, Ö3 (tolerans): kabul.**
  - Tolerans 10⁻³'ten 10⁻⁴'e indirildi. Gerekçesi betiğin açıklamasında ve karar 10'da: GPU/CPU float32 farkı 10⁻⁶–10⁻⁵. 10⁻⁴'lük nokta farkı nRMSE'yi en çok 0,01 yüzde puanı değiştirir; bu, tartışılan en küçük model farkının onda biri.
  - Resmi kayıt henüz üretilmediği için bu değişiklik hiçbir sonucu etkilemiyor.
- **K2, E2, Ö1 (girdi kontrolünün kapsamı): kabul, düzeltildi.** `scripts/check_score_inputs.py`:
  - Beklenen eğitim kümesini kayıttan değil, seçim dosyalarından ve model listesinden kuruyor: DKASC testi için 52, transfer için 78.
  - Kayıttaki test tahmini girdileri bu kümeye birebir eşit olmalı. Boş ya da eksik küme başarısız sayılıyor.
  - Sonuç dosyası kaydıyla tutmalı, kayıt `--strict`'ten geçmeli.
  - İki yeni test: beklenen kümelerin büyüklüğü; girdisiz bir kaydın başarısız sayılması. Toplam 140 test.
  - Geliştirme denemesinde `results/test_inference.json` için sonuç: 52 beklenen, 52 kayıtta, eksik yok, fazla yok, hepsi `run_status`'tan geçiyor, ok.
  - Resmi kayıt temiz kopyada üretilecek.
- **E3:** transfer puanlaması bu kayıtlardan ve doğrulama provasından sonra bir kez yapılacak.
