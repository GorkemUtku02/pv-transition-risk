# Kod haritası

Bu dosya repodaki her kodu yaptığı işe göre gruplar. Bir dosya adına tıklayınca dosya açılır: GitHub'da doğrudan, VS Code'da Markdown önizlemesinde (Ctrl+Shift+V) Ctrl+tıkla.

**Dosyalar neden klasörlere taşınmadı?** Her sonuç dosyasının kanıt kaydı (`<sonuç>.meta.json`), kullandığı kod dosyalarını yollarıyla ve SHA-256'larıyla tutuyor. Bir dosyayı taşımak ya da içindeki bir `import` satırını değiştirmek, bütün sonuçların `check_provenance --strict` kontrolünü bozardı. Bu yüzden dosyalar yerinde duruyor; gruplama burada.

Genel düzen:

| Klasör | Ne var |
| --- | --- |
| [`pvtr/`](pvtr/) | Yöntemin kendisi: veri, ön işleme, etiketler, ölçütler, istatistik (fonksiyonlar; kendi başına çalışmaz) |
| [`pvtr/deep/`](pvtr/deep/) | Derin modeller, TRG-Net ve eğitim |
| [`pvtr/third_party/`](pvtr/third_party/) | Başkalarının kodu (xLSTM, Mamba, Time-Series-Library), lisanslarıyla |
| [`scripts/`](scripts/) | Çalıştırılan betikler; her sonuç dosyasını bunlardan biri yazar |
| [`kaggle/`](kaggle/) | Kaggle'daki eğitim oturumları |
| [`tests/`](tests/) | 161 test (sentetik veriyle) |
| [`results/`](results/) | Sonuçlar; her birinin yanında `.meta.json` kaydı |
| [`paper/`](paper/) | Makalenin LaTeX kaynağı |
| [`docs/`](docs/), [`incelemeler/`](incelemeler/) | Kararlar, öneri, kaynak denetimi, GPT incelemeleri |

## Hızlı arama

| Aradığın | Dosya |
| --- | --- |
| Veri nasıl okunuyor, 5 dakikadan 15 dakikaya | [`pvtr/data.py`](pvtr/data.py) |
| Eğitim / doğrulama / test bölmesi | [`pvtr/split.py`](pvtr/split.py) |
| Kapasite, gündüz maskesi, açık gök indeksi k, normalizasyon | [`pvtr/prepare.py`](pvtr/prepare.py) |
| Açık gök zarfı | [`pvtr/clearsky.py`](pvtr/clearsky.py) |
| Hava rejimi ve geçiş etiketi | [`pvtr/regimes.py`](pvtr/regimes.py) |
| Sabit ayarlar (bölme oranları, pencereler, ufuklar) | [`pvtr/config.py`](pvtr/config.py) |
| LightGBM'in girdileri | [`pvtr/features.py`](pvtr/features.py) |
| Derin modellerin 24 saatlik girdi penceresi | [`pvtr/deep/windows.py`](pvtr/deep/windows.py) |
| xLSTM, Mamba, TimeXer | [`pvtr/deep/experts.py`](pvtr/deep/experts.py) |
| PatchTST, iTransformer, DLinear, CNN-BiLSTM-Attention, TCN-BiLSTM | [`pvtr/deep/references.py`](pvtr/deep/references.py) |
| TRG-Net | [`pvtr/deep/trgnet.py`](pvtr/deep/trgnet.py) |
| Eğitim döngüsü (kayıp, AdamW, erken durma) | [`pvtr/deep/train.py`](pvtr/deep/train.py) |
| Birleştirmeler (statik topluluk, B1a, B1b, B2, C, C-ramp) | [`pvtr/combiners.py`](pvtr/combiners.py) |
| Ölçütler (nRMSE, nMAE, ROC-AUC, kalibrasyon) | [`pvtr/metrics.py`](pvtr/metrics.py) |
| Ortak satır kümesi, doğrulama skorları | [`pvtr/scoring.py`](pvtr/scoring.py) |
| Bootstrap, Holm, Diebold–Mariano | [`pvtr/stats.py`](pvtr/stats.py) |
| Model güven kümesi (MCS) | [`pvtr/mcs.py`](pvtr/mcs.py) |
| Transfer | [`pvtr/transfer.py`](pvtr/transfer.py) |
| Test bölümünün bir kez puanlanması | [`scripts/score_test_split.py`](scripts/score_test_split.py) |
| Makaledeki her sayı | [`scripts/make_latex.py`](scripts/make_latex.py) → [`paper/generated/`](paper/generated/) |
| Sızıntı testi | [`tests/test_no_leakage.py`](tests/test_no_leakage.py) |
| Kararların tarihleri ve gerekçeleri | [`docs/kararlar.md`](docs/kararlar.md) |

