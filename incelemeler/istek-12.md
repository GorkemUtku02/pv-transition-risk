# İstek 12 — Kanıt düzeni, 2. aşama model kodu ve GPU hız testi

Tarih: 22 Kasım 2026
Bu, 12 numaralı paketin birinci turu. Kod paketidir: kodu oku, testleri ve sonuç dosyalarını kontrol et. Henüz hiçbir derin model sonucu yok; hız testi yalnızca süre ve bellek ölçüyor.

## 1. Kanıt düzeni (commit 5eb247e)

- `pvtr/provenance.py`: her sonuç dosyasının yanına `<dosya>.meta.json` yazıyor (komut, kod hash'i ve dosya bazında hash'ler, git commit, girdi verilerinin ve sonucun SHA-256'sı, Python/paket/donanım). git çağrılmıyor, commit `.git` klasöründen okunuyor.
- `scripts/run_baselines.py`, `scripts/run_feasibility.py`: kaydı otomatik yazıyor. Faz 1'in yedi sonuç dosyası iki kez sıfırdan üretildi; CSV'ler bayt bayt aynı çıktı, kayıtlar en son koda göre yazıldı.
- `scripts/verify_data.py`, `scripts/check_provenance.py`; `results/data_checksums.txt`.
- `docs/data-sources.md`: DKASC indirme sayfası, ham ve kesit dosya SHA-256'ları; State Grid veri makalesi, GitHub deposu ve commit'i, orijinal dosyaların SHA-256'ları. `docs/paper-trace.md`: makaledeki öğe → sonuç dosyası → komut.
- `pvtr/config.py`: varsayılan veri klasörü artık repo kökünden `data/raw` (git'e girmiyor).
- `pv-transition-risk.code-workspace`: VS Code görevleri; hiçbiri kendiliğinden çalışmıyor.

## 2. 2. aşama: derin modeller

- `pvtr/deep/windows.py`: 24 saatlik pencere (96 adım), sabit fiziksel ölçekleme (hiçbir istatistik uydurulmuyor), eksik değer 0 + bayrak; bilinen gelecek (hedef zamanlardaki açık gök zarfı ve saat); hedefler baseline'ın `power_target` satırları.
- `pvtr/deep/experts.py`: xLSTM, Mamba ve TimeXer aynı pencerede kodlayıcı; hepsinde aynı biçimde doğrusal çıkış (kodlayıcı çıktısı + bilinen gelecek → 3 ufuk). TimeXer'in kendi normalizasyonu ve çıkış katmanı kullanılmıyor (gerekçe docstring'de).
- `pvtr/deep/train.py`: ufuklara eşit ağırlıklı maskeli MSE, AdamW, batch 128 (gerekçe: saf PyTorch Mamba belleği), doğrulamaya göre erken durdurma, en iyi ağırlıklar; test bölümüne dokunulmuyor. Hız testinden sonra yalnızca TensorBoard etiketleri değişti.
- `pvtr/third_party/`: xlstm (NX-AI, Apache 2.0), mambapy (MIT), Time-Series-Library TimeXer (MIT). `SOURCE.md` ve `LICENSE` her klasörde; değişiklikler `# pvtr change` ile işaretli. TimeXer'in kendi deposunda lisans dosyası olmadığı için aynı grubun MIT lisanslı kütüphanesinden alındı.
- `tests/test_deep.py` (torch gerekiyor); toplam 61 test.
- `scripts/pilot_timing.py` ve sonucu `results/pilot_timing.csv` (+ `.meta.json`): RTX 4050 Laptop, 3 tur. Saniye/tur: xLSTM 72,6, Mamba 50,2, TimeXer 2,5; tepe bellek 1,0 / 2,6 / 0,1 GB.
- Hesaplama planı güncellendi: `docs/model-secimi.md` (Compute plan), `docs/teklif.md` (Risks), `docs/kararlar.md` 2.4 (yalnızca "Kaggle bütçesi" yerine "GPU süresi").

## Kontrol etmeni istediklerim

1. **Sızıntı:** pencere, bilinen gelecek vektörü ve hedeflerde gelecekten bilgi giriyor mu? Pencerenin önceki bölüme uzanması ve `pcs` (açık gök zarfı) kullanımı doğru mu?
2. **Adil karşılaştırma:** üç uzman aynı girdiyi, aynı hedef satırlarını ve aynı eğitim ayarlarını görüyor mu? Çıkış katmanının değiştirilmesi ve TimeXer'de normalizasyonun kapatılması makalede savunulabilir mi?
3. **Üçüncü taraf kod:** lisanslar, kaynak kayıtları ve işaretli değişiklikler yeterli ve doğru mu? xLSTM'de `cuda_init.py` değişikliği davranışı bozuyor mu?
4. **Eğitim döngüsü:** maskeli kayıp, erken durdurma, en iyi ağırlıkların saklanması ve tohum kullanımında hata var mı? Belirlenimcilik (determinism) iddiası doğru mu?
5. **Kanıt kayıtları:** `.meta.json` içeriği, `check_provenance.py` ve `verify_data.py` bir sonucun kaynağını gerçekten kanıtlıyor mu? Eksik bir alan var mı?
6. **Hız testi ve plan:** süre tahminleri doğru hesaplanmış mı, plan gerçekçi mi?
7. Kod, README, `docs/` ve sonuç dosyaları arasında çelişki var mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
