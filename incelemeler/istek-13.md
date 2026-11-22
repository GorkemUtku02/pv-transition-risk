# İstek 13 — Karşılaştırma modelleri, tam eğitim betiği, Kaggle paketi; İnceleme 12 düzeltmelerinin kontrolü

Tarih: 22 Kasım 2026
Bu, 13 numaralı paketin birinci turu ve aynı zamanda 12 numaralı paketin ikinci turu (Codex sınırı yüzünden birleştirildi). Kod paketidir: kodu oku, testleri ve sonuç dosyalarını kontrol et. Henüz hiçbir derin model sonucu yok. Yalnızca kısa duman testleri (her koşu 1 tur, 2 batch; çıktıları `runs/smoke`, git'e girmiyor) çalıştırıldı; hiçbir sayısı bir yerde kullanılmıyor.

## A. İnceleme 12 düzeltmeleri (ikinci tur)

Kabul edilen maddeler ve yapılanlar `incelemeler/yanit-12.md`'de: üçüncü taraf `MANIFEST.json` ve `tests/test_third_party.py` (K1); "kayıtla tutarlılık" ifadesi ve `--strict` (Y1, Ö1); girdilerin rol, yol ve SHA-256 ile kaydı (Y2); çalışma ağacı durumu (Y3); hız testinin "doğrusal tahmin" etiketi (Y4, Ö3); test raporu kaydı (E1); veri doğrulama kaydı (E2); TimeXer adlandırması ve çıkış katmanı boyutu (Ö4); bölüm sınırı regresyon testi (Ö5). K2 reddedildi (karar 3: özgün mimari makaleleri Q1–Q2 kuralının istisnası).

12'den sonra kanıt düzeninde değişenler:

- Kod kaydı artık kapsamın tamamını değil, sonucu üreten sürecin kullandığı dosyaları tutuyor (`pvtr/provenance.py`, `used_code_files`): içe aktarılan repo modülleri, çalışan betik, içe aktarılan her üçüncü taraf paketin `LICENSE`, `SOURCE.md` ve `MANIFEST.json`'u, `requirements*.txt`. Gerekçe: projeye yeni bir dosya eklendiğinde onu hiç kullanmayan eski sonuçların `--strict`'ten düşmemesi. Kapsamın tamamının hash'i yine `code_scope_sha256` olarak kayıtta. `check_provenance.py` yalnızca kayıtta listelenen dosyaları karşılaştırıyor.
- Test raporu testleri alt süreçte çalıştırdığı için kaydı kapsamın tamamını ve `tests/**/*.py`'yi tutuyor (`tested_code_files`).
- Eğitim koşuları spawn süreçlerinde çalışıyor. Spawn ana betiği yeniden içe aktardığı için bir koşunun kaydı veri hazırlama kodunu da içeriyor; bir duman koşusunda kontrol edildi (71 dosya: `pvtr/data.py`, `prepare.py`, `regimes.py`, `scripts/_common.py` dahil) ve girdi olarak ham veri dosyaları SHA-256 ile kayıtlı.
- Kaggle'da `.git` yok. Paketleme betiği commit'i ve commit'teki dosya listesini `PVTR_COMMIT.txt`'ye yazıyor; kayıt orada da `worktree: clean/differs` diyebiliyor.
- Faz 1'in yedi sonucu ve veri doğrulaması bu kodla yeniden üretildi; sekiz CSV de bayt bayt aynı. `check_provenance.py --strict` yalnızca `results/pilot_timing.csv`'de başarısız; bu bilerek: eski kodla ölçüldü, planlama sayısı, makaleye girmez (`docs/paper-trace.md`'de yazılı).

## B. 13. paket

1. **Karşılaştırma modelleri** (`pvtr/deep/references.py`), yalnızca tek başına rakip olarak, TRG-Net dalı değil:
   - PatchTST, iTransformer, DLinear: Time-Series-Library (MIT, commit 4e938a1). Dosyalar, kaynak blob kimlikleri ve işaretli değişiklikler `pvtr/third_party/tsl/MANIFEST.json` ve `SOURCE.md`'de. PatchTST ve DLinear tasarımları gereği yalnızca güç serisini görüyor (kanal bağımsız); iTransformer her girdi sütununu bir değişken jetonu yapıyor ve güç jetonu temsil oluyor. Üçü de TimeXer gibi kendi örnek normalizasyonu olmadan çalışıyor.
   - CNN-BiLSTM-Attention ve TCN-BiLSTM: bizim kodumuz, literatürdeki PV hibritlerine göre (docstring'de kaynaklar). TCN nedensel; bir test gelecekteki adımın çıktıyı etkilemediğini kontrol ediyor.
   - Hepsi uzmanlarla aynı pencereyi, hedef satırlarını, eğitim döngüsünü ve aynı biçimde çıkış katmanını kullanıyor. Hiçbir derin modelde hiperparametre araması yok; sabit varsayılan boyutlar. Parametre sayıları: xLSTM 125.174, Mamba 132.062, TimeXer 109.278, PatchTST 70.430, iTransformer 73.502, DLinear 3.182, CNN-BiLSTM-Attention 23.615, TCN-BiLSTM 40.574.
   - PatchTST ve iTransformer 22 Kasım'da, hiçbir derin model sonucu görülmeden eklendi (`docs/kararlar.md` 2.2, rakip havuzu). Amaç: üç uzmanın "en iyi" olduğunu varsaymamak; havuz genişledikçe test zorlaşıyor.
2. **Tam eğitim** (`pvtr/deep/runner.py`, `scripts/train_models.py`):
   - Her (veri, model, tohum) bir koşu. Bitmemiş koşular birkaç tanesi aynı anda çalışıyor (spawn süreç havuzu, GPU'lara sırayla dağıtım).
   - Her koşunun çıktıları `results/deep/<veri>/<model>/seed<k>/` altında: `history.csv`, `val_predictions.npz`, `test_predictions.sealed.npz`, `summary.json` ve kaydı. Kayıt en son yazılıyor; kaydı olmayan koşu bitmemiş sayılıp yeniden çalışıyor.
   - Süre bütçesi: bütçe dolarken süren koşu durduruluyor ve atılıyor; bir sonraki oturumda baştan çalışıyor (yarım ağırlıktan devam yok).
   - Test bölümü: tahminler yazılıyor ama hiçbir betik puanlamıyor. Kural (karar 2.2): en güçlü rakip doğrulama bölümünde seçilip dosyaya yazılmadan test tahminleri puanlanmaz. Bu teknik bir kilit değil, belgelenmiş bir kural.
   - Veri önbelleği her başlangıçta ham veriden yeniden üretiliyor.
3. **Kaggle paketi**: `scripts/make_kaggle_package.py` (çalışma ağacı commit'le aynı değilse çalışmıyor; kod zip'i ve veri zip'i), `kaggle/pvtr_train.ipynb`, `kaggle/README.md`. Plan: 8 model × 4 veri (DKASC, State Grid 1, 2, 6) × 3 tohum = 96 koşu, 4 koşu aynı anda, oturum başına 11 saat bütçe. Notebook eğitimden önce test raporu ve veri kontrolü kaydı alıyor, sonda `check_provenance.py` çalıştırıyor.
4. **Belgeler**: `docs/model-secimi.md` (PatchTST ve iTransformer satırları, DLinear'ın yalnızca güç serisi kullandığı), `docs/teklif.md` (tek başına modeller listesi), `docs/kararlar.md` 2.2 (rakip havuzu), README (2. aşama tablosu), `docs/paper-trace.md`.
5. **Testler**: 81, Linux + PyTorch CPU, hepsi geçti (`results/tests/linux-cpu.xml` ve kaydı).

Henüz yok: Chronos-2 sıfır atış, TRG-Net ve ablasyon, puanlama, bootstrap ve DM testleri, aktarım.

## Kontrol etmeni istediklerim

1. **İnceleme 12 düzeltmeleri:** her kabul edilen madde gerçekten kapatılmış mı? Açık kalan ya da yanlış kapatılan var mı?
2. **Kod kaydının daraltılması:** "kullanılan dosyalar" kanıtı zayıflatıyor mu? Kayda girmeyen ama sonucu etkileyen bir kod yolu var mı (dinamik içe aktarma, veri önbelleği, notebook hücreleri)?
3. **Adil karşılaştırma:** PatchTST ve DLinear'ın yalnızca güç serisini görmesi, iTransformer'da güç jetonunun temsil olması, örnek normalizasyonunun kapatılması ve ortak çıkış katmanı makalede savunulabilir mi? CNN-BiLSTM-Attention ve TCN-BiLSTM uygulamalarında hata var mı?
4. **Mühürlü test tahminleri:** test tahminlerinin yazılması, rakip seçilmeden önce test bilgisinin doğrulamaya ya da erken durdurmaya sızmasına yol açıyor mu? Kural yeterli mi, yoksa teknik bir önlem mi gerekli?
5. **Paralel eğitim ve devam etme:** eşzamanlı koşular, süre bütçesi, yarıda kalan koşunun atılması, tohum belirlenimciliği ve GPU dağıtımında hata var mı? İki koşu aynı dosyaya yazabilir mi?
6. **Kaggle paketi ve notebook:** paket yalnızca commit'teki kodu mu içeriyor? Kod veri kümesinin bulunması, önceki çıktılardan bitmiş koşuların alınması ve sonuç zip'i doğru mu? Repoya ya da paketlere gizli bilgi (API anahtarı, şifre, `.env`) girebilir mi?
7. Kod, README, `docs/` ve sonuç dosyaları arasında çelişki var mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