## Akış: hangi sırayla çalıştı

1. **Veri:** `make_dkasc_cut.py` → `verify_data.py`
2. **Faz 1:** `run_feasibility.py`, `run_baselines.py`
3. **Derin model eğitimi (Kaggle):** `kaggle_session.py` → `train_models.py`, `train_trgnet.py`, `run_chronos.py`, `run_transfer.py` → bilgisayarda `import_kaggle_results.py`
4. **Doğrulama ve seçimler:** `score_validation.py`, `select_lambda.py`, `select_version.py`, `score_combiners.py`, `score_chronos.py`, `select_rivals.py`
5. **Test (bir kez):** `score_test_split.py`; transfer için `score_transfer.py`
6. **Keşifsel analizler:** `exploratory_comparisons.py`, `pairwise_hybrids.py`, `lambda_extension.py`, `model_confidence_set.py`, `metric_robustness.py`, `expert_diversity.py`
7. **Makale:** `make_paper_tables.py`, `make_paper_figures.py`, `make_data_figure.py`, `make_latex.py`
8. **Kontrol:** `check_provenance.py --strict`, `record_tests.py`

---

## 1. Veri

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`scripts/make_dkasc_cut.py`](scripts/make_dkasc_cut.py) | DKASC'nin yıllık CSV'sinden yalnızca kullanılan sütunları alır (dizi gücü, hava istasyonu); değer değiştirmez | `data/raw/dkasc_kesit_<yıl>.csv.gz` |
| [`pvtr/data.py`](pvtr/data.py) | DKASC ve State Grid'i okur; 5 dakikadan 15 dakikaya ortalar, fiziksel olarak imkânsız değerleri boş sayar, boşlukları doldurmaz | — |
| [`pvtr/config.py`](pvtr/config.py) | Veri klasörleri (`PVTR_DATA_DIR`, `PVTR_SG_DIR`) ve bütün sabit ayarlar | — |
| [`scripts/verify_data.py`](scripts/verify_data.py) | Bilgisayardaki veri dosyalarının sonuçlarda kullanılanlarla aynı olduğunu SHA-256 ile kontrol eder | [`results/data_verification.csv`](results/data_verification.csv) |
| [`results/data_checksums.txt`](results/data_checksums.txt) | Her veri dosyasının SHA-256'sı | — |
| [`docs/data-sources.md`](docs/data-sources.md) | Verinin nereden, hangi tarihte, hangi sürümle indirildiği | — |
| [`scripts/check_sg_irradiance.py`](scripts/check_sg_irradiance.py) | State Grid'in ışınım sütunlarının kontrolü (karar 10'daki "Total solar irradiance" seçimi) | [`results/data_checks/sg_irradiance.json`](results/data_checks/sg_irradiance.json) |

## 2. Ön işleme

