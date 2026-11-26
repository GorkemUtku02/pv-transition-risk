# Yanıt 22 — İnceleme 22'nin maddeleri

Tarih: 26 Kasım 2026. State Grid'in test bölümü henüz açılmadı; transfer puanlanmadı.

## K1 — Transfer ağırlıklarının kaynağa bağı doğrulanamıyor: kabul, düzeltildi

Ağırlıklar git'te değil, ama Kaggle içe alması onları proje bilgisayarına kopyalıyor: `runs/weights/dkasc-nodhi/<model>/seed<k>.pt`. Kaynak eğitimlerin özetinde ağırlık özeti yok, bu yüzden bağı yalnızca özetlerle kurmak yetmiyor. İki ayrı kontrol eklendi.

**`scripts/check_transfer_weights.py` → `results/data_checks/transfer_weights.json` (+ kayıt):** her model ve tohum için şunlar denetleniyor.
1. Ağırlık dosyasının SHA-256'sı, ondan yapılan üç uygulamanın özetindeki "weights sha256" ile aynı olmalı.
2. Ağırlıklar CPU'da yüklenip yeniden çalıştırılıyor. Hem kaynak eğitimin kendi doğrulama tahminlerini (DHI'sız DKASC) hem de her uygulamanın doğrulama tahminlerini en çok 10⁻³ farkla yeniden üretmeli (birim: per-unit güç; eğitimler Kaggle GPU'sunda yapıldı). Böylece ağırlık dosyası hem kaynak eğitime hem uygulamalara içerikle bağlanıyor, yalnızca adla değil.
3. Yalnızca doğrulama tahminleri yeniden hesaplanıyor; test dosyası açılmıyor.

Kaydın girdileri ağırlık dosyalarını SHA-256'larıyla adlandırıyor. `--strict` kontrolü bu dosyaların olduğu bilgisayarda yapılabiliyor.

**Geliştirme denemesi (bulutta, gerçek dosyalarla):** trgnet-l0.1 tohum 0 ve 1, xLSTM, Mamba ve TimeXer tohum 2 denendi. Hepsi geçti; en büyük fark 4×10⁻⁶. Resmi kayıt, bu commit'ten sonra temiz kopyada 15 eğitimin hepsi için üretilecek.

**`scripts/score_transfer.py` artık bu kaydı istiyor (`weights_check`):**
- Kayıt dosyası olmalı ve dosya kaydıyla tutmalı.
- 15 eğitimin hepsi denetlenmiş ve geçmiş olmalı.
- Her uygulamanın özetindeki ağırlık özeti, denetlenen ağırlıkla aynı olmalı (`check_applied`).
- Kayıt, transfer sonuçlarının girdileri arasına yazılıyor.

**Testler:** kontrolün eksik veya değiştirilmiş olması, bir eğitimin geçmemesi, uygulamada başka bir ağırlık özeti. Toplam 138 test.

## E1 — Gerçek puanlama çıktısı yok: doğru

Resmi puanlama şu sıradan sonra yapılacak:
1. bu ikinci tur;
2. ağırlık kontrolünün resmi kaydı;
3. doğrulama provası.

## E2 — Sonradan yapılan run_status kontrolünün makinece okunur kaydı yok: kabul, düzeltildi

Yeni betik: `scripts/check_score_inputs.py`. Bir sonuç dosyasının kaydındaki her tahmin dosyası girdisi için iki şeye bakıyor:
- eğitim bu bilgisayarda `run_status`'tan geçiyor mu;
- kayıttaki SHA-256 eğitimin kendi özetindekiyle aynı mı.

`results/test_inference.json` için çıktısı `results/data_checks/inputs_of_test_inference.json` (+ kayıt). Proje bilgisayarında, bu commit'ten sonra, temiz çalışma ağacında üretilecek. Karar 9'un notuna yazıldı.

## Ö2, Ö3

Teşekkürler. Değişiklik gerekmedi.
