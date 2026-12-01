# İstek 38 — 27. paket, birinci tur: öğrenme hızı duyarlılığı (karar 20), eğitimden önce

Tarih: 1 Aralık 2026

Proje sahibi, olası bir hakem itirazı (hiperparametre araması yok) için bir deney daha istedi: sekiz bağımsız derin
modelin DKASC'de 3×10⁻⁴ ve 3×10⁻³ öğrenme hızlarıyla da eğitilmesi ve yalnız doğrulama bölümünde 10⁻³ ile
karşılaştırılması. Kurallar `docs/kararlar.md` karar 20'de. Hiçbir eğitim yapılmadı, puanlama betiği hiç çalışmadı.
Eğitimler bu turun düzeltmeleri commit'lendikten sonra Kaggle'da (7. oturum) başlayacak.

## Ne değişti

- **Karar 20** (`docs/kararlar.md`): modeller, öğrenme hızları, değişmeyen ayarlar, yalnız doğrulama bölümünde
  betimsel değerlendirme, test tahminlerinin hiç puanlanmaması, makalede nasıl raporlanacağı, sınırlılıklar.
- **Kod** (yalnız yeni dosyalar; önceki kayıtların bağlı olduğu dosyalar değişmedi):
  - `pvtr/deep/lr_check.py`: öğrenme hızları, klasör adları, planlanan eğitimler.
  - `scripts/run_lr_check.py`: `train_models.py`'nin zamanlayıcısı; görevler ana eğitimden yalnız öğrenme hızında
    ayrılıyor; başka dönem, sabır, model ya da veri seti reddediliyor.
  - `scripts/kaggle_lr_session.py`: `kaggle_session.py`'yi değiştirmeden `training_plan` ve `planned_runs`'ı yalnız
    kendi sürecinde genişletiyor (karar 12'deki yöntem). `kaggle/launch.py` plan `["lrcheck"]` olduğunda bunu
    başlatıyor; `kaggle/pvtr_train.ipynb`'de yalnız plan hücresi değişti (7. oturum).
  - `scripts/score_lr_check.py`: yalnız `val_predictions.npz`; her eğitimin bütün eğitim ayarı, pencereleri ve
    `run_status` denetimi; tablo ve özet (en iyi hız, 10⁻³'e göre fark, Spearman ve Kendall τ-b).
  - `tests/test_lr_check.py` (6 test; toplam 174, hepsi geçti). Bulutta CPU ile kısa deneme (`--smoke`): 16
    eğitimin 16'sı başladı ve bitti.
- `README.md`, `KOD_HARITASI.md`.

## Neye bakılsın

1. **Önceden sabitleme:** Karar 20, sonucu görmeden belirlenmiş bir duyarlılık analizi için yeterince kesin mi?
   Sonradan seçim yapmaya açık bir boşluk var mı (ör. hangi istatistiğin raporlanacağı, hangi ufkun öne çıkacağı)?
2. **Adillik:** Yeni eğitimler ana eğitimlerden gerçekten yalnız öğrenme hızında mı ayrılıyor (pencereler, ayarlar,
   donanım)? Karşılaştırma noktası olan 10⁻³ eğitimleri aynı ölçüyle mi okunuyor?
3. **Test bölümü:** Bu eğitimlerin test tahminlerine hiçbir yoldan dokunulmadığı kodda ve kuralda açık mı? Ana
   sonuçların değişmeyeceği yeterince açık yazılmış mı?
4. **Kod:** `run_lr_check.py`'nin görevleri, `kaggle_lr_session.py`'nin planı ve `score_lr_check.py`'nin denetimleri
   doğru mu? Önceki eğitimlerin kayıtlarını bozabilecek bir değişiklik var mı?
5. **Yorum:** Doğrulama bölümünün test bölümünden farklı mevsimde olması ve erken durdurmanın da doğrulamaya bakması,
   bu analizin söyleyebileceklerini nasıl sınırlıyor? Sınırlılıklar doğru yazılmış mı?

Bu, 27. paketin birinci turu.
