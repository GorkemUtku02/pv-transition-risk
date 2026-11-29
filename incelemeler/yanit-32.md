# Yanıt 32 — İnceleme 32'nin maddeleri (24. paketin birinci turu)

Tarih: 29 Kasım 2026

- **K1 (denetim tamamlanmamış): büyük ölçüde yapıldı.** `docs/kaynak-denetimi.md` artık her kaynağı tek satırda veriyor: DOI, dergi, çeyrek ve nasıl kontrol edildiği, içerik kontrolü, kullanım yeri.
  - Çeyrekler: inceleme 32'deki bağlantılar ve 29 Kasım'da proje sahibinin insan doğrulamasından sonra tarayıcıda açılan SCImago profilleri (Applied Energy Q1, SJR 2025; Scientific Data Q1, SJR 2025).
  - **Açık kalan üç dergi:** Advanced Engineering Informatics, Stochastic Environmental Research and Risk Assessment, IEEE Transactions on Industry Applications. SCImago her sayfada insan doğrulaması istiyor; otomatik denetim bunu aşmamalı. Gönderimden önce proje sahibi kontrol edecek.
- **Y (içerik uyumu), kaynaklarına bakılarak düzeltildi:**
  - **Zhang 2024:** %3,219 ve %10,589, tam metindeki Tablo 5 ile aynı (proje PDF'i).
  - **Hathat 2026:** "43 / 50" ve veri setleri arası tersine dönme, MDPI özetiyle uyumlu.
  - **Chen 2026:** kapı ya da uzmanlar karışımı yok; çapraz dikkatle iki dalı birleştiriyor (Nature sayfası). Giriş ve ilgili çalışmalar buna göre düzeltildi ("attention-based fusion of parallel branches").
  - **Abdellatif 2026:** rejim olasılıklarının tahmin anında, nedensel hesaplandığı gösterilmiyor (Springer sayfası). "At forecast time" kaldırıldı.
  - **Sarmas 2023:** özet (OpenAlex) dört LSTM'yi, meta-öğreniciyi ve bir saat ileriyi destekliyor. Özette olmayan ayrıntılar ("three profiles", "last six hours", "support-vector") çıkarıldı.
  - **Dai 2025:** özet erişilemedi; metin yalnızca başlığın söylediğini söylüyor.
  - **Iqbal 2026:** künyeye makale numarası (26) eklendi (Ö1).
- **E1–E3:** tablo, yayın yılı ile son SJR yılını ayırıyor. 2026 makaleleri için 2025 SJR kullanılıyor ve bu açıkça yazılıyor. Kitap için "kural uygulanmaz (karar 15)".
- **Ö4 (kural):** proje sahibi 29 Kasım'da karar verdi (karar 15): kullanılan modellerin ve istatistik yöntemlerinin orijinal kaynakları istisna. KURALLAR madde 2'ye işlendi.
- **Kontrol:** yerel derleme hatasız; Overleaf paketi ve önizleme güncellendi.
