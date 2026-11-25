# İstek 18 — Donmuş uzmanlarla birleştirmeler (karar 7), sürüm ve rakip seçim betikleri, 3. oturum

Tarih: 25 Kasım 2026
Bu, 17. paketin birinci turu. Test bölümü hiçbir model için açılmadı. 4. Kaggle oturumu (iki dallı TRG-Net'ler, 18 eğitim) bu inceleme sırasında çalışıyor; sonuçları bu pakette yok.

## A. Önceki turların kontrolü

- **İnceleme 16 → yanıt 16:** karar 4'e "Makalede sunuluşu" maddesi, karar 5'e "Yorum sınırları" ve "İki dallı sürüm" maddeleri, `pvtr/deep/trg_rules.py: planned_name` (yalnızca ızgaradaki λ ya da 0). 17b807f'de.
- **İnceleme 17 (danışma) → yanıt 17:** karar 6'nın son hali. 0049ae1'de; ilk taslağı 19572c2'de. İkisi de iki dallı sonuçlardan önce.

## B. 3. Kaggle oturumu ve λ seçimi (0049ae1)

- 12 TRG-Net eğitimi (DKASC; λ 0,001, 0,01, 0,1 ve no-BCE; 3 tohum) içe alındı ve proje bilgisayarında `--strict` kontrolünden geçti (`kaggle/OTURUMLAR.md`, 3. oturum).
- `results/selection/lambda.json`: karar 5'in kuralıyla λ = 0,1. Kayıt 17b807f, çalışma ağacı temiz.

## C. 17. paket (commit'lenmemiş)

- **Karar 7** (`docs/kararlar.md`): teklifin ablasyon tablosundaki A, B1a, B1b, B2, C ve C-ramp'in uygulama ayrıntıları.
  - Tohum başına kurulum.
  - Uzman tahmini kullananlar doğrulamada, kullanmayanlar eğitimde öğreniliyor.
  - Doğrulama tahminleri 5 ardışık gün bloğuyla katlar dışından; test tahminleri bütün doğrulamada öğrenilmiş birleştirmeden, `rival.json`'dan sonra.
  - B1a ve B1b'nin eşikleri ve uzman kuralı; C-ramp etiketi.
  - B1b'nin girdileri: güneş yüksekliği yerine hedef anın açık gök zarfı ve günün saati; difüz oranı yalnızca DKASC'de.
  - B2'nin sabit LightGBM ayarları; C ve C-ramp'in sınıflandırıcıları.
  - Zamanlama: karar, betik ilk çalıştırılmadan önce yazıldı. Sonra yalnızca State Grid'de DHI olmadığı için difüz oranı DKASC'ye sınırlandı.
- **Kod:**
  - `pvtr/combiners.py`;
  - `scripts/score_combiners.py`: `results/validation_scores_combiners.csv` ile `results/combiners/<veri seti>.json`; öğrenilen ağırlıklar, eşikler, uzman seçimleri, katlar.
- **Karar 6'nın kodu:**
  - `pvtr/selection.py: choose_version` (yeni modül, çünkü `trg_rules.py` artık TRG-Net eğitimlerinin ve `lambda.json`'ın kaydında);
  - `scripts/select_version.py` → `results/selection/version.json`. `lambda.json`'ın sıkı kontrolden geçmesini istiyor.
- **`scripts/select_rivals.py`:**
  - Karşılaştırılan modeli (COMPONENT_POOL) ve en güçlü rakibi (RIVAL_POOL) 1 sa ve 4 sa için seçip `results/selection/rival.json`'a yazıyor. Testi açan dosya bu.
  - Önce `version.json`'ın sıkı kontrolden geçmesini istiyor; sürüm, karşılaştırılan model bilinmeden kilitlenmiş oluyor.
  - Üç skor dosyasını okuyor (Chronos-2'ninki henüz yok). Havuz eksikse duruyor.
- **Testler:** `tests/test_combiners.py` ve `test_scoring.py`'ye sürüm kuralı. Toplam 113.
  - Katlar;
  - C-ramp etiketi;
  - statik ağırlıklar;
  - B1a/B1b anahtarlaması;
  - katlar dışı tahminin kendi katının hedefinden bağımsız olması;
  - B1b kapısının yalnızca eğitim bölümünden öğrenilmesi.
- **Ön sonuçlar** (commit'lenmemiş kodla, kayıtlarında "differs"; commit'ten sonra yeniden üretilecek), DKASC doğrulaması, geçiş nRMSE %, tohum ortalaması:

| | 1 sa | 4 sa |
|---|---|---|
| Statik topluluk | 6,32 | 7,72 |
| C-ramp | 6,44 | 8,37 |
| B2 | 6,50 | 8,32 |
| C | 6,58 | 8,44 |
| B1a | 7,32 | 11,47 |
| B1b | 7,49 | 11,89 |

- B1a ve B1b 4 saatte zayıf: kapı kapalıyken smart persistence kullanılıyor (Iqbal'in kuralı) ve smart persistence 4 saatte 11,89.
- Bileşen havuzunda en iyiler (önceki dosyadan): 1 sa xLSTM+Mamba ortalaması 6,27; 4 sa xLSTM 7,55.

## Kontrol etmeni istediklerim

1. **A bölümü:** inceleme 16 ve 17'nin maddeleri kapandı mı?
2. **Karar 7, teklife sadakat:** teklifteki tanımlara sadık mı? Uyarlamalar (adım sayısının korunması, güneş yüksekliği yerine zarf, difüz oranının yalnızca DKASC'de olması) savunulabilir mi?
3. **Doğrulamada öğrenme:** uzman tahmini kullanan birleştirmeleri doğrulamada katlar dışından öğrenmek doğru mu? Sızıntı var mı? B2'nin yalnızca doğrulamanın 4/5'iyle öğrenilmesi, eğitimin tamamıyla eğitilen TRG-Net'e karşı haksız mı; makalede nasıl yazılmalı?
4. **Kodun karara uygunluğu:** `pvtr/combiners.py` ve `scripts/score_combiners.py` karar 7'yi doğru uyguluyor mu? Bakmanı istediğim yerler:
   - kat ataması;
   - eşiklerin yalnızca eğitimden gelmesi;
   - B1b'nin eşik seçimi (`metrics.best_threshold`, F1);
   - B2/C/C-ramp girdileri;
   - 15 dakikada C ve C-ramp'in B2 ile aynı olması.
5. **Sıralama güvenceleri:** `select_version.py` ve `select_rivals.py` sırayı doğru güvenceye alıyor mu (λ → sürüm → karşılaştırılan model → test)? `rival.json`'ın biçimi `pvtr.deep.runner.check_selection` ile uyumlu mu?
6. **Test kapısı:** test bölümüne erişen bir yol var mı?
7. **Belgeler:** README, `docs/paper-trace.md` ve karar 7 kodla tutarlı mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
