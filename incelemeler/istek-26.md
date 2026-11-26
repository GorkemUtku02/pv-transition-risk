# İstek 26 — 21. paket, birinci tur: makalenin ilk taslağı (LaTeX)

Tarih: 26 Kasım 2026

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

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
