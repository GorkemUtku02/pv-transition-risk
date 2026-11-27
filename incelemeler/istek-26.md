# İstek 26 — 21. paket, birinci tur: makalenin ilk taslağı (LaTeX) ve yeni bir keşifsel analiz

Tarih: 26 Kasım 2026 (7. madde 27 Kasım'da eklendi)

## Ne var

- **`paper/`:** LaTeX kaynağı (Overleaf için).
  - `main.tex`: Elsevier `elsarticle`; hedef dergi henüz seçilmedi.
  - `sections/*.tex`: özet, giriş, ilgili çalışmalar, veri, modeller, protokol, sonuçlar, tartışma, sonuç, beyanlar.
  - `references.bib`: DOI'li her girdi 26 Kasım'da Crossref'te kontrol edildi.
- **`scripts/make_latex.py`:** sonuç dosyalarından tabloları (`paper/generated/tab_*.tex`) ve metindeki bütün sayıların makrolarını (`paper/generated/numbers.tex`) yazıyor. Metinde elle yazılmış sonuç sayısı yok. İstisna: veri tanımlayıcısının istatistikleri, tarihler, test gün sayısı.
- **`paper/generated/`:** bu commit'in temiz kopyasında üretildi (kayıtlarıyla).
- **`paper/local_check.tex`:** yalnızca yerel derleme denetimi için. Bulutta `elsarticle` yok; Overleaf `main.tex`'i kullanıyor.

## Kontrol etmeni istediklerim

1. **Metindeki her iddia sonuç dosyalarıyla tutarlı mı?** Özellikle şunlara bak:
   - özet;
   - 6.1 (planlanan test);
   - 6.4 (keşifsel: "significant" yalnızca iki ölçüt birlikte sağlanınca);
   - 6.5 (transfer: "none beat smart persistence at 1 h", "Chronos-2 four of six", "xLSTM worst in five of six");
   - tartışmadaki doğrulama–test karşılaştırması.
2. **Protokolün sunuluşu dürüst mü?**
   - Ana iddianın 25 Kasım'da yeniden tanımlanması (karar 4) ve iki dallı sürümlerin sonradan eklenmesi (karar 6) açıkça yazılmış mı?
   - "Pre-registered" ya da "confirmatory" gibi fazla iddialı bir ifade var mı?
   - Keşifsel analizler ve Oracle (karar 11) doğru etiketlenmiş mi?
3. **İlk resmi test çalıştırmasının hatası ve prova** (karar 9 notu) yeterince ve doğru anlatılmış mı?
4. **Transfer bölümü:**
   - TSI varsayımı ve ağırlık kontrolü (karar 10) doğru anlatılmış mı?
   - "TRG-Net transferred better than its comparator" ifadesi betimsel sınırları aşıyor mu?
5. **Kaynaklar:** atıflar doğru yerde mi? Kaynak kuralı (karar 3) çiğneniyor mu? Kontrol edilmemiş konferans girdileri (xLSTM, TimeXer, PatchTST, iTransformer, LightGBM) ve arXiv girdileri (Mamba, Chronos-2) doğru mu?
6. **Bilimsel yazım:** eksik ya da yanlış bir yöntem ayrıntısı, belirsiz bir tanım, tutarsız bir terim var mı?

7. **Yeni keşifsel analiz (27 Kasım; henüz test bölümünde ÇALIŞTIRILMADI):** `scripts/pairwise_hybrids.py`.
   - **Soru:** iki modeli birleştirmek, birleştirilen modellerin her birinin hatasını düşürüyor mu?
   - **Aile:** 6 ikili hibrit (üç eşit ağırlıklı ortalama ve dosyadaki λ ile üç iki dallı TRG-Net), her biri iki bileşenine karşı, 1 sa ve 4 sa: 24 karşılaştırma. Holm 24'ün hepsi üzerinde; karar 11'deki iki ölçütlü kural.
   - **Tanım:** `docs/kararlar.md`, karar 11'in sonundaki "Ek (27 Kasım 2026)".
   - **Prova:** doğrulama bölümünde çalıştı; test dosyası açılmadı.
   - **Ayrıca:** tablo T8 (`make_paper_tables.py`), `tab_pairwise` ve `PairwiseN`/`PairwiseSig` makroları (`make_latex.py`), 2 yeni test (toplam 146).
   - **Kontrol etmeni istediklerim:**
     - Tahminler `score_test_split.py` ile aynı yoldan mı kuruluyor (aynı satırlar, tohum eşleşmesi, ikili ortalama)?
     - Aile ve Holm kapsamı doğru mu?
     - Sonuçları görmeden önce sabitlenmiş sayılır mı, yoksa T1'deki nokta değerleri görüldüğü için seçim yanlılığı var mı? Bunun dürüst bir ifadesi ne olmalı?
     - Betikte, test bölümünde bir kez çalıştırılmadan önce düzeltilmesi gereken bir hata var mı?

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