| Dosya | Ne yapar |
| --- | --- |
| [`pvtr/split.py`](pvtr/split.py) | Zaman sırasıyla %70 / %10 / %20 bölme (`chronological_split`) |
| [`pvtr/clearsky.py`](pvtr/clearsky.py) | Açık gök zarfı: önceki 30 günün aynı 15 dakikalık dilimindeki gücün 95. yüzdeliği (`envelope`) |
| [`pvtr/prepare.py`](pvtr/prepare.py) | Okunan veriyi modelleme tablosuna çevirir: kapasite (DKASC'de eğitim bölümünden vekil), güç / kapasite, gündüz maskesi, k, rejimler, bölüm sınırı temizliği |
| [`scripts/_common.py`](scripts/_common.py) | Betiklerin ortak yardımcıları: DKASC'ye kilitli eşikler (`dkasc_locked_thresholds`), hazırlanmış veriyi yükleme (`load_prepared`) |

## 3. Hava rejimleri ve geçiş etiketleri

| Dosya | Ne yapar |
| --- | --- |
| [`pvtr/regimes.py`](pvtr/regimes.py) | `variability`: son 60 dakikada k'nın standart sapması. `thresholds`: eşikler (yalnızca eğitim bölümünden). `raw_regime`: üç rejim. `sticky`: 30 dakikalık histerezis. `transition_label`: rejim(t+h) ≠ rejim(t) |

## 4. Öznitelikler, LightGBM ve ölçütler

| Dosya | Ne yapar |
| --- | --- |
| [`pvtr/features.py`](pvtr/features.py) | LightGBM'in güç tahmini girdileri (`forecast_features`) ve geçiş sınıflandırıcısının girdileri (`risk_features`); hepsi yalnızca geçmişe bakar |
| [`pvtr/models.py`](pvtr/models.py) | LightGBM regresyonu ve sınıflandırıcısı (doğrulamada erken durma) |
| [`pvtr/metrics.py`](pvtr/metrics.py) | nRMSE, nMAE, nMBE, R², beceri; sınıflandırma için ROC-AUC, PR-AUC, Brier, MCC, kalibrasyon hatası |

## 5. Faz 1: geçişlerin tahmin edilebilirliği ve baseline'lar

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`pvtr/experiments.py`](pvtr/experiments.py) | İki deneyin kendisi: fizibilite ve baseline'lar (persistence, smart persistence, LightGBM) | — |
| [`scripts/run_feasibility.py`](scripts/run_feasibility.py) | Geçiş fizibilite testi; `--thresholds` ile eşik ayarı | [`results/feasibility_dkasc_locked.csv`](results/feasibility_dkasc_locked.csv) ve duyarlılık dosyaları |
| [`scripts/run_baselines.py`](scripts/run_baselines.py) | Baseline tahminleri | [`results/baselines_dkasc_locked.csv`](results/baselines_dkasc_locked.csv) ve duyarlılık dosyaları |
| [`scripts/summarize_feasibility.py`](scripts/summarize_feasibility.py) | README'deki "kaç hücrede kazandı" sayımları | ekrana |

## 6. Derin modellerin tanımları

| Dosya | Ne yapar |
| --- | --- |
| [`pvtr/deep/windows.py`](pvtr/deep/windows.py) | 96 adımlık girdi penceresi, bilinen gelecek vektörü, hedefler; sabit ölçekleme |
| [`pvtr/deep/experts.py`](pvtr/deep/experts.py) | Üç uzman: xLSTM, Mamba, TimeXer (kodlayıcı + ortak biçimli çıkış katmanı) |
| [`pvtr/deep/references.py`](pvtr/deep/references.py) | Beş referans model: PatchTST, iTransformer, DLinear, CNN-BiLSTM-Attention, TCN-BiLSTM |
| [`pvtr/deep/trgnet.py`](pvtr/deep/trgnet.py) | TRG-Net: dallar, ortak GRU kodlayıcı, risk başlığı, kapı, kayıp |
| [`pvtr/third_party/`](pvtr/third_party/) | `xlstm/` (resmi xLSTM), `mambapy/` (saf PyTorch Mamba), `tsl/` (Time-Series-Library); her klasörde lisans, `SOURCE.md`, `MANIFEST.json` |

