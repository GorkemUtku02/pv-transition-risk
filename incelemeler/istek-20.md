# İstek 20 — Test puanlama betiği, transfer kodu (karar 10), 5. oturum ve rakip seçimi

Tarih: 26 Kasım 2026
Bu, 18. paketin birinci turu. Test bölümü hiçbir model için açılmadı. Bu incelemeden sonra test bir kez puanlanacak (`scripts/score_test_split.py`) ve 6. Kaggle oturumu (transfer) çalışacak.

## A. İnceleme 19'un düzeltmeleri (3854eab)

- **K1:** `stats.superiority`'deki p artık sıfıra kaydırılmış bootstrap'tan: p = (1 + #{d* − d̂ ≤ d̂}) / (B + 1). Holm bu p'yi kullanıyor. Eski oran yalnızca betimsel. Ana karar kuralı (yüzdelik üst sınır < 0) değişmedi. Karar 9'da.
- **Y2:** karar 8'e Chronos-2'nin girdi gösterimi farkı.
- **Y3:** karar 9'a BCE etkisinin sürümler arası tutarlılığı (keşifsel tablo; çıkarım yalnızca seçilen sürümle).
- **E1, E2:** README ve paper-trace.

## B. 5. Kaggle oturumu, Chronos-2, rakip seçimi ve karar 10 (commit'lenmemiş; proje bilgisayarında)

- **5. oturum** (3854eab; kısa plan): DKASC'de Oracle (3 tohum) ve Chronos-2 (snapshot 29ec376). 4/4 bitti, içe alındı, `--strict` kontrolünden geçti.
- **`results/validation_scores_chronos.csv`:** Chronos-2, DKASC doğrulaması; geçiş nRMSE 1 sa 7,37, 4 sa 13,05.
- **`results/selection/rival.json`** (3854eab, temiz): karşılaştırılan model 1 sa xLSTM+Mamba ortalaması, 4 sa xLSTM. En güçlü rakip 1 sa xLSTM, 4 sa CNN-BiLSTM-Att. `check_selection` geçiyor.
- **Karar 10** (test açılmadan, proje sahibinin amacı netleştirmesiyle):
  - Bütün eğitim ve kararlar DKASC'de; başka veri setleri yalnızca test. Deney 1 (State Grid'de ayrıca eğitim) çıkarıldı.
  - Transfer için seçilen TRG-Net, no-BCE, xLSTM, Mamba ve TimeXer DKASC'de DHI'sız bir kez eğitilip State Grid'de değiştirilmeden çalıştırılır.
  - DKASC ana sonuçları ve kilitli seçimler değişmez.
- **Karar 10'un 26 Kasım sabahki düzeltmesi:** ilk metin State Grid'de "Global horizontal irradiance" sütununu kullanmayı söylüyordu. Veri kontrolünde bu sütunun öğle ortalamaları (194 / 199 / 130 W/m²) gerçek bir GHI için çok küçük çıktı; DKASC'nin DHI'sına (145) benziyor. "Total solar irradiance" (823 / 426 / 767) ise DKASC GHI'sına (902) karşılık geliyor. Transferde "Total solar irradiance" kullanılıyor, öteki sütun kullanılmıyor, modeller DHI'sız.

## C. Yeni kod (commit'lenmemiş)

- **`scripts/score_test_split.py`** (karar 9):
  - Önce `check_selection`.
  - Ardından üç seçimi kendi girdilerinden yeniden hesaplayıp dosyalarla karşılaştırıyor (inceleme 18, K2, E3): λ (`choose_lambda`), sürüm (`choose_version`), karşılaştırılan model ve rakip (`select_rival`, üç skor dosyası). `--dry-run` burada duruyor; gerçek dosyalarla çalıştırıldı, üç seçim de tutuyor.
  - Sonra test tahminleri `load_test_forecasts` ile okunuyor.
  - Birleştirmeler bütün doğrulamada öğrenilip teste uygulanıyor (karar 7); ikili ortalamalar tohum başına; LightGBM `score_validation.py`'deki gibi yeniden kuruluyor.
  - Çıktılar:
    - `results/test_scores.csv`;
    - `results/test_inference.json`: ana test (üstünlük + koruma, 1 sa ve 4 sa, kesişim-birleşim), 3 günlük bloklar, DM (h−1, 2h, Newey–West gecikmeleri), bileşenlere karşı (Holm), no-BCE'ye ve rakibe karşı, risk başlığının ve LightGBM sınıflandırıcısının test skorları (ROC-AUC, PR-AUC, Brier).
