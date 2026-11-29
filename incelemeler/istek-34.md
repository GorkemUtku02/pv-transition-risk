# İstek 34 — 25. paket, birinci tur: makalenin Solar Energy'ye gönderime hazırlanması

Tarih: 29 Kasım 2026

Proje sahibi hedef dergiyi Solar Energy olarak seçti (yazarlar taslaktaki gibi, fon yok, repo gönderimde private
olacak). Makale derginin "Guide for authors" kurallarına göre yeniden yazıldı, iki keşifsel kontrol ve yeni şekiller
eklendi (karar 16). Kod commit'i c6870e4; sonuç dosyaları ve `paper/generated/` bu commit'ten temiz bir kopyada
üretildi ve bu istekle birlikte repoda.

## Ne değişti

- **Makale** (`paper/main.tex`, `paper/sections/*.tex`): numaralı kaynaklar (`elsarticle-num`), literatür taraması
  girişte (dergi bunu istiyor), ana metin yaklaşık 5500 kelime (dergi: 4000–6000), ayrıntılar ve yedi ek tablo
  `paper/supplementary.tex`'te. Ana metinde 5 tablo, 6 şekil. `related.tex` girişe taşındı.
- **Yeni kaynaklar** (`paper/references.bib`, `docs/kaynak-denetimi.md`): Zhu 2025, Yan 2026, Liu J. 2026, Liu Y. 2025
  (dördü Solar Energy, proje PDF'lerinden tam metin okundu); Zheng 2026 (Scientific Reports), Guarino 2026 (Energy
  Conversion and Management), Husein 2026 (Computers, MDPI) yalnızca özetlerinden. DKASC veri kaynağı eklendi.
- **Karar 16** (`docs/kararlar.md`): `scripts/metric_robustness.py` → `results/exploratory_metric.json` (nRMSE ve nMAE
  sıralamaları); `scripts/expert_diversity.py` → `results/exploratory_diversity.json` (üç uzmanın hata korelasyonu,
  aynı işaret payı, sonradan bakınca en iyi uzman); `scripts/make_data_figure.py` → `F0_regimes_example` (yalnızca
  eğitim bölümü, günler kuralla). Betikler kararın yazılmasından önce geliştirme kopyasında bir kez çalıştırıldı; bu,
  kararda yazıyor.
- **Şekiller**: `scripts/make_paper_figures.py` (F1–F3 dergi ölçüsünde yeniden, S1 ve grafik özet yeni);
  `paper/figures_src/*.tex` (akış ve TRG-Net şemaları, TikZ, veri yok).
- **Tablolar ve makrolar**: `scripts/make_latex.py` (tab_diversity, tab_metric; Metric*, Div*, Feas* makroları).
- **Gönderim dosyaları**: `paper/highlights.txt`, `paper/cover_letter.md` (taslak; hakem adları boş),
  `docs/gonderim-listesi.md`. Testler: `tests/test_supplementary_checks.py` (toplam 161).

## Neye bakılsın

1. **Metin ve sonuçlar.** Metindeki her sayı makrodan ya da üretilmiş tablodan mı geliyor? İddialar sonuç dosyalarıyla
   uyuşuyor mu? Özellikle: "at 1 h the best eighteen lay within about half a percentage point"; "the static ensemble
   closed less than a tenth of that gap" (`exploratory_diversity.json` ve `test_scores.csv`); "most of them were also
   biased low in the transitions at 1 h" (tab_metric'teki nMBE); "xLSTM was the worst in five of the six cases";
   DHI'sız modeller için "within about 0.2 percentage points"; "74 validation days".
2. **Literatür iddiaları.** Girişteki ve tartışmadaki ifadeler kaynaklarına uyuyor mu? Özellikle şu genelleme: "Most
   use a single site or retrain at each site, and few ask whether the gains exceed what the choice of test days alone
   could produce." Kaynakların bir şeyi söylemediği halde onlara atfedilen bir ifade kaldı mı?
3. **Yeni dergilerin çeyreği** (SCImago, en son yıl, bağlantıyla): Solar Energy, Scientific Reports, Energy
   Conversion and Management, Computers (MDPI). Q1/Q2 olmayan varsa yaz; o kaynak çıkarılacak.
4. **Karar 16'nın betikleri.** `metric_robustness.py`: tohum başına ortalama, Oracle'ın dışarıda kalması, Spearman.
   `expert_diversity.py`: tohum eşleşmesi, "sonradan bakınca en iyi uzman" tanımı, test tahminlerinin seçim kapısından
   okunması. `make_data_figure.py`: gün seçme kuralı, yalnızca eğitim bölümü. Hata ya da sızıntı var mı?
5. **Şekiller ve tablolar.** İçerik sonuçlarla aynı mı, etiketler ve başlıklar doğru mu? Ana metindeki "Supplementary
   Table S1–S7" ve "Fig. S1" göndermeleri `supplementary.tex`'teki sırayla eşleşiyor mu?
6. **Dergi kuralları.** Highlights (3–5 madde, en çok 85 karakter), en çok 6 anahtar kelime, numaralı kaynaklar,
   yapay zekâ beyanının başlığı ve yeri, fon cümlesi, veri ve kod erişimi (repo private olacak), ön yazının istenen
   kısımları.
7. **Dürüstlük.** Keşifsel analizler her yerde öyle etiketli mi? Çerçeve değişikliği ve karar 16'nın zamanlaması doğru
   anlatılıyor mu? Olumsuz sonuç eksiksiz mi?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