## 7. Eğitim

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`pvtr/deep/train.py`](pvtr/deep/train.py) | Bütün derin modellerin ortak eğitim döngüsü: üç ufkun MSE ortalaması, AdamW, erken durma, TensorBoard | — |
| [`pvtr/deep/runner.py`](pvtr/deep/runner.py) | Bir eğitim = (veri seti, model, tohum); dosyalarını yazar, bitti mi diye kontrol eder (`run_status`), test tahminlerini seçim yapılmadan açmaz (`load_test_forecasts`) | `results/deep/<veri>/<model>/seed<k>/` |
| [`scripts/train_models.py`](scripts/train_models.py) | Tek başına modelleri eğitir, birkaçını aynı anda | [`results/deep/`](results/deep/) |
| [`scripts/train_trgnet.py`](scripts/train_trgnet.py) | TRG-Net eğitimleri (λ adayları, no-BCE, Oracle, iki dallılar) | `results/deep/dkasc/trgnet-*` |
| [`pvtr/deep/trg_rules.py`](pvtr/deep/trg_rules.py) | TRG-Net eğitim adları, λ ızgarası, λ seçim kuralı (karar 5) | — |
| [`pvtr/deep/trg_extra.py`](pvtr/deep/trg_extra.py), [`scripts/train_trgnet_extra.py`](scripts/train_trgnet_extra.py) | λ 0,3 ve 1,0 eğitimleri, dizüstünde (karar 12) | `results/deep/dkasc/trgnet-l0.3`, `trgnet-l1` |
| [`scripts/pilot_timing.py`](scripts/pilot_timing.py) | İlk deneme: bir dönem ne kadar sürüyor, ne kadar GPU belleği gerekiyor | [`results/pilot_timing.csv`](results/pilot_timing.csv) |

## 8. Kaggle

| Dosya | Ne yapar |
| --- | --- |
| [`kaggle/README.md`](kaggle/README.md) | Kaggle'da oturumun nasıl başlatıldığı |
| [`kaggle/OTURUMLAR.md`](kaggle/OTURUMLAR.md) | 7 oturumun (0–6) tarihi, commit'i, süresi, sonucu |
| [`kaggle/pvtr_train.ipynb`](kaggle/pvtr_train.ipynb) | Kaggle notebook'u: plan ve paketi bulan birkaç satır |
| [`kaggle/launch.py`](kaggle/launch.py) | Notebook'un çalıştırdığı başlatıcı |
| [`scripts/make_kaggle_package.py`](scripts/make_kaggle_package.py) | Son commit'ten Kaggle'a yüklenecek kod ve veri paketini kurar |
| [`scripts/kaggle_session.py`](scripts/kaggle_session.py) | Bir Kaggle oturumu: veri kontrolü, testler, eğitim, katı kontrol |
| [`scripts/kaggle_lr_session.py`](scripts/kaggle_lr_session.py) | 7. oturum (karar 20): `kaggle_session.py`, planı `lrcheck` olan öğrenme hızı eğitimleriyle |
| [`scripts/import_kaggle_results.py`](scripts/import_kaggle_results.py) | Kaggle sonuçlarını repoya alır ve bilgisayarda yeniden kontrol eder |

## 9. Doğrulama puanlaması ve seçimler (test açılmadan önce)

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`pvtr/scoring.py`](pvtr/scoring.py) | Ortak satır kümesi, puanlama, bileşen ve rakip havuzları | — |
| [`pvtr/selection.py`](pvtr/selection.py) | TRG-Net sürüm seçim kuralı (karar 6) | — |
| [`scripts/score_validation.py`](scripts/score_validation.py) | Tek başına modellerin doğrulama skorları | [`results/validation_scores.csv`](results/validation_scores.csv) |
| [`scripts/select_lambda.py`](scripts/select_lambda.py) | λ seçimi (λ = 0,1) | [`results/selection/lambda.json`](results/selection/lambda.json) |
| [`scripts/select_version.py`](scripts/select_version.py) | TRG-Net sürüm seçimi (üç dallı) | [`results/selection/version.json`](results/selection/version.json) |
| [`scripts/select_rivals.py`](scripts/select_rivals.py) | Karşılaştırılan model ve en güçlü rakip | [`results/selection/rival.json`](results/selection/rival.json) |

