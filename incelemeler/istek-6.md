# İstek 6 — Yeni değerlendirme metrikleri (kod)

Tarih: 21 Kasım 2026

## Ne yapıldı

Geçiş riski sınıflandırıcısı ve güç tahmini için yeni metrikler eklendi, tüm sonuç dosyaları yeniden üretildi.

- `pvtr/metrics.py`
  - `mbe`: ortalama sapma; `evaluate` artık "nMBE %" de veriyor.
  - `best_threshold`: olasılık eşiği; varsayılan ölçüt MCC, isteğe bağlı F1. Yalnızca doğrulama tahminleriyle çağrılmalı.
  - `expected_calibration_error`: 10 eşit genişlikte kutuyla kalibrasyon hatası.
  - `classification_scores`: ROC-AUC, PR-AUC, Brier skill, log loss, log-loss skill (referans: eğitim bölümündeki geçiş oranı), ECE, eşik, precision, recall, F1, MCC, balanced accuracy, accuracy ve "hep 'değişim yok' demenin accuracy'si".
- `pvtr/models.py`: `fit_predict_proba(..., also_val=True)` doğrulama ve test tahminlerini ayrı döndürüyor.
- `pvtr/experiments.py`: `run_feasibility` eşiği doğrulama tahminlerinden seçip test bölümünü bu sabit eşikle puanlıyor, tam ve basit model için aynı metrikleri yazıyor.
- `tests/test_metrics.py`, `tests/test_experiments_smoke.py`: yeni testler. 33 test geçti (bulutta Python 3.13, sanal makinede Python 3.10).
- `results/feasibility_absolute.csv`, `results/feasibility_percentile.csv`, `results/feasibility_sensitivity.csv`, `results/baselines.csv`: yeniden üretildi. Eski metriklerin (ROC-AUC, PR-AUC, Brier skill, nRMSE) değerleri birebir aynı kaldı.
- `README.md`: Metrics satırı, fizibilite tablosu (MCC ve ECE sütunları) ve eşik paragrafı güncellendi.

Neden MCC: eşik F1'e göre seçildiğinde, geçişlerin çoğunlukta olduğu State Grid hücrelerinde (ör. sg6, 4 saat) basit model "her yerde geçiş var" diyerek recall 1,0 ve MCC 0 aldı; F1 yine yüksek göründü.

## Kontrol etmeni istediklerim

1. `best_threshold` içindeki MCC hesabı, `precision_recall_curve` çıktısından TP/FP/FN/TN türetmesiyle doğru mu? Uç durumlar: tek değerli olasılıklar, eşitlikler, precision = 0.
2. Eşik seçiminde test verisine sızıntı var mı? Test satırları eşik seçimine hiçbir yoldan giriyor mu?
3. Brier ve log-loss skill referansı (eğitim geçiş oranı) doğru ve adil mi? `log_loss` olasılık 0 ya da 1 olduğunda güvenli mi?
4. ECE uygulaması doğru mu (kutu sınırları, p = 1 durumu)?
5. README'deki sayılar `results/*.csv` dosyalarıyla uyuşuyor mu? Özellikle "MCC'de 8/8 yüzdelik ve 23/24 duyarlılık hücresi" ve "ROC-AUC, Brier, log-loss ve ECE'de 24/24" iddiaları.
6. Eksik ya da yanıltıcı bir metrik var mı? Cosine similarity bilerek eklenmedi (ölçeği görmez); accuracy yalnızca "hep 'değişim yok'" referansının yanında raporlanıyor.

Kapsam dışı: `docs/`, `_calistir/`.
