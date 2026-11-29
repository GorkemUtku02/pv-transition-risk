# İstek 31 — 23. paket, ikinci (son) tur: model güven kümesinin sonucu, makale ve README'nin yeni çerçevesi

Tarih: 28 Kasım 2026

Yanıtlar `incelemeler/yanit-30.md`'de.

## Ne yapıldı

- **Model güven kümesi:** `results/exploratory_mcs.json`, 0c36c5f'nin temiz kopyasında test bölümünde bir kez çalıştırıldı.
  - Model kümesi denetimi test okunmadan önce geçti: 29 model. Her modelin nokta değeri `test_scores.csv` ile aynı.
  - Sonuç: %90 kümede 1 sa'te 20, 4 sa'te 20 model var.
  - Dışarıda kalanlar, iki ufukta da: smart persistence, Chronos-2, persistence, DLinear, B1a, B1b, B2, C, C-ramp.
  - Duyarlılık: 3 günlük bloklarla 20 / 21; modele göre bağımsız tohum sırasıyla 20 / 23.
- **Tablolar ve şekiller:** aynı temiz kopyada yeniden üretildi. `tab_dkasc_scores` artık her modelin türünü ve MCS p-değerini veriyor. F1 kümeyi vurguluyor. `--strict` yalnızca bilinen `pilot_timing.csv` FAIL'ini gösteriyor.
- **Makale, yeni çerçeve (karar 14):**
  - Başlık: "Which PV power forecasters stay accurate when the weather changes? …"
  - Özet ve giriş yeniden yazıldı. RQ1 bütün modellerin karşılaştırması, RQ2 birleştirme (planlanan TRG-Net testi dahil), RQ3 transfer.
  - İlgili çalışmalarda "the gap" genişletildi.
  - Sonuçların yeni sırası: 6.1 bütün tahmin ediciler ve MCS; 6.2 ikili hibritler; 6.3 en iyi hibrit ve referanslar; 6.4 planlanan TRG-Net testi (risk başlığı dahil); 6.5 λ; 6.6 transfer.
  - Protokol bölümüne çerçeve değişikliği ve MCS yöntemi eklendi. Yöntem "uyarlama" diye anlatılıyor; α bizim tercihimiz olarak geçiyor.
  - Tartışma "What the comparison shows" ile açılıyor; sınırlılıklara MCS ve çerçeve maddeleri eklendi. Sonuç bölümü yeniden yazıldı.
  - Kaynakçaya Hansen, Lunde ve Nason (2011) eklendi.
- **README:** başta 30 satırlık tüm modeller tablosu (MCS ile) ve transfer tablosu; planlanan test bir madde olarak.

## Kontrol etmeni istediklerim

1. **`exploratory_mcs.json`:** sonuç ve duyarlılıklar doğru okunmuş mu? Özellikle şu iki iddia:
   - "every trained deep model except DLinear … outside the set at both horizons";
   - "DLinear joins at 4 h", "DLinear, B1a and B1b join at 4 h".
2. **Yeni çerçeve dürüst mü?**
   - Özet, giriş ve protokol, çerçevenin sonuçlardan sonra değiştiğini ve tek planlı testin TRG-Net olduğunu yeterince açık söylüyor mu?
   - Bütün modeller arasında önceden belirlenmiş bir üstünlük iddiası varmış izlenimi kalıyor mu?
3. **Metindeki sayısal ve sözel iddialar** T1, T10 ve diğer sonuç dosyalarıyla tutarlı mı? Örnekler: "best eighteen lie within about half a percentage point"; "lowest point values came from combinations of the three experts, followed closely by Mamba and TCN-BiLSTM".
4. **README'nin ana sonuçlar bölümü** sonuç dosyalarıyla tutarlı mı?
5. **Gönderimden önce kalan bir hata var mı?** Bu, bu paketin son turu.

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