## 10. Donmuş uzmanlarla birleştirmeler

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`pvtr/combiners.py`](pvtr/combiners.py) | Statik topluluk, B1a, B1b, B2, C, C-ramp; katlar dışı doğrulama tahminleri (karar 7) | — |
| [`scripts/score_combiners.py`](scripts/score_combiners.py) | Birleştirmelerin doğrulama tahminleri ve skorları | [`results/validation_scores_combiners.csv`](results/validation_scores_combiners.csv), [`results/combiners/`](results/combiners/) |

## 11. Chronos-2

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`scripts/run_chronos.py`](scripts/run_chronos.py) | Chronos-2 sıfır atış tahminleri (Kaggle'da) | `results/deep/<veri>/chronos2/seed0/` |
| [`scripts/score_chronos.py`](scripts/score_chronos.py) | Chronos-2'nin doğrulama skorları | [`results/validation_scores_chronos.csv`](results/validation_scores_chronos.csv) |

## 12. Test puanlaması ve istatistik

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`pvtr/stats.py`](pvtr/stats.py) | İki aşamalı gün bootstrap'ı, tek yönlü test, p değeri, Holm, Diebold–Mariano (HLN, Newey–West) | — |
| [`scripts/score_test_split.py`](scripts/score_test_split.py) | DKASC test bölümünü bir kez puanlar; önce bütün seçimleri yeniden hesaplar | [`results/test_scores.csv`](results/test_scores.csv), [`results/test_inference.json`](results/test_inference.json) |
| [`scripts/rehearse_score_test_split.py`](scripts/rehearse_score_test_split.py) | Aynı betiğin doğrulama bölümünde provası (test dosyası açmadan) | — |
| [`scripts/check_score_inputs.py`](scripts/check_score_inputs.py) | Puanlamada kullanılan eğitimlerin sonradan kontrolü | [`results/data_checks/`](results/data_checks/) |

## 13. Transfer (State Grid)

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`pvtr/transfer.py`](pvtr/transfer.py) | DHI'sız kaynak veri, hedefe uygulama, ışınım sütunu kontrolü | — |
| [`scripts/run_transfer.py`](scripts/run_transfer.py) | DKASC'de DHI'sız eğitim, sonra State Grid'e uygulama (Kaggle'da) | `results/deep/dkasc-nodhi/`, `results/deep/sg*-transfer/` |
| [`scripts/check_transfer_weights.py`](scripts/check_transfer_weights.py) | Uygulamaların kaynak eğitimin ağırlıklarını kullandığının kontrolü | [`results/data_checks/transfer_weights.json`](results/data_checks/transfer_weights.json) |
| [`scripts/score_transfer.py`](scripts/score_transfer.py) | Transferin bir kez puanlanması | [`results/transfer_scores.csv`](results/transfer_scores.csv), [`results/transfer_inference.json`](results/transfer_inference.json) |
| [`pvtr/deep/finetune.py`](pvtr/deep/finetune.py), [`scripts/run_finetune.py`](scripts/run_finetune.py) | İstasyonun son 28 günüyle ince ayar ve sıfırdan eğitim, dizüstünde (karar 19) | `results/deep/sg*-ft4w/`, `sg*-4w/` |
| [`scripts/score_finetune.py`](scripts/score_finetune.py) | İnce ayarın bir kez puanlanması (karar 19) | `results/finetune_scores.csv`, `results/finetune_inference.json` |

