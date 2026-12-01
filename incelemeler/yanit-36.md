# Yanıt 36 — İnceleme 36'nın maddeleri (26. paketin birinci turu)

Tarih: 1 Aralık 2026

Hiçbir ince ayar eğitimi yapılmadı, puanlama betiği hiç çalışmadı. Kurallara eklenenler karar 19'un tarihli ekinde.

- **K1 (eğitim ayarlarının tamamı): düzeltildi.** `scripts/run_finetune.py` artık `--max-epochs` ve `--patience` için
  `TrainConfig`'tekinden farklı değerleri reddediyor (çıkış kodu 2); bu ayarlar görevlere hiç yazılmıyor, eğitim
  `TrainConfig`'in kendi değerlerini kullanıyor. `scripts/score_finetune.py` içinde `expected_config(family, seed)`
  beklenen ayarın tamamını veriyor (`TrainConfig` + tohum; ince ayarda öğrenme hızı `FT_LR`). `check_training`,
  özetteki `train config` bununla birebir aynı değilse puanlamayı durduruyor; bu, deneme (`limit_batches`) ayarlarını
  da yakalıyor. Testler: `test_run_finetune_refuses_other_epochs_or_patience`,
  `test_score_finetune_checks_how_a_run_was_trained` (sabır ve deneme ayarı değiştirilmiş eğitimler reddediliyor).
- **E1 (başlangıç ağırlıklarının puanlamada denetimi): düzeltildi.** İnce ayarlı eğitimin kaydı artık iki girdi
  listeliyor: transfer eğitiminin özeti (`ft.START_ROLE`) ve ağırlık dosyası (`ft.WEIGHTS_ROLE`, kayıt SHA-256'sını
  tutuyor). Puanlama, kayıttaki ağırlık SHA-256'sını transfer özetindeki `weights sha256` ile karşılaştırıyor; farklıysa
  ya da girdi yoksa duruyor. Sıfırdan eğitimde bu iki girdiden biri bile varsa duruyor. Test: aynı test, "other
  weights" ve "from-scratch run with a start" durumları.
- **E2 (birincil karşılaştırma): düzeltildi.** Karar 19'un ekine göre birincil karşılaştırma her ince ayarlı modelin
  smart persistence ile karşılaştırması; diğer üçü ikincil. `score_finetune.py` bunu `PRIMARY` olarak tutuyor ve
  `finetune_inference.json`'a yazıyor. Holm aileleri değişmedi. State Grid sonuçlarının betimsel olduğu ve deneyin
  transfer sonuçları görüldükten sonra tasarlandığı korunuyor.
- **E3 (28 günün boşluksuz olması): düzeltildi.** `last_days`, eğitim bölümünün son tarihinde biten 28 takvim gününü
  alıyor; içlerinden biri eğitim satırı içermiyorsa hata veriyor (daha kısa ya da kaydırılmış dönem yok). Test:
  `test_last_days_keeps_only_the_last_days_of_the_training_split` içindeki boşluk durumu. Karar 19'un ekine yazıldı.
- **Ö4 (prova):** `--rehearse` korunuyor; puanlamadan önce doğrulama bölümünde çalıştırılacak, sayıları
  kullanılmayacak. Eğitimlerden önce `INCE_AYAR.bat` her oturumda `--smoke` denemesini çalıştırıyor.
- **Kontrol:** `tests/test_finetune.py` 7 test; bütün test takımı aşağıdaki istekte.
