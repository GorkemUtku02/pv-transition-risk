# İstek 16 — TRG-Net kodu, karar 4 ve 5, inceleme 15'in düzeltmeleri

Tarih: 25 Kasım 2026
Bu, 16 numaralı paketin birinci turu. Kod ve karar paketidir. Hiçbir TRG-Net eğitimi yapılmadı; bu paket incelemeden sonra Kaggle'da eğitilecek. Test bölümü hiçbir model için açılmadı.

## A. İnceleme 15'in düzeltmeleri (paket 15'in ikinci ve son turu)

`incelemeler/yanit-15.md`'deki kararların uygulanıp uygulanmadığını kontrol et:

- K1: `results/validation_scores.csv` tam hassasiyetle yazılıyor; `select_rival` bu değerlerle sıralıyor.
- Y2, Y3: `docs/kararlar.md` 2.1'deki açıklama ve `scripts/score_validation.py` docstring'i.
- E1: sonuçlar artık commit'ten üretiliyor. `validation_scores.csv` ve bulut test raporu 425bbf2'nin dosya listesiyle yeniden üretildi; kayıtlarında `git_head` 425bbf2 ve `worktree: clean`. a856034'te depoya girdi. Faz 1 kayıtları 668dc7d'den (temiz).
- E2: docstring'deki var olmayan betik adı kaldırıldı; `select_rival` havuz eksikken hata veriyor.
- E3: `window_observed` `np.isfinite` kullanıyor.

## B. Karar 4 (25 Kasım 2026, 425bbf2): ana iddianın yeniden tanımlanması

Proje sahibinin kararı: ana iddia artık TRG-Net'in **kendi bileşenlerini ve onların basit birleşimlerini** geçip geçmediği. Bileşen havuzu, bu sırayla:
- xLSTM, Mamba ve TimeXer (her biri tek başına);
- üç ikili ortalama (xLSTM+Mamba, xLSTM+TimeXer, Mamba+TimeXer);
- statik topluluk, B1a, B1b, B2.

Karşılaştırılan model bu havuzdan 2.2'nin kuralıyla, DKASC doğrulamasında seçiliyor. Eski ana iddia (bütün modellerin en güçlüsü) ikincil ve betimsel. Kararda neyin görülmüşken değiştirildiği yazılı: tek başına modellerin doğrulama skorları görülmüştü, hiçbir test skoru hesaplanmamıştı. Kod: `pvtr/scoring.py` (`EXPERTS`, `PAIRS`, `COMPONENT_POOL`, `pair_average`); `scripts/score_validation.py` ikili ortalamaları da puanlıyor. Teklif (`docs/teklif.md`), README ve `docs/paper-trace.md` buna göre güncellendi.

## C. TRG-Net (bu paket)

- **Karar 5** (`docs/kararlar.md`): teklifte açık kalan ayrıntılar, hiçbir TRG-Net ya da birleştirme sonucu yokken sabitlendi. Kararda neyin görülmüş olduğu yazılı.
  - Dallar: tek başına boyutlarıyla üç uzman, her birinin kendi çıkış katmanı; rastgele başlangıçtan birlikte eğitiliyor.
  - Ortak kodlayıcı: tek katmanlı 64 birimlik GRU + bilinen gelecek vektörü; risk başlığı ve kapı paylaşıyor, dallar kullanmıyor.
  - Risk başlığı: 64 birim, 2 logit.
  - Kapı: ufuk başına ayrı; 15 dk'da yalnızca kodlayıcı durumu, 1 sa ve 4 sa'te ek olarak p̂; 32 birim, softmax.
  - Kayıp: uzmanlarla aynı MSE + λ·BCE; hiçbir gradyan durdurulmuyor. Erken durma yalnızca doğrulama tahmin kaybıyla.
  - λ adayları: 0,001, 0,01, 0,1. Seçim DKASC doğrulamasında: tohum ortalaması tahmininin 1 sa ve 4 sa geçiş nRMSE ortalaması en düşük olan; eşitlikte küçük λ. Seçim State Grid eğitimlerinden önce dosyaya yazılıyor.
  - No-BCE kontrolü: λ = 0.
  - Oracle: kapıya gerçek etiket y veriliyor, etiket tanımsızsa p̂.
  - Çökme tanımı ve yük dengeleme kuralı.
  - Kaggle oturum sırası.
- `pvtr/deep/trg_rules.py`: torch'suz. Eğitim adları (`trgnet-l<λ>`, `trgnet-l0`, `trgnet-oracle-l<λ>`), λ ızgarası ve seçim kuralı (`choose_lambda`).
- `pvtr/deep/trgnet.py`:
  - ağ (`TRGNet`), `masked_bce`;
  - eğitim döngüsü: `pvtr/deep/train.py: fit`'in kopyası, yalnızca BCE ve kapı tanıları ekli;
  - `run_trg`: `runner.run_one` ile aynı dosyalar ve kayıt; npz'lerde ek olarak p̂, kapı ağırlıkları ve dal tahminleri; test dosyasında yine etiket yok.