- **Transfer (karar 10):**
  - `pvtr/transfer.py`:
    - `without_dhi`;
    - `run_task`: TRG-Net adları `run_trg`'ye, diğerleri `run_one`'a;
    - `apply_run`: eğitilmiş bir DKASC eğitimini hedefin doğrulama ve test başlangıçlarında çalıştırıp bir eğitim klasörü biçiminde yazıyor. Pencere sütunları kaynaktan farklıysa reddediyor. Ağırlıkların SHA-256'sı özette.
  - `scripts/run_transfer.py`: iki adım. Önce DHI'sız DKASC eğitimleri (`train_models.py`'nin zamanlayıcısı, kilidi, atlama kuralı); sonra uygulama ve hedeflerde Chronos-2.
  - `scripts/kaggle_session.py`: plan adı `transfer` (`training_plan`, `planned_runs`).
  - 6. oturumun planı `kaggle/pvtr_train.ipynb`'de.
- **Testler:** `test_transfer.py`, `test_score_test_split.py`, `test_kaggle.py`'ye eklemeler. Toplam 128.
- **Duman testi** (bulutta, gerçek verilerle, CPU, 1 tohum, kısa eğitim, Chronos'suz): `run_transfer.py --smoke` DHI'sız DKASC'de 5 modeli eğitti (pencere sütunları: ghi, temp, rh, k, pcs, gün ve zaman sütunları, p; DHI yok), sonra her birini sg1, sg2 ve sg6'ya uyguladı: 15/15 uygulama `run_status` ok, çıkış kodu 0. Testin etiketleri transfer klasörlerine yazılmıyor. Duman testinden sonra tek düzeltme: özetteki `source run` artık makineye bağlı bir yol değil, `dkasc-nodhi/<model>/seed<n>` adı.

## Kontrol etmeni istediklerim

1. İnceleme 19'un maddeleri kapandı mı?
2. **`score_test_split.py`:** karar 2.2–2.4 ve 9'u doğru uyguluyor mu?
   - Ana iddianın satırları, tohum eşleştirmesi, kesişim-birleşim;
   - koruma şartının tüm gündüzde olması;
   - DM'nin d serisi ve gecikmeleri;
   - Holm'un kapsamı (bileşen havuzunun her üyesi, ufuk başına);
   - birleştirmelerin teste uygulanışı (bütün doğrulamada öğrenme);
   - tohumsuz modellerin işlenişi.

   Test açıldıktan sonra değiştirilmesi gerekecek bir şey görüyor musun? Bu betik bir kez çalışacak.
3. **Seçimlerin yeniden hesaplanması:** yeterli bir güvence mi?
4. **Transfer tasarımı:**
   - DHI'sız DKASC modelleri ve State Grid'de "Total solar irradiance" kullanılması savunulabilir mi?
   - "Global horizontal irradiance" sütunu hakkındaki çıkarım yeterince temkinli mi?
   - Transferde karşılaştırma (TRG-Net ile karşılaştırılan modelin DHI'sız karşılığı ve no-BCE) adil mi?
   - `apply_run`'da hedefte hiçbir şeyin öğrenilmediği doğru mu?
5. **Kod:** `run_transfer.py` ve `kaggle_session.py` değişikliği eğitim güvencelerini koruyor mu?
6. **Belgeler:** README, paper-trace ve kararlar 9–10 kodla tutarlı mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
