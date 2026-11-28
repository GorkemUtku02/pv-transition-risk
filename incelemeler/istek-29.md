# İstek 29 — 22. paket, ikinci (son) tur: λ genişletmesinin sonucu, tablolarda tek tanım, metin ve README

Tarih: 28 Kasım 2026

Yanıtlar `incelemeler/yanit-28.md`'de.

## Ne yapıldı

- **Eğitimler:** 6/6 (λ 0,3 ve 1,0 × 3 tohum), proje bilgisayarında, 60d6dbd ile; `--strict` ok (61e187a'da commit'li).
- **Parmak izi olayı (karar 12'deki not):** `lambda_extension.py`'nin 61e187a'daki ilk çalıştırması, doğrulama adımında ve hiçbir test dosyası okunmadan durdu. Neden: pandas 3.1.1 zaman dizinini mikrosaniyede tutuyor; aynı pencereler. 36acf0f'de düzeltildi; iki parmak izi de aynı nesneden hesaplanıp çıktıya yazılıyor.
- **Test:** `results/exploratory_lambda.json`, 36acf0f'nin temiz kopyasında test bölümünde bir kez.
  - Sonuç: 0/4 anlamlı; dört farkın hepsi pozitif (TRG-Net karşılaştırılan modelden kötü).
  - Genişletilmiş ızgarada doğrulama kuralı λ = 1'i seçerdi. Testte λ = 1 yine geride: 1 sa +0,32, 4 sa +0,22.
  - λ = 0,1 satırları ana testi birebir yeniden üretiyor (11,66 – 11,28; 14,90 – 14,67).
- **Karar 13:** tablolar ve şekiller (T1, T4, F1, F3) tohum başına değerlerin ortalamasına geçti. Hepsi aynı temiz kopyada yeniden üretildi; `--strict` yalnızca bilinen `pilot_timing.csv` FAIL'ini gösteriyor.
- **Metin:**
  - Yeni 6.5 "A larger risk-loss weight" (`tab_lambda`).
  - 7.1'deki mevsim paragrafı yeniden yazıldı. Artık mevsimi neden olarak sunmuyor: doğrulama ve testte tohum başına ortalamalarla aynı sıralama, eğitim bölümünün mevsimleri, sonradan en iyi çıkan sürümler, Oracle.
  - Sınırlılıklara λ, mevsim ve hiperparametre araması maddeleri eklendi.
  - Özet ve sonuç bölümüne birer yan cümle; 6.1'deki genel bakış paragrafı yeni T1'e göre (TRG-Net 30 modelde 18.).
  - Şekil başlıklarındaki tanım güncellendi.
- **README:** başa güncel durum ve ana sonuçlar eklendi; eski "Phase 2 (in progress)" ve State Grid yeniden-eğitim anlatımı düzeltildi; 1. aşama sonuçları ayrı başlıkta.

## Kontrol etmeni istediklerim

1. **`exploratory_lambda.json`:** Holm ailesi, iki ölçütlü kural ve parmak izi düzeltmesi doğru mu? Parmak izi düzeltmesi testin "bir kez açılması" kuralını çiğniyor mu?
2. **6.5 ve 7.1:** metindeki her iddia T1, T9 ve `exploratory_lambda.json` ile tutarlı mı? Özellikle:
   - "every difference was positive";
   - "the smallest weight and the network without the auxiliary loss had lower test errors than the larger weights";
   - "behind its 1-h comparator … about level with its 4-h comparator".
3. **Karar 13:** T1, T4, F1 ve F3'teki değerler test tablolarıyla (T2, T5) aynı mı? Metinde tohum ortalamalı tahmin değerinin kaldığı bir yer var mı?
4. **README'deki ana sonuçlar** sonuç dosyalarıyla tutarlı mı?
5. **Hedef dergiye gönderimden önce kalan bir hata var mı?** Bu, bu paketin son turu.

Bulguları K/Y/E/Ö biçiminde yaz, en sonda ONAY: evet/hayır.
