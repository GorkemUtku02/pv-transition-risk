# İstek 19 — 17. paketin ikinci turu: K1 düzeltmesi, Chronos-2 (karar 8), test istatistiği (karar 9), sürüm seçimi

Tarih: 25 Kasım 2026
Bu, 17. paketin ikinci ve son turu. Test bölümü hiçbir model için açılmadı. Bu turdan sonra 5. Kaggle oturumu çalışacak: State Grid'de TRG-Net ve no-BCE, Oracle ve Chronos-2.

## A. İnceleme 18'in düzeltmeleri (b716057)

- **K1:** C ve C-ramp'in sınıflandırıcıları artık yalnızca eğitim bölümünde öğreniyor; erken durma eğitim günlerinin son %10'unda (`pvtr/combiners.py: training_parts`).
  - Test: doğrulama ve test etiketleri ters çevrilince olasılıklar aynı kalıyor.
  - Birleştirme skorları bu kodla yeniden üretildi: `results/validation_scores_combiners.csv`, `results/combiners/*.json`; kayıtlar b716057 ve temiz.
  - Ön skorlar atıldı.
- **Y1, Y2, Y4:** karar 7'nin metni (45 dakikalık rampa; uyarlamaların anlatımı).
- Not: 759c55f'in commit mesajı yanlışlıkla bir önceki commit'in mesajı; b716057'nin mesajında belirtildi.

## B. 4. Kaggle oturumu ve sürüm seçimi

- 18 eğitim (DKASC; üç iki dallı sürüm × λ 0,1 ve no-BCE × üç tohum), 17b807f'in koduyla. İçe alındı, proje bilgisayarında `--strict` kontrolünden geçti (`kaggle/OTURUMLAR.md`, 4. oturum).
- `results/selection/version.json` (b716057, temiz): karar 6'nın kuralıyla üç dallı TRG-Net, `trgnet-l0.1`. Sıralama (1 sa ve 4 sa geçiş nRMSE ortalaması, DKASC doğrulaması):

| Sürüm | Ortalama |
|---|---|
| üç dallı | 6,954 |
| xLSTM+TimeXer | 7,018 |
| xLSTM+Mamba | 7,186 |
| Mamba+TimeXer | 7,197 |

- Betimsel olarak, seçimde kullanılmayan bir gözlem: iki dallı sürümlerde no-BCE kontrolü BCE'li sürümden her zaman kötü değil. xLSTM+TimeXer'de 1 saatte 6,28'e 6,33; Mamba+TimeXer'de 4 saatte 7,78'e 7,93. Etiket gözetiminin katkısı yalnızca üç dallı sürümde iki ufukta da olumlu. Makalede buna nasıl yer verilmeli? (Soru 4.)

## C. Bu turda eklenenler (commit'lenmemiş)

- **Karar 8, Chronos-2** (`docs/kararlar.md`; `scripts/run_chronos.py`, `scripts/score_chronos.py`):
  - zero-shot, aynı 96 adımlık pencere;
  - geçmiş eş değişkenler (ölçülen seriler ve açık gök zarfı), gelecek eş değişken (t+1…t+16 açık gök zarfı);
  - 0,5 kantil, 16 adım; çıktı bir eğitim klasörü biçiminde (`results/deep/<veri seti>/chronos2/seed0/`), test dosyasında etiket yok.
  - Kaggle'da ayrı bir adım (`scripts/kaggle_session.py: training_plan`, `planned_runs`: Chronos-2 yalnızca seed0).
  - Bulut Hugging Face'e erişemediği için küçük, rastgele ağırlıklı bir Chronos-2 ağıyla test edildi (`tests/test_chronos.py`).
- **`scripts/select_rivals.py`:** tohumsuz modeller (smart persistence, Chronos-2; etiket "single") rakip seçimine bu tahminle katılıyor (`with_single_as_mean`). Önceki sürümde `select_rival` yalnızca "seed mean" okuduğu için RIVAL_POOL hiç tamamlanamazdı.
- **Karar 9, test puanlamasının ayrıntıları** ve `pvtr/stats.py`:
  - iki aşamalı gün bloğu bootstrap'ı (eşleştirilmiş tohum indeksi), 10 000 tekrar, rastgele sayı tohumu 20261121;
  - üstünlük testi (farkın tek yönlü %95 üst sınırı < 0) ve koruma şartı (oranın üst sınırı < 1,02);
  - kesişim-birleşim;
  - 3 günlük hareketli bloklar;
  - Diebold–Mariano (Bartlett HAC; h−1, 2h ve Newey–West gecikmesi; HLN);
  - ikincil karşılaştırmalarda Holm.

  Test puanlama betiği bir sonraki pakette.
- **Kaggle planı** (`kaggle/pvtr_train.ipynb`): 5. oturum (`trgnet-l0.1`, `trgnet-l0`, `trgnet-oracle-l0.1`, `chronos2`; dört veri seti).
- **Testler:** `test_chronos.py`, `test_stats.py`; `test_kaggle.py` ve `test_scoring.py`'ye eklemeler. Toplam 122.

## Kontrol etmeni istediklerim

1. İnceleme 18'in maddeleri (özellikle K1) gerçekten kapandı mı?
2. **Karar 8 ve `run_chronos.py`:**
   - Chronos-2'nin girdileri diğer modellerle adil mi?
   - Gelecek eş değişkende bir sızıntı var mı (açık gök zarfı t anında biliniyor mu)?
   - 0,5 kantilin nokta tahmini olarak kullanılması doğru mu?
   - Kaggle'da çalışmasını engelleyebilecek bir şey görüyor musun (pip kurulumu, model indirme, `predict` çağrısı)?
3. **Karar 9 ve `pvtr/stats.py`:** karar 2.2–2.4'ü doğru uyguluyor mu?
   - Bootstrap'ın tohum eşleştirmesi;
   - p'nin ve reddin tanımı;
   - hareketli bloklar;
   - DM'nin HAC ve HLN hesabı;
   - Holm.

   Nokta tahmininin "tohum başına nRMSE'nin ortalaması" olması uygun mu?
4. **B'deki gözlem:** iki dallı sürümlerde BCE'nin katkısının tutarsız olması makalede nasıl raporlanmalı? Karar 6 ve 9'a bir şey eklenmeli mi?
5. **Seçim betikleri:** `select_rivals.py`'nin "single" tahminleri işlemesi doğru mu? Sıralama güvenceleri yeterli mi?
6. **Belgeler:** kod ve belgeler (README, `docs/paper-trace.md`, kararlar 6–9) tutarlı mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