## 14. Keşifsel analizler (test açıldıktan sonra)

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`scripts/exploratory_comparisons.py`](scripts/exploratory_comparisons.py) | Doğrulamada seçilen en iyi hibrit, referanslara karşı (karar 11) | [`results/exploratory_test.json`](results/exploratory_test.json) |
| [`scripts/pairwise_hybrids.py`](scripts/pairwise_hybrids.py) | Her ikili hibrit, iki bileşenine karşı (24 karşılaştırma) | [`results/exploratory_pairwise.json`](results/exploratory_pairwise.json) |
| [`scripts/lambda_extension.py`](scripts/lambda_extension.py) | λ 0,3 ve 1,0'ın sonucu (karar 12) | [`results/exploratory_lambda.json`](results/exploratory_lambda.json) |
| [`pvtr/mcs.py`](pvtr/mcs.py), [`scripts/model_confidence_set.py`](scripts/model_confidence_set.py) | Model güven kümesi (karar 14) | [`results/exploratory_mcs.json`](results/exploratory_mcs.json) |
| [`scripts/metric_robustness.py`](scripts/metric_robustness.py) | nRMSE ile nMAE sıralamalarının karşılaştırılması (karar 16) | `results/exploratory_metric.json` |
| [`scripts/expert_diversity.py`](scripts/expert_diversity.py) | Üç uzmanın hata benzerliği ve sonradan bakınca en iyi uzman sınırı (karar 16) | `results/exploratory_diversity.json` |
| [`pvtr/deep/lr_check.py`](pvtr/deep/lr_check.py), [`scripts/run_lr_check.py`](scripts/run_lr_check.py), [`scripts/kaggle_lr_session.py`](scripts/kaggle_lr_session.py) | Sekiz derin modelin DKASC'de 3×10⁻⁴ ve 3×10⁻³ öğrenme hızıyla eğitimi, Kaggle 7. oturum (karar 20) | `results/deep/dkasc-lr3e-4/`, `dkasc-lr3e-3/` |
| [`scripts/score_lr_check.py`](scripts/score_lr_check.py) | Öğrenme hızı duyarlılığı, yalnız doğrulama bölümünde (karar 20) | `results/lr_check_scores.csv`, `results/lr_check_summary.json` |

## 15. Makale

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`scripts/make_paper_tables.py`](scripts/make_paper_tables.py) | Makale tabloları, yalnızca sonuç dosyalarından | [`results/paper/tables.md`](results/paper/tables.md), `results/paper/tables/` |
| [`scripts/make_paper_figures.py`](scripts/make_paper_figures.py) | Makale şekilleri | `results/paper/figures/` |
| [`scripts/make_data_figure.py`](scripts/make_data_figure.py) | Veri ve rejim örneği şekli, yalnızca eğitim bölümünden (karar 16) | `results/paper/figures/F0_regimes_example.*` |
| [`scripts/make_latex.py`](scripts/make_latex.py) | LaTeX tabloları ve sayı makroları; makalede elle yazılmış sayı yok | [`paper/generated/`](paper/generated/) |
| [`paper/main.tex`](paper/main.tex) | Ana dosya (Overleaf); bölümler [`paper/sections/`](paper/sections/), kaynaklar [`paper/references.bib`](paper/references.bib) | — |
| [`paper/local_check.tex`](paper/local_check.tex) | Bilgisayarda derleme kontrolü için | — |
| [`docs/paper-trace.md`](docs/paper-trace.md) | Makaledeki her tablo ve şeklin hangi sonuç dosyasından geldiği | — |

## 16. Kanıt kayıtları ve kontroller

| Dosya | Ne yapar | Çıktı |
| --- | --- | --- |
| [`pvtr/provenance.py`](pvtr/provenance.py) | Her sonuç için `.meta.json` kaydı: komut, kod ve girdi SHA-256'ları, commit, paketler, donanım | `<sonuç>.meta.json` |
| [`scripts/check_provenance.py`](scripts/check_provenance.py) | Bütün sonuçları kayıtlarıyla karşılaştırır (`--strict`) | ekrana |
| [`scripts/record_tests.py`](scripts/record_tests.py) | Testleri çalıştırıp raporu kayıtla saklar | [`results/tests/`](results/tests/) |