- `scripts/train_trgnet.py`: `train_models.py`'nin zamanlayıcısını, kilidini, atlama kuralını ve hata kaydını kullanıyor.
- **Donmuş dosyalar.** Eğitim kodu donmuş durumda: `train.py`, `runner.py`, `experts.py`, `windows.py`, `train_models.py` ve diğerleri 96 eğitimin kaydında yer alıyor. Bunlara dokunulmadı; TRG-Net onları yalnızca içe aktarıyor.
- `scripts/kaggle_session.py`: `trgnet` ile başlayan adlar `train_trgnet.py`'ye gidiyor (`training_plan`). Bu değişiklik 2. oturumun kaydını eskitiyor. Bu yüzden `scripts/check_provenance.py`'de Kaggle oturum kayıtları test raporları gibi işleniyor: kod değiştiyse not, hata değil. Gerekçe: oturum kaydı makaleye sayı vermiyor; o oturumun eğitimlerinin kendi kayıtları tam kontrol ediliyor. `docs/paper-trace.md` kural 5'e yazıldı.
- `scripts/select_lambda.py`: karar 5'teki seçimi yapıp `results/selection/lambda.json`'a kanıt kaydıyla yazıyor.
- `kaggle/pvtr_train.ipynb`: 3. oturumun planı (DKASC'de üç λ ve no-BCE, 12 eğitim).
- Teklif (rev 75): ortak kodlayıcı, λ adayları ve risk tablosundaki yük dengeleme satırı karar 5'e göre.
- Testler (`tests/test_trgnet.py`, `test_kaggle.py`, `test_provenance.py`):
  - adlar ve λ kuralı;
  - çıktı biçimleri, kapının toplamının 1 olması;
  - 15 dk kapısının risk girdisi almaması;
  - yalnızca Oracle'ın y'yi kullanması;
  - `masked_bce`;
  - λ = 0'da gradyanın risk başlığına ulaşması;
  - çökme tanısı;
  - tam bir Oracle eğitiminin dosyaları ve `run_status`;
  - oturum planı;
  - eski oturum kaydı kuralı.

  Toplam 106 test.

Henüz yok (17. paket): statik topluluk, B1a, B1b, B2, C, C-ramp (donmuş uzmanlarla, CPU), Chronos-2, karşılaştırılan modelin ve en güçlü rakibin seçimi (`results/selection/rival.json`), test puanlaması.

## Kontrol etmeni istediklerim

1. **A bölümü:** inceleme 15'in maddeleri gerçekten kapandı mı?
2. **Karar 4:** değişikliğin zamanlaması ve gerekçesi dürüstçe yazılmış mı? Bileşen havuzu ve sırası tutarlı mı? Doğrulama skorları görüldükten sonra ana iddiayı değiştirmek, bu yazılış ve eski iddianın da raporlanmasıyla savunulabilir mi; makalede nasıl sunulmalı?
3. **Karar 5 ve TRG-Net kodu:**
   - Teklifle tutarlı mı?
   - Ortak kodlayıcının ayrı bir GRU olması savunulabilir mi?
   - BCE'nin dallara ulaşmaması ana karşılaştırmayı (TRG-Net / no-BCE) zayıflatıyor mu?
   - λ ızgarası ve seçim kuralı doğru mu? λ'nın aynı doğrulama bölümünde seçilmesi sorun yaratıyor mu?
   - Erken durmanın yalnızca MSE'ye göre olması doğru mu?
   - Oracle tanımı doğru mu?
   - Kapasite farkı (TRG-Net yaklaşık üç uzman kadar parametre, ikili ortalamalar iki uzman kadar) karşılaştırmayı bozuyor mu?
4. **Sızıntı:**
   - Gelecek etiketi y yalnızca kayıpta ve Oracle'da mı kullanılıyor (`TRGNet.forward`, `fit`, `predict`)?
   - Test dosyalarında etiket var mı?
5. **Eğitim düzeni:**
   - `train_trgnet.py` ve `kaggle_session.py` değişikliği `train_models.py` ile aynı güvenceleri veriyor mu (kilit, `run_status`, `runs/rejected`, zaman bütçesi, GPU başına sınır)?
   - Oturum kaydı kuralı kanıt düzenini gevşetiyor mu?
6. **Kod ile belgeler** (README, `docs/`, teklif, karar 5) arasında çelişki var mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
