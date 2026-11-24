# Kaggle oturumları

Her oturum için tarih, commit, sonuç ve karar. Oturumun kendi kaydı `results/kaggle/session-<zaman>.json`, yalnızca
sonuçları projeye alınan oturumlar için depoda.

| # | Başlangıç | Commit | Sonuç | Karar |
| --- | --- | --- | --- | --- |
| 0 | 22 Kasım 2026, 22:19 | 78b7724 | Eğitim başlamadı. Paket ve notebook kontrolleri geçti, ama Kaggle yüklenen `.gz` dosyalarını açtığı için DKASC dosyaları bulunamadı. | Veri dosyalarına `.pvtr` eki (ed6652f). |
| 1 | 22 Kasım 2026, 22:40 | ed6652f | 2,55 saat. 96 eğitimden 85'i bitti ve doğrulandı (`--strict` geçti). 11'i başlar başlamaz durdu: DKASC'de TimeXer, iTransformer ve CNN-BiLSTM-Attention (her birinin üç tohumu), State Grid 2 ve 6'da Mamba tohum 1. Durdukları an, aynı GPU'da başka eğitimlerin sürdüğü anlara denk geliyor. Neden: GPU'lar eğitimlere kuyruktaki sıralarına göre dağıtılıyordu ve işçi süreçler bitmiş eğitimlerin GPU belleğini tutmaya devam ediyordu. Bir GPU'ya sınırdan (2) fazla eğitim düşebildi; büyük olasılıkla GPU belleği yetmedi. Hata metni yalnızca Kaggle logunda kaldı. | `train_models.py` düzeltildi: her GPU'ya en çok 2 eğitim, her eğitime yeni bir süreç, hata metni `runs/failed/` altına. `train_models.py` her eğitimin kaydında yer aldığı ve 1. oturumdaki "GPU'yu paylaşan eğitim sayısı" kaydı garanti edilmediği için 96 eğitimin hepsi tek commit'le yeniden yapılacak (yaklaşık 2,5 GPU saati). 1. oturumun çıktısı depoya alınmadı. |
| 2 | 24 Kasım 2026, 14:36 | 79139fb | 2,89 saat. 96 eğitimin 96'sı bitti ve doğrulandı; bütün adımlar geçti (veri, 89 test, eğitim, `--strict`). GPU başına en çok 2 eğitim. | Sonuçlar `scripts/import_kaggle_results.py` ile depoya alındı; 96 eğitim ve iki kayıt proje bilgisayarında `--strict` kontrolünden geçti. |