## 17. Testler

| Konu | Dosyalar |
| --- | --- |
| Veri ve ön işleme | [`test_prepare.py`](tests/test_prepare.py), [`test_clearsky.py`](tests/test_clearsky.py), [`test_split.py`](tests/test_split.py), [`test_regimes.py`](tests/test_regimes.py) |
| Sızıntı ve bölüm sınırları | [`test_no_leakage.py`](tests/test_no_leakage.py), [`test_boundaries.py`](tests/test_boundaries.py) |
| Ölçütler, puanlama, istatistik | [`test_metrics.py`](tests/test_metrics.py), [`test_scoring.py`](tests/test_scoring.py), [`test_stats.py`](tests/test_stats.py), [`test_score_test_split.py`](tests/test_score_test_split.py), [`test_mcs.py`](tests/test_mcs.py) |
| Modeller ve eğitim | [`test_deep.py`](tests/test_deep.py), [`test_trgnet.py`](tests/test_trgnet.py), [`test_third_party.py`](tests/test_third_party.py), [`test_chronos.py`](tests/test_chronos.py), [`test_combiners.py`](tests/test_combiners.py) |
| Transfer | [`test_transfer.py`](tests/test_transfer.py), [`test_score_transfer.py`](tests/test_score_transfer.py), [`test_finetune.py`](tests/test_finetune.py) |
| Kaggle ve kanıt kayıtları | [`test_kaggle.py`](tests/test_kaggle.py), [`test_provenance.py`](tests/test_provenance.py) |
| Keşifsel analizler ve makale | [`test_pairwise_hybrids.py`](tests/test_pairwise_hybrids.py), [`test_lr_check.py`](tests/test_lr_check.py), [`test_lambda_extension.py`](tests/test_lambda_extension.py), [`test_supplementary_checks.py`](tests/test_supplementary_checks.py), [`test_paper_outputs.py`](tests/test_paper_outputs.py) |
| Genel | [`test_experiments_smoke.py`](tests/test_experiments_smoke.py) (Faz 1 betiklerinin uçtan uca denemesi), [`conftest.py`](tests/conftest.py) (ortak sentetik veri) |

## 18. Belgeler ve kayıtlar

| Dosya | Ne var |
| --- | --- |
| [`docs/teklif.md`](docs/teklif.md) | Araştırma önerisi ve literatür boşluğu |
| [`docs/model-secimi.md`](docs/model-secimi.md) | Hangi modeller neden seçildi |
| [`docs/kararlar.md`](docs/kararlar.md) | 16 tarihli karar: ne zaman, neyi görmüşken |
| [`docs/kaynak-denetimi.md`](docs/kaynak-denetimi.md) | Her kaynağın dergisi, çeyreği ve içerik kontrolü |
| [`incelemeler/SUREC.md`](incelemeler/SUREC.md) | GPT kontrol süreci ve 33 incelemenin özeti |
| [`incelemeler/`](incelemeler/) | Her paket için `istek-N`, `inceleme-N`, `yanit-N` |

## 19. Yalnızca bu bilgisayarda (git'e girmez)

| Dosya | Ne yapar |
| --- | --- |
| `_calistir/CALISTIR.bat` | Commit ve GitHub'a gönderim |
| `_calistir/INCELE.bat` | GPT (Codex) incelemesi |
| `_calistir/KURULUM.bat`, `GPU_KONTROL.bat` | Python/PyTorch kurulumu, GPU kontrolü |
| `_calistir/EGIT_LAMBDA.bat` | λ 0,3 ve 1,0 eğitimleri (karar 12) |
| [`pv-transition-risk.code-workspace`](pv-transition-risk.code-workspace) | VS Code çalışma alanı: testler, veri kontrolü, kanıt kontrolü, TensorBoard görevleri (repoda) |
