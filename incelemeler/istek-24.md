# İstek 24 — 20. paket, birinci tur: keşifsel karşılaştırmalar, tablolar ve şekiller (karar 11)

Tarih: 26 Kasım 2026

## Durum

- DKASC testi (karar 9) ve transfer (karar 10) birer kez puanlandı; sonuçlar ve kontrol kayıtları depoda (a935961, 876401f).
- Bu paketteki her şey test bölümleri açıldıktan **sonra** yazıldı. Karar 11 bunu kayda geçiriyor.
- Betikler beb0e7c'de commit'lendi. Sonuçlar bu commit'in temiz kopyasında üretildi:
  - `results/exploratory_test.json`
  - `results/paper/tables/*.csv`, `results/paper/tables.md`
  - `results/paper/figures/F1–F3` (png, pdf)

## Dosyalar

- **`scripts/exploratory_comparisons.py`:**
  - En iyi hibrit (havuz: üç ikili + karar 7'nin altı birleştirmesi) ve en iyi tek model (havuz: sekiz derin model + LightGBM) doğrulamada, kural 2.2 ile seçiliyor.
  - Ufuk başına sekiz karşılaştırma var; karar 9'un istatistikleri kullanılıyor, Holm ufuk içinde.
  - Tahminler `score_test_split.py`'nin fonksiyonlarıyla kuruluyor.
- **`scripts/make_paper_tables.py`, `scripts/make_paper_figures.py`:** yalnızca sonuç dosyalarını okuyor.
- **Testler:** `tests/test_paper_outputs.py`. Toplam 142 test.

## Kontrol etmeni istediklerim

1. **Keşifsel tasarım dürüst mü?**
   - Havuzlar ve doğrulamada seçim, test sonucunun karşılaştırmaları seçmesini önlemeye yetiyor mu?
   - "Keşifsel" etiketi her çıktıda (JSON, T7, F2) açık mı?
   - Holm'un kapsamı (ufuk içinde sekiz karşılaştırma) uygun mu?
2. **Tablolar ve şekiller sonuç dosyalarıyla tutarlı mı?** Yanlış etiketlenmiş bir satır, yanlış ufuk, yanlış yönde fark var mı? Örnek: F2'de fark = TRG-Net − öteki; < 0 TRG-Net lehine.
3. **F2'deki tekrar:** "en iyi tek model" planlanan "en güçlü rakip"le aynıysa F2'de gösterilmiyor. Bu doğru mu?
4. **Bootstrap üst sınırı ile p-değeri ayrışıyor.** Bazı karşılaştırmalarda yüzdelik üst sınır < 0 iken sıfıra kaydırılmış p büyük (ör. keşifsel 1 sa en iyi hibrit vs en iyi tek model: üst sınır −0,03, Holm p 0,40; transfer sg1 4 sa: üst sınır −1,37, p 0,12).
   - Bunun nedeni ne olabilir?
   - Makalede nasıl raporlanmalı? Karar 9: ana karar üst sınırla; Holm p ile.
5. **Makaleye geçmeden önce düzeltilmesi gereken bir şey var mı?**

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
